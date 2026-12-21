import math
from dataclasses import dataclass, replace
from utils import GRAVITY, clamp, mean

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

    def __post_init__(self):
        if not isinstance(self.target,tuple) or len(self.target)!=2 or not all(math.isfinite(v) for v in (*self.target,self.facing,self.observed_at,self.delay,self.ready_at)) or self.delay<0:
            raise ValueError('Invalid player intent')
        if self.expected_at is not None and (not math.isfinite(self.expected_at) or self.expected_at<self.observed_at):
            raise ValueError('Invalid predicted arrival time')

    @property
    def ready_at(self):
        return self.observed_at+self.delay


def step_reacting_player(state,facing,active,pending,time,dt,*,top,accel,brake,turn_rate,side_speed,back_speed,lateral_accel=None,falloff=None,turn_slow=None,brake_taper=None):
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
                                 facing=facing,side_speed=side_speed,back_speed=back_speed,lateral_accel=lateral_accel,falloff=falloff,brake_taper=brake_taper)
            # Individual body rotation slows with speed; balance reduces the penalty.
            rate=(yaw_rate_limit(speed) if turn_rate is None else
                  turn_rate/(1+turn_slow*min(1.,speed/top)**1.35) if turn_slow is not None else turn_rate)
            facing=step_facing(facing,intent.facing,rate,duration)
    if pending is not None and pending.ready_at<=time+dt:
        active=pending
    return state,facing,active


def ballistic_vertical(speed,time):
    """Vertical displacement and velocity under the shared gravity constant."""
    return speed*time-.5*GRAVITY*time*time,speed-GRAVITY*time


@dataclass(frozen=True)
class Jump:
    """Ballistic vertical COM displacement after take-off, with landing recovery."""
    launched_at: float
    speed: float
    recovery: float

    def __post_init__(self):
        if not all(math.isfinite(v) for v in (self.launched_at,self.speed,self.recovery)) or self.speed<=0 or self.recovery<=0:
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

    def relaunch(self,time,speed,recovery):
        if time<self.ready_at: raise ValueError('Jump still airborne or recovering')
        return Jump(time,speed,recovery)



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

    def __post_init__(self):
        if (len(self.direction)!=2 or not all(math.isfinite(x) for x in
                (self.launched_at,self.speed,*self.direction,self.rotation_rate,self.landing_at,self.recovery,self.ground_decel))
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


def step_player_si(x,y,vx,vy,tx,ty,top,accel,brake,dt,*,facing=None,side_speed=None,back_speed=None,lateral_accel=None,falloff=None,brake_taper=None):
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
    """
    if not all(math.isfinite(v) for v in (x,y,vx,vy,tx,ty,top,accel,brake,dt)) or min(top,accel,brake,dt)<=0:
        raise ValueError('Invalid movement state or limits')
    if math.hypot(vx,vy)<SPEED_EPSILON: vx=vy=0.
    dx,dy=tx-x,ty-y
    distance=math.hypot(dx,dy)
    def braking(v):
        return brake if brake_taper is None else brake*(1-brake_taper*min(1.,v/top)**2)
    if brake_taper is None:
        speed=min(top,math.sqrt(2*brake*distance),distance/dt)
    else:
        # Fastest speed from which the tapered braking law still stops in `distance`.
        reach=(1-math.exp(-2*brake_taper*brake*distance/(top*top)))/brake_taper
        speed=min(top,top*math.sqrt(min(1.,reach)),distance/dt)
    if any(v is not None for v in (facing,side_speed,back_speed)):
        if any(v is None or not math.isfinite(v) for v in (facing,side_speed,back_speed)) or not (0<side_speed<=top and 0<back_speed<=top):
            raise ValueError('Invalid directional speed limits')
        if distance:
            f,r,_=body_frame(facing)
            forward=(dx*f[0]+dy*f[1])/distance
            lateral=(dx*r[0]+dy*r[1])/distance
            speed=min(speed,1/math.hypot(forward/(top if forward>=0 else back_speed),lateral/side_speed))
    ux,uy=(dx/distance*speed,dy/distance*speed) if distance else (0,0)
    dvx,dvy=ux-vx,uy-vy
    current=math.hypot(vx,vy)
    if current:
        along=(vx*dvx+vy*dvy)/current
        lateral=(vx*dvy-vy*dvx)/current
        if along < -current and abs(lateral)<=SPEED_EPSILON and current/braking(current)<dt:
            stop=current/braking(current)
            return step_player_si(clamp(x+vx*stop/2,0,105),clamp(y+vy*stop/2,0,68),0.,0.,tx,ty,top,accel,brake,dt-stop,facing=facing,side_speed=side_speed,back_speed=back_speed,lateral_accel=lateral_accel,falloff=falloff,brake_taper=brake_taper)
        if along>0 and falloff is not None:
            # Propulsive force falls as speed approaches the player's maximum.
            gain=accel*max(0.,1-(current/top)**falloff)*dt
            if along>gain:
                dvx-=(along-gain)*vx/current; dvy-=(along-gain)*vy/current; along=gain
        limit=min(braking(current),current/dt) if along<0 else accel
        required=math.hypot(along/limit if along else 0.,lateral/(lateral_accel or accel))
    else:
        required=math.hypot(dvx,dvy)/accel
    fraction=min(1,dt/required) if required else 0
    nvx,nvy=vx+dvx*fraction,vy+dvy*fraction
    if math.hypot(nvx,nvy)<SPEED_EPSILON: nvx=nvy=0.
    nx=clamp(x+(vx+nvx)*dt/2,0,105)
    ny=clamp(y+(vy+nvy)*dt/2,0,68)
    if nx==0 and nvx<0 or nx==105 and nvx>0: nvx=0.
    if ny==0 and nvy<0 or ny==68 and nvy>0: nvy=0.
    return nx,ny,nvx,nvy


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

    @property
    def position(self):
        return self.state[:2]

    @classmethod
    def stationary(cls, team, wide, depth, time):
        direction = 1 if team == 0 else -1
        xy = (105 * (depth if team == 0 else 1-depth), 34+34*direction*wide)
        facing = 0. if team == 0 else math.pi
        return cls((*xy, 0., 0.), facing, PlayerIntent(xy, facing, time, 0.))


    def advance(self, start, end, *, metrics=None, **limits):
        if self.capacity: limits={**limits,**self.capacity}
        dive=self.dive
        if dive and start<dive.ready_at and end>dive.launched_at:
            current=self
            if start<dive.launched_at:
                current=replace(self,dive=None).advance(start,dive.launched_at,metrics=metrics,**limits)
                current=replace(current,dive=dive)
                start=dive.launched_at
            x,y,vx,vy=current.state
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
                return replace(current,dive=None).advance(dive.ready_at,end,metrics=metrics,**limits)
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

    def target(self, xy, facing, time, delay=0.):
        old=self.pending or self.active
        if abs(math.remainder(facing-old.facing,math.tau))<=math.radians(.5): facing=old.facing
        intent = PlayerIntent(xy, facing, time, delay)
        if (xy, facing) == ((self.pending or self.active).target, (self.pending or self.active).facing):
            return self
        return replace(self, pending=intent)


def jump_height(leap, approach, top):
    """V2 jump execution: best from a controlled run-up (40% of top speed), less standing or sprinting."""
    s=min(1.,max(0.,approach/top))
    return leap['height']*(1-.20*max(0.,1-s/.4)**2
                           -(.40-.15*leap['agility']-.10*leap['balance'])*max(0.,(s-.4)/.6)**2)

