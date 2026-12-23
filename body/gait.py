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
    braking, contact_share, gait_timing, heading_style, push, touchdown_share)
from .style import Foot
from .arms import _arm_angles
from .trunk import (
    CHEST_TIME, Gait, LEAN_STIFFNESS, LEAN_TIME, TRUNK_LEAD, _hip, _hip_rise, current_pelvis, pelvis_turn, set_for, trunk_lean, trunk_tilt)
from .steps import SIDES, _foot_offset, _rate, jumping, landing_point
from .stance import _pitches, _top, roll_ankle, stance_leg, stance_pitch, toe_off_thigh
from .swing import foot_point, turn_ahead, within_reach
from .rise import _foot_path, leg_room, pelvis_drop, rising_speed, stays_down, step_rise, touchdown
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
    if now is None:
        return target, speed
    before = phase-beat*dt
    rate = rate or swing(before)
    settled = [_settle(a-t, v-u, dt) for a,t,v,u in zip(now, angles(before), rate, swing(before))]
    return (tuple(t+e for t,(e,_) in zip(target, settled)),
            tuple(u+e for u,(_,e) in zip(speed, settled)))


def _carried(gait, facing, height):
    """(x, y) of the centre of mass from the body's position: the trunk
    carries it over its lean."""
    ahead, right = trunk_tilt(gait)
    return tuple(TRUNK_BALANCE*height*(math.sin(ahead)*f-math.sin(right)*l) for f,l in zip(*_frame(facing)))


def footing(gait, direction, position, facing, height, centre=None):
    """The push over g the planted feet can meet a fall along ``direction``
    (unit x, y) with: the ground's force passes from under a sole through the
    centre of mass (from ``position``, if known), so it slants only as far as
    a sole reaches past that."""
    return max(0., *(foothold(gait, side, direction, position, facing, height, centre) for side, _ in SIDES))


def foothold(gait, side, direction, position, facing, height, centre=None, out=1.):
    """``footing`` of one foot; below 0 it stands on the wrong side to help.
    ``out`` is how far out under its sole it presses, 0 to 1: at its edge."""
    foot = getattr(gait, side)
    if foot.lift is not None:
        return -math.inf
    centre = centre or _carried(gait, facing, height)
    toe, _ = _frame(facing if foot.yaw is None else foot.yaw)
    along = sum(t*d for t,d in zip(toe, direction))
    sole = height*math.hypot((.75 if along > 0 else .25)*FOOT*along, FOOT*BALL_BREADTH/2*math.sqrt(max(0., 1-along*along)))
    reach = sum((a-p-c)*d for a,p,c,d in zip(foot.anchor, position, centre, direction))+sole
    # From lower hips the same feet push at a flatter angle.
    return (reach-(1-out)*sole)/(HIP*height+(gait.rise[0] if gait.rise is not None else 0.))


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
    edge, ankle = (foothold(gait, side, direction, position, facing, height, centre, out) for out in (1., 0.))
    if min(grip, edge+flatter) <= 0: return 0.
    forward, left = _frame(facing)
    drop = -gait.rise[0] if gait.rise is not None else 0.
    high = HIP*height-drop
    pelvis = current_pelvis(gait, math.hypot(*velocity), height)
    hip = (*_hip(side, position, facing, height, pelvis), high+BOOT_SOLE+_hip_rise(side, pelvis, height))
    foot = gait_foot(gait, side, position, velocity, facing, height, None, drop)[0]
    at = (hip, *solve_leg(hip, foot, ankle_height(height), THIGH*height, SHIN*height, (*forward, 0.), side, tilt=pelvis[1]))
    centre = centre or _carried(gait, facing, height)
    along, across = (sum(d*a for d,a in zip(direction, axis)) for axis in (forward, left))
    # Slowing the body, its muscles are stretched as they pull.
    holds = strength*(STRETCHED if direction[0]*velocity[0]+direction[1]*velocity[1] < 0 else 1.)/GRAVITY
    # Of each joint: how far short of the centre of mass it is, its height, and the turning it takes per metre.
    joints = [(sum(d*(p+c-q) for d,p,c,q in zip(direction, position, centre, joint)), joint[2],
               math.hypot(along/fore, across/(aside+KNEE_LIGAMENTS*(name == 'knee')))/holds)
              for joint, (name, (fore, aside)) in zip(at, JOINT_HOLD.items())]
    most = 0.
    for out in SOLE_SPOTS:
        reach = ankle+out*(edge-ankle)
        flattest = min(grip, reach+flatter)
        for steeper in SLANTS:
            push = steeper*flattest
            if push*load <= most: break
            worst = max(abs(short+reach*high-push*z)*turning for short, z, turning in joints)
            most = max(most, push*min(load, 1/worst) if worst else push*load)
    return most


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


class GaitTick:
    """One tick of a gait: what step_gait knows of the body, and the gait as it takes shape."""

    def __init__(self, gait, position, velocity, facing, height, start, end, brace, posture, upset, pressed, startled, slow, heading, turning, floats, pace, wants, moves_to):
        self.gait = gait
        self.position = position
        self.velocity = velocity
        self.facing = facing
        self.height = height
        self.start = start
        self.end = end
        self.brace = brace
        self.posture = posture
        self.upset = upset
        self.pressed = pressed
        self.startled = startled
        self.slow = slow
        self.heading = heading
        self.turning = turning
        self.floats = floats
        self.pace = pace
        self.wants = wants
        self.moves_to = moves_to
        self.shifts = None
        if heading is None: self.heading = facing
        self.dt = end-start
        self.was = gait

    def settle_aim(self):
        """A foot in the air comes round to a new aim smoothly."""
        # With a foot in the air, that one comes round to a new aim smoothly.
        settling = self.gait.aim is not None and any(f.lift is not None for f in (self.gait.left, self.gait.right))
        aim, aim_rate = _settle(math.remainder(self.gait.aim-self.heading, math.tau), self.gait.aim_rate, self.dt, SWING_CORRECTION) if settling else (0., 0.)
        self.gait = replace(self.gait, aim=self.heading+aim, aim_rate=aim_rate)

    def behind_end(self, side):
        # What a turn adds to a contact, or takes from it, is behind the body.
        return self.behind_limit+(contact_share(self.gait, side, self.velocity, self.facing, self.height)-1)*CONTACT_LENGTH*HIP*self.height*self.gait.style.reach

    def used(self, side, foot):
        # How far behind its hip a foot is along the travel, m.
        hip = tuple(p+o for p,o in zip(self.position, _foot_offset(side, self.facing, self.height, self.velocity)))
        return -sum((a-h)*v for a,h,v in zip(foot.anchor, hip, self.velocity))/self.speed if self.speed else 0.

    def read_stride(self):
        """The stride its speed asks for."""
        # A foot's stance ends where the phase passes the duty factor, which a
        # speeding-up body shortens as it goes: each end of the tick has its own.
        self.duty_before = gait_timing(math.hypot(*self.gait.velocity), self.height, self.gait.style)[2]
        self.gait = replace(self.gait, style=heading_style(self.gait.style, self.velocity, self.facing))
        self.speed = math.hypot(*self.velocity)
        _, self.period, self.duty = gait_timing(self.speed, self.height, self.gait.style)
        self.behind_limit = CONTACT_LENGTH*HIP*self.height*self.gait.style.reach*(1-touchdown_share(self.speed, self.height, self.gait.style))

    def set_pace(self):
        """How fast its phase runs on, and the longest its swings may take."""
        down = [side for side,_ in SIDES if getattr(self.gait, side).lift is None]
        ahead, across = (sum(v*x for v,x in zip(self.velocity, axis))/self.speed if self.speed else 0. for axis in _frame(self.facing))
        # (Slower than its legs swing, a hurried body has gone less than a whole
        # contact by the next step, and they have that much less far to come.)
        rescue = self.slow*(math.hypot(RESCUE_SWING[0]*ahead, RESCUE_SWING[1]*across) or RESCUE_SWING[1])
        quick = min(MAX_SWING, max(rescue, self.duty*self.period*self.speed/LEG_SPEED*min(1., self.speed/LEG_SPEED) if self.speed else 0.))
        # So does one that brakes: its next foot is wanted ahead of it at once.
        slowing = braking(set_for(self.gait, self.velocity, self.facing, self.height), self.velocity, self.facing, self.height, self.gait.style)
        longest = MAX_SWING+max(self.upset, slowing)*(quick-MAX_SWING)
        # Turning on the spot, it steps round as fast as it steps aside.
        hurry = _on_the_spot(self.speed**2)*min(1., max(self.behind_turn(self.gait.left), self.behind_turn(self.gait.right))/HIP_ROTATION)
        longest += hurry*(min(longest, self.slow*RESCUE_SWING[1])-longest)
        self.gait = replace(self.gait, swing=self.gait.swing+(longest-self.gait.swing)*(1. if len(down) == 2 else 1-math.exp(-SWING_CORRECTION/2*self.dt)))
        if len(down) == 1 and self.speed and self.duty >= .5:
            # A walker brings its next foot down, if it can, by the time the one
            # it stands on is as far behind it as it can push from.
            foot = self.gait.right if down[0] == 'left' else self.gait.left
            due = max(self.dt, (self.behind_limit-self.used(down[0], getattr(self.gait, down[0])))/self.speed)
            if foot.land > self.gait.phase:
                self.gait = replace(self.gait, swing=min(self.gait.swing, max(quick, (foot.land-foot.lift)/(foot.land-self.gait.phase)*due)))
        self.rate = self.pace*_rate(self.gait, self.speed, self.height)
        if self.upset and len(down) == 1 and rescue:
            # However short its steps, a leg saving it comes through no sooner.
            foot = self.gait.right if down[0] == 'left' else self.gait.left
            self.rate = min(self.rate, (foot.land-foot.lift)/rescue)
        if len(down) == 1 and self.duty < .5:
            # Braking, it stays on its foot for as long as that can push it back.
            side = down[0]; foot = getattr(self.gait, side)
            left = (dict(SIDES)[side]+contact_share(self.gait, side, self.velocity, self.facing, self.height)*self.duty-self.gait.phase) % 1
            stays = stays_down(self.gait, side, (self.behind_end(side)-self.used(side, foot))/self.speed, left/self.rate, slowing, self.position, self.velocity, self.facing, self.height)
            if slowing and left < self.duty: self.rate = left/max(self.dt, stays)
        if self.dt <= .25:
            self.rate = landing_rate(self.gait, self.position, self.velocity, self.facing, self.height, self.rate, self.dt)
            # However it is hurried, no leg comes through faster than legs can.
            for side,_ in SIDES:
                foot = getattr(self.gait, side)
                if foot.lift is None or not quick: continue
                least = quick
                if self.upset and self.speed:
                    # (Sent further than a stride takes it, it has that much more to come.)
                    s = min(1., max(0., (self.gait.phase-foot.lift)/(foot.land-foot.lift)))
                    at, to = (foot_point(self.gait, side, self.position, self.velocity, self.facing, self.height, 0.),
                              landing_point(self.gait, side, self.position, self.velocity, self.facing, self.height, 0.))
                    least = max(quick, math.dist(at[:2], to)/max(.2, 1-s*s*(3-2*s))/LEG_SPEED)
                self.rate = min(self.rate, max(1/self.period if self.speed else 0., (foot.land-foot.lift)/least))
        # With both feet down it stays as it stands until it knows.
        # So it does while it dips to spring off them, and as it drives off both.
        self.springing = self.gait.hop is not None and len(self.gait.hop) == 2 and not _running(self.speed, self.height, self.gait.style)
        self.startled = (self.startled or self.springing and (self.speed <= WALKS_IN or self.gait.rise[2] > 1)) and len(down) == 2
        self.phase = self.gait.phase+(0. if self.startled else self.rate*self.dt)

    def plan_push(self):
        """The push it means to give shapes its next steps, as soon as a step can change."""
        if self.wants is None: return
        now = self.gait.means or push(self.gait.lean, self.facing, self.speed, self.height, self.gait.style)
        goal = tuple(a/GRAVITY for a in self.wants)
        # (Standing on both feet it has no leg on its way to turn aside.)
        swings = any(getattr(self.gait, side).lift is not None for side,_ in SIDES)
        off, rate = zip(*(_settle(a-b, r, self.dt, SWING_CORRECTION) if swings else (0., 0.) for a,b,r in zip(now, goal, self.gait.means_rate)))
        self.gait = replace(self.gait, means=tuple(b+e for b,e in zip(goal, off)), means_rate=rate)

    def behind_turn(self, foot):
        # How far a boot is from the heading its body is turning to.
        return 0. if foot.yaw is None else abs(math.remainder(self.heading-foot.yaw, math.tau))

    def land_feet(self):
        """Bring the feet in the air on, and put down those whose phase has come."""
        self.risen = self.gait.rise
        if self.risen is not None:
            # Where the body's own vertical motion has carried the hips by now.
            self.gait = replace(self.gait, rise=(self.risen[0]+self.risen[1]*self.dt, *self.risen[1:]))
        self.feet = {}
        for side, at in SIDES:
            foot = getattr(self.gait, side)
            if any(foot.astray) or any(foot.astray_rate):
                off, moving = zip(*(_settle(o, r, self.dt, SWING_CORRECTION) for o,r in zip(foot.astray, foot.astray_rate)))
                foot = replace(foot, astray=off, astray_rate=moving)
                self.gait = replace(self.gait, **{side: foot})
            if foot.lift is not None and (foot.caught is not None or self.gait.hop):
                # Held up by what stopped it, or left behind in a long flight, it
                # comes along once its leg is straight.
                at, _, high = _foot_path(self.gait, side, self.position, self.velocity, self.facing, self.height, self.end)
                drop = pelvis_drop(self.gait, self.position, self.velocity, self.facing, self.height, self.end)
                to = (within_reach(self.gait, side, tuple(at), self.position, self.velocity, self.facing, self.height, drop+high) if foot.caught is not None
                      else hung(self.gait, side, at, high, self.position, self.velocity, self.facing, self.height, self.end, drop))
                self.gait = moved(self.gait, side, at, to)
                foot = getattr(self.gait, side)
            if foot.lift is not None and self.phase >= foot.land and self.gait.rise is not None and (
                    self.springing and self.speed > WALKS_IN or not meets_turf(self.gait, side, self.position, self.velocity, self.facing, self.height)):
                # A body still too high for its leg comes down first, and one
                # springing off the other foot has no use for this one yet.
                late = self.phase+self.rate*self.dt/2-foot.land
                foot = replace(foot, lift=foot.lift+late, land=foot.land+late)
            elif foot.lift is not None and self.phase >= foot.land:
                # It met the turf when its phase came round, part way through the tick.
                late = (self.phase-foot.land)/self.rate
                then = tuple(p-v*late for p,v in zip(self.position, self.velocity))
                foot = Foot(touchdown(self.gait, side, then, self.velocity, self.facing, self.height, self.end-late), yaw=self.facing+turn_ahead(self.gait, side, self.facing), landed=self.end-late)
            self.feet[side] = foot

    def holding(self, side):
        # Pressed by another body, a player keeps down the foot that holds it
        # up, whatever its rhythm or stance, until the other holds as well or
        # the body has come over it.
        size = math.hypot(*self.brace)
        if not self.pressed or size <= SET_FOR: return False
        one, other = (foothold(replace(self.gait, **self.feet), s, tuple(-b/size for b in self.brace), self.position, self.facing, self.height)
                      for s in (side, 'right' if side == 'left' else 'left'))
        return one > max(0., other)

    def drives(self, side):
        """Whether a foot that has stepped stands where it would be set down
        again: one set back to push from there does, and is not taken up."""
        foot = self.feet[side]
        return foot.landed is not None and math.dist(foot.anchor, touchdown(
            self.gait, side, self.position, self.velocity, self.facing, self.height, self.end)) < SOLE_STEP*self.height

    def misplaced(self):
        # (the planted foot furthest from where its player means it to stand
        # now, its turn), one at least half a boot from there, if any.
        if not any(self.posture) or any(foot.lift is not None for foot in self.feet.values()): return None
        # (A stance as it means it, but not quite under it, it only leans over;
        # shifting its weight to lift a foot does not change where that goes.)
        off = {side: tuple(a-t for a,t in zip(self.feet[side].anchor, touchdown(replace(self.gait, posture=self.posture), side, self.position, (0., 0.), self.facing, self.height, self.end)))
               for side, _ in SIDES}
        def away(side):
            return math.dist(off['left'], off['right'])/2
        side = max(SIDES, key=lambda s: (not self.holding(s[0]), s[0] == self.gait.shifts, math.hypot(*off[s[0]])))
        return side if away(side[0]) > SOLE_STEP*self.height and not self.holding(side[0]) else None

    def start_off(self):
        """A body moving past both its planted feet steps off with one."""
        self.stands = self.stays()
        # A runner whose hips are too low pushes for as long as its leg reaches,
        # whatever its rhythm.
        self.low = self.duty < .5 and rising_speed(self.gait, self.position, self.velocity, self.facing, self.height) not in (None, self.speed)
        # With both feet under it, it pushes off both.
        if self.speed and not self.startled and not self.stands and all(self.feet[s].lift is None and self.used(s, self.feet[s]) > 0 for s,_ in SIDES) and not (
                self.low and max(self.used(s, self.feet[s]) for s,_ in SIDES) < self.behind_limit):
            # Gait initiation: a body moving past both planted feet steps off
            # with the foot whose turn comes first; the rhythm starts there. Going
            # sideways that is the lead foot: closing the other would trip it.
            forward, left = _frame(self.facing)
            # (Pressed or knocked, it goes where that takes it.)
            going = tuple(v+a*self.gait.swing for v,a in zip(self.velocity, not self.pressed and self.wants or (0., 0.)))
            ahead, across = (sum(v*x for v,x in zip(going, axis)) for axis in (forward, left))
            lead = ('left' if across > 0 else 'right') if abs(across) > abs(ahead) else None
            # A foot the body has all but left behind goes before one just landed,
            # and one that holds off a push last.
            spent = lambda s: max(self.behind_limit, self.used(s[0], self.feet[s[0]]))
            side, at = self.misplaced() or min(SIDES, key=lambda s: (-spent(s), s[0] != lead, self.feet[s[0]].landed or 0., (s[1]+self.duty-self.phase) % 1))
            if self.used(side, self.feet[side]) < self.behind_limit and self.drives(side): return
            self.phase = at+self.duty+math.floor(self.phase-at-self.duty)
            self.feet[side] = Foot(self.feet[side].anchor, self.phase, at+math.ceil(self.phase-at), self.feet[side].yaw)

    def lift_feet(self):
        """Lift the feet whose stance ends, by the rhythm or because the leg reaches no further."""
        self.running = _running(self.speed, self.height, self.gait.style)
        for side, at in SIDES:
            foot = self.feet[side]
            other = self.feet['right' if side == 'left' else 'left']
            if foot.lift is None and self.speed and not self.stands:
                # Walking (a foot down for over half the stride) never leaves the
                # ground with both feet on its own rhythm; running has a flight phase.
                share = contact_share(self.gait, side, self.velocity, self.facing, self.height)
                ends = (not self.startled and math.floor(self.gait.phase-at-share*self.duty_before) < math.floor(self.phase-at-share*self.duty)
                        and (self.duty < .5 or other.lift is None)
                        and not (self.duty >= .5 and self.holding(side)) and not self.low)
                behind = self.used(side, foot)
                if ends:
                    foot = Foot(foot.anchor, self.phase, at+math.ceil(self.phase-at), foot.yaw)
                # How far behind along the travel: a curve's feet land wide of
                # the body, and that sideways offset is not contact used up. A
                # walker's last foot stays down: it settles onto that leg.
                elif not self.startled and behind > 0 and (other.lift is None or self.running) and (behind > self.behind_end(side) and not (other.lift is None and self.drives(side))
                                 or self.overextended(Gait(self.phase, self.feet['left'], self.feet['right'], self.gait.velocity, self.gait.lean, style=self.gait.style, pelvis=self.gait.pelvis, rise=self.gait.rise, brace=self.gait.brace, means=self.gait.means), side)):
                    if other.lift is None:
                        # The body outran the stride (a start, turn or speed-up):
                        # the rhythm restarts from this step, as a person's does.
                        self.phase = at+self.duty+math.floor(self.phase-at-self.duty)
                        foot = Foot(foot.anchor, self.phase, at+math.ceil(self.phase-at), foot.yaw)
                    else:
                        foot = Foot(foot.anchor, self.phase, at+math.ceil(self.phase+(1-self.duty)/2-at), foot.yaw)
            self.feet[side] = foot

    def overextended(self, now, side):
        # A planted foot the hip can no longer reach behind it without
        # extending past its range pushes off (toe-off), as a person's does.
        pelvis = current_pelvis(now, self.speed, self.height)
        hip = (*_hip(side, self.position, self.facing, self.height, pelvis), HIP*self.height+BOOT_SOLE+_hip_rise(side, pelvis, self.height)
               -pelvis_drop(now, self.position, self.velocity, self.facing, self.height, self.end))
        foot = getattr(now, side)
        yaw = foot.yaw if foot.yaw is not None else self.facing
        pitch = stance_pitch(hip, foot.anchor, yaw, self.height, side, leg=stance_leg(self.speed, self.height, now.style))
        ankle = roll_ankle(foot.anchor, yaw, min(pitch, foot.heel) if foot.heel else pitch, self.height, side)
        # Toe-off: a foot stays down while, rolled as far onto its ball as
        # the ankle allows, the leg can keep it with the thigh extended no
        # further than this speed's push-off (the knee wherever the leg's
        # geometry puts it: rolling the heel up lets it bend). Once the
        # other foot bears weight (walking's double support) the push-off
        # is over: the foot rolls through pre-swing until its rhythm lifts
        # it, bounded only by the hip's range.
        other = now.right if side == 'left' else now.left
        limit = toe_off_thigh(self.speed)*self.behind_end(side)/self.behind_limit if other.lift is not None else -HIP_FLEXION[0]
        upper, lower = THIGH*self.height, SHIN*self.height
        forward = (*_frame(self.facing)[0], 0.)
        def extension(pitch):
            at = roll_ankle(foot.anchor, yaw, pitch, self.height, side)
            knee, _ = solve_limb(hip, at, forward, upper, lower, max_bend=KNEE_FLEXION)
            return -hip_angles(hip, knee, forward, side, pelvis[1])[0]
        if min(map(extension, _pitches(hip, foot.anchor, yaw, self.height))) > limit:
            return True
        # Alone on the turf, a foot leaves once the leg, rolled onto the ball
        # (a runner's still bent at push-off, a walker's out straight), no
        # longer reaches it from where the body's rise carries the hip. A
        # curve's outside foot, set wide of its hip, runs out sooner.
        # Only a runner's rising body leaves it: a walker settles onto that leg.
        if other.lift is not None and self.running and (now.rise is None or now.rise[1] > 0):
            straight = upper+lower
            leg = straight+self.running*(stance_leg(self.speed, self.height, now.style)-straight)
            if _top(hip, foot.anchor, yaw, self.height, side, leg=leg) < hip[2]-1e-9:
                return True
        # Sideways too: a foot the leg can no longer reach in a hard turn or
        # shuffle leaves the turf rather than being dragged along it, but a
        # walker settles onto the one leg that holds the body.
        if other.lift is not None and not self.running:
            return False
        # It is over by the next tick.
        left = _frame(self.facing)[1]
        drift = sum(v*l for v,l in zip(self.velocity, left))*self.dt
        hip = (hip[0]+drift*left[0], hip[1]+drift*left[1], hip[2])
        _, reach = solve_leg(hip, ankle, ankle_height(self.height), upper, lower, forward, side, knee_way(forward, (math.cos(yaw), math.sin(yaw))), pelvis[1])
        return math.dist(reach, ankle) > 1e-3

    def spring_off(self):
        """Leave the turf with the feet a jump has used up."""
        spent = [self.gait.rise[0] > leg_room(replace(self.gait, **self.feet), side, self.position, self.velocity, self.facing, self.height)-.005
                 for side, foot in self.feet.items() if foot.lift is None] if self.springing and self.risen is not None else []
        side, at = max(SIDES, key=lambda s: self.used(s[0], self.feet[s[0]]))
        if len(spent) == 2 and self.speed > WALKS_IN:
            if spent[side == 'right']: self.feet[side] = Foot(self.feet[side].anchor, self.phase, at+math.ceil(self.phase+1e-9-at), self.feet[side].yaw)
        elif spent and (self.risen[1] >= self.gait.hop[0]-1e-6 or self.risen[1] > self.gait.hop[0]/2 and any(spent)):
            # Sprung off, it leaves the turf with every foot.
            for side, at in SIDES:
                if self.feet[side].lift is None: self.feet[side] = Foot(self.feet[side].anchor, self.phase, at+math.ceil(self.phase+1e-9-at), self.feet[side].yaw)

    def turn_round(self):
        """Step round, one foot at a time, to a heading too far for planted boots."""
        # A body steps round to a heading its hips would be turned to with a
        # planted boot (AAOS: 45° each way; past half that, standing), one foot at
        # a time: the one further behind, or on the side it turns to.
        if all(foot.lift is None for foot in self.feet.values()):
            inner = 'left' if math.remainder(self.heading-self.facing, math.tau) > 0 else 'right'
            side, at = max(SIDES, key=lambda s: self.behind_turn(self.feet[s[0]])+math.radians(5)*(s[0] == inner))
            if self.behind_turn(self.feet[side]) > HIP_ROTATION*(1-_on_the_spot(self.speed)/2):
                self.feet[side] = Foot(self.feet[side].anchor, self.phase, at+math.ceil(self.phase+1e-9-at), self.feet[side].yaw)

    def step_into_place(self):
        """Standing, set a foot where its player means it to be, or to give or meet a push."""
        # Standing, it sets a foot where its player means it to be, or where
        # another body's push will be met from.
        step = self.misplaced() if self.speed < 1. and not self.startled else None
        # (Its own push it steps for only if the feet it stands on cannot give it.)
        push = max(self.brace, () if self.gives(self.gait.means) else self.gait.means, key=lambda p: math.hypot(*p))
        if step is None and not self.startled and math.hypot(*push) > SET_FOR and self.speed < 1. and all(f.lift is None for f in self.feet.values()):
            def nearer(side):
                to = landing_point(replace(self.gait, brace=self.brace), side, self.position, self.velocity, self.facing, self.height, 0.)
                return -sum((t-a)*b for t,a,b in zip(to, self.feet[side].anchor, push))/math.hypot(*push)
            side = max(SIDES, key=lambda s: (not self.holding(s[0]), nearer(s[0])))
            step = side if nearer(side[0]) > SOLE_STEP*self.height and not self.holding(side[0]) else None
        if step and self.upset < 1 and not self.over('right' if step[0] == 'left' else 'left'):
            self.shifts = step[0]
        elif step:
            side, at = step
            self.feet[side] = Foot(self.feet[side].anchor, self.phase, at+math.ceil(self.phase+1e-9-at), self.feet[side].yaw)

    def gives(self, push):
        """Whether the feet it stands on can give that push (x, y, over g)."""
        size = math.hypot(*push) if push else 0.
        return not size or footing(replace(self.gait, **self.feet), tuple(-p/size for p in push), self.position, self.facing, self.height) >= size

    def stays(self):
        """Whether it stands on both feet and its speed does not carry it off them
        (XcoM), slow as it is or slowing as hard as it means to."""
        if self.moves_to is None or self.pressed or not self.speed or any(f.lift is not None for f in self.feet.values()): return False
        # (On a foot further back than a stride leaves it, its legs only slide apart; one out to its side holds.)
        forward, _ = _frame(self.facing)
        if any(sum((p-a)*f for p,a,f in zip(self.position, foot.anchor, forward)) > self.behind_end(side) and not self.drives(side) for side, foot in self.feet.items()): return False
        way = tuple(v/self.speed for v in self.velocity)
        if self.speed >= WALKS_IN and not (sum(w*a for w,a in zip(way, self.wants or (0., 0.))) < 0 and self.gives(self.gait.means)): return False
        return footing(replace(self.gait, **self.feet), way, self.position, self.facing, self.height, self.moves_to) > 0

    def over(self, side):
        """Whether what carries it on takes it over that planted foot, to stand on it alone."""
        aside = tuple(a-b for a,b in zip(self.feet['right' if side == 'left' else 'left'].anchor, self.feet[side].anchor)); wide = math.hypot(*aside)
        return self.moves_to is None or not wide or foothold(replace(self.gait, **self.feet), side, tuple(a/wide for a in aside), self.position, self.facing, self.height, self.moves_to) >= 0

    def settle_trunk(self):
        """Lean, chest, pelvis and posture follow; makes the new gait."""
        # The trunk lines up with the push of the ground, whose sideways part went
        # with how hard the feet pressed on it (movement.step_player_si); in the
        # air there is no push to line up with.
        load = 1. if self.risen is None else self.risen[2]
        target = self.gait.lean
        if load:
            acceleration = tuple((v-u)/self.dt/load for u,v in zip(self.gait.velocity, self.velocity))
            target = trunk_lean(self.velocity, acceleration, self.facing, self.height, self.gait.style)
        settled = [_settle(a-b, v, self.dt) for a,b,v in zip(self.gait.lean, target, self.gait.lean_rate)]
        # In the air both hold.
        aims = [target[1] if load else a for a in self.gait.chest[:2]]
        (hips, hips_rate), (chest, chest_rate) = (_settle(a-b, v, self.dt, 2.146/time)
                                                  for a,b,v,time in zip(self.gait.chest, aims, self.gait.chest[2:], (LEAN_TIME, CHEST_TIME)))
        lean = tuple(b+e for b,(e,_) in zip(target, settled))
        lean_rate = tuple(e for _,e in settled)
        # Its feet go to meet another body's push no sooner than its trunk does.
        met = [_settle(a-b, v, self.dt) for a,b,v in zip(self.gait.brace, self.brace, self.gait.brace_rate)]
        held = [_settle(a-b, v, self.dt) for a,b,v in zip(self.gait.posture, self.posture, self.gait.posture_rate)]
        # Its trunk leads a turn no further than to where that ends.
        most = abs(math.remainder(self.heading-self.facing, math.tau))/TRUNK_LEAD
        self.turning = max(-most, min(most, self.turning))
        spin, spin_rate = _settle(self.gait.spin-self.turning, self.gait.spin_rate, self.dt)
        # The pelvis keeps the rhythm too, but has inertia.
        self.beat = 1/self.period if self.speed else 0.
        pelvis, pelvis_rate = _keep_rhythm(lambda p: pelvis_turn(p, self.speed, self.height, self.gait.style), self.phase, self.beat, self.gait.pelvis, self.gait.pelvis_rate, self.dt)
        self.new = Gait(self.phase, self.feet['left'], self.feet['right'], tuple(self.velocity), lean, None, self.gait.style, pelvis, lean_rate, self.gait.rise, pelvis_rate, means=self.gait.means, means_rate=self.gait.means_rate, shifts=self.shifts,
                   brace=tuple(b+e for b,(e,_) in zip(self.brace, met)), brace_rate=tuple(e for _,e in met),
                   posture=tuple(b+e for b,(e,_) in zip(self.posture, held)), posture_rate=tuple(e for _,e in held), swing=self.gait.swing, hop=self.gait.hop,
                   guard=self.gait.guard, guard_rate=self.gait.guard_rate,
                   aim=self.gait.aim, aim_rate=self.gait.aim_rate, spin=self.turning+spin, spin_rate=spin_rate,
                   chest=(aims[0]+hips, aims[1]+chest, hips_rate, chest_rate))

    def follow_jump(self):
        """Remember a jump until it lands."""
        if self.gait.hop and self.gait.rise is not None:
            flying = all(foot.lift is not None for foot in self.feet.values())
            if len(self.gait.hop) > 2: self.new = replace(self.new, hop=self.gait.hop if flying else None)
            elif flying: self.new = replace(self.new, hop=(*self.gait.hop, self.end) if self.gait.rise[1] > .1 else None)

    def keep_pitch(self):
        """A foot leaves or meets the turf at the pitch it had."""
        for side, _ in SIDES:
            if (getattr(self.was, side).lift is None) != (self.feet[side].lift is None):
                # It leaves or meets the turf at the pitch it had.
                _, pitch, bend = gait_foot(self.was, side, tuple(p-v*self.dt for p,v in zip(self.position, self.velocity)), self.was.velocity, self.facing, self.height, self.start,
                                           pelvis_drop(self.was, self.position, self.was.velocity, self.facing, self.height, self.start))
                anchor = self.feet[side].anchor
                if self.feet[side].lift is not None:
                    # One the body has left out of reach has come along with its leg.
                    anchor = left_at(self.was, side, tuple(p-v*self.dt for p,v in zip(self.position, self.velocity)), self.was.velocity, self.facing, self.height, self.start)
                self.new = replace(self.new, **{side: replace(self.feet[side], pitch=pitch, bend=bend, anchor=anchor)})
                # A foot that was about to push off, left to stand alone, rolls flat again.
                other = 'right' if side == 'left' else 'left'
                if self.feet[side].lift is not None and self.feet[other].lift is None and _pre_swing(self.was, other, self.was.velocity, self.height, self.start):
                    pitch = gait_foot(self.was, other, tuple(p-v*self.dt for p,v in zip(self.position, self.velocity)), self.was.velocity, self.facing, self.height, self.start,
                                      pelvis_drop(self.was, self.position, self.was.velocity, self.facing, self.height, self.start))[1]
                    self.new = replace(self.new, **{other: replace(self.feet[other], pitch=pitch, eased=self.end)})
        if self.risen is not None:
            if any((getattr(self.gait, s).lift is None) != (self.feet[s].lift is None) for s,_ in SIDES):
                # Another leg now sets the height to aim for: that is a new aim,
                # not a movement of the old one to be followed at its speed.
                self.risen = (*self.risen[:3], None)
            self.new = replace(self.new, rise=step_rise(self.new, self.risen, self.position, self.velocity, self.facing, self.height, self.end, self.dt, self.floats))

    def keep_place(self):
        """A swinging foot stays where it was as its aim changes."""
        for side, other in (('left', 'right'), ('right', 'left')):
            # Its aim changes as a jump begins, and as the other foot leaves or meets
            # the turf: a swinging foot is still where it was.
            if getattr(self.was, side).lift is not None and getattr(self.new, side).lift is not None and (
                    jumping(self.new) and not jumping(self.was) or (getattr(self.was, other).lift is None) != (getattr(self.new, other).lift is None)):
                before = replace(self.new, hop=None if jumping(self.new) and not jumping(self.was) else self.new.hop, **{other: getattr(self.was, other)})
                at, to = (_foot_path(g, side, self.position, self.velocity, self.facing, self.height, self.end, True)[0] for g in (self.new, before))
                self.new = moved(self.new, side, at, to)

    def swing_arms(self):
        """The arms keep the rhythm, within the range of shoulder and elbow."""
        self.arms, self.arm_rate = _keep_rhythm(lambda p: _arm_angles(replace(self.new, phase=p), self.height), self.phase, self.beat, self.gait.arms, self.gait.arm_rate, self.dt)
        # The shoulder and elbow stop at their range.
        ranges = (SHOULDER_FLEXION, SHOULDER_FLEXION, (0., ELBOW_FLEXION), (0., ELBOW_FLEXION))
        self.arms = tuple(max(low, min(high, a)) for a,(low,high) in zip(self.arms, ranges))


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
    tick = GaitTick(gait, position, velocity, facing, height, start, end, brace, posture, upset, pressed, startled, slow, heading, turning, floats, pace, wants, moves_to)
    tick.settle_aim()
    tick.read_stride()
    tick.set_pace()
    tick.plan_push()
    # Over a long prediction the history is unknown: use the steady gait.
    if tick.dt > .25:
        return replace(steady_gait(position, velocity, facing, height, tick.phase, end, tick.gait.style), posture=posture)
    tick.land_feet()
    tick.start_off()
    tick.lift_feet()
    tick.spring_off()
    tick.turn_round()
    tick.step_into_place()
    tick.settle_trunk()
    tick.follow_jump()
    tick.keep_pitch()
    tick.keep_place()
    tick.new = hold_heels(tick.new, position, velocity, facing, height, end, tick.dt)
    tick.swing_arms()
    return replace(tick.new, arms=tick.arms, arm_rate=tick.arm_rate)
