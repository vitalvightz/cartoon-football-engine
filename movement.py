import math
from dataclasses import dataclass, replace
from utils import GRAVITY, clamp, mean

SPEED_EPSILON = 1e-9  # m/s; less than 5e-12 m per 240 Hz tick
ACCEL_FALLOFF = 3.0  # V2 falloff gamma, chosen from the 2.0/2.5/3.0/4.0 sprint sweep (benchmark_physical_v2.py)


def _norm(rating):
    return min(99.,max(0.,float(rating)))/99


@dataclass(frozen=True)
class Capability:
    """V2 physical attribute contract: one player's fatigued physical limits.

    Built once per fatigue update and read by both prediction and live
    execution through ``PhysicalPlayer.advance``. Speeds m/s, accelerations
    m/s^2, rotation rad/s, jump height m (centre of mass), times s.
    """
    top: float
    side_speed: float
    back_speed: float
    accel: float
    brake: float
    lat_accel: float
    turn_rate: float
    turn_slow: float
    jump_max: float
    jump_sprint_loss: float
    jump_recovery: float
    reaction_delay: float
    stability: float

    @classmethod
    def from_ratings(cls, r, depletion=0., transient=0.):
        n={k:_norm(r.get(k,50)) for k in ('pace','acceleration','agility','balance','strength','jumping_reach','conditioning','stamina','anticipation','decision')}
        combined=.80*clamp(depletion,0,1)+.20*clamp(transient,0,1)
        max_loss=.42-.32*n['stamina']
        def fatigue(exp): return 1-max_loss*(1-(1-combined)**exp)
        agi,bal=n['agility'],n['balance']
        top=(4.5+5.8*n['pace']**1.40)*fatigue(1.4)
        acc=n['acceleration']
        a0=2.2+4.6*(3*acc**2-2*acc**3)
        return cls(top=top, side_speed=top*(.55+.10*agi), back_speed=top*(.55+.12*agi),
                   accel=a0*fatigue(1.6), brake=a0*(.80+.12*agi+.08*bal)*fatigue(1.9),
                   lat_accel=a0*(.85+.25*agi+.10*bal)*fatigue(1.6),
                   turn_rate=math.radians(180+280*agi), turn_slow=1.90-.50*bal,
                   jump_max=(.25+.35*n['jumping_reach']**1.10)*fatigue(1.7),
                   jump_sprint_loss=.40-.15*agi-.10*bal,
                   jump_recovery=.32+.78*(1-(.60*n['conditioning']+.40*bal))**1.20,
                   reaction_delay=.15+.20*(1-(.60*n['anticipation']+.40*n['decision'])),
                   stability=.35+.61*(.45*bal+.55*n['strength']))

    @property
    def limits(self):
        return dict(top=self.top,accel=self.accel,brake=self.brake,turn_rate=self.turn_rate,
                    side_speed=self.side_speed,back_speed=self.back_speed,
                    lat_accel=self.lat_accel,turn_slow=self.turn_slow,falloff=ACCEL_FALLOFF)

    def jump_height(self, approach_speed):
        """Takeoff COM rise; best at 40% of top speed, reduced standing and sprinting."""
        s=clamp(approach_speed/self.top,0,1)
        return self.jump_max*(1-.20*max(0.,1-s/.4)**2-self.jump_sprint_loss*max(0.,(s-.4)/.6)**2)

    def jump_speed(self, approach_speed):
        return math.sqrt(2*GRAVITY*self.jump_height(approach_speed))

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

    def __post_init__(self):
        if not isinstance(self.target,tuple) or len(self.target)!=2 or not all(math.isfinite(v) for v in (*self.target,self.facing,self.observed_at,self.delay,self.ready_at)) or self.delay<0:
            raise ValueError('Invalid player intent')
        if self.expected_at is not None and (not math.isfinite(self.expected_at) or self.expected_at<self.observed_at):
            raise ValueError('Invalid predicted arrival time')
        if self.arrival is not None and (not isinstance(self.arrival,tuple) or len(self.arrival)!=2 or not all(math.isfinite(v) for v in self.arrival)):
            raise ValueError('Invalid arrival velocity')

    @property
    def ready_at(self):
        return self.observed_at+self.delay


def step_reacting_player(state,facing,active,pending,time,dt,*,top,accel,brake,turn_rate,side_speed,back_speed,lat_accel=None,turn_slow=None,falloff=None):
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
                                 facing=facing,side_speed=side_speed,back_speed=back_speed,
                                 arrival=intent.arrival,lat_accel=lat_accel,falloff=falloff,
                                 remaining=None if intent.expected_at is None else intent.expected_at-(time+dt-duration if intent is pending else time))
            if turn_rate is None: rate=yaw_rate_limit(speed)
            elif turn_slow is None: rate=turn_rate
            # V2: moving rotation slows with speed; balance reduces the penalty.
            else: rate=turn_rate/(1+turn_slow*min(1.,speed/top)**1.35)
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


def step_player_si(x,y,vx,vy,tx,ty,top,accel,brake,dt,*,facing=None,side_speed=None,back_speed=None,arrival=None,remaining=None,lat_accel=None,falloff=None):
    """Move towards a target using metres, seconds and explicit physical limits.

    Braking can be stronger than acceleration; turning still costs lateral
    acceleration. Direct reversals brake to rest before accelerating again,
    using separate braking and acceleration rates to model a planted cut.
    Optional body-relative speed limits constrain the desired velocity, not
    existing momentum. Facing need not match the movement direction.
    """
    if not all(math.isfinite(v) for v in (x,y,vx,vy,tx,ty,top,accel,brake,dt)) or min(top,accel,brake,dt)<=0:
        raise ValueError('Invalid movement state or limits')
    if math.hypot(vx,vy)<SPEED_EPSILON: vx=vy=0.
    dx,dy=tx-x,ty-y
    distance=math.hypot(dx,dy)
    # A target is passed through with ``arrival`` velocity (default: at rest),
    # so the braking profile ends at that speed instead of always at zero.
    passing=math.hypot(*arrival) if arrival is not None else 0.
    if passing and dx*arrival[0]+dy*arrival[1]<=passing*passing*dt:
        # At or past the target: continue with the intended arrival velocity.
        dx,dy=arrival[0]*dt,arrival[1]*dt
        distance=math.hypot(dx,dy)
        speed=min(top,passing)
    else:
        speed=min(top,math.sqrt(passing*passing+2*brake*distance),distance/dt if not passing else math.inf)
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
    ux,uy=(dx/distance*speed,dy/distance*speed) if distance else (0,0)
    dvx,dvy=ux-vx,uy-vy
    current=math.hypot(vx,vy)
    if current:
        along=(vx*dvx+vy*dvy)/current
        lateral=(vx*dvy-vy*dvx)/current
        if along < -current and abs(lateral)<=SPEED_EPSILON and current/brake<dt:
            stop=current/brake
            return step_player_si(clamp(x+vx*stop/2,0,105),clamp(y+vy*stop/2,0,68),0.,0.,tx,ty,top,accel,brake,dt-stop,facing=facing,side_speed=side_speed,back_speed=back_speed,arrival=arrival,remaining=None if remaining is None else remaining-stop,lat_accel=lat_accel,falloff=falloff)
        side=lat_accel or accel
        if along<0: limit=min(brake,current/dt)
        # V2: forward acceleration falls off as speed approaches the top speed.
        else: limit=accel if falloff is None else accel*max(0.,1-(current/top)**falloff)
        if along>0 and limit<=SPEED_EPSILON:
            # No forward drive left: only the lateral (turning) component remains.
            dvx,dvy=-vy/current*lateral,vx/current*lateral
            required=abs(lateral)/side
        else:
            required=math.hypot(along/limit,lateral/side)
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
    mass: float = 75.
    capability: Capability | None = None

    def effective(self, limits):
        """Shared limits overridden by this player's own V2 capability."""
        return {**limits,**self.capability.limits} if self.capability else limits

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
        limits=self.effective(limits)
        jump=self.jump
        if jump and self.dive is None and start<jump.landing_at and end>jump.launched_at:
            # Airborne: no ground force, so horizontal momentum is conserved.
            current=self
            if start<jump.launched_at:
                current=replace(self,jump=None).advance(start,jump.launched_at,metrics=metrics,**limits)
                current=replace(current,jump=jump); start=jump.launched_at
            x,y,vx,vy=current.state
            flight=min(end,jump.landing_at)-start
            current=replace(current,state=(clamp(x+vx*flight,0,105),clamp(y+vy*flight,0,68),vx,vy))
            if end>jump.landing_at:
                return replace(replace(current,jump=None).advance(jump.landing_at,end,metrics=metrics,**limits),jump=jump)
            return current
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
        if self.dive is not None or self.jump is not None and times and self.jump.landing_at>start and self.jump.launched_at<times[-1]:
            return [self.advance(start, t, **limits) for t in times]
        limits = self.effective(limits)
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
            out.append(replace(self, state=state, facing=facing, active=active,
                               pending=None if active == self.pending else self.pending))
        return out

    def target(self, xy, facing, time, delay=0., *, expected_at=None, arrival=None):
        old=self.pending or self.active
        if abs(math.remainder(facing-old.facing,math.tau))<=math.radians(.5): facing=old.facing
        intent = PlayerIntent(xy, facing, time, delay, expected_at, arrival)
        if (xy, facing, expected_at, arrival) == (old.target, old.facing, old.expected_at, old.arrival):
            return self
        return replace(self, pending=intent)
