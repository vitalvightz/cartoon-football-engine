"""Arm swing, balancing arms and the shoulders they hang from."""
import math
from utils import mix
from .maths import _between
from .anatomy import (
    ARM_SPHERE, ELBOW_FLEXION, FOREARM, LAYOUT_SHOULDER, SHOULDER, SHOULDER_ABDUCTION, SHOULDER_FLEXION, SHOULDER_JOINT, UPPER_ARM)
from .limbs import hip_angles, solve_limb, trunk_axis
from .shape import ELBOW_HANGS, OUT_FRONT
from .stride import BRAKING_LEAN, RUNNING_LEAN, _on_the_spot, _running, gait_timing

def shoulder_joint(zones, side, height):
    """Where the arm of a body not yet given its bones hangs from: above the
    layout's shoulder sphere along the trunk's own axis (so trunk lean
    carries it) and, like the thighs, further in."""
    top = next(z.centre for z in zones if z.zone == side+'_arm')
    chest = [z.centre for z in zones if z.zone == 'chest']; apart = math.dist(*chest)
    inward = ((b-a)/apart*(1 if side == 'left' else -1) for a,b in zip(*chest))
    return tuple(c+(SHOULDER-ARM_SPHERE)*height*u+(LAYOUT_SHOULDER-SHOULDER_JOINT)*height*i for c,u,i in zip(top, trunk_axis(zones), inward))


def _swung(forward, lower, opposite, shoulder, side, swing, up, upper, zones):
    """(elbow, wrist) as the arm swings, the hand no further in than the trunk lets it."""
    angle, elbow_angle, width, spread, fore_spread = swing[side]
    along = sum(a*b for a,b in zip(forward, up))
    ahead = tuple(f-along*u for f,u in zip((*forward[:2], 0.), up))
    size = math.hypot(*ahead)
    ahead = tuple(v/size for v in ahead)
    # Square to the trunk however it leans, or the arm would change length.
    aside_of = tuple(opposite*(up[k-2]*ahead[k-1]-up[k-1]*ahead[k-2]) for k in range(3))
    def direction(a):
        return tuple(math.sin(a)*f-math.cos(a)*u for f,u in zip(ahead, up))
    elbow = tuple(s+upper*(math.cos(spread)*d+math.sin(spread)*o)
                  for s,d,o in zip(shoulder, direction(angle), aside_of))
    # A forearm carried forward turns in towards the midline by the
    # arm width; hanging, it stays by the side.
    inward = tuple(-v for v in aside_of)
    reach = tuple(math.cos(fore_spread)*d+math.sin(fore_spread)*o for d,o in zip(direction(angle+elbow_angle), aside_of))
    trunk = [z for z in zones if z.zone in ('torso', 'chest')]
    def hand_at(turn_in):
        d = tuple(math.cos(turn_in)*r+math.sin(turn_in)*i for r,i in zip(reach, inward))
        size = math.hypot(*d)
        return tuple(e+lower*v/size for e,v in zip(elbow, d))
    def clear(point):
        return all(math.dist(point, z.centre) > z.radius for z in trunk)
    turn_in = width*max(0., math.sin(angle+elbow_angle))
    wrist = hand_at(turn_in)
    if turn_in and not clear(wrist):
        # The hand comes in only as far as the trunk lets it.
        low, high = 0., turn_in
        for _ in range(14):
            mid = (low+high)/2
            low, high = (mid, high) if clear(hand_at(mid)) else (low, mid)
        wrist = hand_at(low)
    return elbow, wrist


def _reaching(elbow, forward, outward, reached, shoulder, towards, wrist):
    """(elbow, wrist) once each bone has turned its share of the way to a reach."""
    # Each bone turns from where it is carried to where the reach has it.
    point, share, *folded = reached
    # Reaching out, the elbow hangs below the arm, a little out and
    # back. That turns evenly with the arm wherever it reaches, all but
    # up behind the back, where no arm goes.
    out_front, hangs = (OUT_FRONT, ELBOW_HANGS)
    axis = tuple(q-p for p,q in zip(shoulder, point)); size = max(1e-9, math.hypot(*axis))
    axis = tuple(v/size for v in axis)
    first, pole = (tuple(a*f+b*o+c*u for f,o,u in zip((*forward[:2], 0.), outward, (0., 0., 1.))) for a,b,c in (out_front, hangs))
    across = sum(p*v for p,v in zip(pole, first)); pole = tuple(p-across*v for p,v in zip(pole, first))
    carry = sum(p*a for p,a in zip(pole, axis))/max(1e-3, 1+sum(v*a for v,a in zip(first, axis)))
    there = towards(point, tuple(p-carry*(v+a) for p,v,a in zip(pole, first, axis)))
    if folded:
        (bar_elbow, bar_wrist), bar = folded
        bent = tuple(s+v for s,v in zip(shoulder, _between((shoulder, shoulder), there[0], bar_elbow, bar)))
        there = bent, tuple(e+v for e,v in zip(bent, _between((there[0], bar_elbow), there[1], bar_wrist, bar)))
    bent = tuple(s+v for s,v in zip(shoulder, _between((shoulder, shoulder), elbow, there[0], share)))
    wrist = tuple(e+v for e,v in zip(bent, _between((elbow, there[0]), wrist, there[1], share)))
    elbow = bent
    return elbow, wrist


def _moved_aside(allowed, aside, elbow, forward, lower, outward, shoulder, side, upper, wrist):
    """(elbow, wrist) with the hand pushed out of the way of something, as far as the arm lets it."""
    # The elbow keeps to its side of the arm as the hand is moved: its
    # plane turns evenly with the line from shoulder to hand.
    def line(point):
        away = tuple(p-s for p,s in zip(point, shoulder)); size = max(1e-9, math.hypot(*away))
        return tuple(v/size for v in away)
    before = line(wrist)
    held = tuple(e-s for e,s in zip(elbow, shoulder)); along = sum(h*b for h,b in zip(held, before))
    held = tuple(h-along*b for h,b in zip(held, before))
    # A straight arm has no side for its elbow yet: pushed, it bends to hang.
    hang = tuple(ELBOW_HANGS[0]*f+ELBOW_HANGS[1]*o+ELBOW_HANGS[2]*u for f,o,u in zip((*forward[:2], 0.), outward, (0., 0., 1.)))
    along = sum(h*b for h,b in zip(hang, before)); much = min(.1, math.hypot(*aside[side]))
    held = tuple(h+much*(v-along*b) for h,v,b in zip(held, hang, before))
    def given(share):
        to = tuple(w+share*v for w,v in zip(wrist, aside[side])); after = line(to)
        carry = sum(h*a for h,a in zip(held, after))/max(1e-3, 1+sum(b*a for b,a in zip(before, after)))
        return solve_limb(shoulder, to, tuple(h-carry*(b+a) for h,b,a in zip(held, before, after)), upper, lower, max_bend=ELBOW_FLEXION)
    low, high = 0., 1.
    if allowed(given(1.)[0]): low = 1.
    else:
        for _ in range(12):
            mid = (low+high)/2
            low, high = (mid, high) if allowed(given(mid)[0]) else (low, mid)
    elbow, wrist = given(low)
    return elbow, wrist


def connected_arms(zones, forward, swing=None, reaching=None, aside=None):
    """Repose existing arm spheres from shoulder, elbow and hand targets.

    ``swing`` maps a side to (shoulder, elbow) angles of a gait's arm swing:
    the upper arm turns forward from hanging along the trunk by the first,
    the forearm further forward by the second; the elbow points back.
    ``reaching`` maps a side to (hand target, share of the way there), and as a
    forearm bar also to its (elbow, wrist) and how far it is folded into it.
    ``aside`` maps a side to how far something in the way moves the hand;
    the elbow bends, and the shoulder turns, as far as they need to.
    """
    from utils import replace
    out = list(zones)
    for side in ('left', 'right'):
        indices = [i for i,z in enumerate(zones) if z.zone == side+'_arm']
        hand = next(i for i,z in enumerate(zones) if z.zone == side+'_hand')
        height = zones[hand].radius/.04
        up = trunk_axis(zones)
        shoulder = shoulder_joint(zones, side, height)
        # Transport the resting elbow plane to the wrist direction. Projecting
        # a fixed pole onto that direction flips the elbow when they coincide.
        # The forward/down reach plane keeps the wrist away from both the
        # shoulder origin and the antipode of the resting arm.
        lateral = (-forward[1], forward[0], 0.)
        opposite = 1. if side == 'left' else -1.
        rest_delta = tuple(b-a for a,b in zip(shoulder, zones[indices[2]].centre))
        rest_length = math.hypot(*rest_delta)
        rest = tuple(v/rest_length for v in rest_delta)
        normal = tuple(f+.35*d for f,d in zip((*forward[:2],0.), rest))
        normal_length = math.hypot(*normal)
        normal = tuple(v/normal_length for v in normal)
        delta = tuple(b-a for a,b in zip(shoulder, zones[hand].centre))
        forward_depth = sum(a*b for a,b in zip(delta,normal))
        correction = max(0., .015*height-forward_depth)
        delta = tuple(a+correction*b for a,b in zip(delta,normal))
        distance = math.hypot(*delta)
        axis = tuple(v/distance for v in delta)
        outward = tuple(opposite*v for v in lateral)
        rest_projection = sum(a*b for a,b in zip(rest,outward))
        pole = tuple(a-rest_projection*b for a,b in zip(outward,rest))
        carry = sum(a*b for a,b in zip(pole,axis))/(1+sum(a*b for a,b in zip(rest,axis)))
        bend = tuple(p-carry*(a+b) for p,a,b in zip(pole,rest,axis))
        target = tuple(a+b for a,b in zip(shoulder,delta))
        upper, lower = UPPER_ARM*height, FOREARM*height
        if swing and side in swing:
            elbow, wrist = _swung(forward, lower, opposite, shoulder, side, swing, up, upper, zones)
        carried = (elbow, wrist) if swing and side in swing else None
        reached = reaching.get(side) if reaching else None
        def allowed(elbow):
            flexion, abduction = hip_angles(shoulder, elbow, forward, side)
            return SHOULDER_FLEXION[0] <= flexion <= SHOULDER_FLEXION[1] and abduction >= SHOULDER_ABDUCTION
        def towards(target, bend=bend):
            elbow, wrist = solve_limb(shoulder, target, bend, upper, lower, max_bend=ELBOW_FLEXION)
            if allowed(elbow): return elbow, wrist
            # Past its shoulder's range the whole arm turns back to the edge of it.
            (least, most), (flexion, abduction) = SHOULDER_FLEXION, hip_angles(shoulder, elbow, forward, side)
            middling = (least+most)/2
            flexion = max(least, min(most, middling+math.remainder(flexion-middling, math.tau)))
            abduction = max(SHOULDER_ABDUCTION, abduction)
            was = tuple((e-s)/upper for e,s in zip(elbow, shoulder))
            edge = tuple(math.cos(abduction)*math.sin(flexion)*f+math.sin(abduction)*o+math.cos(abduction)*math.cos(flexion)*d
                         for f,o,d in zip((*forward[:2], 0.), outward, (0., 0., -1.)))
            fore = tuple(w-e for w,e in zip(wrist, elbow))
            both = tuple(a+b for a,b in zip(was, edge))
            back, on = sum(v*b for v,b in zip(fore, both))/max(1e-9, sum(b*b for b in both)/2), 2*sum(v*a for v,a in zip(fore, was))
            elbow = tuple(s+upper*e for s,e in zip(shoulder, edge))
            return elbow, tuple(k+v-back*b+on*e for k,v,b,e in zip(elbow, fore, both, edge))
        elbow, wrist = carried or towards(target)
        if reached:
            elbow, wrist = _reaching(elbow, forward, outward, reached, shoulder, towards, wrist)
        if aside and side in aside:
            elbow, wrist = _moved_aside(allowed, aside, elbow, forward, lower, outward, shoulder, side, upper, wrist)
        out[indices[1]] = replace(zones[indices[1]], centre=tuple((a+b)/2 for a,b in zip(shoulder,elbow)))
        out[indices[2]] = replace(zones[indices[2]], centre=tuple((a+b)/2 for a,b in zip(elbow,wrist)))
        out[hand] = replace(zones[hand], centre=wrist)
    return tuple(out)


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
    speed = math.hypot(*gait.velocity)
    ahead = math.tan(gait.lean[0]-_running(speed, height, gait.style)*RUNNING_LEAN)
    across = -math.tan(gait.lean[1])              # towards the body's left
    limit = math.tan(math.radians(25))
    # Turning on the spot, they fly out with the turn.
    round_ = _on_the_spot(speed)*gait.spin/FULL_SPIN
    turning = min(1., max(abs(across)/limit, abs(round_)))
    stopping = min(1., max(0., -ahead)/math.tan(-BRAKING_LEAN))
    # Braking, the arm ahead comes out further than the one behind (estimate).
    ahead_l, ahead_r = (gait.arms or _arm_angles(gait, height))[:2]
    split = .5*max(-1., min(1., (ahead_l-ahead_r)/(2*RUN_SWING)))
    outside, inside = turning, .4*turning
    left, right = (inside, outside) if across+limit*round_ > 0 else (outside, inside)
    scale = BALANCE_ARM*gait.style.arm_balance
    return (scale*min(1., max(left, .6*stopping*(1+split))), scale*min(1., max(right, .6*stopping*(1-split))))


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


def arm_swing(gait, height):
    """Each arm as the gait carries it: shoulder and elbow angles forward, how
    far the hand turns in, how far upper arm and forearm go out to the side."""
    left, right, elbow, other_elbow = gait.arms or _arm_angles(gait, height)
    width = gait.style.arm_width
    out_left, out_right = balance_arms(gait, height)
    size = bent = 0.
    if any(gait.thrown):
        away, near, forward = THROWN_ARMS
        ahead, across, round_ = gait.thrown; style = gait.style
        lift, higher, bend, before = gait.air or (style.air_lift, style.air_uneven, style.air_bend, style.air_ahead)
        air = (0., 0., ARMS_BACK) if ahead < 0 else (lift, lift,
                                                       before+AIR_SWING*max(-1., min(1., (gait.rise[1] if gait.rise else 0.)/AIR_SPEED)))
        size = min(1., math.hypot(ahead, across))
        away, near, _ = ((1-gait.aloft)*a+gait.aloft*b for a,b in zip(THROWN_ARMS, air))
        # 1: thrown to its left, or its right arm ahead.
        right_share = (1-max(-1., min(1., (across+round_)/(math.hypot(*gait.thrown)))))/2
        out_left = max(out_left, size*(away+right_share*(near-away)))
        out_right = max(out_right, size*(near+right_share*(away-near)))
        if ahead > 0:
            uneven = size*gait.aloft*higher/2; out_left += uneven; out_right -= uneven
        both = gait.aloft*size*(.5+.5*abs(ahead)); over = max(0., -ahead)
        left, right = (max(SHOULDER_FLEXION[0], a+both*(air[2]-a)+THROWN_ARMS[2]*(1-gait.aloft)*max(-1., min(1., over+turned)))
                       for a,turned in ((left, round_), (right, -round_)))
        bent = gait.aloft*(ahead > 0)       # in a jump the elbows stay bent, the forearms in front
        # Thrown out, an arm straightens as far as it goes.
        elbow, other_elbow = (e+size*(bent*(bend-e)-(1-bent)*.6*min(1., 2*share)*e)
                              for e,share in ((elbow, 1-right_share), (other_elbow, right_share)))
    # Held out, the forearm goes with the upper arm rather than hang from it.
    return {'left': (left, elbow, width*(1-size), gait.style.shoulder_width+out_left, (1-size*bent)*out_left),
            'right': (right, other_elbow, width*(1-size), gait.style.shoulder_width+out_right, (1-size*bent)*out_right)}


def _arm_angles(gait, height):
    """(left shoulder, right shoulder, left elbow, right elbow) for the gait's
    speed, push and phase."""
    speed = math.hypot(*gait.velocity)
    _, period, duty = gait_timing(speed, height, gait.style)
    flight = period/2-duty*period
    running = min(1., flight/(.2*period/2)) if speed and flight > 0 else 0.
    # The arms answer the turn the legs' push gives the body (Hinrichs 1987), so
    # a hard push ahead takes a runner's arms however slow it still is. (Braced
    # against another body, or going sideways, it has them for that.)
    if gait.means and gait.aim is not None and not any(gait.brace):
        running = max(running, min(1., (gait.means[0]*math.cos(gait.aim)+gait.means[1]*math.sin(gait.aim))/RUN_PUSH))
    walk = WALK_SWING*min(1.5, speed/1.4)
    run = RUN_SWING+(SPRINT_SWING-RUN_SWING)*min(1., max(0., (speed-3.)/6.))
    style = gait.style
    swing = (walk+running*(run-walk))*style.arm_swing
    elbow = style.walk_elbow+running*(style.run_elbow-style.walk_elbow)
    # One arm swings less than the other by the asymmetry index; together
    # they keep the style's mean swing.
    lean = style.arm_asymmetry
    mean = 1-abs(lean)/2
    left, right = (1. if lean >= 0 else 1+lean)/mean, (1. if lean <= 0 else 1-lean)/mean
    # Neither arm swings back past the shoulder's 60° of extension (AAOS);
    # a wide swing is held there with its left-right balance kept.
    swing *= min(1., -SHOULDER_FLEXION[0]/(swing*max(left, right) or 1.))
    back = math.cos(2*math.pi*gait.phase)
    return (-swing*left*back, swing*right*math.cos(2*math.pi*(gait.phase+style.arm_phase)),
            max(0., min(ELBOW_FLEXION, elbow+style.elbow_difference/2)),
            max(0., min(ELBOW_FLEXION, elbow-style.elbow_difference/2)))
