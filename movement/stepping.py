"""Running, turning and stopping; predicting where a player can get to."""
import ctypes
import math
import os
import platform
import struct
import subprocess
import sys
import tempfile
import zlib
from dataclasses import dataclass
from pathlib import Path
from utils import clamp, replace
from .pose import SPEED_EPSILON, body_frame, step_facing, yaw_rate_limit
from .traits import PATCHES

def step_player(x,y,vx,vy,tx,ty,pace,acceleration,agility,dt):
    top=3+7*pace/99
    accel=1+5*acceleration/99
    brake=accel*(1+agility/99)
    return step_player_si(x,y,vx,vy,tx,ty,top,accel,brake,dt)


def turf_grip(point,grip,turf):
    """How hard the turf at ``point`` holds a boot, over its load: ``grip`` on
    the whole, on a pitch (how uneven, which) ``turf``."""
    uneven,pitch=turf
    if not uneven: return grip
    total=0.
    for size in PATCHES:
        x,y=(p/size for p in point); i,j=math.floor(x),math.floor(y)
        u,v=((3-2*f)*f*f for f in (x-i,y-j))
        a,b,c,d=(zlib.crc32(b'%d,%d,%d,%d'%(pitch,size*10,i+n,j+m))/2**32 for m in (0,1) for n in (0,1))
        total+=(a+(b-a)*u)*(1-v)+(c+(d-c)*u)*v
    # The two together have a mean of 1 and vary by .3035.
    return grip*(1+uneven*(total-1)/.3035)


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


def turning_rate(speed,top,turn_rate=None,turn_slow=None,**_):
    """Individual body rotation slows with speed; balance reduces the penalty."""
    return (yaw_rate_limit(speed) if turn_rate is None else
            turn_rate/(1+turn_slow*min(1.,speed/top)**1.35) if turn_slow is not None else turn_rate)


def step_reacting_player(state,facing,active,pending,time,dt,*,top,accel,brake,turn_rate,side_speed,back_speed,lateral_accel=None,falloff=None,turn_slow=None,brake_taper=None,load=None,coast=0.):
    """Continue the current intent until a new one is ready; split at that time.

    Returns (movement state, facing, active intent). Passive collisions are
    independent of this command delay. The caller can replace pending cues.
    """
    if not math.isfinite(time+dt) or dt<=0 or active.ready_at>time+1e-12:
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
            rate=turning_rate(speed,top,turn_rate,turn_slow)
            heading=intent.facing if intent.watch is None else travel_facing(
                state[:2],state[2:],facing,intent.target,intent.watch,top=top,accel=accel,
                side_speed=side_speed,back_speed=back_speed,turn_rate=rate)
            facing=step_facing(facing,heading,rate,duration)
    if pending is not None and pending.ready_at<=time+dt:
        active=pending
    return state,facing,active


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


def _cover_time(distance,cap,accel,start=0.,brake=None):
    """Time to cover a distance speeding up from ``start`` to ``cap``, and with ``brake`` to pull up there."""
    start=min(max(0.,start),cap)
    if brake:
        peak=min(cap,math.sqrt((2*accel*brake*max(0.,distance)+brake*start*start)/(accel+brake)))
        if peak<start: return start/brake       # he pulls up past it
        return (peak-start)/accel+peak/brake+max(0.,distance-(peak*peak-start*start)/(2*accel)-peak*peak/(2*brake))/cap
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


def step_player_si(x,y,vx,vy,tx,ty,top,accel,brake,dt,*,facing=None,side_speed=None,back_speed=None,lateral_accel=None,falloff=None,brake_taper=None,arrival=None,remaining=None,load=None,coast=0.):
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
    # Averaged strides (no ``load``) keep the original law: turning at walking
    # pace they overshoot the way they turn to by up to a tick's acceleration.
    live=load is not None
    if not live: load=1.
    if not math.isfinite(x+y+vx+vy+tx+ty+top+accel+brake+dt) or top<=0 or accel<=0 or brake<=0 or dt<=0:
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
    if facing is not None or side_speed is not None or back_speed is not None:
        if facing is None or side_speed is None or back_speed is None or not math.isfinite(facing+side_speed+back_speed) or not (0<side_speed<=top and 0<back_speed<=top):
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
            return step_player_si(clamp(x+vx*stop/2,0,105),clamp(y+vy*stop/2,0,68),0.,0.,tx,ty,top,accel,brake,dt-stop,facing=facing,side_speed=side_speed,back_speed=back_speed,lateral_accel=lateral_accel,falloff=falloff,brake_taper=brake_taper,arrival=arrival,remaining=None if remaining is None else remaining-stop,load=load if live else None,coast=coast)
        if along>0 and falloff is not None:
            # Propulsive force falls as speed approaches the player's maximum.
            gain=load*accel*max(0.,1-(current/top)**falloff)*dt
            if along>gain:
                if live:
                    # It turns only as far as the way it means to go.
                    turn=lateral*(current+gain)/(current+along)
                    dvx+=(turn-lateral)*-vy/current; dvy+=(turn-lateral)*vx/current; lateral=turn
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


def _load_c():
    """stepping.c, the steps below in C, built on first use; None without a C compiler."""
    try:
        source=Path(__file__).with_name('stepping.c')
        built=source.parent/'__pycache__'/f'stepping-{zlib.crc32(source.read_bytes()):08x}-{sys.platform}-{platform.machine()}.so'
        if not built.exists():
            built.parent.mkdir(exist_ok=True)
            with tempfile.TemporaryDirectory(dir=built.parent) as made:
                # No fused or rewritten sums: they would round differently from Python.
                subprocess.run([os.environ.get('CC','cc'),'-O2','-ffp-contract=off','-fno-builtin','-shared','-fPIC',
                                str(source),'-o',f'{made}/step','-lm'],check=True,capture_output=True)
                os.replace(f'{made}/step',built)
        run=ctypes.CDLL(str(built)).movement_run
    except (OSError,subprocess.CalledProcessError):
        return None
    run.argtypes=ctypes.c_char_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_char_p
    return run


_C=_load_c()
_IN,_ROW=struct.Struct('40d'),struct.Struct('7d')


def _step_in_c(state,facing,active,pending,time,arrival,dt,steps,last,*,top,accel,brake,turn_rate,side_speed,back_speed,lateral_accel=None,falloff=None,turn_slow=None,brake_taper=None,load=None,coast=0.):
    """The steps from ``time`` to ``arrival`` as rows (time, state, facing, whether the
    pending intent is on), or None for Python to run them: C refuses what Python would."""
    none=math.nan
    def numbers(intent):
        return (*intent.target,intent.facing,intent.ready_at,intent.observed_at,none if intent.expected_at is None else intent.expected_at,
                *(intent.arrival or (none,none)),*(intent.watch or (none,none)))
    now=numbers(active)
    given=_IN.pack(*state,facing,time,arrival,dt,*now,*(now if pending is None else numbers(pending)),
                   top,accel,brake,*(none if v is None else v for v in (turn_rate,side_speed,back_speed,lateral_accel,falloff,turn_slow,brake_taper,load)),coast)
    out=ctypes.create_string_buffer(56*(1 if last else steps))
    rows=_C(given,pending is not None,2 if active is pending else active==pending,steps,not last,out)
    return None if rows<0 else _ROW.iter_unpack(out.raw[:56*rows])


def _movement_samples(state,facing,active,pending,time,arrival,*,dt=1/240,last=False,**limits):
    """Forecast one proposed intent on the live movement model, not an optimal reach envelope.

    Absolute times share the ball clock. Return position, velocity, heading and
    active intent at arrival without changing the input or restarting reaction.
    ``last`` asks only for the start and the arrival.
    """
    if not all(math.isfinite(v) for v in (time,arrival,dt)) or dt<=0 or arrival<time:
        raise ValueError('Invalid movement prediction interval')
    first=math.floor(time/dt)
    steps=math.ceil(arrival/dt)-first
    if steps>10000:
        raise ValueError('Movement prediction exceeds step budget')
    yield time,state,facing,active
    run=_step_in_c(state,facing,active,pending,time,arrival,dt,steps,last,**limits) if _C and steps>0 else None
    if run is not None:
        for end,x,y,vx,vy,facing,changed in run: yield end,(x,y,vx,vy),facing,pending if changed else active
        return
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
    for _,state,facing,active in _movement_samples(state,facing,active,pending,time,arrival,dt=dt,last=True,**limits):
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
