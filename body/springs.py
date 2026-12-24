"""Springing off the ground, hops and time in the air."""
import math
from utils import GRAVITY
from .maths import _smooth
from .stride import SPRING_TRAVEL, WALKS_IN, _running, gait_timing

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
    fall = SPRINGS[0]*GRAVITY
    return up/math.sqrt(1+drive/fall)*(1/fall+1/drive)+up/drive


def spring_drive(up, feet, height, speed=0.):
    """The net push (m/s²) that body gives off one or two feet to leave at
    ``up`` m/s, moving at ``speed``."""
    drive = max(SPRINGS[feet]*GRAVITY, up*up/2/(SPRING_DIP*height))
    while speed > WALKS_IN and drive < (LEG_FORCE-1)*GRAVITY and _spring_time(up, drive)*speed > SPRING_TRAVEL:
        drive *= 1.1
    return drive


def running_spring(speed, height, style=None):
    """The fastest a runner's leg throws it up (m/s) in the contact it has: a
    half sine's mean of its hardest push, and no more than over the few
    centimetres a running leg straightens (2.8 m/s, .4 m, as this gait has it
    at 3-5 m/s). Slower than that it dips first."""
    _, period, duty = gait_timing(speed, height, style)
    return min(2.8, (LEG_FORCE*2/math.pi-1)*GRAVITY*duty*period) if _running(speed, height, style) else math.inf


def spring_time(up, feet, height, speed=0.):
    """Seconds a body dips and drives, off one or two feet, to leave at ``up`` m/s."""
    return _spring_time(up, spring_drive(up, feet, height, speed))


def spring_carry(up, height, speed=0., style=None):
    """How long (s) at the speed its push along the turf ends up giving is as
    far as a body goes while its legs give that push, evenly but for the last
    tenth (movement.SPRUNG). A running contact is too short for it to matter."""
    if _running(speed, height, style): return 0.
    drive = spring_drive(up, 2 if speed <= WALKS_IN else 1, height, speed)
    return ((up/math.sqrt(1+drive/(SPRINGS[0]*GRAVITY))+.9*up)/2+.1*up)/drive


# People keep their steps to a beat up to 30% slower and 15% quicker than their
# own (doi 10.1371/journal.pone.0127894); jumpers fit the steps they have left
# to the time they have left (doi 10.1016/j.humov.2005.07.002).
STEP_PACE = .70, 1.15


def hop_share(since, left):
    """How far (0-1) feet are drawn up ``since`` s after a hop's take-off and
    ``left`` s before its legs reach the turf: in a short one, hardly."""
    return _smooth(since/HOP_FOLDS)*_smooth(left/HOP_FOLDS)


# The most one leg pushes the ground with: peak vertical forces reach 3.6 BW
# running and 4.2 BW hopping on one leg at top speed (Weyand et al. 2010).
LEG_FORCE = 4.5
