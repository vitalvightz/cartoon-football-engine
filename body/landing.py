"""Bringing a foot down, and adjusting a step in progress."""
import math
from utils import GRAVITY, replace
from .maths import _frame, _smooth
from .anatomy import ANKLE_DORSIFLEXION, BOOT_SOLE, HIP, HIP_ROTATION, SHIN, THIGH
from .limbs import reach_behind
from .stride import _on_the_spot, braking, gait_timing, heading_style, touchdown_share
from .style import Foot, STYLE
from .arms import _arm_angles
from .trunk import Gait, _hip, _hip_rise, current_pelvis, pelvis_turn, set_for, trunk_lean
from .steps import SIDES, _foot_offset, _landing_aim, _rate, jumping, landing_point, leads, own_side
from .stance import SWING_ANKLE, _pitches, _top, heel_up, meeting_leg, meeting_rise, roll_ankle, shin_lean, stance_leg, stance_pitch
from .springs import HOP_FOLDS, JUMP_ANKLE
from .rise import FOOT_FLAT, _foot_path, pelvis_drop, running_level, stance_drop, stance_left

# Walkers correct a swinging foot about .155 s after its landing place moves
# (Zhang et al. 2020): a critically damped return lags a moving aim by 2/rate.
SWING_CORRECTION = 2/.155       # rad/s


def moved(gait, side, at, to):
    """The gait with a swinging foot where ``to`` is instead of ``at``, on its
    way from there to where it was going to land."""
    foot = getattr(gait, side)
    return replace(gait, **{side: replace(foot, **{part: tuple(p+b-a for p,a,b in zip(getattr(foot, part), at, to)) for part in ('anchor', 'astray')})})


def knocked(gait, position, before, after, facing, height):
    """The gait after a knock changes the body's velocity: each swinging foot
    is still on its way to where it was going to land."""
    feet = {}
    for side, _ in SIDES:
        foot = getattr(gait, side)
        if foot.lift is None:
            continue
        def aim(velocity):
            now = replace(gait, style=heading_style(gait.style, velocity, facing))
            rate = _rate(now, math.hypot(*velocity), height, side)
            return landing_point(now, side, position, velocity, facing, height, (foot.land-gait.phase)/rate if rate else 0.)
        feet[side] = replace(foot, astray=tuple(o+a-b for o,a,b in zip(foot.astray, aim(before), aim(after))))
    return replace(gait, **feet)


def steered(gait, side, aside, position, velocity, facing, height):
    """(the gait with a swinging foot now going to land ``aside`` of where its
    stride puts it, where that is, how much of the way there it still gets).

    From where it is it comes round as it does to any other move of its landing place.
    """
    foot = getattr(gait, side); rate = _rate(gait, math.hypot(*velocity), height, side)
    left = max(0., foot.land-gait.phase)/rate if rate else 0.
    after = replace(gait, **{side: replace(foot, aside=aside)})
    was, to = (landing_point(g, side, position, velocity, facing, height, left) for g in (gait, after))
    gets = 1-(1+SWING_CORRECTION*left)*math.exp(-SWING_CORRECTION*left)
    return (replace(gait, **{side: replace(foot, aside=aside, astray=tuple(o+a-b for o,a,b in zip(foot.astray, was, to)))}),
            tuple(p-o for p,o in zip(to, foot.astray)), gets)


def landed_short(before, gait, position, velocity, facing, height, time, rate):
    """How far (x, y, m) the foot that landed since ``before`` is from where
    the body's velocity needs it, or None if none did.

    To be caught, a body needs its foot 1/``rate`` s of a knock's velocity
    further on (XcoM, Hof 2005); its stride would take it further still at
    walking pace, so a foot astray misses by that much less there.
    """
    for side, _ in SIDES:
        foot = getattr(gait, side)
        if foot.lift is None and getattr(before, side).lift is not None:
            since = 0. if foot.landed is None else time-foot.landed     # None: come to stand, in one long look ahead
            then = tuple(p-v*since for p,v in zip(position, velocity))
            aim, _ = _landing_aim(gait, side, then, velocity, facing, height, 0.)
            speed = math.hypot(*velocity)
            _, period, duty = gait_timing(speed, height, gait.style)
            stride = duty*period*touchdown_share(speed, height, gait.style) if speed else math.inf
            more = max(0., 1-1/(rate*stride)) if stride else 0.
            return tuple(a-b+more*c for a,b,c in zip(aim, foot.anchor, getattr(before, side).astray))
    return None


def hung(gait, side, at, high, position, velocity, facing, height, time, drop):
    """Where a foot in the air ``high`` over a turf point comes along with a
    leg that is too short for it, straight towards the hip, or a hip that
    extends no further."""
    leg = meeting_leg(gait, math.hypot(*velocity), height)
    pelvis = current_pelvis(gait, math.hypot(*velocity), height)
    hip = (*_hip(side, position, facing, height, pelvis), HIP*height+BOOT_SOLE+_hip_rise(side, pelvis, height)-drop)
    short = max(0., hip[2]-_top(hip, at, facing, height, side, high, leg))
    out = min(leg, math.dist(hip[:2], at))
    share = min(1., leg/math.hypot(out, math.sqrt(leg*leg-out*out)+short))
    point = tuple(h+share*(p-h) for h,p in zip(hip, at))
    ankle, *_ = gait_foot(moved(gait, side, at, point), side, position, velocity, facing, height, time, drop)
    behind = sum((h-a)*f for h,a,f in zip(hip, ankle, _frame(facing)[0]))
    more = max(0., behind-reach_behind(hip[2]-ankle[2], THIGH*height, SHIN*height))
    return tuple(p+more*f for p,f in zip(point, _frame(facing)[0]))


def meets_turf(gait, side, position, velocity, facing, height):
    """Whether a leg reaches the turf at all from the hip's height now, under
    the hip and stretched to its full length; always, with the other foot down."""
    if gait.left.lift is None or gait.right.lift is None:
        return True
    return gait.rise[0] <= meeting_rise(gait, side, position, velocity, facing, height)


# A swing is hurried or held back at most this much to meet the turf.
SWING_HURRY = 1.8


def landing_rate(gait, position, velocity, facing, height, rate, dt):
    """Strides per second for a body in the air: gravity decides when it comes
    down to the height it lands at, and the next foot is timed to be there."""
    # Hopping, the leading foot waits for the turf and the other swings on.
    if gait.rise is None or gait.left.lift is None or gait.right.lift is None or not rate or gait.hop:
        return rate
    z, v = gait.rise[:2]
    leg = stance_leg(math.hypot(*velocity), height, gait.style)
    level = -running_level(gait, position, velocity, facing, height, braking(set_for(gait, velocity, facing, height), velocity, facing, height, gait.style), leg)
    fall = (v+math.sqrt(max(0., v*v+2*GRAVITY*(z-level))))/GRAVITY
    swing = min(gait.left.land, gait.right.land)-gait.phase
    # Hurried, it lands this tick at the soonest and does not overshoot.
    return min(SWING_HURRY*rate, max(rate, swing/dt), max(rate/SWING_HURRY, swing/fall if fall > 0 else math.inf))


def steady_gait(position, velocity, facing, height, phase, time=None, style=STYLE, seed=True):
    """The gait of a body that has moved at this velocity for a while."""
    style = heading_style(style, velocity, facing)
    speed = math.hypot(*velocity)
    _, period, duty = gait_timing(speed, height, style)
    share = touchdown_share(speed, height, style)
    feet = {}
    for side, start in SIDES:
        offset = _foot_offset(side, facing, height, velocity)
        local = (phase-start) % 1.
        if not speed or local < duty:
            since = local*period if speed else 0.
            back = duty*period*share-since if speed else 0.
            feet[side] = Foot(own_side(tuple(p+v*back+o for p,v,o in zip(position,velocity,offset)), side, position, velocity, facing, height, 0.), yaw=facing,
                              landed=time-since if time is not None and speed else None)
        else:
            lift = phase-(local-duty)
            back = (local-duty)*period+duty*period*share
            feet[side] = Foot(own_side(tuple(p-v*back+o for p,v,o in zip(position,velocity,offset)), side, position, velocity, facing, height, 0.), lift, phase-local+1, facing)
    gait = Gait(phase, feet['left'], feet['right'], tuple(velocity), trunk_lean(velocity, (0., 0.), facing, height, style), None, style,
                pelvis_turn(phase, speed, height, style))
    gait = replace(gait, arms=_arm_angles(gait, height))
    if not seed:
        return gait
    # The vertical state this steady gait would have: its height and speed.
    now = -stance_drop(gait, position, velocity, facing, height, time)
    if not speed:
        return replace(gait, rise=(now, 0., 1., now))
    dt = 1/960
    later = tuple(p+v*dt for p,v in zip(position, velocity))
    after = steady_gait(later, velocity, facing, height, phase+dt/period, None if time is None else time+dt, style, False)
    then = -stance_drop(after, later, velocity, facing, height, None if time is None else time+dt)
    down = any(foot.lift is None for foot in feet.values())
    return replace(gait, rise=(now, (then-now)/dt, float(down), now))


def turned_over(gait, facing, wanted, position, velocity, height, dt):
    """The heading a body turning to ``wanted`` this tick gets to over its boots.

    The hips turn no further than their range over a boot on the turf, and
    turn evenly, to run out of it as the next foot takes over.
    """
    turn = math.remainder(wanted-facing, math.tau)
    feet = [foot for foot in (gait.left, gait.right) if foot.lift is None and foot.yaw is not None]
    if not turn or not feet: return wanted
    way = math.copysign(1., turn)
    room = max(0., min(HIP_ROTATION-way*math.remainder(facing-foot.yaw, math.tau) for foot in feet))
    left = stance_left(gait, velocity, position, facing, height)
    if left is None:
        rate = _rate(gait, math.hypot(*velocity), height)
        left = max([0.]+[(foot.land-gait.phase)/rate for foot in (gait.left, gait.right) if foot.lift is not None])
    return math.remainder(facing+way*min(abs(turn), room*dt/max(dt, left)), math.tau)


def _pre_swing(gait, side, velocity, height, time):
    """How far a walker's trailing foot has rolled up onto its toes: once the
    other foot bears weight, the heel rises and the knee folds (about 40° by
    toe-off, Perry & Burnfield) before the foot leaves the turf."""
    foot, other = (gait.left, gait.right) if side == 'left' else (gait.right, gait.left)
    speed = math.hypot(*velocity)
    if not speed or time is None or other.lift is not None or other.landed is None or (foot.landed or -math.inf) >= other.landed:
        return 0.
    _, period, duty = gait_timing(speed, height, gait.style)
    if duty <= .5:
        return 0.
    # It comes in as walking does: both feet share a tenth of the stride.
    return min(1., speed)*_smooth(10*(duty-.5))*_smooth((time-other.landed)/((duty-.5)*period))


def gait_foot(gait, side, position, velocity, facing, height, time, drop):
    """Ankle target, boot pitch and ankle bend of a foot the gait moves, with the pelvis
    ``drop`` below standing: planted, it rolls on its heel or ball as far as
    the leg needs; swinging, it hangs from the shin between the pitch it left
    the turf with and the one it meets it with."""
    point, yaw, lift = _foot_path(gait, side, position, velocity, facing, height, time, True)
    pelvis = current_pelvis(gait, math.hypot(*velocity), height)
    hip = (*_hip(side, position, facing, height, pelvis), HIP*height+BOOT_SOLE+_hip_rise(side, pelvis, height)-drop)
    leg = meeting_leg(gait, math.hypot(*velocity), height)
    foot = getattr(gait, side)
    if foot.lift is not None:
        # A swinging foot hangs from its leg: no lower than the leg reaches.
        lift += max(0., hip[2]-_top(hip, point, yaw, height, side, lift, leg))
    pitch = stance_pitch(hip, point, yaw, height, side, lift, leg)
    if foot.lift is not None:
        s = (gait.phase-foot.lift)/(foot.land-foot.lift)
        left, lands = 1-_smooth(2*s), _smooth((s-.6)/.4)
        away = 0.
        if jumping(gait):
            # In a jump the turf, not the stride, says when.
            away = _smooth((time-gait.hop[2])/HOP_FOLDS)
            speed = math.hypot(*velocity)
            due = (max(leads(gait, speed), foot.land)-gait.phase)/(_rate(gait, speed, height, side) or 1.)
            left, lands = min(left, 1-away), max((1-away)*lands, 1-_smooth(due/HOP_FOLDS))
        if lands:
            pitch += lands*(heel_up(pitch, hip, point, yaw, height, side)-pitch)
        meets = pitch
        if foot.pitch is not None:
            # Its heel stays up at least as far as the leg needs to reach it.
            held = pitch+left*(foot.pitch-pitch)
            pitch = held if pitch >= 0 else min(pitch, held)
        x, y, z = roll_ankle(point, yaw, pitch, height, side)
        lean = shin_lean(hip, (x, y, z+lift), yaw, height)
        # Stepping on the spot, it holds the boot as level as the ankle can;
        # in a jump the toes come to hang.
        held = SWING_ANKLE+_on_the_spot(math.hypot(*velocity))*max(0., min(ANKLE_DORSIFLEXION, lean)-SWING_ANKLE)
        held += away*(JUMP_ANKLE-held)
        bend = held+left*((foot.bend or 0.)-held)
        pitch = (1-lands)*(bend-lean)+lands*meets
        # The leg lifts it clear of the turf rather than the turf bending it up.
        return (x, y, max(z+lift, roll_ankle(point, yaw, pitch, height, side)[2])), pitch, pitch+lean
    pitch = heel_up(pitch, hip, point, yaw, height, side)
    if foot.heel:
        pitch = min(pitch, foot.heel)
    since = foot.landed if foot.eased is None else foot.eased
    if foot.pitch and since is not None and time is not None:
        # Landing on its heel or toes, it rolls flat, not at once.
        pitch += (1-_smooth((time-since)/FOOT_FLAT))*(foot.pitch-pitch)
    pitch += _pre_swing(gait, side, velocity, height, time)*(min(pitch, _pitches(hip, point, yaw, height)[-1])-pitch)
    ankle = roll_ankle(point, yaw, pitch, height, side)
    return ankle, pitch, pitch+shin_lean(hip, ankle, yaw, height)


# Once the calf has a heel up it holds it there while the leg straightens to
# push off; it comes down no faster than this (rad/s, an estimate).
HEEL_LOWERS = math.radians(40)


def hold_heels(gait, position, velocity, facing, height, time, dt):
    """The gait with each planted heel as far up as it has come this tick."""
    drop = pelvis_drop(gait, position, velocity, facing, height, time)
    pelvis = current_pelvis(gait, math.hypot(*velocity), height)
    leg = meeting_leg(gait, math.hypot(*velocity), height)
    for side, _ in SIDES:
        foot = getattr(gait, side)
        up = 0.
        if foot.lift is None:
            point, yaw, _ = _foot_path(gait, side, position, velocity, facing, height, time, True)
            hip = (*_hip(side, position, facing, height, pelvis), HIP*height+BOOT_SOLE+_hip_rise(side, pelvis, height)-drop)
            up = min(0., foot.heel+HEEL_LOWERS*dt, heel_up(stance_pitch(hip, point, yaw, height, side, 0., leg), hip, point, yaw, height, side))
        if up != foot.heel: gait = replace(gait, **{side: replace(foot, heel=up)})
    return gait
