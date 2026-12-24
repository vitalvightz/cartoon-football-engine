"""Placing arms and legs: joint solving within anatomical limits."""
import math
from .maths import _bar
from .anatomy import (
    ANKLE_DORSIFLEXION, ANKLE_PLANTARFLEXION, FOREARM, HEEL_LIFTS, HIP, HIP_ABDUCTION, HIP_FLEXION, HIP_JOINT, HIP_ROTATION,
    KNEE_FLEXION, LAYOUT_HIP, REACH_AHEAD, SHIN, THIGH, THIGH_SPHERE, TRUNK, UPPER_ARM)
from .boots import ankle_height, fit_boot, on_edge

def segment_lengths(height):
    """Reference joint-to-joint lengths in metres, not collision radii."""
    if not math.isfinite(height) or height <= 0:
        raise ValueError('Invalid stature')
    return {name: height * ratio for name, ratio in (
        ('thigh', THIGH), ('shin', SHIN), ('upper_arm', UPPER_ARM),
        ('forearm', FOREARM), ('trunk', TRUNK))}


def solve_limb(root, target, bend, upper, lower, *, min_bend=0., max_bend=math.pi):
    """Return joint and reachable endpoint; bend is a preferred world direction.

    Bend angles are measured from a straight limb. Lengths are metres.
    This is geometry only: the caller must enforce motion and contact constraints.
    """
    if not all(math.isfinite(x) for x in (*root, *target, *bend, upper, lower, min_bend, max_bend)) or not (upper > 0 and lower > 0 and 0 <= min_bend <= max_bend <= math.pi):
        raise ValueError('Invalid limb geometry')
    delta = tuple(b-a for a,b in zip(root,target))
    distance = math.hypot(*delta)
    axis = tuple(x/distance for x in delta) if distance else (0.,0.,-1.)
    def reach(angle):
        return math.sqrt(max(0., upper**2+lower**2+2*upper*lower*math.cos(angle)))
    d = min(reach(min_bend), max(reach(max_bend), distance))
    projection = sum(a*b for a,b in zip(bend,axis))
    pole = tuple(a-projection*b for a,b in zip(bend,axis))
    length = math.hypot(*pole)
    if length < 1e-12:
        fallback = min(range(3), key=lambda i: abs(axis[i]))
        pole = tuple(float(i==fallback)-axis[fallback]*a for i,a in enumerate(axis))
        length = math.hypot(*pole)
    along = (upper**2-lower**2+d*d)/(2*d) if d else 0.
    sideways = math.sqrt(max(0.,upper**2-along**2))
    joint = tuple(r+along*a+sideways*p/length for r,a,p in zip(root,axis,pole))
    end = tuple(r+d*a for r,a in zip(root,axis))
    return joint,end


def bounded_lean(lean):
    """Project trunk lean onto a coupled sagittal and lateral envelope."""
    sagittal = math.radians(45 if lean[0] >= 0 else 20)
    lateral = math.radians(25)
    scale = max(1., math.hypot(lean[0] / sagittal, lean[1] / lateral))
    return tuple(angle / scale for angle in lean)


def ankle_tilt(shin, forward, clearance, half_length, side, level=None):
    pitch = -math.atan2(sum(a*b for a,b in zip(shin, forward[:2])), shin[2])
    across = shin[1]*forward[0]-shin[0]*forward[1]
    # Off its feet (``level``: the turf's pitch to it) a shin points anywhere.
    roll = -math.atan2(across, shin[2]) if level is None else -math.asin(across/math.hypot(*shin))
    pitch += max(-ANKLE_PLANTARFLEXION, min(ANKLE_DORSIFLEXION, (level or 0.)-pitch))
    # Brockett and Chapman (2016): about 23° inversion and 12° eversion.
    sign=1 if side=='left' else -1
    roll += sign*max(math.radians(-23), min(math.radians(12), -sign*roll))
    limit = math.asin(min(1., max(0., clearance) / half_length))
    return max(-limit, min(limit, pitch)), roll


def reach_behind(depth, upper, lower, thigh=None):
    """Furthest the ankle can be behind the hip at ``depth`` below it, with
    the thigh extended by ``thigh`` (default the hip's range) and the knee
    bent as far as that depth needs."""
    thigh = -HIP_FLEXION[0] if thigh is None else thigh
    if depth > (upper+lower)*math.cos(thigh):
        # Deeper than the straight leg at that angle: the leg reaches its
        # full length before the hip's range (the knee never bends back).
        return math.sqrt(max(0., (upper+lower)**2-depth*depth))
    rest = depth-upper*math.cos(thigh)
    return upper*math.sin(thigh)+math.sqrt(max(0., lower*lower-rest*rest))


def leg_target(hip, target, floor, upper, lower, forward, tilt=0.):
    """Keep the ankle below the hip and inside the reachable ground slice, whose
    sides lean with a pelvis whose left side is ``tilt`` up."""
    x,y,z = (t-h for h,t in zip(hip,target))
    z = max(floor-hip[2], min(-.35*upper, z))
    ahead = max(-reach_behind(-z, upper, lower), min(-REACH_AHEAD*z, x*forward[0]+y*forward[1]))
    aside = math.atan(.63)
    across = max(-z*math.tan(tilt-aside), min(-z*math.tan(tilt+aside), -x*forward[1]+y*forward[0]))
    span = math.hypot(ahead, across)
    reach = math.sqrt(max(0., (upper+lower)**2-z*z))
    scale = min(1., reach/span) if span else 1.
    return (hip[0]+scale*(ahead*forward[0]-across*forward[1]),
            hip[1]+scale*(ahead*forward[1]+across*forward[0]), hip[2]+z)


def hip_angles(hip, knee, forward, side, tilt=0.):
    """(flexion, abduction) of a thigh on a pelvis whose left side is ``tilt`` up."""
    x,y,z = (b-a for a,b in zip(hip,knee))
    ahead,left=x*forward[0]+y*forward[1],y*forward[0]-x*forward[1]
    left,z=left*math.cos(tilt)+z*math.sin(tilt),z*math.cos(tilt)-left*math.sin(tilt)
    across=left*(1 if side=='left' else -1)
    return math.atan2(ahead,-z), math.atan2(across,math.hypot(ahead,z))




def solve_leg(hip, target, floor, upper, lower, forward, side, bend=None, tilt=0.):
    ankle=leg_target(hip,target,floor,upper,lower,forward,tilt)
    bend=(*(bend or forward)[:2],0.)

    def solve(at, bend=bend):
        return solve_limb(hip,at,bend,upper,lower,max_bend=KNEE_FLEXION)

    def allowed(knee):
        flex,abduction=hip_angles(hip,knee,forward,side,tilt)
        return HIP_FLEXION[0]<=flex<=HIP_FLEXION[1] and HIP_ABDUCTION[0]<=abduction<=HIP_ABDUCTION[1]

    facing,way=math.atan2(forward[1],forward[0]),math.atan2(bend[1],bend[0])
    off=math.remainder(way-facing,math.tau)
    def stands(at):
        """(knee, ankle) with the ankle ``at``, the hip turning the knee
        aside as little as its range asks; None if no turn of it does."""
        found=solve(at)
        if allowed(found[0]): return found
        def turned(by):
            return solve(at,(math.cos(way+by),math.sin(way+by),0.))
        for n in range(1,19):
            step=math.radians(5*n)
            sign=next((s for s in (1,-1) if abs(off+s*step)<=max(HIP_ROTATION,abs(off)) and allowed(turned(s*step)[0])),0)
            if not sign: continue
            low,high=step-math.radians(5),step
            for _ in range(12):
                mid=(low+high)/2
                low,high=(low,mid) if allowed(turned(sign*mid)[0]) else (mid,high)
            return turned(sign*high)

    found=stands(ankle)
    if found: return found
    # Shorten the requested excursion towards a grounded stance, as little as
    # lets the hip reach it. Re-solve both segments so a joint limit cannot
    # separate the ankle from the knee.
    rest=leg_target(hip,(hip[0],hip[1],floor),floor,upper,lower,forward,tilt)
    reach=lambda share: stands(tuple(a+share*(b-a) for a,b in zip(rest,ankle)))
    # (The first that is allowed on the way there: past it may lie more that are not.)
    low,found=next(((k/16,leg) for k in range(15,0,-1) if (leg:=reach(k/16))),(0.,solve(rest))); high=low+1/16
    for _ in range(14):
        mid=(low+high)/2; leg=reach(mid)
        if leg: low,found=mid,leg
        else: high=mid
    return found


def folded_leg(hip, target, upper, lower, forward, side):
    """(knee, ankle) of the leg of a body off its feet, as near ``target`` as
    hip and knee bend. Their angles are held within range one by one, so
    they change evenly wherever the foot is, beside or above the hip too."""
    x,y,up = (t-h for h,t in zip(hip,target))
    out = (-forward[1],forward[0]) if side=='left' else (forward[1],-forward[0])
    ahead = x*forward[0]+y*forward[1]
    away = max(-.99,min(.99,(x*out[0]+y*out[1])/(upper+lower)))
    away = max(HIP_ABDUCTION[0],min(HIP_ABDUCTION[1],math.asin(away)))
    ahead,up = ahead/math.cos(away),up/math.cos(away)
    # A foot behind the body comes no higher than the hip.
    up = min(up,max(0.,3*ahead))
    # Nearer the hip than a folded knee brings it, the leg folds under the
    # body: it is moved out to there, evenly, away from a point above the hip.
    folded = math.sqrt(upper**2+lower**2+2*upper*lower*math.cos(KNEE_FLEXION))
    if math.hypot(ahead,up)<folded:
        above = .9*folded; fall = up-above; size = ahead**2+fall**2
        out_by = (math.sqrt((above*fall)**2+size*(folded**2-above**2))-above*fall)/size
        ahead,up = out_by*ahead,above+out_by*fall
    # A leg that bears nothing never locks its knee straight.
    distance = max(1e-6,min(.995*(upper+lower),math.hypot(ahead,up)))
    # From hanging down, forward positive; a foot above the hip is behind it.
    towards = math.atan2(ahead,-up)
    if towards>math.radians(150): towards-=2*math.pi
    inside = max(-1.,min(1.,(upper**2+distance**2-lower**2)/(2*upper*distance)))
    thigh = max(HIP_FLEXION[0],min(HIP_FLEXION[1],towards+math.acos(inside)))
    # The knee bends for how near the foot is, wherever the hip lets it go.
    knee = min(KNEE_FLEXION,math.acos(max(-1.,min(1.,(distance**2-upper**2-lower**2)/(2*upper*lower)))))
    def bone(angle,length):
        flat,tall = length*math.cos(away)*math.sin(angle),length*math.cos(away)*math.cos(angle)
        return tuple(flat*f+length*math.sin(away)*o for f,o in zip(forward,out))+(-tall,)
    bent = tuple(h+v for h,v in zip(hip,bone(thigh,upper)))
    return bent,tuple(k+v for k,v in zip(bent,bone(thigh-knee,lower)))


def knee_way(forward, foot_forward):
    """Which way a knee points: over the boot, as far as the hip turns."""
    facing = math.atan2(forward[1], forward[0])
    turn = facing+max(-HIP_ROTATION, min(HIP_ROTATION, math.remainder(math.atan2(foot_forward[1], foot_forward[0])-facing, math.tau)))
    return math.cos(turn), math.sin(turn)


def connected_leg(zones, neutral, side, forward, *, ground=0., foot_forward=None, foot_pitch=None, bend=None, fallen=None, tilt=0.):
    """Pose existing leg spheres from the same hip, knee and foot target.

    ``tilt`` is how far the pelvis is up on its left, from where the hip's
    range counts. ``fallen`` is (pitch of level turf to a falling body, how far it still
    holds its foot as the gait does, how far its leg has gone loose).

    Segment lengths scale with stature; no new colliders.
    This is an experimental geometric pose, not a contact constraint.
    """
    foot, shin, thigh = (side+'_'+part for part in ('foot','shin','thigh'))
    def midpoint(items, name):
        points=[z.centre for z in items if z.zone==name]
        return tuple(sum(p[i] for p in points)/len(points) for i in range(3))
    target=midpoint(zones,foot)
    # Adult male reference segment lengths as fractions of stature.
    thighs=[z.centre for z in neutral if z.zone==thigh]
    axis=tuple((b-a)/math.dist(*thighs) for a,b in zip(*thighs))
    height=next(z.radius for z in neutral if z.zone==foot)/.04
    upper,lower=THIGH*height,SHIN*height
    hip=tuple(a+(HIP-THIGH_SPHERE)*height*b for a,b in zip(thighs[-1],axis))
    # The layout's thighs hang from the outside of the pelvis.
    inward=(LAYOUT_HIP-HIP_JOINT)*height*(1 if side=='left' else -1)
    hip=(hip[0]+inward*forward[1],hip[1]-inward*forward[0],hip[2])
    # The ankle never sinks below its standing height in a boot.
    if fallen is None or fallen[1]:
        if bend is None and foot_forward is not None:
            bend=knee_way(forward,foot_forward)
        knee,end=solve_leg(hip,target,ground+ankle_height(height),upper,lower,forward,side,bend,tilt)
    if fallen is not None:
        held,was=fallen[1],knee if fallen[1] else None
        if held: target=tuple(t+held*(e-t) for t,e in zip(target,end))
        knee,end=folded_leg(hip,target,upper,lower,forward,side)
        # Its knee goes from where the stride had it.
        if held: knee,end=solve_limb(hip,end,tuple(k-h+held*(w-k) for h,k,w in zip(hip,knee,was)),upper,lower,max_bend=KNEE_FLEXION)
    from utils import replace
    shin_axis=tuple(k-e for k,e in zip(knee,end))
    pitch,roll=ankle_tilt(shin_axis,forward,1.,1.,side,fallen[0] if fallen else None)
    if fallen is not None:
        _,held,loose=fallen
        shin_pitch=-math.atan2(sum(a*b for a,b in zip(shin_axis,forward[:2])),shin_axis[2])
        # Toes half pointed once nothing presses on the sole.
        given,_,*on_shin=foot_pitch or (pitch,0.)      # (one reaching for the ball is not on its stride)
        if on_shin: given+=shin_pitch
        pitch+=held*(given-pitch)+loose*(shin_pitch-ANKLE_PLANTARFLEXION/2-pitch)
        roll*=(1-held)*(1-loose)
    elif foot_pitch is not None:
        # A boot keeps the pitch its gait gives it, but for its share in an action.
        given,share,*on_shin=foot_pitch
        if on_shin: given-=math.atan2(sum(a*b for a,b in zip(shin_axis,(foot_forward or forward)[:2])),shin_axis[2])
        if on_shin: edge=0.
        else:
            # Leaning further than the ankle rolls, the shin tips the boot onto
            # its edge, less as the heel comes up and the toes lie flat.
            edge=share*max(0.,1+min(0.,given)/HEEL_LIFTS)**2*ankle_tilt(shin_axis,foot_forward or forward,1.,1.,side,0.)[1]
            target=on_edge(end,foot_forward or forward,given,edge,height,side)
            knee,end=solve_leg(hip,target,ground+ankle_height(height),upper,lower,forward,side,bend,tilt)
        pitch,roll=pitch+share*(given-pitch),roll*(1-share)+edge
    boot=fit_boot(end,foot_forward or forward,pitch,roll,ground,height,side)
    out=[]
    fractions={shin: iter((.35,.78)), thigh: iter((.18,.61))}
    for z in zones:
        if z.zone==foot:
            # The two layout spheres become the boot's parts, in their place.
            if boot:
                out.extend(_bar(z,*part) for part in boot)
                boot=()
            continue
        elif z.zone in (shin,thigh):
            a,b=(end,knee) if z.zone==shin else (knee,hip)
            # Preserve the original ordering and relative spacing of spheres.
            fraction=next(fractions[z.zone])
            centre=tuple(x+fraction*(y-x) for x,y in zip(a,b))
        else:
            out.append(z); continue
        out.append(replace(z,centre=centre))
    return tuple(out)


def trunk_axis(zones):
    """Unit vector up the ribs: from the foot of them to the chest."""
    def mean(name, every=1):
        points = [z.centre for z in zones if z.zone == name][every-1::every]
        return tuple(sum(p[i] for p in points)/len(points) for i in range(3))
    delta = tuple(b-a for a,b in zip(mean('torso', 2), mean('chest')))
    length = math.hypot(*delta)
    return tuple(v/length for v in delta)


def arm_joints(zones, side):
    """(shoulder, elbow, wrist) of a posed arm, before or after it has its bones."""
    hand = next(z for z in zones if z.zone == side+'_hand'); wrist = hand.centre if hand.axis is None else tuple(c+a for c,a in zip(hand.centre, hand.axis))
    arm = [z for z in zones if z.zone == side+'_arm']
    if arm[0].axis is not None:
        return *(tuple(c+s*a for c,a in zip(arm[0].centre, arm[0].axis)) for s in (1, -1)), wrist
    _, upper, lower = (z.centre for z in arm)
    elbow = tuple(2*l-w for l,w in zip(lower, wrist))
    return tuple(2*u-e for u,e in zip(upper, elbow)), elbow, wrist
