"""Advancing the gait: one tick of walking or running (step_gait)."""
import math
from .trunk import LEAN_STIFFNESS, _ask, _next

def _settle(offset, rate, dt, w=LEAN_STIFFNESS):
    """An offset and its rate after ``dt`` of critically damped return to nothing."""
    decay, push = math.exp(-w*dt), rate+w*offset
    return (offset+push*dt)*decay, (rate-w*push*dt)*decay


# What a leg's joints hold, N m per kg, (fore and aft, sideways), for a player of
# the norm's strength. Hip: abduction 2.25-2.35 in elite footballers, adduction
# 2.4; fore and aft what students' carry as they brake, 4.07 (Lin et al. 2025),
# over their strength and STRETCHED. Knee: extension 3.0-3.35, shortening at 60
# degrees/s (PMC11307174); sideways its ligaments hold 96 N m and tensed muscles
# take that to 135 (IRCOBI 2010 3-8), of 75 kg. Ankle: the most it carries on
# average in cuts, 2.8 fore and aft at 90 degrees (Suzuki et al. 2011) and .7 to
# its side (PAAH 2024); loaded with 2 kN it fails there at 1 (Funk et al. 2002).
JOINT_HOLD = dict(hip=(3.9, 2.3), knee=(3.2, .5), ankle=(2.8, .7))
KNEE_LIGAMENTS = 1.3
# Muscles hold more as they are stretched than as they shorten: thighs 1.29-1.34
# times (302.6 and 235.4 N m, 10.1007/s00421-024-05626-9).
STRETCHED = 1.3
# Where under a sole a foot is tried to press, from under the ankle (0) to its edge,
# and how steeply, of the flattest its push could go from there.
SOLE_SPOTS = 1., .5, 0.
SLANTS = 1., .8, .65, .5, .4


def footing(gait, direction, position, facing, height, centre=None):
    """The push over g the planted feet can meet a fall along ``direction``
    (unit x, y) with: the ground's force passes from under a sole through the
    centre of mass (from ``position``, if known), so it slants only as far as
    a sole reaches past that."""
    return _ask('footing', gait, position, (0., 0.), facing, height, *direction, *(centre or ()))[0]


def foothold(gait, side, direction, position, facing, height, centre=None, out=1.):
    """``footing`` of one foot; below 0 it stands on the wrong side to help.
    ``out`` is how far out under its sole it presses, 0 to 1: at its edge."""
    if getattr(gait, side).lift is not None: return -math.inf
    return _ask('foothold', gait, position, (0., 0.), facing, height, side == 'right', *direction, *(centre or (None, None)), out)[0]


def leg_gives(gait, side, direction, load, grip, flatter, position, velocity, facing, height, strength, centre=None):
    """The hardest push back against going ``direction`` (unit x, y) this planted
    leg gives, over g, as it bears ``load`` body weights.

    The ground's force starts under the sole and passes through the centre of
    mass, or as much ``flatter`` than that as the body may tip for now, and no
    flatter than ``grip``; or it goes steeper, easier on a bent knee. Each
    joint carries it times how far beside the joint it goes, and what is over
    what they hold does not push. ``strength`` is over the norm's, ``centre``
    as in ``footing``.
    """
    return _ask('leg_gives', gait, position, velocity, facing, height, side == 'right', *direction, load, grip, flatter, strength, *(centre or ()))[0]


def left_at(gait, side, position, velocity, facing, height, time):
    """Where a planted foot leaves the turf: its place on it, or as far
    towards that as its leg still reaches, once the body has gone from it."""
    return tuple(_ask('left_at', gait, position, velocity, facing, height, side == 'right', time)[:2])


def catch_foot(gait, side, normal, position, velocity, facing, height, time, swept=None):
    """The gait once something stops a swinging foot or sweeps a planted one
    away. ``normal`` points from the obstacle to the foot: a foot
    already swinging away from it is not stopped. A body sliding through takes
    the foot along by ``swept`` (m), and it cannot step until that is clear."""
    return _next('catch_foot', gait, position, velocity, facing, height, side == 'right', *normal, time, swept)[0]


def step_gait(gait, position, velocity, facing, height, start, end, brace=(0., 0.), posture=(0.,)*7, upset=0., pressed=False, startled=False, slow=1., heading=None, turning=0., floats=0., pace=1., wants=None, moves_to=None):
    """Advance the gait over [start, end] with the body's state at ``end``.

    A foot lands at its stride phase where landing_point puts it, lifts when
    its stance ends, or earlier once the body has passed it further than its
    push-off point (an acceleration, turn or stop the stride did not anticipate).
    ``brace`` is the push over g it means its feet to meet another body with,
    ``posture`` the one it means to hold (Gait.posture). ``upset`` is how far
    its feet are from where it needs them, 0 to 1: it hurries its steps. ``pressed`` is whether
    another body has hold of its balance already, ``startled`` whether it has
    been knocked and does not know it yet. ``slow`` is
    how long its rescue steps take, over an average player's. ``heading`` is
    the one it is turning to, if any, and ``turning`` how fast it does, rad/s.
    ``floats`` is how much longer than usual a runner means its next flight to
    be, s, to come to a jump on the right foot, ``pace`` how much quicker a
    walker steps to. ``wants`` is the (x, y) acceleration it means to have, m/s^2:
    its next steps land where the ground can give that (Gait.means). ``moves_to``
    is where, from its position, its speed carries its centre of mass (XcoM,
    Hof et al. 2005): standing, it lifts no foot in no hurry before that is
    over the other (Gait.shifts).
    """
    return _next('step_gait', gait, position, velocity, facing, height, start, end, *brace, *posture, upset, pressed, startled, slow, heading, turning, floats, pace,
                 *(wants or (None, None)), *(moves_to or (None, None)))[0]
