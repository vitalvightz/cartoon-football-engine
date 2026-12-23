"""Where feet are set down."""
import math
from utils import GRAVITY
from .maths import _frame, _smooth
from .anatomy import ANKLE, HIP, HIP_JOINT
from .stride import WALKS_IN, _running, gait_timing, placement, push, touchdown_share
from .trunk import set_for

SIDES = (('left', 0.), ('right', .5))


# The feet stand about hip breadth apart and close in on the line of travel
# as the body moves ahead: ankles 8-9.5 cm apart walking, 3.6 ± 2.6 cm at
# 3 m/s (Arellano & Kram 2011) and about 1.5 cm at top speed (PLOS ONE 2014,
# 0115637). Half that distance is LINE + (STAND-LINE) exp(-v) in stature
# units, v in m/s: 9.5, 3.1 and 1.4 cm apart at 1.4, 3 and 9 m/s for 1.8 m.
FEET_STANDING, FEET_LINE = .095, .004


def _foot_line(velocity, facing):
    """How far beside the midline the feet land, in stature units. Only
    travel ahead narrows it: a shuffle or backpedal keeps its base."""
    forward, left = _frame(facing)
    ahead, across = (sum(v*x for v,x in zip(velocity, axis)) for axis in (forward, left))
    return FEET_LINE+(FEET_STANDING-FEET_LINE)*math.exp(-max(0., ahead-abs(across)))


def _foot_offset(side, facing, height, velocity):
    """A foot's place beside the body, from the midline (metres, x and y)."""
    _, left = _frame(facing)
    lateral = _foot_line(velocity, facing)*(height if side == 'left' else -height)
    return tuple(lateral*l for l in left)


def jumping(gait):
    """Whether it is in the air of a jump, not of a hop over something."""
    return bool(gait.hop) and len(gait.hop) > 2 and not gait.hop[1] and None not in (gait.left.lift, gait.right.lift)


def leads(gait, speed):
    """The phase the first foot lands at out of a jump: from standing, both."""
    return (min if speed > WALKS_IN else max)(gait.left.land, gait.right.land)


def _rate(gait, speed, height, only=None):
    """Strides per second; a foot in the air always lands within gait.swing.

    With ``only`` a side, the rate that foot's own swing needs: another
    foot's hurry ends when it lands, so it does not bring this one down sooner.
    In a jump the leading foot swings for as long as the body is in the air.
    """
    _, period, _ = gait_timing(speed, height, gait.style)
    rate = 1/period if speed else 0.
    for side, _ in SIDES:
        foot = getattr(gait, side)
        if foot.lift is not None and only in (None, side):
            rate = max(rate, (foot.land-foot.lift)/gait.swing)
    if jumping(gait):
        z, v, *_ = gait.rise
        # It is there just before the turf is.
        first = leads(gait, speed)
        due = first if only is None else max(first, getattr(gait, only).land)
        left = max(1/240, (v+math.sqrt(max(0., v*v+2*GRAVITY*z)))/GRAVITY-.03)
        return max(0., due-gait.phase)/(left+(due-first)/rate)
    return rate


# Moving sideways, athletes shuffle: the lead foot steps out, the trailing
# one closes in, and the feet never cross; each stays on its own side of
# the body, far enough from the midline (their radius, and a centimetre for
# the pelvis swaying) for the shins to clear.
STANCE_NARROWEST = .054
# How low players carry the hips over their steps, even braking or cutting:
# the centre of mass comes down to about .45 of stature from .56 standing
# (an estimate from change-of-direction studies). Feet that would land
# further out than the legs reach from there land closer (``touchdown``).
LOWEST_HIPS = .11
# Nor does a foot land where the body would leave it behind out of the leg's
# sideways reach before the contact is over: hip abduction carries it about
# .63 of the hip's height above the ankle out (leg_target), at its lowest.
STANCE_WIDEST = HIP_JOINT+.63*(HIP-ANKLE-LOWEST_HIPS)


def _narrowest(velocity, facing):
    """Least distance of a foot from the midline, in stature units: the
    shuffle's, down to the midline itself for a sprinter's narrow line."""
    return min(STANCE_NARROWEST, _foot_line(velocity, facing)-FEET_LINE)


def leaned(gait, velocity, facing, height):
    """How far left (m) of the body its midline meets the turf: a runner leans
    into a curve from the feet, which both land outside it; a shuffler, whose
    feet must not cross, keeps them under it."""
    speed = math.hypot(*velocity)
    if not speed:
        return 0.
    shift = placement(set_for(gait, velocity, facing, height), facing, velocity, height, gait.style, gait.brace, gait.rise)
    forward, left = _frame(facing)
    ahead = max(0., sum(v*f for v,f in zip(velocity, forward)))/speed
    return ahead**2*_running(speed, height, gait.style)*sum(s*l for s,l in zip(shift, left))


def own_side(point, side, position, velocity, facing, height, line, least=0.):
    """Keep a foot's turf point on its own side of the body's midline, which
    meets the turf ``line`` to its left (``leaned``), within reach."""
    _, left = _frame(facing)
    sign = 1. if side == 'left' else -1.
    across = sum((p-q)*l for p,q,l in zip(point, position, left))
    out = min(STANCE_WIDEST*height, max(max(least, _narrowest(velocity, facing))*height+sign*line, sign*across))
    return tuple(p+(out-sign*across)*sign*l for p,l in zip(point, left))


def crosses(point, side, position, velocity, facing, height, line, running=0.):
    """Whether the body's midline (``leaned``) is past a foot's turf point, onto its other side.

    A body travelling sideways towards the foot needs room for the shins; one
    running ahead may have it as near its midline as its line of travel puts it.
    A runner's other leg is in the air: only what the leg reaches ends its step.
    """
    _, left = _frame(facing)
    sign = 1. if side == 'left' else -1.
    across, towards = (sign*sum(a*l for a,l in zip(v, left)) for v in (tuple(p-q for p,q in zip(point, position)), velocity))
    speed = math.hypot(*velocity)
    sideways = _smooth(2*towards/speed) if speed else 0.
    return across < sideways*_narrowest(velocity, facing)*height+sign*line-(1-sideways)*running*STANCE_WIDEST*height


def landing_point(gait, side, position, velocity, facing, height, remaining):
    """Where a swinging foot lands: its touchdown share of the contact ahead
    of the hip, shifted as the body inclines to speed up, brake or turn and
    as its player means to stand."""
    point, after = _landing_aim(gait, side, position, velocity, facing, height, remaining)
    # It lands on its own side of the body as it is now and as it will be
    # when this contact ends, so drifting sideways over it does not cross it.
    line = leaned(gait, velocity, facing, height)
    point = tuple(p+a for p,a in zip(point, getattr(gait, side).aside))
    point = own_side(own_side(point, side, position, velocity, facing, height, line), side, after, velocity, facing, height, line)
    return tuple(p+a for p,a in zip(point, getattr(gait, side).astray))


def _landing_aim(gait, side, position, velocity, facing, height, remaining):
    """(where a foot should land to stay under the body, where the body is
    when that contact ends), whether or not the leg can go there."""
    speed = math.hypot(*velocity)
    style, lean, brace = gait.style, set_for(gait, velocity, facing, height), gait.brace
    _, period, duty = gait_timing(speed, height, style)
    ahead = remaining+(duty*period*touchdown_share(speed, height, style) if speed else 0.)
    offset = _foot_offset(side, facing, height, velocity)
    there = gait.posture[2:4] if side == 'left' else gait.posture[4:6]
    offset = tuple(o+there[0]*f+there[1]*l for o,f,l in zip(offset, *_frame(facing)))
    shift = placement(lean, facing, velocity, height, style, brace, gait.rise)
    point = tuple(p+v*ahead+o+s for p,v,o,s in zip(position,velocity,offset,shift))
    # A turning body goes round an arc meanwhile.
    stay = remaining+duty*period if speed else 0.
    along, aside = stay, 0.
    if speed:
        # The part of its push that meets another body turns nothing.
        a = tuple(x-b for x,b in zip(push(lean, facing, speed, height, style), brace))
        turning = GRAVITY*(velocity[0]*a[1]-velocity[1]*a[0])/speed**2
        turn = max(-math.pi, min(math.pi, turning*stay))
        if abs(turn) > 1e-9:
            along, aside = stay*math.sin(turn)/turn, stay*(1-math.cos(turn))/turn
    after = (position[0]+velocity[0]*along-velocity[1]*aside, position[1]+velocity[1]*along+velocity[0]*aside)
    return point, after
