"""The gait state, and lean and turn of trunk, spine and pelvis."""
import math
from dataclasses import dataclass
from utils import GRAVITY
from .maths import _frame, _square, _unit
from .anatomy import HIP_JOINT, SHOULDER
from .limbs import bounded_lean, trunk_axis
from .stride import MAX_SWING, RUNNING_LEAN, _on_the_spot, _running, gait_timing, touchdown_share
from .style import Foot, STYLE, Style
from .arms import arm_swing

@dataclass(frozen=True)
class Gait:
    phase: float                  # strides; left lands at whole, right at half
    left: Foot
    right: Foot
    velocity: tuple = (0., 0.)    # body velocity when the gait last stepped
    lean: tuple = (0., 0.)        # trunk lean (forward, right), radians
    arms: tuple | None = None     # (left shoulder, right shoulder, left elbow, right elbow), radians
    style: Style = STYLE          # the player's style, reach set for the heading
    pelvis: tuple | None = None   # (rotation, list) now, radians; see pelvis_turn
    lean_rate: tuple = (0., 0.)   # how fast the trunk lean changes, rad/s
    # The body's vertical state: (pelvis height above standing, its speed,
    # ground force on the feet in body weights, height the legs aim for).
    rise: tuple | None = None
    pelvis_rate: tuple | None = None    # how fast the pelvis and arm angles
    arm_rate: tuple | None = None       # change, rad/s
    brace: tuple = (0., 0.)       # (x, y) push over g of the feet that meets another body,
    brace_rate: tuple = (0., 0.)  # and how fast it changes, 1/s
    # The posture the player holds by choice (movement.BodyPose): trunk lean
    # (forward, right), how far each foot stands from its usual place (left
    # foot forward and left, right foot forward and left) and how much lower
    # the hips are, m; and how fast each changes.
    posture: tuple = (0.,)*7
    posture_rate: tuple = (0.,)*7
    swing: float = MAX_SWING      # longest its feet stay in the air now, s
    # How far it is being thrown off balance (forward, right), 1 when no step
    # can save it, and how far its left arm goes ahead of its right against
    # that; and how fast each changes, 1/s.
    thrown: tuple = (0., 0., 0.)
    thrown_rate: tuple = (0., 0., 0.)
    aloft: float = 0.             # how far its arms are held as in a jump, not as in a fall
    air: tuple | None = None      # how it holds them this time (jump_arms)
    # Going over something it saw coming: (speed its push-off is to give, how
    # high it draws its feet, m; when it took off, once it has).
    hop: tuple | None = None
    # The heading it is turning to, as its feet aim for it, and how fast that
    # changes; how fast the body turns, as its trunk and arms answer it, rad/s,
    # and how fast that changes.
    aim: float | None = None
    aim_rate: float = 0.
    # How far the waist is turned to put an arm between it and another body, + left.
    guard: float = 0.
    guard_rate: float = 0.
    spin: float = 0.
    spin_rate: float = 0.
    # The sideways lean its own push asks for and as the chest follows it, and
    # how fast each changes: the hips go into a cut first (trunk_tilt).
    chest: tuple = (0.,)*4
    # The push over g (x, y) it means to give, which its feet are set for before
    # its trunk has come to it, and how fast that changes, 1/s. None: nobody
    # says what it means to do, and its feet follow its trunk.
    means: tuple | None = None
    means_rate: tuple = (0., 0.)
    # The foot it is shifting its weight off, to lift it.
    shifts: str | None = None


# The trunk follows a change of acceleration within about a step. It has
# rotational inertia, so its lean turns critically damped: a sudden change
# of push sets it turning gradually, never at once, and it is 63% of the way
# there after LEAN_TIME, as a first-order follow would be.
LEAN_TIME = .15
LEAN_STIFFNESS = 2.146/LEAN_TIME        # rad/s: 1-(1+x)e^-x = .63 at x = 2.146
# Sideways the hips lean with the push but the chest comes after them: in a 90
# degree cut it stays within about 10 degrees of upright (PMC12952934), the waist bent
# about 20 (PMC8766617), where round a curve the whole body leans as one. The
# time it takes is an estimate, longer than a cut's one contact of about .3 s.
CHEST_TIME = .5


def trunk_lean(velocity, acceleration, facing, height, style=STYLE):
    """Trunk lean (forward, right) that keeps the body over its push.

    The body tilts with the ground force it needs: forward by atan(a/g)
    when speeding up, back when braking, and into a turn by atan(a/g) of
    the sideways (centripetal) acceleration; running adds a slight forward lean.
    """
    forward, left = _frame(facing)
    ahead = sum(a*f for a,f in zip(acceleration, forward))
    across = sum(a*l for a,l in zip(acceleration, left))
    speed = math.hypot(*velocity)
    _, period, duty = gait_timing(speed, height, style)
    flight = period/2-duty*period
    running = min(1., flight/(.2*period/2)) if speed and flight > 0 else 0.
    return bounded_lean((math.atan2(ahead, GRAVITY)+running*RUNNING_LEAN, -math.atan2(across, GRAVITY)))


def set_for(gait, velocity, facing, height):
    """The lean (forward, right) its feet are set for: its trunk's own, or the
    one the push it means to give would take."""
    if gait.means is None: return gait.lean
    forward, left = _frame(facing)
    ahead, across = (sum(a*b for a,b in zip(gait.means, axis)) for axis in (forward, left))
    return math.atan(ahead)+_running(math.hypot(*velocity), height, gait.style)*RUNNING_LEAN, -math.atan(across)


def trunk_tilt(gait):
    """The trunk's own lean (forward, right), with the posture held by choice."""
    ahead, right = (a+b for a,b in zip(gait.lean, gait.posture))
    return ahead, right+gait.chest[1]-gait.chest[0]


# The trunk turns into a curve ahead of the hips, towards where the body is
# heading: by the heading change of about a step (an estimate; football
# sprints are mostly curved and mostly run with trunk rotation, EPL video
# analysis, PLoS One 2022), within the thoracolumbar spine's rotation of
# about 30° each way.
TRUNK_LEAD = .2
TRUNK_ROTATION = math.radians(30)


# The shoulders are carried round by the arms, .4 of their swing, which makes
# the 23 degrees in all men's turn in a run (22.6 +- 3.5, Ford et al. 2013; 23.8 at
# 3 m/s, Pontzer et al. 2009). The back twists 43 degrees each way at most, a fifth
# of it below the ribs, and bends 55 of the 98 a body bends forward, the hips
# the rest (22 healthy adults, J Biomech 2018).
SHOULDERS_SWING, SPINE_TWIST, LOW_TWIST, BACK_BENDS = .4, math.radians(43), .2, 55/98
# The neck turns 71 +- 10 degrees each way and bends 57 forward, 59 back and 42 sideways
# (300 young adults, JTSS 2023). Past NECK_EASY the ribs help it round, and at
# its end they go with it. The eyes
# do the first EYES of a look (estimates). A head bobs and leans less than the
# trunk under it: half of the neck's bending back upright is below it (estimate).
NECK_TURN, NECK_EASY, EYES = map(math.radians, (71, 50, 20))
NECK_LOOKS, NECK_LEVELS = (math.radians(-45), math.radians(45)), .5


def shoulders_turn(gait, height, look=0.):
    """How far the ribs and shoulders face to the left of the hips' heading:
    with a turn, with the arms, and to help the neck to ``look`` that far round."""
    arms = arm_swing(gait, height)
    helps = math.copysign(max(0., abs(look)-NECK_EASY), look)
    turn = trunk_turn(gait)-SHOULDERS_SWING*(arms['left'][0]-arms['right'][0])/2+helps
    return max(-SPINE_TWIST, min(SPINE_TWIST, max(look-NECK_TURN, min(look+NECK_TURN, turn))))


def spine(zones, height, facing, pelvis, turn, bend, gaze, upright=1.):
    """A leaning layout's trunk bent and twisted between its joints: the pelvis
    lies across the hips (its ``pelvis`` rotation and list), the ribs ``turn`` about
    their own line, the back rounds by its share of the ``bend`` forward from
    the hips, and the neck holds the head up and to its ``gaze`` (heading, down)."""
    from dataclasses import replace
    forward, left = ((*v, 0.) for v in _frame(facing))
    torso = [z.centre for z in zones if z.zone == 'torso']
    hips = tuple((a+b)/2 for a,b in zip(torso[0], torso[2])); up = trunk_axis(zones)
    back = _unit(_square(tuple(-f for f in forward), up))
    # Hips and neck stay on the line it leans along; between, the low back
    # bends evenly up to the ribs, which are straight.
    ribs, neck = .10, SHOULDER+.01-.55
    bow = BACK_BENDS/(1-BACK_BENDS/2)*bend/2*ribs*(1-ribs/neck)*height
    turned, tilted = pelvis
    across = tuple(math.cos(tilted)*(math.cos(turned)*l+math.sin(turned)*f)+math.sin(tilted)*u for l,f,u in zip(left, forward, (0., 0., 1.)))
    def moved(z, at, share):
        v = tuple(a-b for a,b in zip(z.centre, hips)); high = sum(a*b for a,b in zip(v, up))
        flat = tuple(a-high*u for a,u in zip(v, up)); c, s = math.cos(share*turn), math.sin(share*turn)
        side = (up[1]*flat[2]-up[2]*flat[1], up[2]*flat[0]-up[0]*flat[2], up[0]*flat[1]-up[1]*flat[0])
        out = bow*max(0., (neck-at)/(neck-ribs))
        return replace(z, centre=tuple(h+high*u+c*f+s*q+out*b for h,u,f,q,b in zip(hips, up, flat, side, back)))
    out, seen = [], 0
    for z in zones:
        if z.zone == 'torso':
            low = seen%2 == 0; seen += 1
            if low:
                wide = math.dist(torso[0], torso[2])/2*(1 if seen < 3 else -1)
                z = replace(z, centre=tuple(h+wide*a for h,a in zip(hips, across)))
            else: z = moved(z, ribs, LOW_TWIST)
        elif z.zone == 'chest': z = moved(z, .21, 1.)
        elif z.zone.endswith(('_arm', '_hand')): z = moved(z, .22, 1.)
        out.append(z)
    joint = tuple(h+neck*height*u for h,u in zip(hips, up)); line = trunk_axis(out)
    line = _unit(tuple(a+upright*NECK_LEVELS*(b-a) for a,b in zip(line, (0., 0., 1.))))
    heading, down = gaze
    # (the skull nods on top of the neck: half of it moves the head.)
    ahead = _unit(_square((math.cos(heading), math.sin(heading), 0.), line)); c, s = math.cos(upright*down/2), math.sin(upright*down/2)
    return tuple(replace(z, centre=tuple(j+math.dist(z.centre, joint)*(c*a+s*b) for j,a,b in zip(joint, line, ahead)))
                 if z.zone == 'head' else z for z in out)


def trunk_turn(gait):
    """Trunk yaw relative to the hips, positive to the left."""
    across = -math.tan(gait.lean[1])*GRAVITY    # sideways acceleration, to the left
    speed = math.hypot(*gait.velocity)
    rate = across/max(1., speed)+_on_the_spot(speed)*gait.spin
    return max(-TRUNK_ROTATION, min(TRUNK_ROTATION, TRUNK_LEAD*rate+gait.guard))


# The pelvis turns with the legs (Saunders' determinants of gait): the hip
# of the leg reaching forward comes forward, about 4° each way walking and
# 8° running, furthest at that foot's heel strike.
PELVIS_TURN = tuple(map(math.radians, (4, 8)))


# It also tilts (list): the hip over the stance leg rides higher than the
# swinging side, most at mid-stance, about 5° walking and 7° running.
PELVIS_LIST = tuple(map(math.radians, (5, 7)))


def pelvis_range(speed, height, style=STYLE):
    """(rotation amplitude, list amplitude, left mid-stance phase)."""
    _, period, duty = gait_timing(speed, height, style)
    flight = period/2-duty*period
    running = min(1., flight/(.2*period/2)) if speed and flight > 0 else 0.
    walking = min(1., speed/1.4)
    turn = walking*PELVIS_TURN[0]+running*(PELVIS_TURN[1]-PELVIS_TURN[0])
    tilt = walking*PELVIS_LIST[0]+running*(PELVIS_LIST[1]-PELVIS_LIST[0])
    middle = duty*touchdown_share(speed, height, style)      # left mid-stance
    return turn*style.pelvis, tilt*style.pelvis, middle


def pelvis_turn(phase, speed, height, style=STYLE):
    """(rotation, list) of the pelvis, each positive with the left hip
    forward or up."""
    turn, tilt, middle = pelvis_range(speed, height, style)
    return (turn*math.cos(2*math.pi*phase), tilt*math.cos(2*math.pi*(phase-middle)))


def current_pelvis(gait, speed, height):
    """The pelvis (rotation, list) the gait carries now."""
    turn, tilt = gait.pelvis if gait.pelvis is not None else pelvis_turn(gait.phase, speed, height, gait.style)
    return turn, tilt+pelvis_lean(gait, speed, height)


def pelvis_lean(gait, speed, height):
    """How far the pelvis inclines with the trunk: a runner leans into a curve
    from the feet, so the outside hip rides above the inside one."""
    return _running(speed, height, gait.style)*gait.lean[1]


def _hip(side, position, facing, height, pelvis=(0., 0.)):
    """Hip joint (x, y) and its height above the pelvis centre."""
    sign = 1. if side == 'left' else -1.
    turn, tilt = pelvis
    forward, left = _frame(facing)
    ahead, lateral = sign*HIP_JOINT*height*math.sin(turn), sign*HIP_JOINT*height*math.cos(turn)
    return tuple(p+ahead*f+lateral*l for p,f,l in zip(position, forward, left))


def _hip_rise(side, pelvis, height):
    return (1. if side == 'left' else -1.)*HIP_JOINT*height*math.sin(pelvis[1])
