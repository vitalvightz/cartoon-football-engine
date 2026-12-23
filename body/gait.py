"""Advancing the gait: one tick of walking or running (step_gait)."""
import math
from dataclasses import replace
from utils import GRAVITY
from .maths import _frame
from .anatomy import (
    BALL_BREADTH, BOOT_SOLE, ELBOW_FLEXION, FOOT, HIP, HIP_FLEXION, HIP_ROTATION, KNEE_FLEXION, SHIN, SHOULDER_FLEXION, THIGH)
from .boots import ankle_height
from .limbs import hip_angles, knee_way, solve_leg, solve_limb
from .stride import (
    CONTACT_LENGTH, LEG_SPEED, MAX_SWING, RESCUE_SWING, SET_FOR, SOLE_STEP, TRUNK_BALANCE, WALKS_IN, _on_the_spot, _running,
    contact_share, gait_timing, heading_style, touchdown_share)
from .style import Foot
from .arms import _arm_angles
from .trunk import (
    CHEST_TIME, Gait, LEAN_STIFFNESS, LEAN_TIME, TRUNK_LEAD, _hip, _hip_rise, current_pelvis, pelvis_turn, trunk_lean, trunk_tilt)
from .steps import SIDES, _foot_offset, _rate, crosses, jumping, landing_point, leaned
from .stance import _pitches, _top, roll_ankle, stance_leg, stance_pitch, toe_off_thigh
from .swing import turn_ahead, within_reach
from .rise import _foot_path, leg_room, pelvis_drop, rising_speed, step_rise, touchdown
from .landing import SWING_CORRECTION, _pre_swing, gait_foot, hold_heels, hung, landing_rate, meets_turf, moved, steady_gait

def _settle(offset, rate, dt, w=LEAN_STIFFNESS):
    """An offset and its rate after ``dt`` of critically damped return to nothing."""
    decay, push = math.exp(-w*dt), rate+w*offset
    return (offset+push*dt)*decay, (rate-w*push*dt)*decay


def _keep_rhythm(angles, phase, beat, now, rate, dt):
    """Angles that swing with the stride, carried over a tick, and their rates.

    ``angles`` gives them at a stride phase and ``beat`` is the strides per
    second. A limb in rhythm follows exactly. When the stride rephases or
    changes, the limb's inertia carries on its motion and it falls in with
    the new rhythm as the trunk follows a new lean, without a jump of speed.
    """
    def swing(p):
        h = 1e-4
        return tuple((b-a)/(2*h)*beat for a,b in zip(angles(p-h), angles(p+h)))
    target, speed = angles(phase), swing(phase)
    if now is None or rate is None:
        return target, speed
    before = phase-beat*dt
    settled = [_settle(a-t, v-u, dt) for a,t,v,u in zip(now, angles(before), rate, swing(before))]
    return (tuple(t+e for t,(e,_) in zip(target, settled)),
            tuple(u+e for u,(_,e) in zip(speed, settled)))


def footing(gait, direction, position, facing, height, centre=None):
    """The push over g the planted feet can meet a fall along ``direction``
    (unit x, y) with: the ground's force passes from under a sole through the
    centre of mass (from ``position``, if known), so it slants only as far as
    a sole reaches past that."""
    return max(0., *(foothold(gait, side, direction, position, facing, height, centre) for side, _ in SIDES))


def foothold(gait, side, direction, position, facing, height, centre=None):
    """``footing`` of one foot; below 0 it stands on the wrong side to help."""
    foot = getattr(gait, side)
    if foot.lift is not None:
        return -math.inf
    forward, left = _frame(facing)
    # The trunk carries the centre of mass over its lean.
    ahead, right = trunk_tilt(gait)
    centre = centre or tuple(TRUNK_BALANCE*height*(math.sin(ahead)*f-math.sin(right)*l) for f,l in zip(forward, left))
    toe, _ = _frame(facing if foot.yaw is None else foot.yaw)
    along = sum(t*d for t,d in zip(toe, direction))
    sole = height*math.hypot((.75 if along > 0 else .25)*FOOT*along, FOOT*BALL_BREADTH/2*math.sqrt(max(0., 1-along*along)))
    reach = sum((a-p-c)*d for a,p,c,d in zip(foot.anchor, position, centre, direction))+sole
    # From lower hips the same feet push at a flatter angle.
    return reach/(HIP*height+(gait.rise[0] if gait.rise is not None else 0.))


# What a leg's joints hold, N m per kg, (fore and aft, sideways), for a player of
# the norm's strength. Hip: abduction 2.25-2.35 in elite footballers, adduction
# 2.4; fore and aft an estimate. Knee: extension 3.0-3.35 (PMC11307174);
# sideways its ligaments hold 96 N m and tensed muscles take that to 135 (IRCOBI
# 2010 3-8), of 75 kg. Ankle: to its side 24 N m in young women (Ottaviani et
# al. 2001); fore and aft an estimate.
JOINT_HOLD = dict(hip=(3., 2.3), knee=(3.2, .5), ankle=(2., .4))
KNEE_LIGAMENTS = 1.3


def leg_bears(gait, side, direction, push, position, velocity, facing, height, strength):
    """The most of its weight (over g) this planted leg bears while the turf
    pushes back at ``push`` of that along ``direction``, before a joint gives.

    The ground's force passes through the centre of mass, so each joint
    carries it times how far beside the joint it goes. ``strength`` is over the
    norm's.
    """
    forward, left = _frame(facing)
    ahead, right = trunk_tilt(gait)
    drop = -gait.rise[0] if gait.rise is not None else 0.
    pelvis = current_pelvis(gait, math.hypot(*velocity), height)
    hip = (*_hip(side, position, facing, height, pelvis), HIP*height+BOOT_SOLE+_hip_rise(side, pelvis, height)-drop)
    ankle = gait_foot(gait, side, position, velocity, facing, height, None, drop)[0]
    knee, ankle = solve_leg(hip, ankle, ankle_height(height), THIGH*height, SHIN*height, (*forward, 0.), side, tilt=pelvis[1])
    ahead, right = TRUNK_BALANCE*height*math.sin(ahead), TRUNK_BALANCE*height*math.sin(right)
    beyond = sum(d*(p+ahead*f-right*l) for d,p,f,l in zip(direction, position, forward, left))
    along, across = (sum(d*a for d,a in zip(direction, axis)) for axis in (forward, left))
    worst = 0.
    for joint, at in zip(('hip', 'knee', 'ankle'), (hip, knee, ankle)):
        aside = abs(beyond-sum(d*a for d,a in zip(direction, at))+push*(HIP*height-drop-at[2]))
        fore, side_hold = (strength*h for h in JOINT_HOLD[joint])
        if joint == 'knee': side_hold += KNEE_LIGAMENTS
        worst = max(worst, GRAVITY*aside*math.hypot(along/fore, across/side_hold))
    return 1/worst if worst else math.inf


def left_at(gait, side, position, velocity, facing, height, time):
    """Where a planted foot leaves the turf: its place on it, or as far
    towards that as its leg still reaches, once the body has gone from it."""
    anchor = getattr(gait, side).anchor
    drop = pelvis_drop(gait, position, velocity, facing, height, time)
    pelvis = current_pelvis(gait, math.hypot(*velocity), height)
    hip = (*_hip(side, position, facing, height, pelvis), HIP*height+BOOT_SOLE+_hip_rise(side, pelvis, height)-drop)
    ankle = gait_foot(gait, side, position, velocity, facing, height, time, drop)[0]
    _, held = solve_leg(hip, ankle, ankle_height(height), THIGH*height, SHIN*height, (*_frame(facing)[0], 0.), side, tilt=pelvis[1])
    return tuple(p+h-a for p,h,a in zip(anchor, held, ankle))


def catch_foot(gait, side, normal, position, velocity, facing, height, time, swept=None):
    """The gait once something stops a swinging foot or sweeps a planted one
    away. ``normal`` points from the obstacle to the foot: a foot
    already swinging away from it is not stopped. A body sliding through takes
    the foot along by ``swept`` (m), and it cannot step until that is clear."""
    foot, other = getattr(gait, side), gait.right if side == 'left' else gait.left
    rate = _rate(gait, math.hypot(*velocity), height, side)
    if foot.lift is not None and not rate:
        return gait
    drop = pelvis_drop(gait, position, velocity, facing, height, time)
    ankle, pitch, bend = gait_foot(gait, side, position, velocity, facing, height, time, drop)
    if foot.lift is None:
        # Swept off the turf, it starts its next step.
        at = dict(SIDES)[side]
        land = at+math.ceil(gait.phase+.25-at)
        if rate:
            # Out of rhythm, it does not hurry the other leg.
            land = min(land, gait.phase+rate*gait.swing)
        if other.caught is not None and abs(other.land-land) < .5:
            # The one already caught is on its way, and this one follows it.
            land = other.land+.5
        anchor = left_at(gait, side, position, velocity, facing, height, time)
        return replace(gait, **{side: replace(foot, anchor=anchor, lift=gait.phase, land=land, landed=None, pitch=pitch, bend=bend)})
    # Its next swing starts turned the way it is now.
    point, yaw, z = _foot_path(gait, side, position, velocity, facing, height, time, True)
    def stopped(**parts):
        # Its boot hangs otherwise as a swing starts: the ankle stays where it is.
        for _ in range(3):
            new = replace(gait, **{side: replace(foot, **parts)})
            x, y, up = (a-b for a,b in zip(ankle, gait_foot(new, side, position, velocity, facing, height, time, drop)[0]))
            parts['anchor'] = (parts['anchor'][0]+x, parts['anchor'][1]+y)
            parts['caught'] = max(0., min(highest, parts['caught']+up))
        return replace(gait, **{side: replace(foot, **parts)})
    # However often it is caught, thigh level and knee folded is as high as it goes.
    highest = (HIP-SHIN*math.sin(KNEE_FLEXION))*height-drop
    z = min(z, highest)
    if swept is not None:
        point = tuple(p+swept*n for p,n in zip(point, normal))
        ankle = (*(a+swept*n for a,n in zip(ankle, normal)), ankle[2])
        # It comes down again on its own beat, not together with the other leg.
        at = dict(SIDES)[side]
        land = at+round(gait.phase+(rate*gait.swing or .25)-at)
        if land < gait.phase+.25: land += 1
        if other.lift is not None and abs(other.land-land) < .25:
            # The other leg, freer, goes ahead to land and this one follows it.
            land = other.land+.5
        return stopped(anchor=point, yaw=yaw, lift=gait.phase, land=land, pitch=pitch, bend=bend, caught=z)
    planned = landing_point(gait, side, position, velocity, facing, height, max(0., foot.land-gait.phase)/rate)
    off = tuple(a-b for a,b in zip(point, planned))
    if sum(a*n for a,n in zip(off, normal)) <= 0:
        return gait
    # Stopped dead, it was going to come down where it is until the leg
    # brings it on: lifted over early in its swing, put down short late in
    # it, for want of time (Eng et al. 1994).
    return stopped(anchor=point, yaw=yaw, lift=gait.phase, land=max(foot.land, gait.phase+1e-6), pitch=pitch, bend=bend, caught=z,
                   astray=tuple(a+o for a,o in zip(foot.astray, off)), astray_rate=(0., 0.))


def step_gait(gait, position, velocity, facing, height, start, end, brace=(0., 0.), posture=(0.,)*7, upset=0., pressed=False, startled=False, slow=1., heading=None, turning=0., floats=0., pace=1.):
    """Advance the gait over [start, end] with the body's state at ``end``.

    A foot lands at its stride phase where landing_point puts it, lifts when
    its stance ends, or earlier once the body has passed it further than its
    push-off point (an acceleration, turn or stop the stride did not anticipate).
    ``brace`` is the push over g it means its feet to meet another body with,
    ``posture`` the one it means to hold (Gait.posture). ``upset`` is how far
    out of balance it is, 0 to 1: it hurries its steps. ``pressed`` is whether
    another body has hold of its balance already, ``startled`` whether it has
    been knocked and does not know it yet. ``slow`` is
    how long its rescue steps take, over an average player's. ``heading`` is
    the one it is turning to, if any, and ``turning`` how fast it does, rad/s.
    ``floats`` is how much longer than usual a runner means its next flight to
    be, s, to come to a jump on the right foot, ``pace`` how much quicker a
    walker steps to.
    """
    dt = end-start
    was = gait
    if heading is None: heading = facing
    # With a foot in the air, that one comes round to a new aim smoothly.
    settling = gait.aim is not None and any(f.lift is not None for f in (gait.left, gait.right))
    aim, aim_rate = _settle(math.remainder(gait.aim-heading, math.tau), gait.aim_rate, dt, SWING_CORRECTION) if settling else (0., 0.)
    gait = replace(gait, aim=heading+aim, aim_rate=aim_rate)
    # A foot's stance ends where the phase passes the duty factor, which a
    # speeding-up body shortens as it goes: each end of the tick has its own.
    duty_before = gait_timing(math.hypot(*gait.velocity), height, gait.style)[2]
    gait = replace(gait, style=heading_style(gait.style, velocity, facing))
    speed = math.hypot(*velocity)
    _, period, duty = gait_timing(speed, height, gait.style)
    behind_limit = CONTACT_LENGTH*HIP*height*gait.style.reach*(1-touchdown_share(speed, height, gait.style))
    def behind_end(side):
        # What a turn adds to a contact, or takes from it, is behind the body.
        return behind_limit+(contact_share(gait, side, velocity, facing, height)-1)*CONTACT_LENGTH*HIP*height*gait.style.reach
    def used(side, foot):
        # How far behind its hip a foot is along the travel, m.
        hip = tuple(p+o for p,o in zip(position, _foot_offset(side, facing, height, velocity)))
        return -sum((a-h)*v for a,h,v in zip(foot.anchor, hip, velocity))/speed if speed else 0.
    down = [side for side,_ in SIDES if getattr(gait, side).lift is None]
    ahead, across = (sum(v*x for v,x in zip(velocity, axis))/speed if speed else 0. for axis in _frame(facing))
    rescue = slow*math.hypot(RESCUE_SWING[0]*ahead, RESCUE_SWING[1]*across)
    quick = min(MAX_SWING, max(rescue, duty*period*speed/LEG_SPEED if speed else 0.))
    longest = MAX_SWING+upset*(quick-MAX_SWING)
    def behind_turn(foot):
        # How far a boot is from the heading its body is turning to.
        return 0. if foot.yaw is None else abs(math.remainder(heading-foot.yaw, math.tau))
    # Turning on the spot, it steps round as fast as it steps aside.
    hurry = _on_the_spot(speed)*min(1., max(behind_turn(gait.left), behind_turn(gait.right))/HIP_ROTATION)
    longest += hurry*(min(longest, slow*RESCUE_SWING[1])-longest)
    gait = replace(gait, swing=gait.swing+(longest-gait.swing)*(1. if hurry and len(down) == 2 else 1-math.exp(-SWING_CORRECTION/2*dt)))
    if len(down) == 1 and speed and duty >= .5:
        # A walker brings its next foot down, if it can, by the time the one
        # it stands on is as far behind it as it can push from.
        foot = gait.right if down[0] == 'left' else gait.left
        due = max(dt, (behind_limit-used(down[0], getattr(gait, down[0])))/speed)
        if foot.land > gait.phase:
            gait = replace(gait, swing=min(gait.swing, max(quick, (foot.land-foot.lift)/(foot.land-gait.phase)*due)))
    rate = pace*_rate(gait, speed, height)
    if upset and len(down) == 1 and rescue:
        # However short its steps, a leg saving it comes through no sooner.
        foot = gait.right if down[0] == 'left' else gait.left
        rate = min(rate, (foot.land-foot.lift)/rescue)
    if dt <= .25:
        rate = landing_rate(gait, position, velocity, facing, height, rate, dt)
        # However it is hurried, no leg comes through faster than legs can.
        for foot in (gait.left, gait.right):
            if foot.lift is not None and quick: rate = min(rate, max(1/period if speed else 0., (foot.land-foot.lift)/quick))
    # With both feet down it stays as it stands until it knows.
    # So it does while it dips to spring off them, and as it drives off both.
    springing = gait.hop is not None and len(gait.hop) == 2 and not _running(speed, height, gait.style)
    startled = (startled or springing and (speed <= WALKS_IN or gait.rise[2] > 1)) and len(down) == 2
    phase = gait.phase+(0. if startled else rate*dt)
    # Over a long prediction the history is unknown: use the steady gait.
    if dt > .25:
        return replace(steady_gait(position, velocity, facing, height, phase, end, gait.style), posture=posture)
    risen = gait.rise
    if risen is not None:
        # Where the body's own vertical motion has carried the hips by now.
        gait = replace(gait, rise=(risen[0]+risen[1]*dt, *risen[1:]))
    feet = {}
    for side, at in SIDES:
        foot = getattr(gait, side)
        if any(foot.astray) or any(foot.astray_rate):
            off, moving = zip(*(_settle(o, r, dt, SWING_CORRECTION) for o,r in zip(foot.astray, foot.astray_rate)))
            foot = replace(foot, astray=off, astray_rate=moving)
            gait = replace(gait, **{side: foot})
        if foot.lift is not None and (foot.caught is not None or gait.hop):
            # Held up by what stopped it, or left behind in a long flight, it
            # comes along once its leg is straight.
            at, _, high = _foot_path(gait, side, position, velocity, facing, height, end)
            drop = pelvis_drop(gait, position, velocity, facing, height, end)
            to = (within_reach(gait, side, tuple(at), position, velocity, facing, height, drop+high) if foot.caught is not None
                  else hung(gait, side, at, high, position, velocity, facing, height, end, drop))
            gait = moved(gait, side, at, to)
            foot = getattr(gait, side)
        if foot.lift is not None and phase >= foot.land and gait.rise is not None and (
                springing and speed > WALKS_IN or not meets_turf(gait, side, position, velocity, facing, height)):
            # A body still too high for its leg comes down first, and one
            # springing off the other foot has no use for this one yet.
            late = phase+rate*dt/2-foot.land
            foot = replace(foot, lift=foot.lift+late, land=foot.land+late)
        elif foot.lift is not None and phase >= foot.land:
            # It met the turf when its phase came round, part way through the tick.
            late = (phase-foot.land)/rate
            then = tuple(p-v*late for p,v in zip(position, velocity))
            foot = Foot(touchdown(gait, side, then, velocity, facing, height, end-late), yaw=facing+turn_ahead(gait, side, facing), landed=end-late)
        feet[side] = foot
    def holding(side):
        # Pressed by another body, a player keeps down the foot that holds it
        # up, whatever its rhythm or stance, until the other holds as well or
        # the body has come over it.
        size = math.hypot(*brace)
        if not pressed or size <= SET_FOR: return False
        one, other = (foothold(replace(gait, **feet), s, tuple(-b/size for b in brace), position, facing, height)
                      for s in (side, 'right' if side == 'left' else 'left'))
        return one > max(0., other)
    def misplaced():
        # (the planted foot furthest from where its player means it to stand
        # now, its turn), one at least half a boot from there, if any.
        if not any(posture) or any(foot.lift is not None for foot in feet.values()): return None
        def away(side):
            return math.dist(feet[side].anchor, touchdown(replace(gait, posture=posture), side, position, velocity, facing, height, end))
        side = max(SIDES, key=lambda s: (not holding(s[0]), away(s[0])))
        return side if away(side[0]) > SOLE_STEP*height and not holding(side[0]) else None
    # A runner whose hips are too low pushes for as long as its leg reaches,
    # whatever its rhythm.
    low = duty < .5 and rising_speed(gait, position, velocity, facing, height) not in (None, speed)
    # With both feet under it, it pushes off both.
    if speed and not startled and all(feet[s].lift is None and used(s, feet[s]) > 0 for s,_ in SIDES) and not (
            low and max(used(s, feet[s]) for s,_ in SIDES) < behind_limit):
        # Gait initiation: a body moving past both planted feet steps off
        # with the foot whose turn comes first; the rhythm starts there. Going
        # sideways that is the lead foot: closing the other would trip it.
        forward, left = _frame(facing)
        ahead, across = (sum(v*x for v,x in zip(velocity, axis)) for axis in (forward, left))
        lead = ('left' if across > 0 else 'right') if abs(across) > abs(ahead) else None
        # A foot the body has all but left behind goes before one just landed.
        spent = lambda s: max(behind_limit, used(s[0], feet[s[0]]))
        side, at = misplaced() or min(SIDES, key=lambda s: (-spent(s), s[0] != lead, duty < .5 and feet[s[0]].landed or 0., (s[1]+duty-phase) % 1))
        phase = at+duty+math.floor(phase-at-duty)
        feet[side] = Foot(feet[side].anchor, phase, at+math.ceil(phase-at), feet[side].yaw)
    running = _running(speed, height, gait.style)
    def overextended(now, side):
        # A planted foot the hip can no longer reach behind it without
        # extending past its range pushes off (toe-off), as a person's does.
        pelvis = current_pelvis(now, speed, height)
        hip = (*_hip(side, position, facing, height, pelvis), HIP*height+BOOT_SOLE+_hip_rise(side, pelvis, height)
               -pelvis_drop(now, position, velocity, facing, height, end))
        foot = getattr(now, side)
        yaw = foot.yaw if foot.yaw is not None else facing
        pitch = stance_pitch(hip, foot.anchor, yaw, height, side, leg=stance_leg(speed, height, now.style))
        ankle = roll_ankle(foot.anchor, yaw, min(pitch, foot.heel) if foot.heel else pitch, height, side)
        # Toe-off: a foot stays down while, rolled as far onto its ball as
        # the ankle allows, the leg can keep it with the thigh extended no
        # further than this speed's push-off (the knee wherever the leg's
        # geometry puts it: rolling the heel up lets it bend). Once the
        # other foot bears weight (walking's double support) the push-off
        # is over: the foot rolls through pre-swing until its rhythm lifts
        # it, bounded only by the hip's range.
        other = now.right if side == 'left' else now.left
        limit = toe_off_thigh(speed)*behind_end(side)/behind_limit if other.lift is not None else -HIP_FLEXION[0]
        upper, lower = THIGH*height, SHIN*height
        forward = (*_frame(facing)[0], 0.)
        def extension(pitch):
            at = roll_ankle(foot.anchor, yaw, pitch, height, side)
            knee, _ = solve_limb(hip, at, forward, upper, lower, max_bend=KNEE_FLEXION)
            return -hip_angles(hip, knee, forward, side, pelvis[1])[0]
        if min(map(extension, _pitches(hip, foot.anchor, yaw, height))) > limit:
            return True
        # Alone on the turf, a foot leaves once the leg, rolled onto the ball
        # (a runner's still bent at push-off, a walker's out straight), no
        # longer reaches it from where the body's rise carries the hip. A
        # curve's outside foot, set wide of its hip, runs out sooner.
        # Only a runner's rising body leaves it: a walker settles onto that leg.
        if other.lift is not None and running and (now.rise is None or now.rise[1] > 0):
            straight = upper+lower
            leg = straight+running*(stance_leg(speed, height, now.style)-straight)
            if _top(hip, foot.anchor, yaw, height, side, leg=leg) < hip[2]-1e-9:
                return True
        # A shuffling body arriving over its lead foot pushes off from it
        # before crossing it (by the next tick): the feet never cross, unless
        # the body is still coming down on that foot alone and needs it.
        ahead = tuple(p+v*dt for p,v in zip(position, velocity))
        falling = other.lift is not None and now.rise is not None and now.rise[1] < 0
        # One driving it into the air stays till it has.
        driving = gait.hop is not None and len(gait.hop) == 2
        if not falling and not driving and crosses(foot.anchor, side, ahead, velocity, facing, height, leaned(now, velocity, facing, height), running):
            return True
        # Sideways too: a foot the leg can no longer reach in a hard turn or
        # shuffle leaves the turf rather than being dragged along it, but a
        # walker settles onto the one leg that holds the body.
        if other.lift is not None and not running:
            return False
        # Like a crossing, it is over by the next tick.
        left = _frame(facing)[1]
        drift = sum(v*l for v,l in zip(velocity, left))*dt
        hip = (hip[0]+drift*left[0], hip[1]+drift*left[1], hip[2])
        _, reach = solve_leg(hip, ankle, ankle_height(height), upper, lower, forward, side, knee_way(forward, (math.cos(yaw), math.sin(yaw))), pelvis[1])
        return math.dist(reach, ankle) > 1e-6
    for side, at in SIDES:
        foot = feet[side]
        other = feet['right' if side == 'left' else 'left']
        if foot.lift is None and speed:
            # Walking (a foot down for over half the stride) never leaves the
            # ground with both feet on its own rhythm; running has a flight phase.
            share = contact_share(gait, side, velocity, facing, height)
            ends = (not startled and math.floor(gait.phase-at-share*duty_before) < math.floor(phase-at-share*duty)
                    and (duty < .5 or other.lift is None)
                    and not (duty >= .5 and holding(side)) and not low)
            behind = used(side, foot)
            if ends:
                foot = Foot(foot.anchor, phase, at+math.ceil(phase-at), foot.yaw)
            # How far behind along the travel: a curve's feet land wide of
            # the body, and that sideways offset is not contact used up. A
            # walker's last foot stays down: it settles onto that leg.
            elif not startled and behind > 0 and (other.lift is None or running) and (behind > behind_end(side)
                             or overextended(Gait(phase, feet['left'], feet['right'], gait.velocity, gait.lean, style=gait.style, pelvis=gait.pelvis, rise=gait.rise, brace=gait.brace), side)):
                if other.lift is None:
                    # The body outran the stride (a start, turn or speed-up):
                    # the rhythm restarts from this step, as a person's does.
                    phase = at+duty+math.floor(phase-at-duty)
                    foot = Foot(foot.anchor, phase, at+math.ceil(phase-at), foot.yaw)
                else:
                    foot = Foot(foot.anchor, phase, at+math.ceil(phase+(1-duty)/2-at), foot.yaw)
        feet[side] = foot
    spent = [gait.rise[0] > leg_room(replace(gait, **feet), side, position, velocity, facing, height)-.005
             for side, foot in feet.items() if foot.lift is None] if springing and risen is not None else []
    side, at = max(SIDES, key=lambda s: used(s[0], feet[s[0]]))
    if len(spent) == 2 and speed > WALKS_IN:
        if spent[side == 'right']: feet[side] = Foot(feet[side].anchor, phase, at+math.ceil(phase+1e-9-at), feet[side].yaw)
    elif spent and (risen[1] >= gait.hop[0]-1e-6 or risen[1] > gait.hop[0]/2 and any(spent)):
        # Sprung off, it leaves the turf with every foot.
        for side, at in SIDES:
            if feet[side].lift is None: feet[side] = Foot(feet[side].anchor, phase, at+math.ceil(phase+1e-9-at), feet[side].yaw)
    # A body steps round to a heading its hips would be turned to with a
    # planted boot (AAOS: 45° each way; past half that, standing), one foot at
    # a time: the one further behind, or on the side it turns to.
    if all(foot.lift is None for foot in feet.values()):
        inner = 'left' if math.remainder(heading-facing, math.tau) > 0 else 'right'
        side, at = max(SIDES, key=lambda s: behind_turn(feet[s[0]])+math.radians(5)*(s[0] == inner))
        if behind_turn(feet[side]) > HIP_ROTATION*(1-_on_the_spot(speed)/2):
            feet[side] = Foot(feet[side].anchor, phase, at+math.ceil(phase+1e-9-at), feet[side].yaw)
    # Standing, it sets a foot where its player means it to be, or where
    # another body's push will be met from.
    step = misplaced() if speed < 1. and not startled else None
    if step is None and not startled and math.hypot(*brace) > SET_FOR and speed < 1. and all(f.lift is None for f in feet.values()):
        def nearer(side):
            to = landing_point(replace(gait, brace=brace), side, position, velocity, facing, height, 0.)
            return -sum((t-a)*b for t,a,b in zip(to, feet[side].anchor, brace))/math.hypot(*brace)
        side = max(SIDES, key=lambda s: (not holding(s[0]), nearer(s[0])))
        step = side if nearer(side[0]) > SOLE_STEP*height and not holding(side[0]) else None
    if step:
        side, at = step
        feet[side] = Foot(feet[side].anchor, phase, at+math.ceil(phase+1e-9-at), feet[side].yaw)
    # The trunk lines up with the push of the ground, whose sideways part went
    # with how hard the feet pressed on it (movement.step_player_si); in the
    # air there is no push to line up with.
    load = 1. if risen is None else risen[2]
    target = gait.lean
    if load:
        acceleration = tuple((v-u)/dt/load for u,v in zip(gait.velocity, velocity))
        target = trunk_lean(velocity, acceleration, facing, height, gait.style)
    settled = [_settle(a-b, v, dt) for a,b,v in zip(gait.lean, target, gait.lean_rate)]
    # In the air both hold.
    aims = [target[1] if load else a for a in gait.chest[:2]]
    (hips, hips_rate), (chest, chest_rate) = (_settle(a-b, v, dt, 2.146/time)
                                              for a,b,v,time in zip(gait.chest, aims, gait.chest[2:], (LEAN_TIME, CHEST_TIME)))
    lean = tuple(b+e for b,(e,_) in zip(target, settled))
    lean_rate = tuple(e for _,e in settled)
    # Its feet go to meet another body's push no sooner than its trunk does.
    met = [_settle(a-b, v, dt) for a,b,v in zip(gait.brace, brace, gait.brace_rate)]
    held = [_settle(a-b, v, dt) for a,b,v in zip(gait.posture, posture, gait.posture_rate)]
    # Its trunk leads a turn no further than to where that ends.
    most = abs(math.remainder(heading-facing, math.tau))/TRUNK_LEAD
    turning = max(-most, min(most, turning))
    spin, spin_rate = _settle(gait.spin-turning, gait.spin_rate, dt)
    # The pelvis keeps the rhythm too, but has inertia.
    beat = 1/period if speed else 0.
    pelvis, pelvis_rate = _keep_rhythm(lambda p: pelvis_turn(p, speed, height, gait.style), phase, beat, gait.pelvis, gait.pelvis_rate, dt)
    new = Gait(phase, feet['left'], feet['right'], tuple(velocity), lean, None, gait.style, pelvis, lean_rate, gait.rise, pelvis_rate,
               brace=tuple(b+e for b,(e,_) in zip(brace, met)), brace_rate=tuple(e for _,e in met),
               posture=tuple(b+e for b,(e,_) in zip(posture, held)), posture_rate=tuple(e for _,e in held), swing=gait.swing, hop=gait.hop,
               guard=gait.guard, guard_rate=gait.guard_rate,
               aim=gait.aim, aim_rate=gait.aim_rate, spin=turning+spin, spin_rate=spin_rate,
               chest=(aims[0]+hips, aims[1]+chest, hips_rate, chest_rate))
    if gait.hop and gait.rise is not None:
        flying = all(foot.lift is not None for foot in feet.values())
        if len(gait.hop) > 2: new = replace(new, hop=gait.hop if flying else None)
        elif flying: new = replace(new, hop=(*gait.hop, end) if gait.rise[1] > .1 else None)
    for side, _ in SIDES:
        if (getattr(was, side).lift is None) != (feet[side].lift is None):
            # It leaves or meets the turf at the pitch it had.
            _, pitch, bend = gait_foot(was, side, tuple(p-v*dt for p,v in zip(position, velocity)), was.velocity, facing, height, start,
                                       pelvis_drop(was, position, was.velocity, facing, height, start))
            anchor = feet[side].anchor
            if feet[side].lift is not None:
                # One the body has left out of reach has come along with its leg.
                anchor = left_at(was, side, tuple(p-v*dt for p,v in zip(position, velocity)), was.velocity, facing, height, start)
            new = replace(new, **{side: replace(feet[side], pitch=pitch, bend=bend, anchor=anchor)})
            # A foot that was about to push off, left to stand alone, rolls flat again.
            other = 'right' if side == 'left' else 'left'
            if feet[side].lift is not None and feet[other].lift is None and _pre_swing(was, other, was.velocity, height, start):
                pitch = gait_foot(was, other, tuple(p-v*dt for p,v in zip(position, velocity)), was.velocity, facing, height, start,
                                  pelvis_drop(was, position, was.velocity, facing, height, start))[1]
                new = replace(new, **{other: replace(feet[other], pitch=pitch, eased=end)})
    if risen is not None:
        if any((getattr(gait, s).lift is None) != (feet[s].lift is None) for s,_ in SIDES):
            # Another leg now sets the height to aim for: that is a new aim,
            # not a movement of the old one to be followed at its speed.
            risen = (*risen[:3], None)
        new = replace(new, rise=step_rise(new, risen, position, velocity, facing, height, end, dt, floats))
    for side, other in (('left', 'right'), ('right', 'left')):
        # Its aim changes as a jump begins, and as the other foot leaves or meets
        # the turf: a swinging foot is still where it was.
        if getattr(was, side).lift is not None and getattr(new, side).lift is not None and (
                jumping(new) and not jumping(was) or (getattr(was, other).lift is None) != (getattr(new, other).lift is None)):
            before = replace(new, hop=None if jumping(new) and not jumping(was) else new.hop, **{other: getattr(was, other)})
            at, to = (_foot_path(g, side, position, velocity, facing, height, end, True)[0] for g in (new, before))
            new = moved(new, side, at, to)
    new = hold_heels(new, position, velocity, facing, height, end, dt)
    arms, arm_rate = _keep_rhythm(lambda p: _arm_angles(replace(new, phase=p), height), phase, beat, gait.arms, gait.arm_rate, dt)
    # The shoulder and elbow stop at their range.
    ranges = (SHOULDER_FLEXION, SHOULDER_FLEXION, (0., ELBOW_FLEXION), (0., ELBOW_FLEXION))
    arms = tuple(max(low, min(high, a)) for a,(low,high) in zip(arms, ranges))
    return replace(new, arms=arms, arm_rate=arm_rate)
