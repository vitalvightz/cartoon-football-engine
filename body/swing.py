"""The path of a foot through the air and how far a leg reaches."""
import math
from .trunk import _ask

# A step opens the hip out as far as it turns, but toes a foot in less: past
# about this the knee swings across the other leg (estimate).
TOE_IN = math.radians(30)


def foot_yaw(gait, side, facing):
    """Heading of one boot: held while planted, turned with the swing."""
    foot = getattr(gait, side)
    if foot.lift is None: return facing if foot.yaw is None else foot.yaw
    return _ask('foot_yaw', gait, (0., 0.), (0., 0.), facing, 1., side == 'right')[0]


# A swinging foot rises about a tenth of the stride (an estimate) and meets
# the turf coming down at a quarter of the running speed: sprinters' feet
# land at 2.0-2.5 m/s vertically at 9-10 m/s (Nemtsev; PMC8580521).
SWING_HEIGHT, LANDING_SPEED = .1, .25


# Fastest a leg swings a crossed foot back over to its own side (m/s; an estimate).
CROSS_SPEED = 8.


def foot_point(gait, side, position, velocity, facing, height, radius):
    """Ankle target of one foot now: on the pitch or in its swing.

    ``radius`` is the ankle's standing height above the turf.
    """
    x, y, high = _ask('foot_point', gait, position, velocity, facing, height, side == 'right')[:3]
    return x, y, radius+high


def within_reach(gait, side, point, position, velocity, facing, height, drop):
    """The turf point nearest ``point`` that the leg reaches with the pelvis
    ``drop`` below standing."""
    return tuple(_ask('within_reach', gait, position, velocity, facing, height, side == 'right', *point, drop)[:2])
