"""Springing off the ground, hops and time in the air."""
import math
from operator import index
from .maths import _solve

# Legs take this long (s) to fold up under a hop, and again to come down (estimate).
HOP_FOLDS = .15
# In a jump the toes hang this far (18-22° at landing after headers, Mancini
# 2022, Weinhandl 2024).
JUMP_ANKLE = math.radians(-20)
# and its feet are this far (stature) up under it: knees at about 65° (estimate).
JUMP_TUCK = .085
# To spring from standing or walking it first drops at this share of g, then
# drives up at these net shares off one foot and off two: about 1.8 and 2.3
# body weights of push, as in jumps with a dip (estimates).
SPRINGS = .7, .8, 1.3


# It dips no further than this (stature; knees at about 90-100°, as they are at
# the deepest of a jump, 70-97°): to go higher it drives harder.
SPRING_DIP = .14


def _spring_time(up, drive):
    if not drive: raise ZeroDivisionError('division by zero')
    return _solve('spring_time',up,drive)[0]


def spring_drive(up, feet, height, speed=0.):
    """The net push (m/s²) to leave the turf at ``up`` m/s."""
    feet=index(feet)
    if not -len(SPRINGS)<=feet<len(SPRINGS): raise IndexError('tuple index out of range')
    if not height: raise ZeroDivisionError('division by zero')
    return _solve('spring_drive',up,feet%len(SPRINGS),height,speed)[0]


def running_spring(speed, height, style=None):
    """The most upward speed a runner's available stance time can give."""
    stride,reach=(style.stride,style.reach) if style is not None else (1.,1.)
    return _solve('running_spring',speed,height,stride,reach)[0]


def spring_carry(up, height, speed=0., style=None):
    """Effective time the horizontal push carries the body along before flight."""
    stride,reach=(style.stride,style.reach) if style is not None else (1.,1.)
    return _solve('spring_carry',up,height,speed,stride,reach)[0]


# People keep their steps to a beat up to 30% slower and 15% quicker than their
# own (doi 10.1371/journal.pone.0127894); jumpers fit the steps they have left
# to the time they have left (doi 10.1016/j.humov.2005.07.002).
STEP_PACE = .70, 1.15


# The most one leg pushes the ground with: peak vertical forces reach 3.6 BW
# running and 4.2 BW hopping on one leg at top speed (Weyand et al. 2010).
LEG_FORCE = 4.5
