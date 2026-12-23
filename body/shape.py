"""The solid body: collision shapes, mass, and how hard each spot is."""
import functools
import math
from utils import replace
from .maths import _bar, _cross, _smooth, _square, _unit
from .anatomy import (
    AVERAGE_BUILD, AVERAGE_STATURE, FOOT, FOREARM_WITH_ARM, FORE_TAPER, GIRTH, LIMB_SPREAD, SHIN_INSIDE, SHIN_TAPER, SKULL, SLIMMER,
    THICK, THIGH_TAPER, TRUNK_LEVELS, UPPER_TAPER)
from .limbs import arm_joints
from .hands import forearm_frame

def own_limbs(key):
    """How thick a player's own limbs are for its size, times the norm's, as in
    ``LIMB_SPREAD``: drawn once, within two standard deviations."""
    import random
    rng = random.Random(f'{key}:limbs')
    z = {part: max(-2., min(2., rng.gauss(0., 1.))) for part in LIMB_SPREAD}
    z['fore'] = max(-2., min(2., FOREARM_WITH_ARM*z['upper']+math.sqrt(1-FOREARM_WITH_ARM**2)*z['fore']))
    return tuple(1+spread*z[part] for part,spread in LIMB_SPREAD.items())


@functools.lru_cache(maxsize=256)
def build(height, mass, limbs=(1.,)*4):
    """{part: (radius, half breadth beyond it)} of a body of that size, m."""
    heavy = mass/height**2/AVERAGE_BUILD
    slim = height*(height/AVERAGE_STATURE)**SLIMMER
    own = dict(zip(LIMB_SPREAD, limbs))
    size = {part: slim*share*heavy**power*own.get(part, 1.) for part,(share,power) in THICK.items()}
    wide = {part: (slim*share*heavy**power-math.tau*size[part])/4 for part,(share,power) in GIRTH.items()}
    return {part: (radius, wide.get(part, 0.)) for part,radius in size.items()}


def shin_inside(side, knee, ankle, boot, height):
    """From an ankle's joint to the end of the shin inside of it. It faces as
    the toes do, the boot's part furthest from the ankle."""
    up = _unit(tuple(k-a for k,a in zip(knee, ankle)))
    toes = max((tuple(c-a for c,a in zip(z.centre, ankle)) for z in boot), key=lambda v: sum(x*x for x in v))
    return tuple(SHIN_INSIDE*height*(1 if side == 'right' else -1)*v for v in _cross(up, _unit(_square(toes, up))))


def _arm_bones(joints, arm, hands, size):
    shoulder, elbow, wrist = joints
    return [_bar(arm, a, b, size[part][0], None, taper*size[part][0])
            for a,b,part,taper in ((shoulder, elbow, 'upper', UPPER_TAPER), (elbow, wrist, 'fore', FORE_TAPER))
            ]+[replace(z, radius=size['hand'][0]) for z in hands]


def arm_bones(zones, height, mass, limbs=(1.,)*4):
    """The arms and hands of ``bones`` alone."""
    size = build(height, mass, limbs)
    return tuple(bone for side in ('left', 'right') for bone in _arm_bones(
        arm_joints(zones, side), next(z for z in zones if z.zone == side+'_arm'), [z for z in zones if z.zone == side+'_hand'], size))


def bones(zones, height, mass, limbs=(1.,)*4):
    """A posed body's collision parts: a capsule round each bone, across the
    body for the trunk's, as thick as its owner is. Boots keep their own
    parts; a hand is its wrist until ``with_hands``."""
    size = build(height, mass, limbs); by = {}
    for z in zones: by.setdefault(z.zone, []).append(z)
    out = []
    def bone(like, upper, lower, part, zone=None, taper=0.):
        out.append(_bar(like, upper, lower, size[part][0], zone, taper*size[part][0]))
    arms = {side: arm_joints(zones, side) for side in ('left', 'right')}
    left, right = arms['left'][0], arms['right'][0]
    throat = tuple((a+b)/2 for a,b in zip(left, right))
    skull = by['head'][0]; up = tuple(h-t for h,t in zip(skull.centre, throat)); long = math.hypot(*up)
    # Its crown is where the player's height is measured to.
    middle = tuple(c+((1-SKULL-.94)*height-size['head'][0])*u/long for c,u in zip(skull.centre, up))
    bone(skull, *(tuple(c+s*SKULL*height*u/long for c,u in zip(middle, up)) for s in (1, -1)), 'head')
    bone(skull, middle, throat, 'neck', 'neck')
    # The layout's spheres lie at these shares of the bone from its lower end.
    def ends(side, part, low, high):
        a, b = (z.centre for z in by[side+'_'+part])
        return [tuple(x+(share-low)/(high-low)*(y-x) for x,y in zip(a, b)) for share in (1., 0.)]
    thighs = {side: ends(side, 'thigh', .18, .61) for side in ('left', 'right')}
    # At the hip a thigh is deeper than wide: as a round bar it lies further in,
    # so that it stands out no wider than the pelvis.
    hips = thighs['left'][0], thighs['right'][0]; apart = math.dist(*hips)
    in_ = max(0., apart/2+(1+THIGH_TAPER)*size['thigh'][0]-sum(size['pelvis']))/apart
    for (hip, other),side in zip((hips, hips[::-1]), thighs): thighs[side][0] = tuple(a+in_*(b-a) for a,b in zip(hip, other))
    for side in ('left', 'right'):
        out.extend(by[side+'_foot'])
        top, end = ends(side, 'shin', .35, .78)
        bone(by[side+'_shin'][0], top, tuple(e+i for e,i in zip(end, shin_inside(side, top, end, by[side+'_foot'], height))), 'shin', taper=SHIN_TAPER)
        bone(by[side+'_thigh'][0], *thighs[side], 'thigh', taper=THIGH_TAPER)
        out.extend(_arm_bones(arms[side], by[side+'_arm'][0], by[side+'_hand'], size))
    # From the hips up, between the three pairs the layout gives the trunk.
    torso, chest = [z.centre for z in by['torso']], [z.centre for z in by['chest']]
    levels = ((.55, torso[0], torso[2]), (.65, torso[1], torso[3]), (.76, *chest))
    for level,at in TRUNK_LEVELS.items():
        (low, *a), (high, *b) = levels[:2] if at < .65 else levels[1:]
        ends = [tuple(x+(at-low)/(high-low)*(y-x) for x,y in zip(p, q)) for p,q in zip(a, b)]
        apart = math.dist(*ends); wide = size[level][1]/apart
        bone(by['torso' if at < .65 else 'chest'][0], *(tuple((x+y)/2+s*wide*(x-y) for x,y in zip(*ends)) for s in (1, -1)), level)
    bone(by['chest'][0], left, right, 'shoulders')
    return tuple(out)


# Each part's share of the mass, how far down it its centre lies, and its radii of
# gyration across and along it, of its length (100 young men, de Leva 1996).
LIMBS = dict(upper=(.0271, .5772, .285, .158), fore=(.0162, .4574, .276, .121),
             thigh=(.1416, .4095, .329, .149), shin=(.0433, .4395, .251, .102))
HEAD_MASS, HAND_MASS, FOOT_MASS = .0694, .0061, .0137
# The trunk's lower, middle and upper thirds: mass, and radii about an upright
# axis and across it, of stature. They lie between its capsules, from the hips up.
TRUNK_MASS = (.1117, .049, .046), (.1633, .058, .060), (.1596, .046, .050)


def _masses(zones, height):
    """[(share of the mass, x, y, z, its own inertia about the upright axis and
    about a level one, m^2)] of a posed body's bones."""
    by = {}
    for z in zones: by.setdefault(z.zone, []).append(z)
    parts = []
    def bone(z, name):
        share, down, across, along = LIMBS[name]
        square = 4*sum(a*a for a in z.axis); up = 4*z.axis[2]**2/square
        parts.append((share, *(c+(1-2*down)*a for c,a in zip(z.centre, z.axis)),
                      square*(across**2*(1-up)+along**2*up), square*across**2))
    for side in ('left', 'right'):
        for z,name in zip(by[side+'_arm'], ('upper', 'fore')): bone(z, name)
        for name in ('thigh', 'shin'): bone(by[side+'_'+name][0], name)
        parts.append((HAND_MASS, *by[side+'_hand'][0].centre, 0., 0.))
        foot = by[side+'_foot']; own = (.25*FOOT*height)**2
        parts.append((FOOT_MASS, *(sum(z.centre[k] for z in foot)/len(foot) for k in range(3)), own, own))
    parts.append((HEAD_MASS, *by['head'][0].centre, (.045*height)**2, (.055*height)**2))
    pelvis, waist, ribs, chest = (z.centre for z in (*by['torso'], *by['chest'][:2]))
    for (share, round_, over), one, other in zip(TRUNK_MASS, (pelvis, waist, chest), (pelvis, ribs, chest)):
        parts.append((share, *((a+b)/2 for a,b in zip(one, other)), (round_*height)**2, (over*height)**2))
    return parts


def weigh(zones, height):
    """(centre of mass (x, y, z), inertia about the upright axis through it,
    and about a level one, both m² (per kg)) of a posed body's bones."""
    parts = _masses(zones, height)
    whole = sum(p[0] for p in parts)
    x, y, z = (sum(p[0]*p[k] for p in parts)/whole for k in (1, 2, 3))
    turn = level = 0.
    for share, a, b, c, own, across in parts:
        flat = (a-x)**2+(b-y)**2
        turn += share*(own+flat); level += share*(across+flat/2+(c-z)**2)
    return (x, y, z), turn/whole, level/whole


def swung(was, now, height, turned=0.):
    """How far (rad) a body with nothing to hold on to turns about its long
    axis as its limbs go from one pose to the next while its trunk turned that
    far: together they turn no more than they did, so the trunk goes the other way."""
    poses = [_masses(zones, height) for zones in (was, now)]; whole = sum(p[0] for p in poses[0])
    middles = [[sum(p[0]*p[k] for p in parts)/whole for k in (1, 2)] for parts in poses]
    turns = inertia = 0.; c, s = math.cos(turned), math.sin(turned)
    for one, two in zip(*poses):
        (x, y), (u, v) = ([p[k]-m[k-1] for k in (1, 2)] for p,m in zip((one, two), middles))
        x, y = c*x-s*y, s*x+c*y
        turns += one[0]*(x*v-y*u); inertia += one[0]*(one[4]+x*x+y*y)
    return -turns/inertia


# How hard each part is to press in, N/m (ISO/TS 15066:2016, table A.3), and the
# muscle on the inside of a limb (forearms, DGUV IFA 5160). Bone right under the
# skin, at the points of the elbow and the knee, as on the skull (estimate).
FIRM = dict(head=150e3, neck=50e3, shoulders=35e3, chest=25e3, ribs=25e3, waist=10e3, pelvis=25e3,
            upper=30e3, fore=40e3, hand=75e3, thigh=50e3, shin=60e3, foot=75e3)
BONE, FACE, FLESH = 150e3, 75e3, 21e3
# How far those spots reach, of stature: a kneecap is 44 mm across (PMC2311467),
# an elbow's point about 25; the hollows behind them, the calf and the face (estimates).
KNEECAP_SPOT, ELBOW_SPOT, HOLLOW, CALF, FACED = .0125, .007, .02, .025, .031


def firmness(zones, height, forward, face=None):
    """What tells how hard (N/m) a posed body is under the skin of one of its
    bones (``zones``) nearest to a point."""
    by = {}
    for z in zones: by.setdefault(z.zone, []).append(z)
    base = {id(z): FIRM[z.zone.rpartition('_')[2]] for z in zones if z.zone in ('head', 'neck') or z.zone.endswith(('hand', 'thigh', 'shin', 'foot'))}
    for z,name in zip((*by['torso'], *by['chest']), ('pelvis', 'waist', 'ribs', 'chest', 'shoulders')): base[id(z)] = FIRM[name]
    spots = {}
    def spot(z, s, way, reach, hard):
        spots.setdefault(id(z), []).append((tuple(c+s*a+(z.radius+s*z.taper)*w for c,a,w in zip(z.centre, z.axis, way)), reach*height, hard))
    def inside(one, joint, other, straight):
        # The side a joint folds to; straight, the one it would.
        return _unit(tuple(a+b+.02*c for a,b,c in zip(*(_unit(tuple(p-q for p,q in zip(end, joint))) for end in (one, other)), straight)))
    skull = by['head'][0]
    spot(skull, -1., _unit(_square(face or forward, _unit(skull.axis))), FACED, FACE)
    for side in ('left', 'right'):
        upper, fore = by[side+'_arm']; base[id(upper)], base[id(fore)] = FIRM['upper'], FIRM['fore']
        joints = arm_joints(zones, side)
        fold = inside(*joints, forearm_frame(joints, side, forward)[2])
        thigh, shin = by[side+'_thigh'][0], by[side+'_shin'][0]
        hip, knee, ankle = (tuple(c+s*a for c,a in zip(z.centre, z.axis)) for z,s in ((thigh, 1), (shin, 1), (shin, -1)))
        across = shin_inside(side, knee, ankle, by[side+'_foot'], height)
        # A knee is a hinge: it folds as the toes point, not sideways.
        back = _unit(_square(inside(hip, knee, tuple(a-i for a,i in zip(ankle, across)), tuple(-f for f in forward)), _unit(across)))
        for z,s,way,reach in ((upper, -1., fold, ELBOW_SPOT), (fore, 1., fold, ELBOW_SPOT), (thigh, -1., back, KNEECAP_SPOT), (shin, 1., back, KNEECAP_SPOT)):
            spot(z, s, tuple(-w for w in way), reach, BONE); spot(z, s, way, HOLLOW, FLESH)
        for s in (.6, .2): spot(shin, s, _unit(_square(back, _unit(shin.axis))), CALF, FLESH)
    def firm(z, point):
        hard, on, thick = base[id(z)], z.centre, z.radius
        if z.axis is not None:
            s = sum((p-c)*a for p,c,a in zip(point, z.centre, z.axis))/sum(a*a for a in z.axis)
            s = min(1., max(-1., s)); on = tuple(c+s*a for c,a in zip(z.centre, z.axis)); thick += s*z.taper
        far = math.dist(point, on) or 1.
        skin = tuple(o+thick*(p-o)/far for o,p in zip(on, point))
        for at,reach,there in spots.get(id(z), ()):
            # All of it as far as it reaches, none from half as far again.
            hard += (1-_smooth(2*(math.dist(skin, at)/reach-1)))*(there-hard)
        return hard
    return firm


# A football presses in like a spring of 35.4 kN/m and springs back with .8 of
# its speed (Tierney et al. 2021; Townend 1988).
BALL_FIRM, BALL_SPRINGS = 35.4e3, .8


def rebound(firm):
    """The share of its speed a ball keeps off a body that hard: the two are
    squashed by the same push, and only the ball gives back what went into it.
    .72 off a forehead, where players' own headers gave .7 +- .11."""
    return BALL_SPRINGS*math.sqrt(firm/(firm+BALL_FIRM))


# The middle of where hands reach: (ahead, outward, up) from the shoulder. No
# arm goes to its other end, up behind the back; they stop about this far
# round, which is straight up (the shoulder flexes 180°, AAOS).
OUT_FRONT, REACH_ROUND = (.81, .41, -.42), 1.95
# How an elbow hangs below an arm held out: down, a little out and back.
ELBOW_HANGS = (-.3, .6, -1.)


def in_front(point, side):
    """A hand's place (ahead, left, up) from its shoulder, brought round to where arms go."""
    first = (OUT_FRONT[0], OUT_FRONT[1]*(1 if side == 'left' else -1), OUT_FRONT[2])
    size = max(1e-9, math.hypot(*point))
    along = max(-1., min(1., sum(p*f for p,f in zip(point, first))/size))
    if math.acos(along) <= REACH_ROUND: return tuple(point)
    across = tuple(p/size-along*f for p,f in zip(point, first)); wide = max(1e-9, math.hypot(*across))
    return tuple(size*(math.cos(REACH_ROUND)*f+math.sin(REACH_ROUND)*a/wide) for f,a in zip(first, across))
