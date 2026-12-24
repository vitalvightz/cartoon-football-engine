"""Running, turning and stopping; predicting where a player can get to."""
import ctypes
import math
import struct
import zlib
from dataclasses import dataclass
from native import library
from utils import replace
from .pose import yaw_rate_limit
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
    # It means to go round whoever stands or runs in its way, not to meet them.
    yields: bool = False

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


# The steps themselves are C++: native/movement/stepping.cpp. A question goes there as a row of numbers, NaN for
# whatever is not given: where the player is, from when to when, the two intents and the limits.
QUESTION,ROW=struct.Struct('41d'),struct.Struct('7d')
LONGEST=10000    # ticks; nothing looks further ahead than this
NONE=math.nan
NO_INTENT=(NONE,)*10
TROUBLE=(None,'Invalid reaction step or active intent','Stale pending intent','Invalid movement state or limits',
         'Invalid directional speed limits','Invalid facing or turn rate')
_question=ctypes.create_string_buffer(QUESTION.size)
_rows=ctypes.create_string_buffer(ROW.size*(LONGEST+1))
_count,_when=ctypes.c_int(),ctypes.c_double()


def _intent(intent):
    return (*intent.target,intent.facing,intent.observed_at+intent.delay,intent.observed_at,NONE if intent.expected_at is None else intent.expected_at,
            *(intent.arrival or (NONE,NONE)),*(intent.watch or (NONE,NONE)))


def _limits(*,top,accel,brake,turn_rate=None,side_speed=None,back_speed=None,lateral_accel=None,falloff=None,turn_slow=None,brake_taper=None,load=None,coast=0.,stops=None):
    return [NONE if v is None else v for v in (top,accel,brake,turn_rate,side_speed,back_speed,lateral_accel,falloff,turn_slow,brake_taper,load,coast,stops)]


def _ask(state,facing,active,pending,time,until,dt,limits):
    QUESTION.pack_into(_question,0,*state,facing,time,until,dt,*_intent(active),*(NO_INTENT if pending is None else _intent(pending)),*_limits(**limits))
    return _question


def step_reacting_player(state,facing,active,pending,time,dt,**limits):
    """Continue the current intent until a new one is ready; split at that time.

    Returns (movement state, facing, active intent). Passive collisions are
    independent of this command delay. The caller can replace pending cues.
    """
    trouble=library().movement_step(_ask(state,facing,active,pending,time,time+dt,dt,limits),_rows)
    if trouble: raise ValueError(TROUBLE[trouble])
    _,*state,facing,switched=ROW.unpack_from(_rows)
    return tuple(state),facing,pending if switched else active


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


# A player keeps watching the play (backpedalling or shuffling) while that
# costs at most this much time against turning to run (an estimate).
MONITOR_MARGIN=.3


def travel_facing(position,velocity,facing,target,watch,*,turn_rate=None,**limits):
    """Heading for moving to ``target`` while watching ``watch``.

    Keeping the watch heading moves the body backwards or sideways, slower
    and with less acceleration; turning the hips costs turning time but then
    runs forwards. The player keeps watching unless turning to run is
    faster by more than MONITOR_MARGIN: short drops are backpedalled, long
    recoveries run. With nothing to watch the player faces the run.
    """
    QUESTION.pack_into(_question,0,*position,*velocity,facing,0.,0.,0.,*target,*NO_INTENT[2:8],*(watch or (NONE,NONE)),*NO_INTENT,*_limits(turn_rate=turn_rate,**limits))
    return library().movement_facing(_question,ctypes.c_double(yaw_rate_limit(math.hypot(*velocity)) if turn_rate is None else turn_rate))


def step_player_si(x,y,vx,vy,tx,ty,top,accel,brake,dt,*,facing=None,side_speed=None,back_speed=None,lateral_accel=None,falloff=None,brake_taper=None,arrival=None,remaining=None,load=None,coast=0.,stops=None):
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
    ``stops`` is how hard its strides slow it on average, if known: it comes in
    no faster than that lets it, whatever a foot can do for a moment.
    """
    QUESTION.pack_into(_question,0,x,y,vx,vy,NONE if facing is None else facing,0.,NONE if remaining is None else remaining,dt,
                       tx,ty,*NO_INTENT[2:6],*(arrival or (NONE,NONE)),NONE,NONE,*NO_INTENT,
                       *_limits(top=top,accel=accel,brake=brake,turn_rate=None,side_speed=side_speed,back_speed=back_speed,lateral_accel=lateral_accel,
                                falloff=falloff,brake_taper=brake_taper,load=load,coast=coast,stops=stops))
    trouble=library().movement_move(_question,_rows)
    if trouble: raise ValueError(TROUBLE[trouble])
    return ROW.unpack_from(_rows)[1:5]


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


def _interval(time,arrival,dt):
    if not all(math.isfinite(v) for v in (time,arrival,dt)) or dt<=0 or arrival<time:
        raise ValueError('Invalid movement prediction interval')
    if math.ceil(arrival/dt)-math.floor(time/dt)>LONGEST:
        raise ValueError('Movement prediction exceeds step budget')


def _refuse(trouble,time,state):
    if trouble: raise ValueError(f'time={time:.9f}s tick={math.floor(time*240)} state={state!r}: {TROUBLE[trouble]}')


def _forecast(state,facing,active,pending,time,arrival,dt,limits,every):
    """The rows from ``time`` on, all or only the last: (time, x, y, vx, vy, heading, whether on the pending intent)."""
    _interval(time,arrival,dt)
    trouble=library().movement_run(_ask(state,facing,active,pending,time,arrival,dt,limits),every,_rows,ctypes.byref(_count))
    return trouble,ROW.iter_unpack(memoryview(_rows)[:_count.value*ROW.size].tobytes())


def _movement_samples(state,facing,active,pending,time,arrival,*,dt=1/240,**limits):
    """Forecast one proposed intent on the live movement model, not an optimal reach envelope.

    Absolute times share the ball clock. Return position, velocity, heading and
    active intent at arrival without changing the input or restarting reaction.
    """
    trouble,rows=_forecast(state,facing,active,pending,time,arrival,dt,limits,True)
    yield time,state,facing,active
    for time,x,y,vx,vy,facing,switched in rows:
        state=x,y,vx,vy
        yield time,state,facing,pending if switched else active
    _refuse(trouble,time,state)


def predict_player_movement(state,facing,active,pending,time,arrival,*,dt=1/240,**limits):
    """Return the executable pose at an absolute time, without changing live state."""
    trouble,rows=_forecast(state,facing,active,pending,time,arrival,dt,limits,False)
    for time,x,y,vx,vy,facing,switched in rows: state=x,y,vx,vy; active=pending if switched else active
    _refuse(trouble,time,state)
    return state,facing,active


def player_arrival_time(state,facing,active,pending,time,horizon,target,radius,*,dt=1/240,**limits):
    """First swept horizontal reach of a fixed target, or None by absolute horizon.

    Caller supplies the existing reaction intent (including any new deflection delay).
    This is a centre-radius screening test, not a full limb/pose contact test.
    Interpolate within the live movement step; no requirement to stop at contact.
    """
    if not math.isfinite(radius) or radius<0 or len(target)!=2 or not all(math.isfinite(v) for v in target):
        raise ValueError('Invalid reach target')
    _interval(time,horizon,dt)
    trouble=library().movement_arrival(_ask(state,facing,active,pending,time,horizon,dt,limits),*map(ctypes.c_double,(*target,radius)),_rows,ctypes.byref(_when))
    _refuse(trouble,ROW.unpack_from(_rows)[0],ROW.unpack_from(_rows)[1:5])
    return None if math.isnan(_when.value) else _when.value
