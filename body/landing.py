"""Bringing a foot down, and adjusting a step in progress."""
import math
from .style import STYLE
from .trunk import _ask, _next, _standing
from .steps import SIDES

# Walkers correct a swinging foot about .155 s after its landing place moves
# (Zhang et al. 2020): a critically damped return lags a moving aim by 2/rate.
SWING_CORRECTION = 2/.155       # rad/s


# A swing is hurried or held back at most this much to meet the turf.
SWING_HURRY = 1.8


# Once the calf has a heel up it holds it there while the leg straightens to
# push off; it comes down no faster than this (rad/s, an estimate).
HEEL_LOWERS = math.radians(40)


def knocked(gait, position, before, after, facing, height):
    """The gait after a knock changes the body's velocity: each swinging foot
    is still on its way to where it was going to land."""
    return _next('knocked', gait, position, before, facing, height, *after)[0]


def steered(gait, side, aside, position, velocity, facing, height):
    """(the gait with a swinging foot now going to land ``aside`` of where its
    stride puts it, where that is, how much of the way there it still gets).

    From where it is it comes round as it does to any other move of its landing place.
    """
    after, (x, y, gets, _) = _next('steered', gait, position, velocity, facing, height, side == 'right', *aside)
    return after, (x, y), gets


def landed_short(before, gait, position, velocity, facing, height, time, rate):
    """How far (x, y, m) the foot that landed since ``before`` is from where
    the body's velocity needs it, or None if none did.

    To be caught, a body needs its foot 1/``rate`` s of a knock's velocity
    further on (XcoM, Hof 2005); its stride would take it further still at
    walking pace, so a foot astray misses by that much less there.
    """
    for side, _ in SIDES:
        was = getattr(before, side)
        if getattr(gait, side).lift is None and was.lift is not None:
            return tuple(_ask('landed_short', gait, position, velocity, facing, height, side == 'right', time, rate, *was.astray)[:2])
    return None


def steady_gait(position, velocity, facing, height, phase, time=None, style=STYLE):
    """The gait of a body that has moved at this velocity for a while."""
    return _next('steady_gait', _standing(style), position, velocity, facing, height, phase, time)[0]


def turned_over(gait, facing, wanted, position, velocity, height, dt):
    """The heading a body turning to ``wanted`` this tick gets to over its boots.

    The hips turn no further than their range over a boot on the turf, and
    turn evenly, to run out of it as the next foot takes over.
    """
    return _ask('turned_over', gait, position, velocity, facing, height, wanted, dt)[0]


def gait_foot(gait, side, position, velocity, facing, height, time, drop):
    """Ankle target, boot pitch and ankle bend of a foot the gait moves, with the pelvis
    ``drop`` below standing: planted, it rolls on its heel or ball as far as
    the leg needs; swinging, it hangs from the shin between the pitch it left
    the turf with and the one it meets it with."""
    x, y, z, pitch, bend = _ask('gait_foot', gait, position, velocity, facing, height, side == 'right', time, drop)[:5]
    return (x, y, z), pitch, bend
