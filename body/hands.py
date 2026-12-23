"""Hands, wrists and fingers."""
import ctypes
import math
import struct
from utils import load_c, replace
from .maths import _cross, _square, _unit
from .anatomy import THICK
from .limbs import arm_joints

# An open hand's length (ANSUR II), where its knuckles are and how long the
# parts of its fingers are, as shares of that (thumb to little; Buryanov &
# Kotiuk 2010), and each finger's place across it, from the thumb's side.
HAND_LENGTH, HAND_THICK = .1092, THICK['hand'][0]
KNUCKLES = .51
FINGERS = ((.17, .17, .13), (.21, .12, .10), (.235, .14, .115), (.22, .135, .11), (.17, .095, .10))
ACROSS = (.17, .14, .045, -.05, -.14)
# How far their three joints bend open, at rest (Lee & Jung 2014) and in a fist.
CURLS = ((0., 5., 0.), (45., 40., 10.), (85., 100., 70.))
# How far out of line each goes to spread (a knuckle gives about 25 degrees,
# none once it is bent; Physiopedia).
SPREADS = tuple(map(math.radians, (25, 20, 5, -10, -25)))
# How far a wrist bends back, forward, to the thumb and to the little finger
# (circled, it stays in the oval these make); how far a forearm twists either
# way; and how far off what the hand lies flat on that leaves the wrist.
WRIST_RANGE = tuple(map(math.radians, (80, 75, 20, 31)))
TWIST = math.radians(90)
WRIST_OFF = THICK['hand'][0]+.0625*math.cos(WRIST_RANGE[0])
# A hand swings from its wrist like a weight this far off (share of stature:
# .0034 kg m^2 for .46 kg), held by muscles of 1.2 N m/rad when loose and 26
# locked, over that inertia; its damping, of critical (.2 measured loose, the
# other an estimate); how fast it tenses, eases, twists and closes, 1/s; and
# the fastest it turns, rad/s.
HAND_SWINGS, HAND_HELD, HAND_DAMPING = .06, (353., 7650.), (.2, .5)
TENSES, EASES, TWISTS, CLOSES, WRIST_RATE = 8., 4., 10., 6., 25.


def forearm_frame(joints, side, forward, twist=0.):
    """(along the forearm, the way the back of the hand faces, the thumb's
    way): untwisted the thumb is on the side the elbow bends to, as when a
    hand hangs palm in or shakes another."""
    shoulder, elbow, wrist = joints
    along = _unit(tuple(b-a for a,b in zip(elbow, wrist))); upper = _unit(tuple(b-a for a,b in zip(shoulder, elbow)))
    # A straight arm bends no way: the straighter, the more it points ahead, or up.
    thumb = _unit(_square(tuple(-u+.5*(f+k) for u,f,k in zip(upper, forward, (0., 0., 1.))), along))
    back = _cross(thumb, along) if side == 'left' else _cross(along, thumb)
    c, s = math.cos(twist), math.sin(twist)
    return along, tuple(c*b+s*t for b,t in zip(back, thumb)), tuple(c*t-s*b for b,t in zip(back, thumb))


def _hand_way(frame, bend):
    """Where a hand bent (back, to the thumb) points."""
    along, back, thumb = frame; angle = math.hypot(*bend)
    if not angle: return along
    c, s = math.cos(angle), math.sin(angle)/angle
    return tuple(c*a+s*(bend[0]*b+bend[1]*t) for a,b,t in zip(*frame))


def _hand_bend(frame, way):
    """(back, to the thumb) of a hand that points ``way``."""
    on, back, tilt = (sum(a*b for a,b in zip(way, axis)) for axis in frame); off = math.hypot(back, tilt)
    angle = math.atan2(off, on)
    return (angle*back/off, angle*tilt/off) if off > 1e-9 else (0., 0.)


def _off_turf(way, wrist, height, thick, long, forward):
    """The same unless the turf is there: then flat enough on it, the fingers going ``forward``."""
    least = max(-1., min(1., (thick-wrist[2])/long))
    if way[2] >= least: return way
    along = way[0]*forward[0]+way[1]*forward[1]
    more = math.sqrt(max(0., along*along+1-least*least-way[0]**2-way[1]**2))-along
    return way[0]+more*forward[0], way[1]+more*forward[1], least


def finger_bends(curl):
    """Radians a finger's three joints are bent."""
    low, high, share = (*CURLS[:2], 2*curl) if curl < .5 else (*CURLS[1:], 2*curl-1)
    return tuple(math.radians(a+share*(b-a)) for a,b in zip(low, high))


def hand_reach(curl):
    """How far from the wrist the furthest of a hand is (share of stature)."""
    at, turned, most = KNUCKLES, 0., KNUCKLES
    for long,bent in zip(FINGERS[2], finger_bends(curl)):
        turned += bent; at += long*math.cos(turned); most = max(most, at)
    return HAND_LENGTH*most+THICK['hand'][0]*min(1., 2*curl)*.4


def lay_hand(joints, side, forward, palm, fingers):
    """(twist, bend) that lays a hand flat with its palm to ``palm`` and its
    fingers to ``fingers``, as nearly as forearm and wrist go."""
    along, back, thumb = forearm_frame(joints, side, forward)
    up = _square(tuple(f-p for f,p in zip(fingers, palm)), along)
    twist = max(-TWIST, min(TWIST, math.atan2(sum(a*b for a,b in zip(up, thumb)), sum(a*b for a,b in zip(up, back)))))
    bend = _hand_bend(forearm_frame(joints, side, forward, twist), fingers)
    over = math.hypot(bend[0]/WRIST_RANGE[bend[0] < 0], bend[1]/WRIST_RANGE[2+(bend[1] < 0)])
    return twist, tuple(b/max(1., over) for b in bend)


def move_wrist(wrist, joints, side, height, forward, wants, dt):
    """A ``Wrist`` a tick later. The hand has its own weight: it is left
    behind as the forearm swings, and muscles, stiffer the more they are
    tensed, bring it back to where it is wanted: ``wants`` is (twist, bend,
    curl, tense, spread)."""
    if _C:
        none, out = (math.nan,)*3, ctypes.create_string_buffer(168)
        shoulder, elbow, hand = joints
        if _C(_WRIST.pack(*wrist.bend, wrist.twist, wrist.curl, wrist.spread, wrist.tense, *(wrist.way or none), *wrist.rate, *(wrist.rest or none), *(wrist.at or none), *wrist.goes),
              _NINE.pack(*shoulder, *elbow, *hand), _FOUR.pack(height, *forward), _SIX.pack(wants[0], *wants[1], *wants[2:]), side == 'right', dt, out):
            on, tilt, twist, curl, spread, tense, *v = _WRIST.unpack(out.raw)
            return type(wrist)((on, tilt), twist, curl, spread, tense, *(tuple(v[i:i+3]) for i in range(0, 15, 3)))
    def near(now, goal, up, down=None): return max(now-(down or up)*dt, min(now+up*dt, goal))
    twist, bend, curl, tense, spread = wants
    twist = near(wrist.twist, max(-TWIST, min(TWIST, twist)), TWISTS)
    tense = near(wrist.tense, tense, TENSES, EASES)
    frame = forearm_frame(joints, side, forward, twist); at = joints[2]
    rest = _hand_way(frame, bend)
    kept = dict(twist=twist, tense=tense, curl=near(wrist.curl, curl, CLOSES), spread=near(wrist.spread, spread, CLOSES), rest=rest, at=at)
    if wrist.way is None:
        return replace(wrist, bend=bend, way=rest, **kept)
    goes = tuple((a-b)/dt for a,b in zip(at, wrist.at))
    held = HAND_HELD[0]+(HAND_HELD[1]-HAND_HELD[0])*tense
    damped = 2*math.sqrt(held)*(HAND_DAMPING[0]+(HAND_DAMPING[1]-HAND_DAMPING[0])*tense)
    # What the wrist's own jolt does to it, and its muscles (they carry its
    # weight already where it rests).
    jolt = tuple((b-a)/dt/(HAND_SWINGS*height) for a,b in zip(goes, wrist.goes))
    way = wrist.way
    push = _square(tuple(j+held*(r-w)-damped*(v-(r-q)/dt) for j,r,w,v,q in zip(jolt, rest, way, wrist.rate, wrist.rest)), way)
    rate = tuple(v+a*dt for v,a in zip(wrist.rate, push)); fast = math.hypot(*rate)
    if fast > WRIST_RATE: rate = tuple(v*WRIST_RATE/fast for v in rate)
    way = free = _unit(tuple(w+v*dt for w,v in zip(way, rate)))
    # The joint stops it at the edge of its range, the turf above itself.
    now = _hand_bend(frame, way)
    over = math.hypot(now[0]/WRIST_RANGE[now[0] < 0], now[1]/WRIST_RANGE[2+(now[1] < 0)])
    if over > 1: now = tuple(b/over for b in now); way = _hand_way(frame, now)
    thick = THICK['hand'][0]*height; flat = _off_turf(way, at, height, thick, hand_reach(kept['curl'])*height-thick, forward)
    if flat != way: way = flat; now = _hand_bend(frame, way)
    if way != free: rate = tuple((a-b)/dt for a,b in zip(way, wrist.way)) if math.dist(way, wrist.way) < WRIST_RATE*dt else (0., 0., 0.)
    return replace(wrist, bend=now, way=way, rate=_square(rate, way), goes=goes, **kept)


def with_hands(zones, height, forward, wrists):
    """The body with its hands: each a bone from its wrist to as far as its
    fingers go, held as its ``Wrist`` says and never through the turf."""
    out = []
    for z in zones:
        side, _, part = z.zone.partition('_')
        if part != 'hand': out.append(z); continue
        joints = arm_joints(zones, side); wrist = wrists[side == 'right']
        long = hand_reach(wrist.curl)*height-z.radius
        way = _off_turf(_hand_way(forearm_frame(joints, side, forward, wrist.twist), wrist.bend), joints[2], height, z.radius, long, forward)
        out.append(replace(z, centre=tuple(w+long/2*v for w,v in zip(joints[2], way)), axis=tuple(-long/2*v for v in way)))
    return tuple(out)


def fingers(zones, side, height, forward, curl, twist=0., fan=0., spread=0.):
    """A posed hand's thumb and four fingers, each its joints from knuckle to
    tip, each finger curled ``fan`` more than the one before (at rest)."""
    joints = arm_joints(zones, side); hand = next(z for z in zones if z.zone == side+'_hand')
    long = HAND_LENGTH*height; spread *= 1-curl; way = _unit(tuple(-a for a in hand.axis)); wrist = joints[2]
    along, back, thumb = forearm_frame(joints, side, forward, twist)
    # The hand's own back and thumb, as the wrist's bend carried them.
    turn = _cross(along, way); on = sum(a*b for a,b in zip(along, way))
    def carried(v): return tuple(on*a+b+c*sum(p*q for p,q in zip(turn, v))/(1+on) for a,b,c in zip(v, _cross(turn, v), turn))
    back, thumb = carried(back), carried(thumb)
    out = []
    for n,(parts,across) in enumerate(zip(FINGERS, ACROSS)):
        if n: at, ahead, bends = tuple(w+long*(KNUCKLES*h+across*t) for w,h,t in zip(wrist, way, thumb)), tuple(math.cos(SPREADS[n]*spread)*h+math.sin(SPREADS[n]*spread)*t for h,t in zip(way, thumb)), finger_bends(max(0., min(1., curl+fan*(n-2)*4*curl*(1-curl))))
        else:
            # The thumb leaves the palm near the wrist, out and a little in front of it.
            at = tuple(w+long*(.16*h+.1*t) for w,h,t in zip(wrist, way, thumb))
            ahead = _unit(tuple(h+(.75-.45*curl+.5*spread)*t-.5*curl*b for h,t,b in zip(way, thumb, back))); bends = (0., .5*curl, .6*curl)
        finger, turned = [at], 0.
        down = _unit(_square(tuple(-b for b in back), ahead))
        for length,bent in zip(parts, bends):
            turned += bent
            at = tuple(a+long*length*(math.cos(turned)*h+math.sin(turned)*d) for a,h,d in zip(at, ahead, down)); finger.append(at)
        out.append(finger)
    return out


_FOUR, _SIX, _NINE, _WRIST = (struct.Struct(f'{n}d') for n in (4, 6, 9, 21))
# hands.c, move_wrist in C to the last bit; None without a C compiler.
_C, = load_c(__file__, 'move_wrist', given=['body'])
if _C: _C.argtypes = (ctypes.c_char_p,)*4+(ctypes.c_int, ctypes.c_double, ctypes.c_char_p)
