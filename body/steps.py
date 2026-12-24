"""Where feet are set down."""
from utils import replace
from .anatomy import ANKLE, HIP, HIP_JOINT
from .style import STYLE
from .trunk import _ask, _standing

SIDES = (('left', 0.), ('right', .5))


# The feet stand about hip breadth apart and close in on the line of travel
# as the body moves ahead: ankles 8-9.5 cm apart walking, 3.6 ± 2.6 cm at
# 3 m/s (Arellano & Kram 2011) and about 1.5 cm at top speed (PLOS ONE 2014,
# 0115637). Half that distance is LINE + (STAND-LINE) exp(-v) in stature
# units, v in m/s: 9.5, 3.1 and 1.4 cm apart at 1.4, 3 and 9 m/s for 1.8 m.
FEET_STANDING, FEET_LINE = .095, .004


# Moving sideways, athletes shuffle: the lead foot steps out, the trailing
# one closes in; each lands on its own side of the body, far enough from the
# midline (their radius, and a centimetre for the pelvis swaying) for the
# shins to clear. Once down it may be passed over.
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
# Nor further across the body than a hip comes in, some 20 degrees: set down
# beyond that, a turn's inside foot left the turf again as it landed.
CROSSED_WIDEST = .36*(HIP-ANKLE-LOWEST_HIPS)-HIP_JOINT


def heading_style(style, velocity, facing):
    """The style with step reach set for the body's direction of travel."""
    reach, = _ask('reach', _standing(style), (0., 0.), velocity, facing, 1.)[:1]
    return style if style.reach == reach else replace(style, reach=reach)


def touchdown_share(speed, height, style=STYLE):
    """Share of a foot's contact travel done before the hip passes over it."""
    return _ask('contact', _standing(style), (0., 0.), (speed, 0.), 0., height)[0]


def braking(lean, velocity, facing, height, style=STYLE):
    """0 to 1: how hard the body slows against its direction of travel
    (1 at the hardest braking lean), whichever way it faces."""
    return _ask('contact', _standing(style, lean), (0., 0.), velocity, facing, height)[1]


def placement(lean, facing, velocity, height, style=STYLE):
    """(x, y) shift of a landing foot for a body inclined by its push.

    ``lean`` is the gait's trunk lean, which carries the body's a/g. Along
    the direction of travel a speeding-up body lands its feet a little
    behind, a braking one well ahead, though never past the point where its
    momentum would carry it to rest (the extrapolated centre of mass, Hof
    et al. 2005): from there the leg would push it back again. Across the
    travel feet land outside the turn in full. So they do along it for the
    part of the push, ``brace`` (over g), that meets another body: that one
    does not carry the body on over its feet. A runner's line from lowered
    hips meets the turf nearer for the same lean.
    """
    return tuple(_ask('contact', _standing(style, lean), (0., 0.), velocity, facing, height)[2:4])


def landing_point(gait, side, position, velocity, facing, height, remaining):
    """Where a swinging foot lands: its touchdown share of the contact ahead
    of the hip, shifted as the body inclines to speed up, brake or turn and
    as its player means to stand."""
    return tuple(_ask('landing_point', gait, position, velocity, facing, height, side == 'right', remaining)[:2])


def _rate(gait, speed, height, only=None):
    """Strides per second; a foot in the air always lands within gait.swing.

    With ``only`` a side, the rate that foot's own swing needs: another
    foot's hurry ends when it lands, so it does not bring this one down sooner.
    In a jump the leading foot swings for as long as the body is in the air.
    """
    return _ask('rate', gait, (0., 0.), (speed, 0.), 0., height, None if only is None else only == 'right')[0]
