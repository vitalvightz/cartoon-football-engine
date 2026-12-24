"""The gait state, and lean and turn of trunk, spine and pelvis."""
import ctypes
import functools
import math
import struct
from dataclasses import dataclass, fields
from native import library
from utils import GRAVITY, replace
from .maths import _frame, _square, _unit
from .anatomy import SHOULDER
from .limbs import trunk_axis
from .stride import MAX_SWING, _on_the_spot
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


# The stride itself is C++: native/body/. A gait goes there and comes back as a row of numbers in the order of its fields,
# NaN for whatever is not given; what it is asked of the gait follows, with the body's place, velocity, heading and height.
GAIT, ASKED = struct.Struct('141d'), struct.Struct('30d')
NONE = math.nan
_nothing = {n: (NONE,)*n for n in (2, 3, 4)}
_answer = (ctypes.c_double*145)()
_rows, _worked = {}, {}      # gaits as rows, by identity; the gaits that came of what was asked


@functools.lru_cache(maxsize=1024)
def _style_row(style):
    *row, limbs = (getattr(style, f.name) for f in fields(style))
    return (*row, *limbs)


def _foot_row(f):
    lift, land, yaw, landed, pitch, bend, eased, caught = (NONE if v is None else v for v in (f.lift, f.land, f.yaw, f.landed, f.pitch, f.bend, f.eased, f.caught))
    return (*f.anchor, lift, land, yaw, landed, pitch, bend, eased, caught, *f.astray, *f.astray_rate, *f.aside, *(f.slip or _nothing[4]), f.heel)


def _row(gait):
    """The gait as numbers; the same gait is asked about again and again."""
    known = _rows.get(id(gait))
    if known is not None and known[0] is gait: return known[1]
    none = _nothing; hop = gait.hop or none[3]
    row = GAIT.pack(gait.phase, *_foot_row(gait.left), *_foot_row(gait.right), *gait.velocity, *gait.lean, *(gait.arms or none[4]), *_style_row(gait.style),
        *(gait.pelvis or none[2]), *gait.lean_rate, *(none[4] if gait.rise is None else (*gait.rise[:3], NONE if gait.rise[3] is None else gait.rise[3])),
        *(gait.pelvis_rate or none[2]), *(gait.arm_rate or none[4]), *gait.brace, *gait.brace_rate, *gait.posture, *gait.posture_rate, gait.swing, *gait.thrown,
        *gait.thrown_rate, gait.aloft, *(gait.air or none[4]), *hop, *(NONE,)*(3-len(hop)), NONE if gait.aim is None else gait.aim, gait.aim_rate, gait.guard, gait.guard_rate,
        gait.spin, gait.spin_rate, *gait.chest, *(gait.means or none[2]), *gait.means_rate, NONE if gait.shifts is None else float(gait.shifts == 'right'))
    return _remember(gait, row)


def _remember(gait, row):
    if len(_rows) > 512: _rows.clear()
    _rows[id(gait)] = gait, row
    return row


def _foot(v):
    x, y, lift, land, yaw, landed, pitch, bend, eased, caught, ax, ay, rx, ry, ox, oy, *slip, heel = v
    lift, land, yaw, landed, pitch, bend, eased, caught = (None if n != n else n for n in (lift, land, yaw, landed, pitch, bend, eased, caught))
    return Foot((x, y), lift, land, yaw, landed, pitch, bend, eased, caught, (ax, ay), (rx, ry), (ox, oy), None if slip[0] != slip[0] else tuple(slip), heel)


def _gait(row, style):
    """The gait those numbers are; ``style`` is the one it had, but for its reach."""
    v = GAIT.unpack_from(row)
    if not all(map(math.isfinite, (*v[:3], *v[22:24], *v[43:47]))): raise ValueError('Invalid stride')
    def given(a, b): return None if v[a] != v[a] else v[a:b]
    rise, hop = given(83, 87), given(123, 126)
    gait = Gait(v[0], _foot(v[1:22]), _foot(v[22:43]), v[43:45], v[45:47], given(47, 51), style if style.reach == v[61] else replace(style, reach=v[61]),
        given(79, 81), v[81:83], rise and (*rise[:3], None if rise[3] != rise[3] else rise[3]), given(87, 89), given(89, 93), v[93:95], v[95:97], v[97:104],
        v[104:111], v[111], v[112:115], v[115:118], v[118], given(119, 123), hop and (hop if hop[2] == hop[2] else hop[:2]), None if v[126] != v[126] else v[126],
        *v[127:132], v[132:136], given(136, 138), v[138:140], None if v[140] != v[140] else 'right' if v[140] else 'left')
    _remember(gait, bytes(row)[:GAIT.size])
    return gait


def _asked(gait, position, velocity, facing, height, besides):
    return _row(gait)+ASKED.pack(*position, *velocity, facing, height, *(NONE if v is None else v for v in besides), *(NONE,)*(24-len(besides)))


def _ask(what, gait, position, velocity, facing, height, *besides):
    """Ask the C++ ``what`` (native/body/calls.cpp) of the gait of a body there. The numbers of its answer are in ``_answer``."""
    getattr(library(), 'body_'+what)(_asked(gait, position, velocity, facing, height, besides), _answer)
    return _answer


def _next(what, gait, position, velocity, facing, height, *besides):
    """The gait that comes of asking ``what`` of this one. What was asked before is not worked out again: every option a
    passer weighs plays the same players on through the same ticks. If nothing came of it, it is the same gait."""
    asked = _asked(gait, position, velocity, facing, height, besides); known = _worked.get((what, asked))
    if known is None:
        if len(_worked) > 4096: _worked.clear()
        getattr(library(), 'body_'+what)(asked, _answer)
        same = bytes(_answer)[:GAIT.size] == asked[:GAIT.size]
        known = _worked[what, asked] = None if same else _gait(_answer, gait.style), tuple(_answer[GAIT.size//8:])
    return known[0] or gait, known[1]


@functools.lru_cache(maxsize=1024)
def _standing(style=STYLE, lean=(0., 0.)):
    """A gait of that style and no more, to ask what hangs on neither feet nor phase."""
    return Gait(0., Foot((0., 0.)), Foot((0., 0.)), lean=lean, style=style)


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
    from utils import replace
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


def current_pelvis(gait, speed, height):
    """The pelvis (rotation, list) the gait carries now, each positive with the left hip forward or up."""
    return tuple(_ask('pelvis', gait, (0., 0.), (speed, 0.), 0., height)[:2])
