"""Boots: their parts, how they bend and how they rest on the turf."""
import functools
import math
from .anatomy import ANKLE, ANKLE_FROM_HEEL, BOOT_SOLE, BOOT_UPPER, FIFTH_MTP, FIRST_MTP, FOOT, STUDS, STUD_TIP, TOE_EXTENSION, TOE_ROOM

def shoe_size(height, foot=FOOT):
    """Estimated boot size from stature, by the ISO/TS 19407 conversions."""
    length = foot*height*1000
    half = lambda x: round(2*x)/2
    uk = half((length+2*8.47)/8.47-25)
    return dict(foot_mm=round(length), mondopoint=5*round(length/5),
                uk=uk, us=uk+1, eu=half((length+2*6.67)/6.67))


def ankle_height(height):
    """Ankle joint above the turf when standing in boots."""
    return ANKLE*height+BOOT_SOLE


@functools.lru_cache(maxsize=256)
def boot_parts(height, side):
    """The boot's collision parts in the foot frame, the ankle joint at the origin.

    x runs from heel to toe, y towards the foot's own left, z up. Each row is
    a bar: (one end, the other, radius, is_toe, is_stud). The toe rows turn
    about the line through their roots at the first and fifth metatarsal heads.

    Along from the heel, across towards the little toe, radius and, for an end
    not on the sole, height over it are shares of foot length. They are fitted
    to what a ball and a limb meet, from all sides, of the mean of 91 feet
    scanned under full body weight (Schuster et al., doi 10.48610/a559c92) in
    a boot: a ball met with a level foot lies 1.5 mm off, where one foot is
    about 4 mm off another. The inside bar leaves the sole behind the ball of the foot,
    for the arch.
    """
    fl = FOOT*height
    out = 1. if side == 'left' else -1.     # towards the little toe
    sole = -ankle_height(height)
    def bar(radius, *ends, toe=False):
        r = radius*fl+BOOT_UPPER
        return (*(((at-ANKLE_FROM_HEEL)*fl, out*across*fl, sole+(BOOT_SOLE+up[0]*fl if up else r))
                  for at,across,*up in ends), r, toe, False)
    def studs(*ends, toe=False):
        return (*(((at-ANKLE_FROM_HEEL)*fl, out*across*fl, sole-STUDS+STUD_TIP) for at,across in ends), STUD_TIP, toe, True)
    return (bar(.096, (FIRST_MTP, -.086), (.452, -.030, .076)),     # inside, up into the arch
            bar(.075, (.650, .108), (.125, .045)),                  # outside
            bar(.061, (1-.061+TOE_ROOM/fl, -.118), (FIRST_MTP, -.125), toe=True),       # big toe
            bar(.055, (.858, .089), (FIFTH_MTP, .134), toe=True),   # little toes
            bar(.119, (.537, -.033, .102), (.231, -.017, .251)),    # instep
            bar(.106, (.333, -.042, .126), (.106, -.005)),          # heel, and up under the ankle
            bar(.058, (.997, -.074), (.843, .096), toe=True),       # toe cap, from the big toe round to the little ones
            studs((.12, -.06), (.12, .05)),
            studs((.70, -.13), (.60, .13)),
            studs((.87, -.14), (.87, .06), toe=True))


def _mtp_axis(rows):
    (x1,y1,z1), (x5,y5,z5) = rows[2][1], rows[3][1]     # the roots of the big and little toes
    # Oriented towards the foot's own left on either foot, so a positive
    # turn about it bends the toes the same way on both.
    sign = math.copysign(1/math.dist((x1,y1,z1), (x5,y5,z5)), y1-y5)
    return (x5,y5,z5), ((x1-x5)*sign, (y1-y5)*sign, (z1-z5)*sign)


def _rotate(v, axis, angle):
    # Rodrigues rotation of v about a unit axis.
    c, s = math.cos(angle), math.sin(angle)
    d = sum(a*b for a,b in zip(v,axis))
    cross = (axis[1]*v[2]-axis[2]*v[1], axis[2]*v[0]-axis[0]*v[2], axis[0]*v[1]-axis[1]*v[0])
    return tuple(a*c+b*s+k*d*(1-c) for a,b,k in zip(v,cross,axis))


@functools.lru_cache(maxsize=256)
def _toes(height, side, toe):
    """The boot's toe rows, bent up by ``toe`` at the ball of the foot."""
    rows = boot_parts(height, side)
    point, axis = _mtp_axis(rows)
    bend = lambda end: tuple(p+q for p,q in zip(point, _rotate(tuple(a-b for a,b in zip(end, point)), axis, -toe)))
    return tuple((bend(a), bend(b), *rest) for a,b,*rest in rows if rest[1])


def on_edge(ankle, forward, pitch, roll, height, side):
    """Where the ankle of a boot goes as it tips by ``roll``, the edge of the
    sole it tips onto staying where it is at the ball of the foot."""
    rows = boot_parts(height, side)
    # (The toes bend out of the way, all but the roots of the first two bars.)
    ends = [(*end, r) for a,b,r,toe,stud in rows if not toe and not stud for end in (a, b)]+[(*b, r) for _,b,r,toe,_ in rows if toe][:2]
    cp, sp, cr, sr = math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    def lowest(cr, sr): return min(x*sp+(y*sr+z*cr)*cp-r for x,y,z,r in ends)
    _, y, z = min((rows[0][0], rows[1][0]), key=lambda end: end[1]*roll)
    ahead, across = (y*sr+z*cr-z)*sp, y-(y*cr-z*sr)
    return (ankle[0]+ahead*forward[0]-across*forward[1], ankle[1]+ahead*forward[1]+across*forward[0], ankle[2]+lowest(1., 0.)-lowest(cr, sr))


def pose_boot(ankle, forward, pitch, roll, toe, height, side):
    """World (one end, the other, radius) of each part of the boot.

    pitch > 0 lifts the toes, roll > 0 lifts the foot's right edge, as in
    ankle_tilt; toe > 0 bends the toes up at the ball of the foot.
    """
    cp, sp, cr, sr = math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    (ax, ay, az), (fx, fy, *_) = ankle, forward
    def place(end):
        x, y, z = end
        across, up = y*cr-z*sr, y*sr+z*cr
        axial = x*cp-up*sp
        return (ax+axial*fx-across*fy, ay+axial*fy+across*fx, az+x*sp+up*cp)
    toes = iter(_toes(height, side, toe) if toe else ())
    return [(place(a), place(b), r) for a,b,r,*_ in (next(toes) if toe and row[3] else row for row in boot_parts(height, side))]


def rests_at(zone, s=0.):
    """How high above the turf a part's bone lies at ``s`` along it when it rests there: no stud holds a body up, it sinks in."""
    return -math.inf if zone.radius == STUD_TIP else zone.radius+s*zone.taper


def fit_boot(ankle, forward, pitch, roll, ground, height, side):
    """Turn the boot as the ankle asks, but never into the turf.

    The foot gives up pitch and roll towards level until its heel, midfoot
    and ball clear the ground and the toes can too, bent up at the ball of
    the foot within their 70° limit; then the toes bend only as far as needed.
    Its studs sink in.
    """
    floor = ground-ankle[2]-1e-12
    foot, flat = ([row[:3] for row in boot_parts(height, side) if row[3] == toe and not row[4]] for toe in (False, True))
    def clears(rows, scale):
        cp, sp, cr, sr = math.cos(scale*pitch), math.sin(scale*pitch), math.cos(scale*roll), math.sin(scale*roll)
        return all(x*sp+(y*sr+z*cr)*cp-r >= floor for a,b,r in rows for x,y,z in (a, b))
    most = [row[:3] for row in _toes(height, side, TOE_EXTENSION) if not row[4]]
    fits = lambda scale: clears(foot, scale) and clears(most, scale)
    scale = 1.
    if not fits(1.):
        low, high = 0., 1.
        for _ in range(30):
            mid = (low+high)/2
            low, high = (mid, high) if fits(mid) else (low, mid)
        scale = low
    # Turning about the axis, an end of a toe part rises as a cosine of the bend:
    # it bends to where that first has it on the turf. The roots are on the axis.
    toe, (point, axis) = 0., _mtp_axis(boot_parts(height, side))
    cp, sp, cr, sr = math.cos(scale*pitch), math.sin(scale*pitch), math.cos(scale*roll), math.sin(scale*roll)
    height_of = lambda x, y, z: x*sp+(y*sr+z*cr)*cp
    roots = [row[1] for row in flat[:2]]
    for tip,r in ((end,r) for *ends,r in flat for end in ends if end not in roots):
        if height_of(*tip)-r >= floor: continue
        off = [p-q for p,q in zip(tip, point)]; along = sum(p*q for p,q in zip(off, axis))
        still = height_of(*(p+along*q for p,q in zip(point, axis)))-r-floor
        turns = height_of(*(p-along*q for p,q in zip(off, axis)))
        rises = -height_of(axis[1]*off[2]-axis[2]*off[1], axis[2]*off[0]-axis[0]*off[2], axis[0]*off[1]-axis[1]*off[0])
        toe = max(toe, math.atan2(rises, turns)-math.acos(max(-1., min(1., -still/math.hypot(rises, turns))))+1e-9)
    toe = min(toe, TOE_EXTENSION)
    return pose_boot(ankle, forward, scale*pitch, scale*roll, toe, height, side)
