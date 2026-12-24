"""The solid body: collision shapes, mass, and how hard each spot is."""
import functools
import math
from .anatomy import AVERAGE_BUILD, AVERAGE_STATURE, FOREARM_WITH_ARM, GIRTH, LIMB_SPREAD, SLIMMER, THICK


def own_limbs(key):
    """How thick a player's own limbs are for its size, times the norm's, as in
    ``LIMB_SPREAD``: drawn once, within two standard deviations."""
    import random
    rng = random.Random(f'{key}:limbs')
    z = {part: max(-2., min(2., rng.gauss(0., 1.))) for part in LIMB_SPREAD}
    z['fore'] = max(-2., min(2., FOREARM_WITH_ARM*z['upper']+math.sqrt(1-FOREARM_WITH_ARM**2)*z['fore']))
    return tuple(1+spread*z[part] for part,spread in LIMB_SPREAD.items())


@functools.lru_cache(maxsize=256)
def build(height, mass, limbs=(1.,)*4):
    """{part: (radius, half breadth beyond it)} of a body of that size, m."""
    heavy = mass/height**2/AVERAGE_BUILD
    slim = height*(height/AVERAGE_STATURE)**SLIMMER
    own = dict(zip(LIMB_SPREAD, limbs))
    size = {part: slim*share*heavy**power*own.get(part, 1.) for part,(share,power) in THICK.items()}
    wide = {part: (slim*share*heavy**power-math.tau*size[part])/4 for part,(share,power) in GIRTH.items()}
    return {part: (radius, wide.get(part, 0.)) for part,radius in size.items()}


# Each part's share of the mass, how far down it its centre lies, and its radii of
# gyration across and along it, of its length (100 young men, de Leva 1996).
LIMBS = dict(upper=(.0271, .5772, .285, .158), fore=(.0162, .4574, .276, .121),
             thigh=(.1416, .4095, .329, .149), shin=(.0433, .4395, .251, .102))
HEAD_MASS, HAND_MASS, FOOT_MASS = .0694, .0061, .0137
# The trunk's lower, middle and upper thirds: mass, and radii about an upright
# axis and across it, of stature. They lie between its capsules, from the hips up.
TRUNK_MASS = (.1117, .049, .046), (.1633, .058, .060), (.1596, .046, .050)


# How hard each part is to press in, N/m (ISO/TS 15066:2016, table A.3), and the
# muscle on the inside of a limb (forearms, DGUV IFA 5160). Bone right under the
# skin, at the points of the elbow and the knee, as on the skull (estimate).
FIRM = dict(head=150e3, neck=50e3, shoulders=35e3, chest=25e3, ribs=25e3, waist=10e3, pelvis=25e3,
            upper=30e3, fore=40e3, thigh=50e3, shin=60e3, hand=75e3, foot=75e3)
BONE, FACE, MUSCLE = 150e3, 75e3, 21e3
# How far those spots reach, of stature: a kneecap is 44 mm across (PMC2311467),
# an elbow's point about 25; the hollows behind them, the calf and the face (estimates).
KNEECAP_SPOT, ELBOW_SPOT, HOLLOW, CALF, FACED = .0125, .007, .02, .025, .031


# A football presses in like a spring of 35.4 kN/m and springs back with .8 of
# its speed (Tierney et al. 2021; Townend 1988).
BALL_FIRM, BALL_SPRINGS = 35.4e3, .8


def rebound(firm):
    """The share of its speed a ball keeps off a body that hard: the two are
    squashed by the same push, and only the ball gives back what went into it.
    .72 off a forehead, where players' own headers gave .7 +- .11."""
    return BALL_SPRINGS*math.sqrt(firm/(firm+BALL_FIRM))


# The middle of where hands reach: (ahead, outward, up) from the shoulder. No
# arm goes to its other end, up behind the back; they stop about this far
# round, which is straight up (the shoulder flexes 180°, AAOS).
OUT_FRONT, REACH_ROUND = (.81, .41, -.42), 1.95
# How an elbow hangs below an arm held out: down, a little out and back.
ELBOW_HANGS = (-.3, .6, -1.)
