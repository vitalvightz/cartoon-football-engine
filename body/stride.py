"""Stride numbers from speed: length, timing, ground contact, braking."""
import functools
import math
from utils import GRAVITY, replace
from .maths import _frame
from .anatomy import HIP

# Alexander (1976, Nature 261:129): relative stride length of walking and
# running animals, stride/h = 2.3 (v^2/gh)^0.3, with h the hip height.
STRIDE_COEFFICIENT, STRIDE_EXPONENT = 2.3, .3
# Distance the body travels over a planted foot, as a fraction of hip height.
# With Alexander's stride this gives duty factors of about .62 walking at
# 1.4 m/s, .36 running at 3.5 m/s and .22 sprinting at 8 m/s, and a swing time
# of .37-.44 s at every running speed, as Weyand et al. (2000) measured.
CONTACT_LENGTH = .9
# How far ahead of the hip the ankle lands, as a fraction of stature. It is
# not one share of the contact at every speed: walkers vault over a foot
# planted well ahead (foot centre of mass about .40 m ahead of the pelvis at
# 1.34 m/s, Balasubramanian et al. 2010, so the ankle about .19 of stature);
# joggers land nearly under the body (heel 9 cm ahead of the centre of mass
# at about 3 m/s, Heiderscheit et al. 2011: the ankle, .23 of
# the foot's length in front of the heel, about .085);
# sprinting footballers reach out again (toe .24 ± .03 of stature ahead of the
# centre of mass at about 9 m/s, Garden et al., ISBS 2022, with the foot about
# flat at touchdown: the ankle .77 of a .152-stature foot behind its toe, so
# about .123 of stature ahead). A runner's trunk leans the centre of mass
# ahead of the hip, by .016 of stature jogging and .024 sprinting with this
# body's segment masses, so from the hip the foot lands that much further on.
TOUCHDOWN_WALK, TOUCHDOWN_JOG, TOUCHDOWN_SPRINT = .19, .101, .147
JOG_SPEED, SPRINT_SPEED = 3., 9.
# A body speeding up, braking or turning inclines over its feet: the ground
# force passes through the centre of mass, so the feet land behind it,
# ahead of it or outside the turn by about the hip height times a/g.
# That holds fully sideways (curve sprinting), braking and standing; in the
# line of running, accelerating footballers still land close under the body
# (toe .12 of stature ahead in the first three steps against .24 at top speed,
# ISBS 2022: the ankle level with the centre of mass), so only this part of it.
PLACE_ACCELERATING = .4
# Not yet running, a starting player (not one braced against another) has the reach to set a foot further back:
# this much of it. Its second and third steps then land about .1 m behind the
# hips (footballers' land level with them, sprinters' .1-.2 m behind).
PLACE_STARTING = .75
# Standing, a foot is set out for a push of no more than this, over g: what the
# first contact of a footballer's start gives. Further out its leg is at the end
# of its reach as it lands, and gives nothing.
SET_OUT = .45
# How far the trunk, head and arms, .678 of the body's mass .18 of stature
# above the hips, carry its centre of mass when they lean (Winter).
TRUNK_BALANCE = .122
# A push that a standing body's soles cannot meet (over g) has it set a foot
# for it, if that puts the foot at least half its length further out.
SET_FOR, SOLE_STEP = .1, .08
# The trunk extends back at most 20° (bounded_lean): the hardest braking.
BRAKING_LEAN = math.radians(-20)
# Slowest walking keeps a foot down for at most about three quarters of a stride.
MAX_DUTY = .75
# A leg's swing takes about .35-.45 s at every gait speed (Weyand et al. 2000);
# a slow shuffle does not hang a foot in the air for longer.
MAX_SWING = .45
# Losing its balance a body steps faster: rescue steps swing for about .16 s
# forwards or backwards and .27 s sideways (McIlroy & Maki 1996). No leg
# comes through faster than sprinters', about a metre of contact in .37 s
# (Weyand et al. 2000).
RESCUE_SWING, LEG_SPEED = (.16, .27), 2.8


MAX_STEP_RATE = 5.


@functools.lru_cache(maxsize=1024)
def _running(speed, height, style=None):
    """0 walking, 1 once flight lasts a fifth of a step."""
    _, period, duty = gait_timing(speed, height, style)
    flight = period/2-duty*period
    return min(1., flight/(.2*period/2)) if speed and flight > 0 else 0.


# How far a leg reaches in each direction from under the hip, relative to
# forwards, from the hip's range (see leg_target): flexion carries the foot
# about 1.4 times the hip's height above it ahead, extension .55 behind and
# abduction .63 out to the side. Moving backwards or sideways, steps and
# contacts shorten in proportion and the cadence rises to keep the speed.
BACK_REACH, SIDE_REACH = .55/1.4, .63/1.4


def heading_style(style, velocity, facing):
    """The style with step reach set for the body's direction of travel."""
    speed = math.hypot(*velocity)
    if not speed:
        return style if style.reach == 1. else replace(style, reach=1.)
    forward, left = _frame(facing)
    ahead = sum(v*f for v,f in zip(velocity, forward))/speed
    across = sum(v*l for v,l in zip(velocity, left))/speed
    reach = 1/math.hypot(ahead/(1. if ahead >= 0 else BACK_REACH), across/SIDE_REACH)
    # Barely moving, the direction is noise: it shapes the steps from 1 m/s.
    reach = 1+(reach-1)*min(1., speed)
    return style if abs(style.reach-reach) < 1e-12 else replace(style, reach=reach)


@functools.lru_cache(maxsize=1024)
def touchdown_share(speed, height, style=None):
    """Share of a foot's contact travel done before the hip passes over it."""
    if speed <= 0:
        return 0.
    running = _running(speed, height, style)
    sprint = min(1., max(0., (speed-JOG_SPEED)/(SPRINT_SPEED-JOG_SPEED)))
    ahead = TOUCHDOWN_WALK+running*(TOUCHDOWN_JOG+sprint*(TOUCHDOWN_SPRINT-TOUCHDOWN_JOG)-TOUCHDOWN_WALK)
    ahead *= style.reach if style is not None else 1.
    # Steps shrink to nothing as the body slows to a standstill.
    ahead *= min(1., speed)
    _, period, duty = gait_timing(speed, height, style)
    return min(1., ahead*height/(duty*period*speed))


@functools.lru_cache(maxsize=1024)
def push(lean, facing, speed, height, style=None):
    """The body's horizontal acceleration over g, from its trunk lean."""
    forward, left = _frame(facing)
    ahead = math.tan(lean[0]-_running(speed, height, style)*RUNNING_LEAN)
    across = -math.tan(lean[1])
    return tuple(ahead*f+across*l for f,l in zip(forward, left))


def braking(lean, velocity, facing, height, style=None):
    """0 to 1: how hard the body slows against its direction of travel
    (1 at the hardest braking lean), whichever way it faces."""
    speed = math.hypot(*velocity)
    if not speed:
        return 0.
    a = push(lean, facing, speed, height, style)
    against = -sum(x*v for x,v in zip(a, velocity))/speed
    # There is little to brake at a walking pace or less: the strategy
    # grows with the momentum to absorb, fully from 1 m/s.
    return min(1., speed)*min(1., max(0., against/math.tan(-BRAKING_LEAN)))


# Round a curve the inside leg cannot push as hard, so its foot is down longer
# and the outside one shorter (Chang & Kram 2007): .148 s against .137 for
# footballers at about .4 g (Filter et al. 2020), 6-12% longer for bend
# sprinters at about .25 g (Churchill et al. 2015). Each foot's share per g of
# turning is an estimate between the two.
BEND_CONTACT = .15


def contact_share(gait, side, velocity, facing, height):
    """How long this foot is down against its usual contact, as a runner turns."""
    speed = math.hypot(*velocity)
    if not speed: return 1.
    (x, y), (vx, vy) = push(gait.lean, facing, speed, height, gait.style), velocity
    return 1+_running(speed, height, gait.style)*BEND_CONTACT*(vx*y-vy*x)/speed*(1 if side == 'left' else -1)


@functools.lru_cache(maxsize=1024)
def placement(lean, facing, velocity, height, style=None, brace=(0., 0.), rise=None):
    """(x, y) shift of a landing foot for a body inclined by its push.

    ``lean`` is the gait's trunk lean, which carries the body's a/g. Along
    the direction of travel a speeding-up body lands its feet a little
    behind, a braking one well ahead, though never past the point where its
    momentum would carry it to rest (the extrapolated centre of mass, Hof
    et al. 2005): from there the leg would push it back again. Across the
    travel feet land outside the turn in full. So they do along it for the
    part of the push, ``brace`` (over g), that meets another body: that one
    does not carry the body on over its feet. ``rise`` is the gait's: a
    runner's line from lowered hips meets the turf nearer for the same lean.
    """
    speed = math.hypot(*velocity)
    a = push(lean, facing, speed, height, style)
    hip = HIP*height
    out = tuple(x+b for x,b in zip(a, brace))
    still = tuple(-hip*x*min(1., SET_OUT/max(SET_OUT, math.hypot(*out))) for x in out)
    if not speed:
        return still
    unit = tuple(v/speed for v in velocity)
    along = sum(x*u for x,u in zip(a, unit))
    k = PLACE_ACCELERATING
    if along > 0:
        if not any(brace): k = PLACE_STARTING-(PLACE_STARTING-k)*_running(speed, height, style)
        shift = -k*hip*along
    else:
        _, period, duty = gait_timing(speed, height, style)
        ahead = duty*period*speed*touchdown_share(speed, height, style)
        shift = min(-hip*along, max(0., speed*math.sqrt(hip/GRAVITY)-ahead))
    against = sum(b*u for b,u in zip(brace, unit))
    shift -= (1-k)*hip*max(0., against)
    low = hip+(_running(speed, height, style)*min(0., rise[0]) if rise else 0.)
    moving = tuple(shift*u-low*(x-along*u) for x,u in zip(a, unit))
    # Barely moving, the direction of travel is noise: the same in every
    # direction until 1 m/s.
    return tuple(s+min(1., speed)*(m-s) for s,m in zip(still, moving))


@functools.lru_cache(maxsize=1024)
def gait_timing(speed, height, style=None):
    """(stride length m, stride time s, duty factor) at a forward speed."""
    hip = HIP*height
    if speed <= 0:
        return 0., math.inf, MAX_DUTY
    stride = STRIDE_COEFFICIENT*hip*(speed*speed/(GRAVITY*hip))**STRIDE_EXPONENT
    reach = style.reach if style is not None else 1.
    stride *= reach*(style.stride if style is not None else 1.)
    # Legs cycle no faster than about 5 steps a second (elite sprinters,
    # Mero et al.): beyond that the steps lengthen instead.
    stride = max(stride, 2*speed/MAX_STEP_RATE)
    return stride, stride/speed, min(MAX_DUTY, CONTACT_LENGTH*hip*reach/stride)


def flight_time(speed, height, style=None):
    """Seconds of each step with no foot down: none walking."""
    _, period, duty = gait_timing(speed, height, style)
    return max(0., period/2-duty*period) if speed else 0.


# Runners carry the trunk about 5-10° forward at a steady speed.
RUNNING_LEAN = math.radians(7)


def _on_the_spot(speed):
    """How far (0-1) a body moves its feet to turn rather than to travel."""
    return 1-min(1., speed)


# Walking into it, it springs while the foot it stands on goes from about half
# this (m) ahead of it to half this behind (estimate); slower, off both feet.
SPRING_TRAVEL, WALKS_IN = .6, .5
