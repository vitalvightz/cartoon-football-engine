"""Bringing a foot down, and adjusting a step in progress."""
import math
from .style import STYLE
from .trunk import _ask, _next, _standing

# Walkers correct a swinging foot about .155 s after its landing place moves
# (Zhang et al. 2020): a critically damped return lags a moving aim by 2/rate.
SWING_CORRECTION = 2/.155       # rad/s


# A swing is hurried or held back at most this much to meet the turf.
SWING_HURRY = 1.8


# Once the calf has a heel up it holds it there while the leg straightens to
# push off; it comes down no faster than this (rad/s, an estimate).
HEEL_LOWERS = math.radians(40)


def steered(gait, side, aside, position, velocity, facing, height):
    """(the gait with a swinging foot now going to land ``aside`` of where its
    stride puts it, where that is, how much of the way there it still gets).

    From where it is it comes round as it does to any other move of its landing place.
    """
    after, (x, y, gets, _) = _next('steered', gait, position, velocity, facing, height, side == 'right', *aside)
    return after, (x, y), gets


def steady_gait(position, velocity, facing, height, phase, time=None, style=STYLE):
    """The gait of a body that has moved at this velocity for a while."""
    return _next('steady_gait', _standing(style), position, velocity, facing, height, phase, time)[0]


def gait_foot(gait, side, position, velocity, facing, height, time, drop):
    """Ankle target, boot pitch and ankle bend of a foot the gait moves, with the pelvis
    ``drop`` below standing: planted, it rolls on its heel or ball as far as
    the leg needs; swinging, it hangs from the shin between the pitch it left
    the turf with and the one it meets it with."""
    x, y, z, pitch, bend = _ask('gait_foot', gait, position, velocity, facing, height, side == 'right', time, drop)[:5]
    return (x, y, z), pitch, bend
