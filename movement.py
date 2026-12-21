import math
from dataclasses import dataclass, replace
from utils import GRAVITY, clamp, mean

TICK = 1/240+1e-9  # s; the longest step of the live clock
SPEED_EPSILON = 1e-9  # m/s; less than 5e-12 m per 240 Hz tick

def coverage(position, defensive_depth, eff, press, instructions, transition, k,z,attacking,team):
    pos,base_x,depth=position(k,team,"attack" if attacking else "defend"); side=base_x/.75
    if not attacking: depth=defensive_depth(k,team)
    mobility=(eff(k,'pace')+eff(k,'work_rate'))/200
    x=side*.75+clamp(z-side*.75,-1,1)*mobility*(.25 if attacking else .18+.22*press[team])
    y=clamp(depth+(.12 if attacking else -.12)*mobility,0,1)
    instruction=instructions[team]
    if instruction and instruction[0]==k:
        problem,zone=instruction[1:]
        if not attacking and problem!="limited_attack": x+=.20*(zone*.75-x); y+=.12*(.35-y)
        if attacking and problem=="limited_attack": y=min(1,y+.08)
    if not attacking:
        x*=.92; y+=.10*(.35-y)
        if transition==team: y+=.06*mobility
    elif transition==team:
        y=min(1,y+.08*mobility)
    target=.75 if attacking else .35
    return math.exp(-1.8*(x-z*.75)**2-2*(y-target)**2)*(.8+.2*eff(k,'off_the_ball' if attacking else 'positioning')/100)

def support_targets(ball, teammates, opponents, offside, intelligence, supporters=3):
    """Coordinated support from live space, in team-relative metres (x attacks, y from centre).

    Candidate points ring the ball; each offers an open lane, free space and a gain
    in positional threat (xT). Football intelligence decides how much a player
    weighs that opportunity against the run it costs. Greedy assignment keeps
    supporters apart, so the shape emerges from space instead of fixed slots.
    """
    from passing import pitch_value
    def lane(target):
        x,y=target[0]-ball[0],target[1]-ball[1]
        length=x*x+y*y
        clearance=5.
        for px,py in opponents:
            t=clamp(((px-ball[0])*x+(py-ball[1])*y)/length,0,1)
            clearance=min(clearance,math.hypot(px-ball[0]-t*x,py-ball[1]-t*y))
        return clearance
    here=pitch_value((ball[0],34+ball[1]),0)
    opportunities=[]
    for radius in (7.,13.,20.):
        for step in range(12):
            angle=step*math.pi/6
            target=(min(clamp(ball[0]+radius*math.cos(angle),3.15,101.85),offside),clamp(ball[1]+radius*math.sin(angle),-32.3,32.3))
            if math.dist(target,ball)<1: continue
            space=min((math.dist(target,o) for o in opponents),default=10.)
            gain=pitch_value((target[0],34+target[1]),0)-here
            opportunities.append((target,lane(target),min(space,10.),gain))
    if not opportunities: return {}
    scale=max(abs(o[3]) for o in opportunities) or 1.
    targets={}
    while len(targets)<min(supporters,len(teammates)):
        best=None
        for k,position in teammates.items():
            if k in targets: continue
            for target,clearance,space,gain in opportunities:
                spacing=min((math.dist(target,v) for v in targets.values()),default=10.)
                if spacing<6: continue
                # Opportunity in [0,3]: open lane, free space, threat gain relative to the options.
                value=clearance/5+space/10+gain/scale
                score=intelligence[k]*value-math.dist(position,target)/10
                if best is None or score>best[0]: best=(score,k,target)
        if best is None: break
        targets[best[1]]=best[2]
    return targets


def pressure_reach(ball, defensive_width, defensive_depth, eff, k,team):
    x=ball[0]/105 if team==0 else 1-ball[0]/105
    y=(ball[1]-34)/34*(1 if team==0 else -1)
    wide=defensive_width(k,team)
    distance=math.hypot(105*(defensive_depth(k,team)-x),34*(wide-y))
    return math.exp(-distance/(12+(.5*eff(k,'pace')+.5*eff(k,'acceleration'))/5))

def step_player(x,y,vx,vy,tx,ty,pace,acceleration,agility,dt):
    top=3+7*pace/99
    accel=1+5*acceleration/99
    brake=accel*(1+agility/99)
    return step_player_si(x,y,vx,vy,tx,ty,top,accel,brake,dt)


def body_frame(facing):
    """World-space unit axes (forward, right, up); angles are in radians."""
    if not math.isfinite(facing):
        raise ValueError('Invalid facing')
    c,s=math.cos(facing),math.sin(facing)
    return (c,s,0.),(s,-c,0.),(0.,0.,1.)


@dataclass(frozen=True)
class BodyPose:
    """Independent heading, forward/right lean angles, footprint semi-axes (m).

    Lean may rotate existing upper-body zones. The footprint is a separate
    base-of-support ellipse, not a ball collider.
    """
    facing: float
    lean: tuple
    footprint: tuple

    def __post_init__(self):
        if not math.isfinite(self.facing) or any(not isinstance(v,tuple) or len(v)!=2 or not all(math.isfinite(x) for x in v) for v in (self.lean,self.footprint)) or math.hypot(*self.lean)>=math.pi/2 or min(self.footprint)<=0:
            raise ValueError('Invalid body pose')


def yaw_rate_limit(speed):
    # Provisional game-feel rates, not measured human yaw limits.
    return math.radians(360 if speed<1 else 270 if speed<4 else 180)


def step_facing(facing,target,turn_rate,dt):
    """Rotate towards an independently chosen heading at a bounded rad/s."""
    if not all(math.isfinite(v) for v in (facing,target,turn_rate,dt)) or turn_rate<0 or dt<=0:
        raise ValueError('Invalid facing or turn rate')
    delta=math.remainder(target-facing,math.tau)
    return math.remainder(facing+clamp(delta,-turn_rate*dt,turn_rate*dt),math.tau)


@dataclass(frozen=True)
class PlayerIntent:
    """A chosen target/heading based on a cue, with nonnegative response delay.

    Cue times may precede ball release. Predictions can be wrong; the caller
    supplies the observed target, never a guaranteed future ball position.
    """
    target: tuple
    facing: float
    observed_at: float
    delay: float
    expected_at: float | None = None
    # Velocity to pass through the target with; None means stop there.
    arrival: tuple | None = None
    # A point the player keeps an eye on (the ball, an attacker). With one,
    # the body chooses its heading as it moves (travel_facing): it watches
    # while backpedalling or shuffling, turns to run over a longer recovery,
    # and faces the point again once there. ``facing`` is then unused.
    watch: tuple | None = None

    def __post_init__(self):
        if not isinstance(self.target,tuple) or len(self.target)!=2 or not all(math.isfinite(v) for v in (*self.target,self.facing,self.observed_at,self.delay,self.ready_at)) or self.delay<0:
            raise ValueError('Invalid player intent')
        if self.expected_at is not None and (not math.isfinite(self.expected_at) or self.expected_at<self.observed_at):
            raise ValueError('Invalid predicted arrival time')
        if self.watch is not None and (not isinstance(self.watch,tuple) or len(self.watch)!=2 or not all(math.isfinite(v) for v in self.watch)):
            raise ValueError('Invalid watch point')
        if self.arrival is not None and (not isinstance(self.arrival,tuple) or len(self.arrival)!=2 or not all(math.isfinite(v) for v in self.arrival)):
            raise ValueError('Invalid arrival velocity')

    @property
    def ready_at(self):
        return self.observed_at+self.delay


def step_reacting_player(state,facing,active,pending,time,dt,*,top,accel,brake,turn_rate,side_speed,back_speed,lateral_accel=None,falloff=None,turn_slow=None,brake_taper=None,load=1.,coast=0.):
    """Continue the current intent until a new one is ready; split at that time.

    Returns (movement state, facing, active intent). Passive collisions are
    independent of this command delay. The caller can replace pending cues.
    """
    if not all(math.isfinite(v) for v in (time,dt,time+dt)) or dt<=0 or active.ready_at>time+1e-12:
        raise ValueError('Invalid reaction step or active intent')
    if pending is not None and pending.observed_at<active.observed_at:
        raise ValueError('Stale pending intent')
    waiting=dt if pending is None else clamp(pending.ready_at-time,0,dt)
    for duration,intent in ((waiting,active),(dt-waiting,pending)):
        if duration>0:
            speed=math.hypot(*state[2:])
            state=step_player_si(*state,*intent.target,top,accel,brake,duration,
                                 facing=facing,side_speed=side_speed,back_speed=back_speed,lateral_accel=lateral_accel,falloff=falloff,brake_taper=brake_taper,load=load,coast=coast,
                                 arrival=intent.arrival,
                                 remaining=None if intent.expected_at is None else intent.expected_at-(time+dt-duration if intent is pending else time))
            # Individual body rotation slows with speed; balance reduces the penalty.
            rate=(yaw_rate_limit(speed) if turn_rate is None else
                  turn_rate/(1+turn_slow*min(1.,speed/top)**1.35) if turn_slow is not None else turn_rate)
            heading=intent.facing if intent.watch is None else travel_facing(
                state[:2],state[2:],facing,intent.target,intent.watch,top=top,accel=accel,
                side_speed=side_speed,back_speed=back_speed,turn_rate=rate)
            facing=step_facing(facing,heading,rate,duration)
    if pending is not None and pending.ready_at<=time+dt:
        active=pending
    return state,facing,active


def ballistic_vertical(speed,time):
    """Vertical displacement and velocity under the shared gravity constant."""
    return speed*time-.5*GRAVITY*time*time,speed-GRAVITY*time


# Take-off. The legs give one push: the attribute sets its vertical speed V,
# and a flatter push is faster, V*(1+PUSH_FLAT*cos(elevation)). PUSH_FLAT is
# fitted to two sources: elite keepers' far-leg push of 2.7 m/s sideways and
# 3.1 m/s up (Ibrahim et al. 2019), and standing long jumps leaving at about
# 35 degrees faster than a vertical jump (Wakai & Linthorne 2005).
PUSH_FLAT=.3
# Backward pushes are weaker than forward or sideways ones (estimate).
PUSH_BACK=.5
# (vertical capacity standing, extra with a full run-up, share of the run-up
# kept in the air). One foot alone gives about .77 of a two-foot jump's speed
# (unipodal 20-21 cm against CMJ 34 cm); with a run-up the two styles reach
# about as high (J Appl Biomech 1996), one foot keeping more of its speed.
# The run-up gain and kept shares are estimates.
TAKEOFF={'two':(1.,.08,.5),'one':(.77,.18,.8)}
RUNUP=3.  # m/s of approach that gives the whole run-up gain (estimate)


def push_speed(capacity,elevation):
    """Push speed (m/s) at an elevation angle (rad) for vertical capacity V."""
    return capacity*(1+PUSH_FLAT*math.cos(elevation))


def push_elevation(capacity,vertical):
    """Flattest elevation whose push still gives this vertical speed, or None."""
    top=math.radians(82)  # push_speed*sin peaks here for PUSH_FLAT .3
    if vertical>push_speed(capacity,top)*math.sin(top): return None
    low,high=0.,top
    for _ in range(40):
        mid=(low+high)/2
        if push_speed(capacity,mid)*math.sin(mid)<vertical: low=mid
        else: high=mid
    return high


def push_reach(facing,direction):
    """Share of the forward horizontal push available in a world direction."""
    f,r,_=body_frame(facing)
    forward=direction[0]*f[0]+direction[1]*f[1]
    side=direction[0]*r[0]+direction[1]*r[1]
    return 1/math.hypot(forward/(1 if forward>=0 else PUSH_BACK),side)


def plan_takeoff(capacity,approach,facing,vertical,wanted,top,foot='two',runup=True):
    """Jump for a planned vertical speed and wanted air velocity (m/s).

    The run-up is braked to the style's kept share; the rest of the push is
    shared between height and the horizontal change still wanted. Returns
    (Jump fields: vertical speed, horizontal push) or None if out of reach.
    ``runup`` False means the capacity already includes the approach speed
    (V2 jump_height), so the run-up gain is not applied a second time.
    """
    base,gain,kept=TAKEOFF[foot]
    capacity*=base+(gain*min(1.,math.hypot(*approach)/RUNUP) if runup else 0.)
    vertical=min(vertical,capacity)
    elevation=push_elevation(capacity,vertical)
    if elevation is None or vertical<=0: return None
    carried=tuple(kept*v for v in approach)
    change=tuple(w-c for w,c in zip(wanted,carried))
    size=math.hypot(*change)
    if size>SPEED_EPSILON:
        most=push_speed(capacity,elevation)*math.cos(elevation)*push_reach(facing,tuple(c/size for c in change))
        change=tuple(c*min(1.,most/size) for c in change)
    # The legs cannot throw the body faster than the player can run.
    air=tuple(c+d for c,d in zip(carried,change))
    if math.hypot(*air)>top:
        air=tuple(a*top/math.hypot(*air) for a in air)
    return vertical,tuple(a-v for a,v in zip(air,approach))


@dataclass(frozen=True)
class Jump:
    """Ballistic COM flight after take-off, with landing recovery.

    ``push`` is the horizontal velocity change at take-off. In the air the
    body keeps its horizontal velocity: a new cue cannot steer it.
    """
    launched_at: float
    speed: float
    recovery: float
    push: tuple = (0.,0.)

    def __post_init__(self):
        if (not all(math.isfinite(v) for v in (self.launched_at,self.speed,self.recovery,*self.push))
                or len(self.push)!=2 or self.speed<=0 or self.recovery<=0):
            raise ValueError('Invalid jump')

    @property
    def landing_at(self):
        return self.launched_at+2*self.speed/GRAVITY

    @property
    def ready_at(self):
        return self.landing_at+self.recovery

    def sample(self,time):
        if not math.isfinite(time): raise ValueError('Invalid jump time')
        if time<self.launched_at or time>=self.landing_at: return 0.,0.
        t=time-self.launched_at
        z,vz=ballistic_vertical(self.speed,t)
        return max(0,z),vz

    def relaunch(self,time,speed,recovery,push=(0.,0.)):
        if time<self.ready_at: raise ValueError('Jump still airborne or recovering')
        return Jump(time,speed,recovery,push)



@dataclass(frozen=True)
class Dive:
    """Whole-body take-off, ballistic flight and grounded recovery.

    Ground push-off uses the normal movement integrator before launched_at.
    In the air horizontal momentum is conserved; landing time is supplied by
    the existing body geometry's first contact with the ground.
    """
    launched_at: float
    speed: float
    direction: tuple
    rotation_rate: float
    landing_at: float
    recovery: float
    ground_decel: float = 0.
    # Horizontal velocity change from the leg push at take-off.
    push: tuple = (0.,0.)

    def __post_init__(self):
        if (len(self.direction)!=2 or len(self.push)!=2 or not all(math.isfinite(x) for x in
                (self.launched_at,self.speed,*self.direction,self.rotation_rate,self.landing_at,self.recovery,self.ground_decel,*self.push))
                or self.ground_decel<0 or self.speed<0 or (not self.ground_decel and not self.speed) or self.rotation_rate<=0 or self.landing_at<=self.launched_at
                or self.recovery<=0 or abs(math.hypot(*self.direction)-1)>1e-8):
            raise ValueError('Invalid dive')

    @property
    def ready_at(self): return self.landing_at+self.recovery

    def angle(self,time):
        flight=min(max(0.,time-self.launched_at),self.landing_at-self.launched_at)
        rise=min(self.recovery,.35) if self.ground_decel else self.recovery
        return min(math.pi/2,flight*self.rotation_rate)*clamp((self.ready_at-time)/rise,0.,1.)

    def sample(self,time):
        if self.ground_decel or time<self.launched_at or time>=self.landing_at: return 0.,0.
        t=time-self.launched_at
        return ballistic_vertical(self.speed,t)

    def rotate(self,vector,time,inverse=False):
        """Rotate around the hip in the world-space dive plane."""
        angle=self.angle(time)*(-1 if inverse else 1)
        c,s=math.cos(angle),math.sin(angle)
        dx,dy=self.direction
        x,y,z=vector; along=x*dx+y*dy
        change=along*(c-1)+z*s
        return x+change*dx,y+change*dy,z*c-along*s

def target_facing(position,target,ball_position,fallback):
    x,y=ball_position if ball_position is not None else target
    dx,dy=x-position[0],y-position[1]
    return math.atan2(dy,dx) if math.hypot(dx,dy)>SPEED_EPSILON else fallback


# Speed and acceleration by direction relative to facing, as shares of the
# forward values. Backward sprint: about 70% of forward speed (Arata: 5.1
# against 7.3 m/s; collegiate footballers 29% slower backward, J Sports Sci
# 2021), and backward acceleration about half of forward (handball players
# 1.41-1.65 s for 5 m backward against 1.07-1.17 s forward, Frontiers 2023;
# time from rest goes as 1/sqrt(a)). Sideways shuffle: .5 of top speed
# reproduces college basketball 5-5 shuffle times (3.6-3.9 s), an estimate.
SIDE_SPEED_SHARE=.5
BACK_SPEED_SHARE=.7
BACK_ACCEL_SHARE=.5


def direction_shares(facing,direction):
    """(forward, lateral) components of a unit direction in the body frame."""
    f,r,_=body_frame(facing)
    return direction[0]*f[0]+direction[1]*f[1],direction[0]*r[0]+direction[1]*r[1]


def _cover_time(distance,cap,accel,start=0.):
    """Time to cover a distance speeding up from ``start`` to ``cap``."""
    start=min(max(0.,start),cap)
    ramp=(cap*cap-start*start)/(2*accel)
    if distance<=ramp:
        return (math.sqrt(start*start+2*accel*distance)-start)/accel
    return (cap-start)/accel+(distance-ramp)/cap


# A player keeps watching the play (backpedalling or shuffling) while that
# costs at most this much time against turning to run (an estimate).
MONITOR_MARGIN=.3


def travel_facing(position,velocity,facing,target,watch,*,top,accel,side_speed,back_speed,turn_rate=None,**_):
    """Heading for moving to ``target`` while watching ``watch``.

    Keeping the watch heading moves the body backwards or sideways, slower
    and with less acceleration; turning the hips costs turning time but then
    runs forwards. The player keeps watching unless turning to run is
    faster by more than MONITOR_MARGIN: short drops are backpedalled, long
    recoveries run. With nothing to watch the player faces the run.
    """
    dx,dy=target[0]-position[0],target[1]-position[1]
    distance=math.hypot(dx,dy)
    look=None
    if watch is not None:
        wx,wy=watch[0]-position[0],watch[1]-position[1]
        if math.hypot(wx,wy)>SPEED_EPSILON: look=math.atan2(wy,wx)
    if distance<=SPEED_EPSILON:
        return look if look is not None else facing
    run=math.atan2(dy,dx)
    if look is None:
        return run
    speed=math.hypot(*velocity)
    rate=yaw_rate_limit(speed) if turn_rate is None else turn_rate
    along=(velocity[0]*dx+velocity[1]*dy)/distance
    unit=(dx/distance,dy/distance)
    ahead,across=direction_shares(look,unit)
    cap=min(top,1/math.hypot(ahead/(top if ahead>=0 else back_speed),across/side_speed))
    gain=accel/math.hypot(ahead/(1. if ahead>=0 else BACK_ACCEL_SHARE),across)
    watching=abs(math.remainder(look-facing,math.tau))/rate+_cover_time(distance,cap,gain,along)
    running=abs(math.remainder(run-facing,math.tau))/rate+_cover_time(distance,top,accel,along)
    return look if watching<=running+MONITOR_MARGIN else run


def _tapered_speed(room,passing,brake,taper,top,dt):
    """End-of-tick speed v that still arrives under the tapered braking law.

    Solves D(v) + v*dt/2 = room, where D is the distance to brake from v to the
    arrival speed when capacity is brake*(1-taper*(v/top)^2).
    """
    sq=top*top
    start=1-taper*min(1.,passing*passing/sq)
    scale=2*taper*brake/sq
    def excess(v):
        return math.log(start/(1-taper*v*v/sq))/scale+v*dt/2-room
    if excess(0.)>=0: return 0.
    # The continuous solution is an upper bound; the function is convex, so
    # Newton steps come down to the root without passing it.
    v=min(top,math.sqrt(max(0.,sq/taper*(1-start*math.exp(-scale*room)))))
    for _ in range(6):
        error=excess(v)
        if error<=0: break
        v=max(0.,v-error/(v/(brake*(1-taper*v*v/sq))+dt/2))
    return v


def step_player_si(x,y,vx,vy,tx,ty,top,accel,brake,dt,*,facing=None,side_speed=None,back_speed=None,lateral_accel=None,falloff=None,brake_taper=None,arrival=None,remaining=None,load=1.,coast=0.):
    """Move towards a target using metres, seconds and explicit physical limits.

    Braking can be stronger than acceleration; turning still costs lateral
    acceleration. Direct reversals brake to rest before accelerating again,
    using separate braking and acceleration rates to model a planted cut.
    Optional body-relative speed limits constrain the desired velocity, not
    existing momentum. Facing need not match the movement direction.
    Optional individual limits: forward acceleration falls off as
    accel*(1-(v/top)**falloff) and direction changes use lateral_accel;
    without them the original constant-acceleration law applies.
    With brake_taper k, brake is the peak deceleration at low speed and capacity
    falls as brake*(1-k*(v/top)**2); approach speeds use the same law.
    ``load`` is how hard the feet press on the ground, in body weights: the
    push they can give goes with it, none at all in the air. The limits are
    what a stride averages (one body weight), and what the player plans on,
    allowing for the ``coast`` seconds a step may spend in the air first.
    """
    if not all(math.isfinite(v) for v in (x,y,vx,vy,tx,ty,top,accel,brake,dt)) or min(top,accel,brake,dt)<=0:
        raise ValueError('Invalid movement state or limits')
    if math.hypot(vx,vy)<SPEED_EPSILON: vx=vy=0.
    dx,dy=tx-x,ty-y
    distance=math.hypot(dx,dy)
    def braking(v):
        return brake if brake_taper is None else brake*(1-brake_taper*min(1.,v/top)**2)
    # A target is passed through with ``arrival`` velocity (default: at rest),
    # so the braking profile ends at that speed instead of always at zero.
    passing=math.hypot(*arrival) if arrival is not None else 0.
    if passing and dx*arrival[0]+dy*arrival[1]<=passing*passing*dt:
        # At or past the target: continue with the intended arrival velocity.
        dx,dy=arrival[0]*dt,arrival[1]*dt
        distance=math.hypot(dx,dy)
        speed=min(top,passing)
    else:
        # The braking profile the tick itself keeps: this tick's travel on
        # its average velocity, (v0 + v1)/2*dt, plus the braking distance
        # from its end speed v1 to the arrival speed fills the distance. The
        # continuous sqrt(arrival^2 + 2*brake*distance) lags a tick behind it
        # and carries a stopping player past the target.
        closing=max(0.,(vx*dx+vy*dy)/distance) if distance else 0.
        room=distance-closing*(dt/2+coast)
        if brake_taper is None:
            rest=room+passing*passing/(2*brake)
            reach=brake*(math.sqrt(dt*dt/4+2*rest/brake)-dt/2) if rest>0 else 0.
        else:
            reach=_tapered_speed(room,passing,brake,brake_taper,top,dt)
        speed=min(top,reach,distance/dt if not passing else math.inf)
        if remaining is not None and remaining>dt:
            # Arrive when expected, not early: the uniform-acceleration speed
            # that covers the distance in the remaining time and ends at the
            # arrival speed ((v + arrival)/2 = distance / remaining).
            speed=min(speed,max(0.,2*distance/remaining-passing))
    if any(v is not None for v in (facing,side_speed,back_speed)):
        if any(v is None or not math.isfinite(v) for v in (facing,side_speed,back_speed)) or not (0<side_speed<=top and 0<back_speed<=top):
            raise ValueError('Invalid directional speed limits')
        if distance:
            f,r,_=body_frame(facing)
            forward=(dx*f[0]+dy*f[1])/distance
            lateral=(dx*r[0]+dy*r[1])/distance
            speed=min(speed,1/math.hypot(forward/(top if forward>=0 else back_speed),lateral/side_speed))
            # Speeding up backwards is weaker than forwards (BACK_ACCEL_SHARE).
            accel=accel/math.hypot(forward/(1. if forward>=0 else BACK_ACCEL_SHARE),lateral)
    if load<=0:
        # In the air nothing pushes the body: it keeps its velocity.
        return step_coasting(x,y,vx,vy,dt)
    ux,uy=(dx/distance*speed,dy/distance*speed) if distance else (0,0)
    dvx,dvy=ux-vx,uy-vy
    current=math.hypot(vx,vy)
    if current:
        along=(vx*dvx+vy*dvy)/current
        lateral=(vx*dvy-vy*dvx)/current
        if along < -current and abs(lateral)<=SPEED_EPSILON and current/(load*braking(current))<dt:
            stop=current/(load*braking(current))
            return step_player_si(clamp(x+vx*stop/2,0,105),clamp(y+vy*stop/2,0,68),0.,0.,tx,ty,top,accel,brake,dt-stop,facing=facing,side_speed=side_speed,back_speed=back_speed,lateral_accel=lateral_accel,falloff=falloff,brake_taper=brake_taper,arrival=arrival,remaining=None if remaining is None else remaining-stop,load=load,coast=coast)
        if along>0 and falloff is not None:
            # Propulsive force falls as speed approaches the player's maximum.
            gain=load*accel*max(0.,1-(current/top)**falloff)*dt
            if along>gain:
                dvx-=(along-gain)*vx/current; dvy-=(along-gain)*vy/current; along=gain
        # Tapered capacity rises as the player slows: take it at the tick's
        # mid speed, so the tick keeps the braking profile it planned on.
        limit=min(load*braking(max(0.,current-load*braking(current)*dt/2)),current/dt) if along<0 else load*accel
        required=math.hypot(along/limit if along else 0.,lateral/(load*(lateral_accel or accel)))
    else:
        required=math.hypot(dvx,dvy)/(load*accel)
    fraction=min(1,dt/required) if required else 0
    nvx,nvy=vx+dvx*fraction,vy+dvy*fraction
    return step_coasting(x,y,vx,vy,dt,nvx,nvy)


def step_coasting(x,y,vx,vy,dt,nvx=None,nvy=None):
    """Move for a tick from one velocity to another (default: unchanged)."""
    if nvx is None: nvx,nvy=vx,vy
    if math.hypot(nvx,nvy)<SPEED_EPSILON: nvx=nvy=0.
    nx=clamp(x+(vx+nvx)*dt/2,0,105)
    ny=clamp(y+(vy+nvy)*dt/2,0,68)
    if nx==0 and nvx<0 or nx==105 and nvx>0: nvx=0.
    if ny==0 and nvy<0 or ny==68 and nvy>0: nvy=0.
    return nx,ny,nvx,nvy


def resolve_player_normal_contact(first, second, normal, first_mass, second_mass):
    """Apply an inelastic impulse along the normal from second to first."""
    length=math.hypot(*normal)
    if not length:
        return first,second
    normal=tuple(x/length for x in normal)
    closing=sum((b-a)*n for a,b,n in zip(first.state[2:],second.state[2:],normal))
    if closing<=0:
        return first,second
    impulse=closing/(1/first_mass+1/second_mass)
    first_velocity=tuple(v+n*(impulse/first_mass) for v,n in zip(first.state[2:],normal))
    second_velocity=tuple(v+n*(-impulse/second_mass) for v,n in zip(second.state[2:],normal))
    return (replace(first,state=(*first.position,*first_velocity)),
            replace(second,state=(*second.position,*second_velocity)))


def _movement_samples(state,facing,active,pending,time,arrival,*,dt=1/240,**limits):
    """Forecast one proposed intent on the live movement model, not an optimal reach envelope.

    Absolute times share the ball clock. Return position, velocity, heading and
    active intent at arrival without changing the input or restarting reaction.
    """
    if not all(math.isfinite(v) for v in (time,arrival,dt)) or dt<=0 or arrival<time:
        raise ValueError('Invalid movement prediction interval')
    first=math.floor(time/dt)
    steps=math.ceil(arrival/dt)-first
    if steps>10000:
        raise ValueError('Movement prediction exceeds step budget')
    yield time,state,facing,active
    for i in range(steps):
        start=max(time,(first+i)*dt)
        end=min(arrival,(first+i+1)*dt)
        if end>start:
            try:
                state,facing,active=step_reacting_player(state,facing,active,pending,start,end-start,**limits)
            except ValueError as exc:
                raise ValueError(f'time={start:.9f}s tick={math.floor(start*240)} state={state!r}: {exc}') from exc
            if active == pending: pending=None
            yield end,state,facing,active


def predict_player_movement(state,facing,active,pending,time,arrival,*,dt=1/240,**limits):
    """Return the executable pose at an absolute time, without changing live state."""
    for _,state,facing,active in _movement_samples(state,facing,active,pending,time,arrival,dt=dt,**limits):
        pass
    return state,facing,active


def player_arrival_time(state,facing,active,pending,time,horizon,target,radius,*,dt=1/240,**limits):
    """First swept horizontal reach of a fixed target, or None by absolute horizon.

    Caller supplies the existing reaction intent (including any new deflection delay).
    This is a centre-radius screening test, not a full limb/pose contact test.
    Interpolate within the live movement step; no requirement to stop at contact.
    """
    if not math.isfinite(radius) or radius<0 or len(target)!=2 or not all(math.isfinite(v) for v in target):
        raise ValueError('Invalid reach target')
    previous=None
    for at,pose,_,_ in _movement_samples(state,facing,active,pending,time,horizon,dt=dt,**limits):
        dx,dy=pose[0]-target[0],pose[1]-target[1]
        if previous is None:
            if math.hypot(dx,dy)<=radius:
                return at
        else:
            before,x,y=previous
            vx,vy=dx-x,dy-y
            a=vx*vx+vy*vy
            b=x*vx+y*vy
            c=x*x+y*y-radius*radius
            discriminant=b*b-a*c
            if a and discriminant>=0:
                fraction=(-b-math.sqrt(discriminant))/a
                if 0<=fraction<=1:
                    return before+(at-before)*fraction
        previous=at,dx,dy
    return None


@dataclass(frozen=True)
class PhysicalPlayer:
    """Persistent SI snapshot; tactical coordinates are not physical state."""
    state: tuple
    facing: float
    active: PlayerIntent
    pending: PlayerIntent | None = None
    jump: Jump | None = None
    pose: BodyPose | None = None
    control: object | None = None
    dive: Dive | None = None
    # Individual movement limits; they override the caller's shared limits.
    capacity: dict | None = None
    # Individual jump capability: max height (m), recovery (s), agility, balance (0-1).
    leap: dict | None = None
    mass: float = 75.
    height: float = 1.8
    gait: object | None = None  # body.Gait; experimental connected body only
    gait_style: str | None = None  # body.GAIT_STYLES name; None draws from the norm
    balance: float | None = None   # balance attribute (0-99); None: the norm

    @property
    def position(self):
        return self.state[:2]

    @classmethod
    def stationary(cls, team, wide, depth, time, height=1.8, gait_style=None, balance=None):
        direction = 1 if team == 0 else -1
        xy = (105 * (depth if team == 0 else 1-depth), 34+34*direction*wide)
        facing = 0. if team == 0 else math.pi
        return cls((*xy, 0., 0.), facing, PlayerIntent(xy, facing, time, 0.), height=height, gait_style=gait_style, balance=balance)


    def advance(self, start, end, *, metrics=None, **limits):
        if self.capacity: limits={**limits,**self.capacity}
        if self.gait is not None and self.gait.rise is not None and end-start<=TICK:
            # Live, the feet push only as hard as they press on the turf; a
            # longer look ahead uses the stride's average, one body weight.
            from body import flight_time
            limits.update(load=self.gait.rise[2],coast=flight_time(math.hypot(*self.state[2:]),self.height,self.gait.style))
        return self._step_gait(self._move(start, end, metrics=metrics, **limits), start, end)

    def _step_gait(self, after, start, end):
        """Carry the gait, if any, with the movement model's own state."""
        if after.gait is None or end <= start:
            return after
        from body import step_gait
        return replace(after, gait=step_gait(self.gait, after.position, after.state[2:], after.facing, after.height, start, end))

    def _move(self, start, end, *, metrics=None, **limits):
        dive=self.dive
        if dive and start<dive.ready_at and end>dive.launched_at:
            current=self
            if start<dive.launched_at:
                current=replace(self,dive=None)._move(start,dive.launched_at,metrics=metrics,**limits)
                current=replace(current,dive=dive)
                start=dive.launched_at
            x,y,vx,vy=current.state
            if start<=dive.launched_at: vx+=dive.push[0]; vy+=dive.push[1]
            flight=0. if dive.ground_decel else max(0.,min(end,dive.landing_at)-start)
            x+=vx*flight; y+=vy*flight
            recovery=max(0.,min(end,dive.ready_at)-max(start,dive.launched_at if dive.ground_decel else dive.landing_at))
            if recovery and math.hypot(vx,vy)>SPEED_EPSILON:
                # Use the same ground braking law for the landing slide without
                # allowing a new target to accelerate a grounded keeper.
                decel=dive.ground_decel or limits['brake']
                braking=min(recovery,math.hypot(vx,vy)/decel)
                x,y,vx,vy=step_player_si(x,y,vx,vy,x,y,limits['top'],limits['accel'],decel,braking)
            current=replace(current,state=(x,y,vx,vy))
            if end>dive.ready_at:
                return replace(current,dive=None)._move(dive.ready_at,end,metrics=metrics,**limits)
            return current
        jump=self.jump
        if jump and start<jump.landing_at and end>jump.launched_at:
            # Ground movement up to take-off, then free flight: the push is
            # added once, and no cue can change horizontal velocity in the air.
            current=self
            if start<jump.launched_at:
                current=self._move(start,jump.launched_at,metrics=metrics,**limits)
                start=jump.launched_at
            x,y,vx,vy=current.state
            if start<=jump.launched_at: vx+=jump.push[0]; vy+=jump.push[1]
            flight=min(end,jump.landing_at)-start
            x,y=clamp(x+vx*flight,0,105),clamp(y+vy*flight,0,68)
            if x in (0,105): vx=0.
            if y in (0,68): vy=0.
            current=replace(current,state=(x,y,vx,vy))
            if end>jump.landing_at:
                return current._move(jump.landing_at,end,metrics=metrics,**limits)
            return current
        if metrics is None:
            state, facing, active = predict_player_movement(
                self.state, self.facing, self.active, self.pending, start, end, **limits)
        else:
            previous=self.state; heading=self.facing; before=start
            for at,state,facing,active in _movement_samples(self.state,self.facing,self.active,self.pending,start,end,**limits):
                dt=at-before
                if dt>0:
                    speed=math.hypot(*state[2:])
                    metrics['ticks']+=1
                    metrics['max_speed_ms']=max(metrics['max_speed_ms'],speed)
                    metrics['max_acceleration_ms2']=max(metrics['max_acceleration_ms2'],math.dist(previous[2:],state[2:])/dt)
                    metrics['max_turn_rate']=max(metrics['max_turn_rate'],abs(math.remainder(facing-heading,math.tau))/dt)
                    # Momentum above a (fatigued) top speed is braked, so bound by the entry speed too.
                    excess=math.dist(previous[:2],state[:2])-max(limits['top'],math.hypot(*previous[2:]))*dt
                    metrics['max_displacement_excess_m']=max(metrics['max_displacement_excess_m'],excess)
                    if excess>1e-8: raise AssertionError('Physical player displacement exceeded speed limit')
                    if self.pending is not None and at<self.pending.ready_at: metrics['waiting_ticks']+=1
                previous,heading,before=state,facing,at
        return replace(self, state=state, facing=facing, active=active,
                       pending=None if active == self.pending else self.pending)

    def advance_many(self, start, times, *, dt=1/240, **limits):
        """``[self.advance(start, t) for t in times]`` in one pass over the movement grid.

        ``advance`` integrates whole grid ticks and then one partial tick up to
        its end time, so every result is the grid state before ``t`` plus that
        same partial tick: identical arithmetic, without re-simulating from
        ``start`` for each time. ``times`` must be ascending.
        """
        if self.dive is not None or self.jump is not None:
            return [self.advance(start, t, **limits) for t in times]
        first = math.floor(start/dt)
        grid = [(start, self.state, self.facing, self.active, self.pending)]
        out = []
        for t in times:
            k = max(0, math.ceil(t/dt)-first-1)
            while len(grid) <= k:
                at, state, facing, active, pending = grid[-1]
                end = max(start, (first+len(grid))*dt)
                if end > at:
                    state, facing, active = step_reacting_player(state, facing, active, pending, at, end-at, **limits)
                    if active == pending: pending = None
                grid.append((end, state, facing, active, pending))
            at, state, facing, active, pending = grid[k]
            if t > at:
                state, facing, active = step_reacting_player(state, facing, active, pending, at, t-at, **limits)
            out.append(self._step_gait(replace(self, state=state, facing=facing, active=active,
                               pending=None if active == self.pending else self.pending), start, t))
        return out

    def target(self, xy, facing, time, delay=0., *, expected_at=None, arrival=None, watch=None):
        old=self.pending or self.active
        if abs(math.remainder(facing-old.facing,math.tau))<=math.radians(.5): facing=old.facing
        intent = PlayerIntent(xy, facing, time, delay, expected_at, arrival, watch)
        if (xy, facing, expected_at, arrival, watch) == (old.target, old.facing, old.expected_at, old.arrival, old.watch):
            return self
        return replace(self, pending=intent)


def jump_height(leap, approach, top):
    """V2 jump execution: best from a controlled run-up (40% of top speed), less standing or sprinting."""
    s=min(1.,max(0.,approach/top))
    return leap['height']*(1-.20*max(0.,1-s/.4)**2
                           -(.40-.15*leap['agility']-.10*leap['balance'])*max(0.,(s-.4)/.6)**2)

