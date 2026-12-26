"""Boots: their parts, how they bend and how they rest on the turf."""
import functools
import math
from .maths import _solve
from .anatomy import ANKLE, BOOT_SOLE, FIFTH_MTP, FIRST_MTP, FOOT, STUD_TIP

# The boot's collision parts: (radius, one end, the other, whether of the toes),
# an end as (along from the heel, across towards the little toe, height over the
# sole; 0: it rests on it), all shares of foot length. They are fitted to what a
# ball and a limb meet, from all sides, of the mean of 91 feet scanned under full
# body weight (Schuster et al., doi 10.48610/a559c92) in a boot: a ball met with
# a level foot lies 1.5 mm off, where one foot is about 4 mm off another. The
# inside bar leaves the sole behind the ball of the foot, for the arch.
BOOT_BARS = (
    (.096, (FIRST_MTP, -.086, 0.), (.452, -.030, .076), 0),     # inside, up into the arch
    (.075, (.650, .108, 0.), (.125, .045, 0.), 0),              # outside
    (.061, (1-.061, -.118, 0.), (FIRST_MTP, -.125, 0.), 1),     # big toe; its tip has TOE_ROOM too
    (.055, (.858, .089, 0.), (FIFTH_MTP, .134, 0.), 1),         # little toes
    (.119, (.537, -.033, .102), (.231, -.017, .251), 0),        # instep
    (.106, (.333, -.042, .126), (.106, -.005, 0.), 0),          # heel, and up under the ankle
    (.058, (.997, -.074, 0.), (.843, .096, 0.), 1))             # toe cap, from the big toe round to the little ones
BOOT_STUDS = (((.12, -.06), (.12, .05), 0), ((.70, -.13), (.60, .13), 0), ((.87, -.14), (.87, .06), 1))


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
    """
    v = _solve('boot', height, side == 'right')
    return tuple((tuple(v[i:i+3]), tuple(v[i+3:i+6]), v[i+6], bool(v[i+7]), bool(v[i+8])) for i in range(0, 90, 9))


def pose_boot(ankle, forward, pitch, roll, toe, height, side):
    """World (one end, the other, radius) of each part of the boot.

    pitch > 0 lifts the toes, roll > 0 lifts the foot's right edge, as in
    ankle_tilt; toe > 0 bends the toes up at the ball of the foot.
    """
    return _posed(_solve('pose_boot', *ankle, *forward[:2], pitch, roll, toe, height, side == 'right'))


def fit_boot(ankle, forward, pitch, roll, ground, height, side):
    """Turn the boot as the ankle asks, but never into the turf.

    The foot gives up pitch and roll towards level until its heel, midfoot
    and ball clear the ground and the toes can too, bent up at the ball of
    the foot within their 70° limit; then the toes bend only as far as needed.
    Its studs sink in.
    """
    return _posed(_solve('fit_boot', *ankle, *forward[:2], pitch, roll, ground, height, side == 'right'))


def _posed(v): return [(tuple(v[i:i+3]), tuple(v[i+3:i+6]), v[i+6]) for i in range(0, 80, 8)]


def rests_at(zone, s=0.):
    """How high above the turf a part's bone lies at ``s`` along it when it rests there: no stud holds a body up, it sinks in."""
    return -math.inf if zone.radius == STUD_TIP else zone.radius+s*zone.taper
