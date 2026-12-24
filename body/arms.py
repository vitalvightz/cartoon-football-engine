"""How arms swing, balance and are thrown up in a jump. Placing them is C++: native/body/arms.cpp."""
import math
from utils import mix
from .trunk import _ask_upper


# Arm swing, opposite the legs: each shoulder flexes furthest near the other
# foot's heel strike. Walkers swing about 25-30° of shoulder range with a
# nearly straight elbow (about 20°); runners hold the elbow near 90° (Pontzer
# et al. 2019: 1.5-1.6 rad) and swing wider as they speed up.
WALK_SWING, RUN_SWING, SPRINT_SWING = map(math.radians, (14, 30, 50))
RUN_PUSH = .4       # push over g that swings them as a runner's do (estimate: a footballer's first steps average .45)


# Arms keep balance as well as swinging: free arm movement improves balance,
# most in the hardest tasks (meta-analysis of 25 studies, PLoS One 2025), as
# counterweights and against the body's rotation. Turning, the arm on the
# outside of the turn lifts out from the side, the inside one less; braking
# both come out. They lift in proportion to the push the body resists, up
# to about 45° at the trunk's sideways limit (an estimate: studies give the
# pattern, not angles). Balance sets how much a player needs: from 1.3 times
# the norm at no balance to .7 at the most.
BALANCE_ARM = math.radians(45)
# Losing its balance altogether, a body throws its arms out with the elbows
# opening, each its own way: most on the side away from the fall, and on from
# where its swing had it, against the legs: one goes ahead and further out,
# the other back (Pijnappels et al. 2010, Bruijn et al. 2022; the arms take up
# 13% of the body's rotation, Roos et al. 2007). Going over backwards both come
# forward as well. The angles are estimates from falls on film: (away side out,
# near side out, forward or back).
THROWN_ARMS = tuple(map(math.radians, (80, 45, 50)))
# Dipping to jump, the arms swing back this far, and up as it leaves the turf
# (Lees et al. 2004; the angle an estimate within the shoulder's 60°).
ARMS_BACK = math.radians(-45)
# In the air they come up in front and drive back as the head goes to the
# ball: this far ahead at 2.5 m/s up and as far back at 2.5 m/s down (estimate).
AIR_SWING, AIR_SPEED = math.radians(30), 2.5
# How far off its own way a jump with no control at all has its arms (lift,
# unevenness, bend, ahead; standard deviations, estimates), and how far they go.
AIR_MESS = tuple(map(math.radians, (25, 35, 25, 20)))
AIR_LIFT, AIR_BEND = (tuple(map(math.radians, r)) for r in ((25, 120), (30, 130)))


# As fast as people turn on the spot (rad/s): their heads peak at about 300
# degrees a second in a hurried turn (Khobkhun et al. 2023), athletes' faster (estimate).
FULL_SPIN = math.radians(400)


def balance_arms(gait, height):
    """Extra shoulder abduction (left, right) the arms use to keep balance."""
    return tuple(_ask_upper('balance_arms', gait, height)[:2])


def arm_swing(gait, height):
    """Each arm as the gait carries it: shoulder and elbow angles forward, how
    far the hand turns in, how far upper arm and forearm go out to the side."""
    v = _ask_upper('arm_swing', gait, height)
    return {'left': tuple(v[:5]), 'right': tuple(v[5:10])}


def jump_arms(style, luck, control):
    """(lift, how much higher the left, bend, ahead) of the arms in one jump:
    the player's own way, and off it by chance the more the less ``control``
    (0-1) it has. ``luck`` is a seed; no two of its jumps are alike."""
    held = []
    for own,wild in zip((style.air_lift, style.air_uneven, style.air_bend, style.air_ahead), AIR_MESS):
        far, luck = mix(luck)
        way, luck = mix(luck)
        held.append(own+(1-control)*wild*max(-2., min(2., math.sqrt(-2*math.log(1-far))*math.cos(math.tau*way))))
    lift, uneven, bend, ahead = held
    return max(AIR_LIFT[0], min(AIR_LIFT[1], lift)), uneven, max(AIR_BEND[0], min(AIR_BEND[1], bend)), ahead
