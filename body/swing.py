"""The path of a foot through the air and how far a leg reaches."""
import math
from .maths import _smooth
from .anatomy import BOOT_SOLE, FOOT, HIP, HIP_JOINT, HIP_ROTATION
from .stride import _on_the_spot, gait_timing
from .trunk import _hip, _hip_rise, current_pelvis
from .steps import FEET_STANDING, _rate, landing_point, leaned, own_side
from .stance import _top, stance_leg

def within_reach(gait, side, point, position, velocity, facing, height, drop):
    """The turf point nearest ``point`` that the leg reaches with the pelvis
    ``drop`` below standing."""
    leg = stance_leg(math.hypot(*velocity), height, gait.style)
    pelvis = current_pelvis(gait, math.hypot(*velocity), height)
    hip = (*_hip(side, position, facing, height, pelvis), HIP*height+BOOT_SOLE+_hip_rise(side, pelvis, height)-drop)
    yaw = foot_yaw(gait, side, facing)     # as its boot points, which in a stagger is not where the body faces
    def margin(t):
        at = tuple(h+t*(p-h) for h,p in zip(hip, point))
        return _top(hip, at, yaw, height, side, leg=leg)-hip[2]
    # A landing the body already drops to meet sits at the edge of reach;
    # a body still too high to meet the turf even under the hip falls that
    # far anyway, so only the reach lost to distance shortens the landing.
    under = min(0., margin(0.))
    reaches = lambda t: margin(t) >= under-1e-4
    if reaches(1.):
        return point
    low, high = 0., 1.
    for _ in range(16):
        mid = (low+high)/2
        low, high = (mid, high) if reaches(mid) else (low, mid)
    return tuple(h+low*(p-h) for h,p in zip(hip, point))


# A step opens the hip out as far as it turns, but toes a foot in less: past
# about this the knee swings across the other leg (estimate).
TOE_IN = math.radians(30)


def turn_ahead(gait, side, facing):
    """How far ahead of the hips a boot lands: towards the heading the body is
    turning to, as far as the hip turns that way."""
    left = 0. if gait.aim is None else math.remainder(gait.aim-facing, math.tau)
    low, high = (-TOE_IN, HIP_ROTATION) if side == 'left' else (-HIP_ROTATION, TOE_IN)
    return max(low, min(high, left))


def foot_yaw(gait, side, facing):
    """Heading of one boot: held while planted, turned with the swing."""
    foot = getattr(gait, side)
    held = facing if foot.yaw is None else foot.yaw
    if foot.lift is None:
        return held
    s = min(1., max(0., (gait.phase-foot.lift)/(foot.land-foot.lift)))
    return held+s*s*(3-2*s)*math.remainder(facing+turn_ahead(gait, side, facing)-held, math.tau)


# A swinging foot rises about a tenth of the stride (an estimate) and meets
# the turf coming down at a quarter of the running speed: sprinters' feet
# land at 2.0-2.5 m/s vertically at 9-10 m/s (Nemtsev; PMC8580521).
SWING_HEIGHT, LANDING_SPEED = .1, .25


# Fastest a leg swings a crossed foot back over to its own side (m/s; an estimate).
CROSS_SPEED = 8.


def foot_point(gait, side, position, velocity, facing, height, radius, time=None):
    """Ankle target of one foot now: on the pitch or in its swing.

    ``radius`` is the ankle's standing height above the turf.
    """
    foot = getattr(gait, side)
    if foot.lift is None:
        return (*foot.anchor, radius)
    speed = math.hypot(*velocity)
    s = min(1., max(0., (gait.phase-foot.lift)/(foot.land-foot.lift)))
    rate = _rate(gait, speed, height, side)
    target = landing_point(gait, side, position, velocity, facing, height, (foot.land-gait.phase)/rate if rate else 0.)
    blend = s*s*(3-2*s)
    stride, _, duty = gait_timing(speed, height, gait.style)
    # Stepping on the spot, a foot's stride is as far as its toes go.
    turns = 0. if foot.yaw is None else abs(math.remainder(facing+turn_ahead(gait, side, facing)-foot.yaw, math.tau))
    sweep = math.dist(foot.anchor, target)+FOOT*height*turns
    # (A slight drift as it turns takes hardly any of that away.)
    stride += _on_the_spot(speed*speed)*max(0., sweep-stride)
    # The heel comes up early in the swing and the foot then eases down to
    # the turf: a second harmonic sets how fast it lands (LANDING_SPEED).
    high = SWING_HEIGHT*stride
    if foot.caught is not None:
        # Starting again from where it was stopped, it has less time to rise.
        high *= min(1., (foot.land-foot.lift)/(1-duty))
    early = (high-LANDING_SPEED*stride*(foot.land-foot.lift)/math.pi)/2
    lift = high*math.sin(math.pi*s)+early*math.sin(2*math.pi*s)+(foot.caught or 0.)*(1-s*s)
    # Through the swing too the foot keeps to its own side of the body, and
    # passes the planted leg under its own hip. A foot the body had already
    # passed when it left the turf comes back over there as it swings.
    # How far something has thrown it off that way is on top, as it lands.
    line = tuple(a+blend*(b-o-a) for a,b,o in zip(foot.anchor, target, foot.astray))
    # Stepping round, it goes round the standing leg with the body, not across.
    wide = HIP_JOINT+_on_the_spot(speed)*min(1., turns/HIP_ROTATION)*(FEET_STANDING-HIP_JOINT)
    beside = own_side(line, side, position, velocity, facing, height, leaned(gait, velocity, facing, height), wide*math.sin(math.pi*s))
    # From far across, it takes the time a leg swings over in.
    over = 1.5*math.dist(line, beside)*rate/((foot.land-foot.lift)*CROSS_SPEED)
    away = _smooth(s/max(.1, min(1., over)))
    point = tuple(p+away*(q-p)+blend*o for p,q,o in zip(line, beside, foot.astray))
    return (*point, radius+lift)
