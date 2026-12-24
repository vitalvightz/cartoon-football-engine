"""The leg on the ground: hip, knee and ankle through a step."""
import functools
import math
from .anatomy import ANKLE_DORSIFLEXION, BOOT_SOLE, FOOT, HEEL_LIFTS, HIP, KNEE_FLEXION, SHIN, THIGH
from .boots import ankle_height, boot_parts
from .limbs import solve_limb
from .stride import JOG_SPEED, SPRINT_SPEED, gait_timing
from .style import STYLE
from .trunk import _hip, _hip_rise, current_pelvis

def meeting_rise(gait, side, position, velocity, facing, height):
    """The highest pelvis (as Gait.rise) from which that leg meets the turf."""
    pelvis = current_pelvis(gait, math.hypot(*velocity), height)
    stands = HIP*height+BOOT_SOLE+_hip_rise(side, pelvis, height)
    hip = (*_hip(side, position, facing, height, pelvis), stands+gait.rise[0])
    leg = meeting_leg(gait, math.hypot(*velocity), height)
    return _reach(hip, hip[:2], facing, 0., height, side, leg=leg)-stands


def roll_ankle(anchor, yaw, pitch, height, side):
    """Ankle of a planted boot pitched on the turf.

    The boot rolls about the ball of the foot (pitch < 0, heel up) or its
    heel (pitch > 0, toes up), which stays where it touches the turf.
    """
    parts = boot_parts(height, side)
    x, _, z = parts[0][0] if pitch < 0 else parts[5][1]
    c, s = math.cos(pitch), math.sin(pitch)
    ahead = x-(x*c-z*s)
    return (anchor[0]+ahead*math.cos(yaw), anchor[1]+ahead*math.sin(yaw),
            ankle_height(height)+z-(x*s+z*c))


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


def _pitches(hip, anchor, yaw, height):
    ahead = (anchor[0]-hip[0])*math.cos(yaw)+(anchor[1]-hip[1])*math.sin(yaw)
    limit = ANKLE_DORSIFLEXION if ahead > 0 else -HEEL_RISE
    # A foot under the hip stands flat; the roll opens up over a foot length.
    limit *= min(1., abs(ahead)/(FOOT*height))
    return tuple(limit*i/8 for i in range(9))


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


def toe_off_thigh(speed):
    """Thigh extension behind the vertical at toe-off, at this speed."""
    return TOE_OFF_THIGH*(1-math.exp(-max(0., speed)/TOE_OFF_SPEED))


def push_off_behind(speed, height, leg):
    """How far behind the hip the ankle pushes off: the thigh at its
    toe-off extension, the knee bent to the stance leg's length ``leg``."""
    upper, lower = THIGH*height, SHIN*height
    bend = math.acos(max(-1., min(1., (leg*leg-upper*upper-lower*lower)/(2*upper*lower))))
    thigh = toe_off_thigh(speed)
    return upper*math.sin(thigh)+lower*math.sin(thigh+bend)


@functools.lru_cache(maxsize=1024)
def stance_leg(speed, height, style=STYLE):
    """Hip-to-ankle length of the stance leg at this speed's least knee bend."""
    _, period, duty = gait_timing(speed, height, style)
    flight = period/2-duty*period
    running = min(1., flight/(.2*period/2)) if speed and flight > 0 else 0.
    # Standing still the knees straighten; walking brings in the first 10°.
    walk, jog, sprint = STANCE_KNEE
    fast = min(1., max(0., (speed-JOG_SPEED)/(SPRINT_SPEED-JOG_SPEED)))
    bend = min(1., speed/1.)*walk+running*(jog+fast*(sprint-jog)-walk)
    upper, lower = THIGH*height, SHIN*height
    return math.sqrt(upper*upper+lower*lower+2*upper*lower*math.cos(bend))


def meeting_leg(gait, speed, height):
    """The leg a foot in the air is put down with: as this speed's stance has
    it, but out of a jump its knee is bent as a runner's (19-24° at landing
    after headers, Mancini 2022)."""
    leg = stance_leg(speed, height, gait.style)
    return min(leg, stance_leg(JOG_SPEED, height, gait.style)) if gait.hop and len(gait.hop) > 2 else leg


def _reach(hip, anchor, yaw, pitch, height, side, lift=0., leg=None):
    # Highest hip the stance leg allows over a boot at this pitch and lift.
    leg = leg or (THIGH+SHIN)*height
    ankle = roll_ankle(anchor, yaw, pitch, height, side)
    d = math.dist(hip[:2], ankle[:2])
    return ankle[2]+lift+math.sqrt(max(0., leg*leg-d*d))


def _top(hip, anchor, yaw, height, side, lift=0., leg=None):
    return max(_reach(hip, anchor, yaw, p, height, side, lift, leg) for p in _pitches(hip, anchor, yaw, height))


def stance_pitch(hip, anchor, yaw, height, side, lift=0., leg=None):
    """Least boot pitch that lets the leg reach a hip at this height.

    A foot under the body stays flat; it rolls onto its heel ahead of the
    body or its ball behind it only as far as the leg needs.
    """
    if _reach(hip, anchor, yaw, 0., height, side, lift, leg) >= hip[2]:
        return 0.
    best = max(_pitches(hip, anchor, yaw, height), key=lambda p: _reach(hip, anchor, yaw, p, height, side, lift, leg))
    low, high = 0., best
    for _ in range(16):
        mid = (low+high)/2
        low, high = (low, mid) if _reach(hip, anchor, yaw, mid, height, side, lift, leg) >= hip[2] else (mid, high)
    return high


def shin_lean(hip, ankle, yaw, height):
    """How far the shin leans forward over a boot heading ``yaw``."""
    forward = (math.cos(yaw), math.sin(yaw), 0.)
    knee, ankle = solve_limb(hip, ankle, forward, THIGH*height, SHIN*height, max_bend=KNEE_FLEXION)
    return math.atan2(sum((k-a)*f for k,a,f in zip(knee, ankle, forward)), knee[2]-ankle[2])


def heel_up(pitch, hip, anchor, yaw, height, side):
    """``pitch``, or as far up on the ball of the foot from there as the ankle
    needs where the shin leans further over the boot than it bends."""
    def bends(p):
        return p+shin_lean(hip, roll_ankle(anchor, yaw, p, height, side), yaw, height) <= HEEL_LIFTS
    if bends(pitch):
        return pitch
    low, high = pitch, -HEEL_RISE
    for _ in range(16):
        mid = (low+high)/2
        low, high = (low, mid) if bends(mid) else (mid, high)
    return high
