"""The leg on the ground: hip, knee and ankle through a step."""
import math
from .trunk import _ask, _standing

# A boot pitches within the ankle's range: ahead of the hip it rolls on its
# heel, toes up to the AAOS 20° dorsiflexion (heel strike); behind it, on
# the ball of the foot, heel up as far as the flat toes bend: their 70°
# (TOE_EXTENSION), about the slanting line of the ball, lets the boot pitch
# 67°. The shank leans forward by then, so the ankle itself is well short of
# its 50° plantarflexion.
HEEL_RISE = math.radians(67)
# Swinging, the ankle comes back to about level on its shin by mid-swing and
# stays there until it sets the boot for the turf (Fukuchi et al. 2017).
SWING_ANKLE = math.radians(3)


# The knee never straightens fully on the ground: about 10° walking and, at a
# runner's touchdown and push-off, 17° jogging to 23° sprinting (17.1 ± 2.8°
# at 2.78 m/s to 22.7 ± 3.5° at 8.33 m/s, Willer et al. 2024).
STANCE_KNEE = tuple(map(math.radians, (10, 17, 23)))


# Push-off: the thigh's extension behind the vertical at toe-off rises
# with speed and levels off: 15.5, 18.1, 21.6 and 24.7° at 2.78-4.44 m/s
# (treadmill running, ISBS 2008), 28.7 ± 3.6° in maximal sprinting
# (Frontiers 2019). 29°·(1-exp(-v/2.9 m/s)) passes within about 2.4° of
# each with no threshold between gaits. It bounds single support only:
# walking's push-off ends at the other foot's heel strike, and its rhythm
# then ends contact (``overextended``).
TOE_OFF_THIGH, TOE_OFF_SPEED = math.radians(29), 2.9


def meeting_rise(gait, side, position, velocity, facing, height):
    """The highest pelvis (as Gait.rise) from which that leg meets the turf."""
    return _ask('meeting_rise', gait, position, velocity, facing, height, side == 'right')[0]


def roll_ankle(anchor, yaw, pitch, height, side):
    """Ankle of a planted boot pitched on the turf.

    The boot rolls about the ball of the foot (pitch < 0, heel up) or its
    heel (pitch > 0, toes up), which stays where it touches the turf.
    """
    return tuple(_ask('roll_ankle', _standing(), anchor, (0., 0.), yaw, height, pitch)[:3])


def stance_pitch(hip, anchor, yaw, height, side):
    """Least boot pitch that lets the leg reach a hip at this height.

    A foot under the body stays flat; it rolls onto its heel ahead of the
    body or its ball behind it only as far as the leg needs.
    """
    return _ask('stance_pitch', _standing(), anchor, (0., 0.), yaw, height, *hip)[0]


def heel_up(pitch, hip, anchor, yaw, height, side):
    """``pitch``, or as far up on the ball of the foot from there as the ankle
    needs where the shin leans further over the boot than it bends."""
    return _ask('heel_up', _standing(), anchor, (0., 0.), yaw, height, *hip, pitch)[0]
