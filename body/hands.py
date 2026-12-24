"""Hands, wrists and fingers."""
import math
from .maths import _cross, _square, _unit
from .anatomy import THICK
from .limbs import arm_joints

# An open hand's length (ANSUR II), where its knuckles are and how long the
# parts of its fingers are, as shares of that (thumb to little; Buryanov &
# Kotiuk 2010), and each finger's place across it, from the thumb's side.
HAND_LENGTH = .1092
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
FOREARM_TWIST = math.radians(90)
WRIST_OFF = THICK['hand'][0]+.0625*math.cos(WRIST_RANGE[0])
# A hand swings from its wrist like a weight this far off (share of stature:
# .0034 kg m^2 for .46 kg), held by muscles of 1.2 N m/rad when loose and 26
# locked, over that inertia; its damping, of critical (.2 measured loose, the
# other an estimate); how fast it tenses, eases, twists and closes, 1/s; and
# the fastest it turns, rad/s.
HAND_SWINGS, HAND_HELD, HAND_DAMPING = .06, (353., 7650.), (.2, .5)
TENSES, RELAXES, TWISTS, CLOSES, WRIST_RATE = 8., 4., 10., 6., 25.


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


def finger_bends(curl):
    """Radians a finger's three joints are bent."""
    low, high, share = (*CURLS[:2], 2*curl) if curl < .5 else (*CURLS[1:], 2*curl-1)
    return tuple(math.radians(a+share*(b-a)) for a,b in zip(low, high))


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
