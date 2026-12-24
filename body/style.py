"""Each player's own way of moving."""
import math
from dataclasses import dataclass
from .shape import own_limbs

@dataclass(frozen=True)
class Foot:
    """A planted foot holds its pitch point; a swinging one is in the air."""
    anchor: tuple                 # (x, y) where it is (or was last) planted
    lift: float | None = None     # stride phase at lift-off; None while planted
    land: float | None = None     # stride phase at which it lands
    yaw: float | None = None      # heading the boot points while planted
    landed: float | None = None   # clock time it last met the turf, if seen
    pitch: float | None = None    # boot pitch it left or met the turf with, if seen,
    bend: float | None = None     # and how far its ankle was bent (toes up, from square to the shin)
    eased: float | None = None    # when it began to roll flat from there, if not as it landed
    # A swing something stopped: how high the foot was when it was caught, at
    # ``anchor``. From there it swings on as far as its time still lets it.
    caught: float | None = None
    # A knock or a stop changes at once how far a swinging foot has to go, not
    # where the leg is taking it: how far (x, y, m) it is still off where it
    # should land, and how fast that changes.
    astray: tuple = (0., 0.)
    astray_rate: tuple = (0., 0.)
    # How far (x, y, m) from where its stride puts it the player means to set
    # it down instead, to miss what lies there (steered).
    aside: tuple = (0., 0.)
    # It slid on the turf, until it next lands: (since when, its velocity x, y,
    # how far it has slid).
    slip: tuple | None = None
    heel: float = 0.              # planted, the pitch its heel is still held up at (hold_heels)


@dataclass(frozen=True)
class Style:
    """One player's persistent way of moving, as departures from the norm.

    Each scales or replaces a value of the shared gait model, so it carries
    through walking, running, sprinting, speeding up, braking and turning.
    """
    def __hash__(self): return hash((self.reach, self.stride, self.arm_width, self.hand_curl))    # a few tell them apart
    arm_swing: float = 1.         # shoulder swing range, times the norm
    arm_asymmetry: float = 0.     # (left-right)/larger swing; positive: left swings more
    walk_elbow: float = math.radians(35)
    run_elbow: float = math.radians(92)
    arm_width: float = math.radians(5)   # forearm turned in towards the midline
    shoulder_width: float = 0.
    elbow_difference: float = 0.
    arm_phase: float = 0.
    stride: float = 1.
    pelvis: float = 1.            # pelvis rotation and list, times the norm
    # Step and contact length for the direction of travel (set each tick
    # from the body's heading; 1 running forwards). Not a personal trait.
    reach: float = 1.
    # How much the arms work to keep balance, times the norm: set from the
    # player's balance (a well-balanced player needs smaller corrections).
    arm_balance: float = 1.
    # How it holds its hands when they have nothing to do: how firm on the
    # run (0 floppy, 1 locked), how closed, how far back and palm down.
    hand_tone: float = .35
    hand_curl: float = .45
    hand_back: float = math.radians(16)
    hand_turn: float = math.radians(20)
    # How closed they go as it braces (some open them, some make fists), how
    # much more closed the left is than the right, how much more each finger
    # curls than the one before, and how much all that wanders.
    hand_brace: float = .45
    hand_uneven: float = 0.
    hand_fan: float = .08
    hand_wander: float = .06
    # Its arms in the air: how far up they come from hanging, how much higher
    # the left than the right, how bent, how far forward.
    air_lift: float = math.radians(68)
    air_uneven: float = 0.
    air_bend: float = math.radians(85)
    air_ahead: float = math.radians(15)
    limbs: tuple = (1.,)*4        # how thick its limbs are for its size; see own_limbs


STYLE = Style()

# Spread between people, as (norm, standard deviation, hard limit in SD).
# Arm swing range 25.9 ± 10.3° walking (Punt et al. 2015, PLoS One); the
# asymmetry index averages 12.5 ± 24 with left-dominant swing about twice as
# common, above 50 counts as abnormal (Kuhtz-Buschbeck et al. 2008; Killeen
# et al. 2018), so athletes keep within ±25; elbow 0.61 ± 0.07 rad walking
# and 1.61 ± 0.27 rad running (Pontzer et al. 2019); pelvis rotation range
# about 10-16° in running men (IMU study, Sensors 2023), ±20%. Arm width has
# no published spread: an estimate of 5 ± 3°, never across the body.
STYLE_SPREAD = dict(
    arm_swing=(1., .3, 2.), arm_asymmetry=(.06, .12, 2.),
    walk_elbow=(math.radians(35), math.radians(4), 2.),
    run_elbow=(math.radians(92), math.radians(12), 2.),
    arm_width=(math.radians(5), math.radians(3), 1.6), pelvis=(1., .2, 2.),
    # Provisional estimates, not measured population ranges.
    shoulder_width=(math.radians(8), math.radians(4), 2.),
    elbow_difference=(0., math.radians(4), 2.),
    arm_phase=(0., .015, 2.), stride=(1., .04, 2.),
    # Runners' hands are open, half closed or in a loose fist, firm or
    # flopping, as each one likes; seen in photos, nowhere measured. Only
    # the wrist's rest is (16 back; Lee & Jung 2014).
    hand_tone=(.35, .12, 2.), hand_curl=(.45, .15, 2.),
    hand_back=(math.radians(16), math.radians(10), 2.), hand_turn=(math.radians(20), math.radians(20), 2.),
    hand_brace=(.45, .2, 2.), hand_uneven=(0., .08, 2.), hand_fan=(.08, .035, 2.), hand_wander=(.06, .025, 2.),
    # Arms in headers "differ from player to player" (Kristensen et al. 2004)
    # and are for balance and protection; the angles are read off match photos.
    air_lift=(math.radians(68), math.radians(16), 1.5), air_uneven=(0., math.radians(15), 2.),
    air_bend=(math.radians(85), math.radians(15), 2.), air_ahead=(math.radians(15), math.radians(12), 2.))
MAX_ASYMMETRY = .25


# Fifteen ways athletes run, each a centre in the spread above (in standard
# deviations) that the player's own variation scatters around. Every one is
# the same gait model inside the same limits: no style is a caricature.
GAIT_STYLES = dict(
    textbook={},
    long_strider=dict(stride=1.5, arm_swing=-.5, hand_curl=-1.),
    quick_stepper=dict(stride=-1.5, arm_swing=.5, hand_tone=-1., hand_curl=-1.),
    pumping_arms=dict(arm_swing=1.4, run_elbow=1., hand_tone=1.2, hand_curl=-1.5, hand_turn=-1.),
    compact_arms=dict(arm_swing=-1.3, shoulder_width=-1., hand_curl=.8),
    loose_elbows=dict(run_elbow=-1.3, arm_swing=.8, shoulder_width=.8,
                      hand_tone=-1.8, hand_curl=-.6, hand_back=-1.3, hand_turn=1.),
    wide_carriage=dict(shoulder_width=1.5, arm_width=.8, hand_curl=-1.2, hand_back=1., hand_turn=1.5),
    tucked=dict(shoulder_width=-1.3, arm_width=-1., run_elbow=.8, hand_curl=1.),
    rolling_hips=dict(pelvis=1.5, hand_tone=-1.2, hand_turn=.8),
    stiff_hips=dict(pelvis=-1.3, stride=.7, hand_tone=1.2, hand_curl=.8),
    left_dominant=dict(arm_asymmetry=1.2),
    right_dominant=dict(arm_asymmetry=-1.5),
    off_beat=dict(arm_phase=1.5, arm_asymmetry=.5),
    uneven_elbows=dict(elbow_difference=1.5),
    powerful=dict(stride=1.2, arm_swing=1.2, pelvis=1., shoulder_width=.5, hand_tone=1.5, hand_curl=1.6))
# Around a named style a player varies by this much of the population spread.
STYLE_VARIATION = .6


def movement_style(key, preset=None, balance=None):
    """A player's persistent style: each trait drawn once from a normal
    spread, cut at two standard deviations, so most sit near the norm.
    A named preset moves the centre; the player still varies around it."""
    import random
    rng = random.Random(f'{key}:movement')
    centre = GAIT_STYLES.get(preset) if preset else None
    values = {}
    for name, (norm, spread, limit) in STYLE_SPREAD.items():
        z = rng.gauss(0., 1.)
        if centre is not None:
            z = centre.get(name, 0.)+STYLE_VARIATION*z
        values[name] = norm+spread*max(-limit, min(limit, z))
    values['arm_asymmetry'] = max(-MAX_ASYMMETRY, min(MAX_ASYMMETRY, values['arm_asymmetry']))
    if balance is not None:
        values['arm_balance'] = ARM_BALANCE[0]+(ARM_BALANCE[1]-ARM_BALANCE[0])*min(1., max(0., balance/99))
    return Style(**values, limbs=own_limbs(key))
ARM_BALANCE = (1.3, .7)
