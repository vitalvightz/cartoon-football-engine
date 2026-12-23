"""How the body rises and drops through a step."""
import ctypes
import functools
import math
import struct
from utils import GRAVITY, load_c, replace
from .maths import SOFT_DROP, _frame, _smooth, _soft_max
from .anatomy import BOOT_SOLE, HIP, SHIN, THIGH
from .boots import ankle_height, boot_parts
from .stride import CONTACT_LENGTH, WALKS_IN, _on_the_spot, _running, braking, contact_share, gait_timing, placement, touchdown_share
from .trunk import _hip, _hip_rise, current_pelvis, pelvis_lean, pelvis_turn
from .steps import LOWEST_HIPS, SIDES, _foot_offset, _rate, jumping, landing_point, leaned, own_side
from .stance import HEEL_RISE, _top, push_off_behind, roll_ankle, stance_leg
from .springs import JUMP_TUCK, LEG_FORCE, SPRINGS, SPRING_DIP, hop_share, hop_times, spring_drive
from .swing import foot_point, foot_yaw, within_reach

def touchdown(gait, side, position, velocity, facing, height, time, remaining=0.):
    """Where a foot landing in ``remaining`` seconds meets the turf: its
    landing point, or as far towards it as the leg then reaches from the hip
    (a runner's body is in flight and cannot drop to meet a far landing)."""
    drop = pelvis_drop(gait, position, velocity, facing, height, time)
    if remaining:
        position = tuple(p+v*remaining for p,v in zip(position, velocity))
        if gait.rise is not None and gait.left.lift is not None and gait.right.lift is not None:
            drop -= gait.rise[1]*remaining-GRAVITY*remaining*remaining/2
        else:
            # Its push carries a runner to the height it lands at.
            running = _running(math.hypot(*velocity), height, gait.style)
            if running:
                level = running_level(gait, position, velocity, facing, height, braking(gait.lean, velocity, facing, height, gait.style),
                                      stance_leg(math.hypot(*velocity), height, gait.style))
                drop += running*(level-drop)
    return within_reach(gait, side, landing_point(gait, side, position, velocity, facing, height, 0.), position, velocity, facing, height, drop)


def _foot_path(gait, side, position, velocity, facing, height, time, reachable=False):
    # (turf point under the ankle, boot heading, height above the turf).
    foot = getattr(gait, side)
    yaw = foot_yaw(gait, side, facing)
    if foot.lift is None:
        return foot.anchor, yaw, 0.
    x, y, z = foot_point(gait, side, position, velocity, facing, height, 0., time)
    s = (gait.phase-foot.lift)/(foot.land-foot.lift)
    if reachable and s > .5 and not jumping(gait):
        # Over the second half of the swing the foot heads for where it will
        # meet the turf (touchdown), which the body may not let it reach as
        # far as planned, so it lands where it was going.
        w = _smooth((s-.5)/.5)
        rate = _rate(gait, math.hypot(*velocity), height, side)
        left = max(0., foot.land-gait.phase)/rate if rate else 0.
        aim = touchdown(gait, side, position, velocity, facing, height, time, left)
        then = tuple(p+v*left for p,v in zip(position, velocity))
        # (How far it has been thrown off is on top of that, as in foot_point.)
        plan = tuple(p-o for p,o in zip(landing_point(gait, side, then, velocity, facing, height, 0.), foot.astray))
        plan = tuple(p+o for p,o in zip(own_side(plan, side, then, velocity, facing, height, leaned(gait, velocity, facing, height)), foot.astray))
        x, y = (p+w*(a-q) for p,a,q in zip((x, y), aim, plan))
    times = hop_times(gait, position, velocity, facing, height, time)
    if times and foot.caught is None:
        # Over something they come up as high as it takes, in a jump as far under the hips.
        z += max(0., (gait.hop[1] or gait.rise[0]+JUMP_TUCK*height)-z)*hop_share(*times)
    return (x, y), yaw, z


# A boot landing on its heel is flat about this many seconds later (the
# first 8% of a walking stride, Perry & Burnfield; a fifth of a run's contact).
FOOT_FLAT = .05


def bounce(gait, speed, height):
    """How far running lowers the pelvis below its height at mid-flight.

    Morin et al. (2005) sine-wave spring-mass model with this gait's contact
    and flight times: ballistic in the air, a half-sine ground force in stance.
    It gives about 7 cm of vertical travel jogging and 4 cm sprinting.
    """
    _, period, duty = gait_timing(speed, height, gait.style)
    contact, flight = duty*period, period/2-duty*period
    if not speed or flight <= 0:
        return 0.
    since = min((gait.phase-at) % 1 for _,at in SIDES)*period    # since touchdown
    g = GRAVITY
    if since < contact:
        w = math.pi/contact
        peak = g*math.pi/2*(flight/contact+1)                       # Fmax/m
        z = -g*flight/2*since+peak/w*(since-math.sin(w*since)/w)-g*since*since/2
        return g*flight*flight/8-z
    since -= contact+flight/2
    return g*since*since/2


# Walking moves the body from one leg to the other without a jolt: vertical
# velocity of the centre of mass changes smoothly (it is redirected through
# double support). The pelvis eases down to where the next foot will land
# over the second half of its swing, and after contact the knee flexes in
# the loading response (0-12% of the stride, Perry & Burnfield) to hold it
# there briefly instead of bouncing straight back up.
LOADING_RESPONSE = .12
DESCENT = .4                     # swing share after which the body eases down


def _walking_transfer(gait, position, velocity, facing, height, period, leg, time=None):
    """(loading hold, landing descent): least pelvis drops for a smooth
    weight transfer between walking legs. The hold is never below a
    planted leg's own need; the descent starts from nothing."""
    standing = HIP*height+BOOT_SOLE
    speed = math.hypot(*velocity)
    hold = descent = 0.
    for side, at in SIDES:
        foot = getattr(gait, side)
        if foot.lift is not None:
            s = (gait.phase-foot.lift)/(foot.land-foot.lift)
            weight = _smooth((s-DESCENT)/(1-DESCENT))
            if not weight:
                continue
            ahead = (foot.land-gait.phase)*period
            land_phase = foot.land
        else:
            # Only a landing the gait saw loads the leg (a rephased stride's
            # phase says nothing about when a long-planted foot came down).
            ahead = -(time-foot.landed) if time is not None and foot.landed is not None else -math.inf
            weight = 1-_smooth(-ahead/(LOADING_RESPONSE*period))
            if not weight:
                ahead = 0.
            land_phase = gait.phase+ahead/period
        # The hip where the body is when this foot meets the turf.
        then = tuple(p+v*ahead for p,v in zip(position, velocity))
        point = (landing_point(gait, side, then, velocity, facing, height, 0.)
                 if foot.lift is not None else foot.anchor)
        yaw = foot.yaw if foot.yaw is not None else facing
        # The pelvis at that moment, still lagging a rephased stride as it does now.
        pelvis = tuple(a+c-n for a,c,n in zip(pelvis_turn(land_phase, speed, height, gait.style),
                                              current_pelvis(gait, speed, height),
                                              pelvis_turn(gait.phase, speed, height, gait.style)))
        top = _top(_hip(side, then, facing, height, pelvis), point, yaw, height, side, leg=leg)
        need = standing+_hip_rise(side, pelvis, height)-top
        if foot.lift is None:
            # The loading response eases into the leg's own reach, not past it.
            pelvis = current_pelvis(gait, speed, height)
            now = standing+_hip_rise(side, pelvis, height)-_top(_hip(side, position, facing, height, pelvis), point, yaw, height, side, leg=leg)
            hold = max(hold, now+weight*max(0., need-now))
        else:
            descent = max(descent, weight*need)
    return hold, descent


def contact_travel(gait, velocity, facing, height, slowing, leg):
    """(x, y) from the hip to where a running foot lands and pushes off."""
    speed = math.hypot(*velocity)
    unit = tuple(v/speed for v in velocity)
    # Steps shorten moving sideways or backwards, but a braking or cutting
    # body still sinks as far as for its full contact (the penultimate-step
    # lowering). A foot lifts once the hip extends past its range behind it
    # (``overextended``), so it never pushes off further back; by then the
    # boot has rolled onto its ball and carried the ankle forward over it.
    contact = CONTACT_LENGTH*HIP*height*(gait.style.reach+slowing*(1-gait.style.reach))
    share = touchdown_share(speed, height, gait.style)
    rolled = roll_ankle((0., 0.), 0., -HEEL_RISE, height, 'left')[0]
    behind = min(contact*(1-share), push_off_behind(speed, height, leg)+rolled)
    # The foot lands shifted by the body's push (``placement``): braking feet
    # reach ahead and a curve's stay outside it all through the contact.
    shift = placement(gait.lean, facing, velocity, height, gait.style, gait.brace, gait.rise)
    along = sum(s*u for s,u in zip(shift, unit))
    return (tuple(contact*share*u+s for u,s in zip(unit, shift)),
            tuple(s-(along+behind)*u for u,s in zip(unit, shift)))


def running_level(gait, position, velocity, facing, height, slowing, leg):
    """Pelvis drop low enough to land where the gait puts a foot ahead of
    the hip and to push off where it leaves it behind."""
    if _C and not math.isnan(level := _C[0](gait_numbers(gait, position, velocity, facing, height), slowing, leg)): return level
    speed = math.hypot(*velocity)
    if not speed:
        return 0.
    _, _, duty = gait_timing(speed, height, gait.style)
    land, leave = contact_travel(gait, velocity, facing, height, slowing, leg)
    line, lean = leaned(gait, velocity, facing, height), pelvis_lean(gait, speed, height)
    level = 0.
    for side, at in SIDES:
        base = tuple(p+o for p,o in zip(position, _foot_offset(side, facing, height, velocity)))
        # Touchdown, then push-off a duty factor of the stride later.
        for reach, phase in ((land, at), (leave, at+duty)):
            turn, tilt = pelvis_turn(phase, speed, height, gait.style)
            pelvis = turn, tilt+lean
            hip = _hip(side, position, facing, height, pelvis)
            anchor = own_side(tuple(h+r for h,r in zip(base, reach)), side, position, velocity, facing, height, line)
            level = max(level, HIP*height+BOOT_SOLE+_hip_rise(side, pelvis, height)-_top(hip, anchor, facing, height, side, leg=leg))
    return min(LOWEST_HIPS*height, level)


def rising_speed(gait, position, velocity, facing, height):
    """The fastest a runner whose hips are too low can go and still bring them
    up over its next step, or None if they are not too low.

    The faster it runs the shorter each foot is down, so the harder it pushes
    only to stay up; what is left of LEG_FORCE raises it. After a trip people
    push themselves back up over the next steps (Pijnappels et al. 2004;
    Debelle et al. 2020).
    """
    speed = math.hypot(*velocity)
    if gait.rise is None or gait.hop or not speed: return None
    def step(v):
        _, period, duty = gait_timing(v, height, gait.style)
        return period/2, duty*period
    time, contact = step(speed)
    if contact >= time: return None
    # Every step the hips also dip a little as the leg takes the landing.
    dip = GRAVITY*(time-contact)/2*contact/2
    if -gait.rise[0]-dip <= 0: return None      # (no lower than running at its highest)
    if _C and not math.isnan(able := _C[1](gait_numbers(gait, position, velocity, facing, height))): return None if able < 0 else able
    leg = stance_leg(speed, height, gait.style)
    level = running_level(gait, position, velocity, facing, height, braking(gait.lean, velocity, facing, height, gait.style), leg)
    low = -gait.rise[0]-level-dip
    if low <= 0: return None
    while speed > 0:
        time, contact = step(speed)
        # A contact's force is near a half sine: its peak is pi/2 of its mean.
        if contact >= time or math.pi/2*time/contact*(1+2*low/(GRAVITY*time*time)) <= LEG_FORCE: return speed
        speed -= .1
    return None


# How fast a walker's legs take up a change of the height they aim for: the
# critically damped rate that gives a 1.4 m/s walk its measured 4.5-5 cm of
# travel and 25° of loading-response knee flexion.
VAULT_RATE = 10.5
# A walk raises and lowers the pelvis at up to about .5 m/s (5 cm twice a
# stride). A height that changes faster is a new aim, taken up at VAULT_RATE.
VAULT_SPEED = .5


def pelvis_drop(gait, position, velocity, facing, height, time):
    """How far the pelvis is below standing now."""
    return -gait.rise[0] if gait.rise is not None else stance_drop(gait, position, velocity, facing, height, time)


def _push_off_force(z, v, elapsed, left, z1, v1):
    """Leg force per mass now that carries the pelvis from (z, v) to (z1, v1)
    in ``left`` seconds, ``elapsed`` into the contact (at any height if z1 is None).

    The force of a running contact is close to a half sine (Morin et al.
    2005); a second sine, skewing it early or late, lets it also end at the
    wanted height. In a steady run the second is nearly nothing.
    """
    contact = elapsed+left
    s, pi = elapsed/contact, math.pi
    gain = (v1-v+GRAVITY*left)/contact
    lift = 0. if z1 is None else (z1-z-v*left+GRAVITY*left*left/2)/(contact*contact)
    # Remaining impulse of each sine, and the height it still gives.
    a0, b0 = (1+math.cos(pi*s))/pi, (math.cos(2*pi*s)-1)/(2*pi)
    a1 = (1-s)*math.cos(pi*s)/pi+math.sin(pi*s)/pi**2
    b1 = (1-s)*math.cos(2*pi*s)/(2*pi)+math.sin(2*pi*s)/(4*pi**2)
    det = a0*b1-a1*b0
    # Late in the contact only the push-off speed can still be set.
    skew = (a0*lift-a1*gain)/det*(1-_smooth((s-.4)/.3)) if s < .7 and z1 is not None else 0.
    return (gain-b0*skew)/a0*math.sin(pi*s)+skew*math.sin(2*pi*s)


def stance_left(gait, velocity, position, facing, height):
    """Seconds until the foot a runner stands on leaves the turf, or None."""
    down = [(side, at) for side, at in SIDES if getattr(gait, side).lift is None]
    speed = math.hypot(*velocity)
    if len(down) != 1 or not speed or not _running(speed, height, gait.style): return None
    side, at = down[0]
    _, period, duty = gait_timing(speed, height, gait.style)
    hip = tuple(p+o for p,o in zip(position, _foot_offset(side, facing, height, velocity)))
    back = -sum((a-h)*u for a,h,u in zip(getattr(gait, side).anchor, hip, velocity))/speed
    behind = CONTACT_LENGTH*HIP*height*gait.style.reach*(1-touchdown_share(speed, height, gait.style))
    share = contact_share(gait, side, velocity, facing, height)
    behind += (share-1)*CONTACT_LENGTH*HIP*height*gait.style.reach
    return max(0., min((behind-back)/speed, ((at+share*duty-gait.phase) % 1)*period))


def leg_room(gait, side, position, velocity, facing, height):
    """The highest pelvis (as Gait.rise) that planted leg holds up, on its toes."""
    pelvis, foot = current_pelvis(gait, math.hypot(*velocity), height), getattr(gait, side)
    return (_top(_hip(side, position, facing, height, pelvis), foot.anchor, facing if foot.yaw is None else foot.yaw, height, side)
            -_hip_rise(side, pelvis, height)-HIP*height-BOOT_SOLE)


def step_rise(gait, rise, position, velocity, facing, height, time, dt, floats=0.):
    """Advance the body's vertical state over the tick ending now.

    With no foot down the body is a projectile. With one down, the legs push
    (never pull, and no harder than they can): a runner to leave the ground
    in time for the next foot's landing, a walker to vault over the stance
    leg. The ground force is therefore whatever the motion took.
    """
    z, v, was, aim = rise
    if _C:
        out = ctypes.create_string_buffer(32)
        if _C[3](gait_numbers(gait, position, velocity, facing, height), _FOUR.pack(z, v, was, math.nan if aim is None else aim), time, dt, floats, out):
            z, v, force, target = _FOUR.unpack(out.raw)
            return z, v, force, None if math.isnan(target) else target
    planted = [(side, at) for side, at in SIDES if getattr(gait, side).lift is None]
    if not planted:
        return z+v*dt-GRAVITY*dt*dt/2, v-GRAVITY*dt, 0., None
    speed = math.hypot(*velocity)
    _, period, duty = gait_timing(speed, height, gait.style)
    running = _smooth((period/2-duty*period)/(.2*period/2)) if speed else 0.
    force, target = 0., None
    if running < 1:
        target = -stance_drop(gait, position, velocity, facing, height, time, False)
        rate = v if aim is None else max(-VAULT_SPEED, min(VAULT_SPEED, (target-aim)/dt))
        walking = GRAVITY+VAULT_RATE*(VAULT_RATE*(target-z)+2*(rate-v))
        # A walker does not push itself off the ground: gravity can still stop
        # its rise before a leg it stands on, which its travel may be
        # leaving behind, is straight.
        for side, _ in planted:
            left = leg_room(gait, side, tuple(p+u*dt for p,u in zip(position, velocity)), velocity, facing, height)-z
            closing = min(0., left-(leg_room(gait, side, position, velocity, facing, height)-z))/dt
            walking = min(walking, GRAVITY+(closing+math.sqrt(2*GRAVITY*max(0., left))-v)/dt)
        if gait.hop and len(gait.hop) == 2:
            # Springing, it dips until its drive just straightens its legs as
            # it reaches the speed it leaves with, however it was moving: a
            # leg already straight has nothing to push with.
            # A walker springs off its front leg; the one it is leaving behind goes as it runs out.
            ahead = lambda s: sum(a*v for a,v in zip(getattr(gait, s[0]).anchor, velocity))
            pushing = [max(planted, key=ahead)] if speed > WALKS_IN else planted
            space = min(leg_room(gait, side, position, velocity, facing, height) for side, _ in pushing)-z
            # (On its toes it is that much higher already as it leaves.)
            up, most = math.sqrt(max(1., gait.hop[0]**2-2*GRAVITY*max(0., space+z))), spring_drive(gait.hop[0], len(pushing), height, speed)
            needs = (up*up-v*v)/2/space if space > 0 else math.inf
            # (Once it drives, it drives on, however its leg comes to stand.)
            drives = needs <= 1.1*most or v > .8*up or was > 1.5 and v > 0 or z < -SPRING_DIP*height
            walking = GRAVITY+(min(needs, 1.5*most, (up-v)/dt) if drives else -SPRINGS[0]*GRAVITY)
        force += (1-running)*walking
    if running:
        leg = stance_leg(speed, height, gait.style)
        slowing = braking(gait.lean, velocity, facing, height, gait.style)
        ahead, behind = (abs(sum(r*u for r,u in zip(reach, velocity)))/speed
                         for reach in contact_travel(gait, velocity, facing, height, slowing, leg))
        low = rising_speed(replace(gait, rise=rise), position, velocity, facing, height) not in (None, speed)
        def left(side, at):
            foot = getattr(gait, side)
            hip = tuple(p+o for p,o in zip(position, _foot_offset(side, facing, height, velocity)))
            back = -sum((a-h)*u for a,h,u in zip(foot.anchor, hip, velocity))/speed
            share = contact_share(gait, side, velocity, facing, height)
            far = behind+(share-1)*(ahead+behind)
            return max(1/240, (far-back)/speed if low else min((far-back)/speed, ((at+share*duty-gait.phase) % 1)*period))
        side, at = max(planted, key=lambda s: left(*s))
        remaining = left(side, at)
        foot, other = getattr(gait, side), gait.right if side == 'left' else gait.left
        elapsed = time-foot.landed if foot.landed is not None else (ahead+behind)/speed-remaining
        elapsed = min((ahead+behind)/speed, max(dt/2, elapsed))
        flight = min(MAX_FLIGHT, max(0., (other.land-gait.phase)*period-remaining)) if other.lift is not None else 0.
        usual = (.5-duty)*period
        if low and other.lift is None: flight = min(MAX_FLIGHT, usual)
        if floats: flight = min(MAX_FLIGHT, max(.03, flight+floats))
        level = -running_level(gait, position, velocity, facing, height, slowing, leg)
        off = max(GRAVITY*flight/2, gait.hop[0] if gait.hop and len(gait.hop) == 2 else 0.)
        # Hopping, its leg straightens as hard as it can, wherever that takes it.
        push = _push_off_force(z, v, elapsed, remaining, None if gait.hop and len(gait.hop) == 2 else level, off)
        # Rising from a crouch, as in braking, it keeps weight on the foot
        # rather than springing up and floating to its height: over the
        # take-off speed, it rises only as fast as a walker's legs would
        # take up that change of height at the most (VAULT_RATE).
        # Knocked low, a runner may push off as fast as brings it back to its
        # height by the next landing.
        fastest = off+max(0., level-z)*(max(VAULT_RATE/math.e, 1/max(usual, flight)) if low else VAULT_RATE/math.e)
        force += running*min(push, GRAVITY+(fastest-v)/dt)
    force = max(0., min(LEG_FORCE*GRAVITY*len(planted), force))
    a = force-GRAVITY
    return z+v*dt+a*dt*dt/2, v+a*dt, force/GRAVITY, target


# Runners stay in the air about .12 s a step, jogging to sprinting (Weyand et
# al. 2000); no stride is planned around a longer flight than this.
MAX_FLIGHT = .2


def stance_drop(gait, position, velocity, facing, height, time, bouncing=True):
    """How far the pelvis sits below standing in boots.

    Walking forwards vaults over the planted leg; running, and moving
    sideways or backwards, holds a level low enough for the feet to land and
    push off where the gait puts them (running bounces on it). Either way
    the legs always reach their feet, which roll on heel and ball. This is
    where a steady rhythm carries the pelvis; the moving body's own height is
    ``Gait.rise``, which only its legs' push and gravity change (step_rise).
    Without ``bouncing`` it leaves out the running bounce, which those give.
    """
    if _C and not math.isnan(drop := _C[2](gait_numbers(gait, position, velocity, facing, height), math.nan if time is None else time, bouncing)): return drop
    standing = HIP*height+BOOT_SOLE
    speed = math.hypot(*velocity)
    _, period, duty = gait_timing(speed, height, gait.style)
    flight = period/2-duty*period
    # Running takes over from walking within about a step (flight time grows
    # from nothing to a fifth of the step), easing in and out so the pelvis
    # height has no kink at the change.
    running = _smooth(flight/(.2*period/2)) if speed and flight > 0 else 0.
    # Shuffling sideways or backpedalling, athletes stay low and level in an
    # athletic stance rather than vaulting over each step; the share grows as
    # the travel turns away from straight ahead (and from 1 m/s, below which
    # the direction is noise). A braking body stays low until it has stopped.
    slowing = braking(gait.lean, velocity, facing, height, gait.style)
    level_share = running
    if speed:
        forward, _ = _frame(facing)
        ahead = max(0., sum(v*f for v,f in zip(velocity, forward))/speed)
        level_share = max(running, min(1., speed)*max(slowing, _smooth(1-ahead)))
    leg = stance_leg(speed, height, gait.style)
    pelvis = current_pelvis(gait, speed, height)
    drop = 0.
    for side, _ in SIDES:
        point, yaw, lift = _foot_path(gait, side, position, velocity, facing, height, time)
        hip = _hip(side, position, facing, height, pelvis)
        # A swinging foot behind the hip hangs from a folding knee (the heel
        # rises towards the buttock): only the leg's full length bounds it.
        trailing = (getattr(gait, side).lift is not None
                    and sum((p-h)*v for p,h,v in zip(point, hip, velocity)) < 0)
        top = _top(hip, point, yaw, height, side, lift, (THIGH+SHIN)*height if trailing else leg)
        if getattr(gait, side).lift is not None and _on_the_spot(speed):
            # Stepping on the spot, the hips stay as low as it takes to set it down where it goes.
            place = landing_point(gait, side, position, velocity, facing, height, 0.)
            top += _on_the_spot(speed)*min(0., _top(hip, place, yaw, height, side, leg=leg)-top)
        need = standing+_hip_rise(side, pelvis, height)-top
        # A walker's landing foot draws the body down before it touches; a
        # runner's or shuffler's swinging leg does not pull the body off its
        # level, except when braking: athletes lower the centre of mass in
        # the steps before a stop or cut (the penultimate-step strategy).
        foot = getattr(gait, side)
        if foot.lift is None:
            weight = 1.
        else:
            # A foot just off the turf lets the body rise over the first
            # third of its swing, not at once: height has no jumps.
            s = min(1., max(0., (gait.phase-foot.lift)/(foot.land-foot.lift)/.3))
            weight = max(1-level_share, slowing, 1-s*s*(3-2*s))
        drop = max(drop, weight*need)
    # A walker vaults over the stance leg: the pelvis is highest with that leg
    # upright under it, the boot flat and the swing side's hip dropped (list),
    # and rising on the toes behind only slows its fall from there (Gard &
    # Childress 2001: heel rise and the heel rocker shape the vertical path).
    middle = duty*touchdown_share(speed, height, gait.style)
    walk = (standing+_hip_rise('left', pelvis_turn(middle, speed, height, gait.style), height)
            -ankle_height(height)-leg)
    if speed and level_share < 1:
        drop = max(drop, (1-level_share)*max(_walking_transfer(gait, position, velocity, facing, height, period, leg, time)))
    level = 0.
    if level_share:
        level = running_level(gait, position, velocity, facing, height, slowing, leg)
        level = max(0., level-GRAVITY*max(0., flight)**2/8)+(running*bounce(gait, speed, height) if bouncing else 0.)
    # Where the pelvis prefers to sit (the vault or the level) is not a hard
    # limit like the legs' reach above, so the two blend and the corner where
    # they cross is rounded (never below either).
    soft = SOFT_DROP*min(1., speed)*(1-running)
    return max(gait.posture[6], _soft_max(drop, (1-level_share)*walk+level_share*level, soft))


_NUMBERS, _FOUR = struct.Struct('52d'), struct.Struct('4d')


def gait_numbers(gait, position, velocity, facing, height):
    """A gait and its body as rise.c reads them (its ``Body``)."""
    none, style, hop, stands = math.nan, gait.style, gait.hop or (), gait.posture
    def foot(f):
        return (*f.anchor, none if f.lift is None else f.lift, none if f.land is None else f.land, none if f.yaw is None else f.yaw,
                none if f.landed is None else f.landed, none if f.caught is None else f.caught, *f.astray)
    ball, heel = _rolls(height)
    return _NUMBERS.pack(gait.phase, *foot(gait.left), *foot(gait.right), *gait.lean, style.reach, style.stride, style.pelvis,
                         *(gait.pelvis or (none, none)), *gait.brace, *(gait.rise[:2] if gait.rise else (none, none)), *stands[2:],
                         gait.swing, none if gait.aim is None else gait.aim, *(none if h is None else h for h in hop), *(none,)*(3-len(hop)), len(hop),
                         *position[:2], *velocity, facing, height, *ball, *heel, ankle_height(height))


@functools.lru_cache(maxsize=256)
def _rolls(height):
    """Where a boot rolls (along it and up, from the ankle): the ball of the foot, the heel (stance.roll_ankle)."""
    parts = boot_parts(height, 'left')
    return parts[0][0][::2], parts[5][1][::2]


def _load():
    level, able, drop, rise = found = load_c(__file__, 'running_level', 'rising_speed', 'stance_drop', 'step_rise', given=['body'])
    if not level: return None
    number, whole, raw = ctypes.c_double, ctypes.c_int, ctypes.c_char_p
    level.argtypes, able.argtypes, drop.argtypes, rise.argtypes = (raw, number, number), (raw,), (raw, number, whole), (raw, raw, number, number, number, raw)
    level.restype = able.restype = drop.restype = number
    return found


# rise.c, the four above in C to the last bit; None without a C compiler.
_C = _load()
