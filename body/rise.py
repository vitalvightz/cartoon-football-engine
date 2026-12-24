"""How the body rises and drops through a step."""
from .trunk import _ask

# A boot landing on its heel is flat about this many seconds later (the
# first 8% of a walking stride, Perry & Burnfield; a fifth of a run's contact).
FOOT_FLAT = .05


# Walking moves the body from one leg to the other without a jolt: vertical
# velocity of the centre of mass changes smoothly (it is redirected through
# double support). The pelvis eases down to where the next foot will land
# over the second half of its swing, and after contact the knee flexes in
# the loading response (0-12% of the stride, Perry & Burnfield) to hold it
# there briefly instead of bouncing straight back up.
LOADING_RESPONSE = .12
DESCENT = .4                     # swing share after which the body eases down


# How fast a walker's legs take up a change of the height they aim for: the
# critically damped rate that gives a 1.4 m/s walk its measured 4.5-5 cm of
# travel and 25° of loading-response knee flexion.
VAULT_RATE = 10.5
# A walk raises and lowers the pelvis at up to about .5 m/s (5 cm twice a
# stride). A height that changes faster is a new aim, taken up at VAULT_RATE.
VAULT_SPEED = .5


# Runners stay in the air about .12 s a step, jogging to sprinting (Weyand et
# al. 2000); no stride is planned around a longer flight than this.
MAX_FLIGHT = .2


def bounce(gait, speed, height):
    """How far running lowers the pelvis below its height at mid-flight.

    Morin et al. (2005) sine-wave spring-mass model with this gait's contact
    and flight times: ballistic in the air, a half-sine ground force in stance.
    It gives about 7 cm of vertical travel jogging and 4 cm sprinting.
    """
    return _ask('contact', gait, (0., 0.), (speed, 0.), 0., height)[4]


def rising_speed(gait, position, velocity, facing, height):
    """The fastest a runner whose hips are too low can go and still bring them
    up over its next step, or None if it need not slow down for them.

    The faster it runs the shorter each foot is down, so the harder it pushes
    only to stay up; what is left of LEG_FORCE raises it. After a trip people
    push themselves back up over the next steps (Pijnappels et al. 2004;
    Debelle et al. 2020).
    """
    if gait.rise is None or gait.hop or not any(velocity): return None
    speed = _ask('rising_speed', gait, position, velocity, facing, height)[0]
    return None if speed != speed else speed


def pelvis_drop(gait, position, velocity, facing, height, time):
    """How far the pelvis is below standing now."""
    return -gait.rise[0] if gait.rise is not None else _ask('pelvis_drop', gait, position, velocity, facing, height, time)[0]


def stance_left(gait, velocity, position, facing, height):
    """Seconds until the foot a runner stands on leaves the turf, or None."""
    left = _ask('stance_left', gait, position, velocity, facing, height)[0]
    return None if left != left else left
