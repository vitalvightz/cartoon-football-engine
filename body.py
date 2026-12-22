"""Connected two-segment limb geometry. No independent physics or animation clock."""
import functools
import math

# Joint landmark heights above the floor as fractions of stature: Drillis and
# Contini (1966), as tabulated in Winter (2009), Fig. 4.1. Segment lengths are
# their differences, so the limb chain is consistent by construction.
ANKLE, KNEE, HIP, WRIST, ELBOW, SHOULDER = .039, .285, .530, .485, .630, .818
THIGH, SHIN = HIP-KNEE, KNEE-ANKLE
# Hip joint centres sit about 86 mm either side of the midline in adult men
# (81-96 mm, dual fluoroscopy of men about 1.78 m tall, Fiorentino et al.
# 2016). Half of Winter's hip width (.095) is the outside of the pelvis.
HIP_JOINT = .0485
UPPER_ARM, FOREARM, TRUNK = SHOULDER-ELBOW, ELBOW-WRIST, SHOULDER-HIP
# Upper thigh sphere height in ball.standing_contact_zones' layout (stature units).
THIGH_SPHERE = .45
LAYOUT_HIP = .095                # and how far that sphere is from the midline

# Adult reference ranges of motion, AAOS (Norkin and White, Measurement of
# Joint Motion, 5th ed., 2016), measured from anatomical neutral.
HIP_FLEXION = tuple(map(math.radians, (-30, 120)))
HIP_ABDUCTION = tuple(map(math.radians, (-30, 45)))
KNEE_FLEXION = math.radians(135)
SHOULDER_FLEXION = tuple(map(math.radians, (-60, 180)))
SHOULDER_ABDUCTION = math.radians(-40)
ELBOW_FLEXION = math.radians(150)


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


# AAOS adult ankle range: 20° dorsiflexion, 50° plantarflexion.
ANKLE_DORSIFLEXION, ANKLE_PLANTARFLEXION = math.radians(20), math.radians(50)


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


# The ankle stays within about the AAOS hip range from the hip: up to 1.4
# times its depth ahead (flexion) and, behind, as far as the thigh at the
# hip's 30° of extension carries it with the knee bent to reach that depth.
REACH_AHEAD = 1.4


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


def leg_target(hip, target, floor, upper, lower, forward):
    """Keep the ankle below the hip and inside the reachable ground slice."""
    x,y,z = (t-h for h,t in zip(hip,target))
    z = max(floor-hip[2], min(-.35*upper, z))
    ahead = max(-reach_behind(-z, upper, lower), min(-REACH_AHEAD*z, x*forward[0]+y*forward[1]))
    across = max(.63*z, min(-.63*z, -x*forward[1]+y*forward[0]))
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
    ankle=leg_target(hip,target,floor,upper,lower,forward)
    bend=(*(bend or forward)[:2],0.)

    def solve(at, bend=bend):
        return solve_limb(hip,at,bend,upper,lower,max_bend=KNEE_FLEXION)

    def allowed(knee):
        flex,abduction=hip_angles(hip,knee,forward,side,tilt)
        return HIP_FLEXION[0]<=flex<=HIP_FLEXION[1] and HIP_ABDUCTION[0]<=abduction<=HIP_ABDUCTION[1]

    knee,end=solve(ankle)
    if allowed(knee):
        return knee,end
    # The hip turns the knee aside, as little as lets the foot stay.
    facing,way=math.atan2(forward[1],forward[0]),math.atan2(bend[1],bend[0])
    off=math.remainder(way-facing,math.tau)
    def turned(by):
        return solve(ankle,(math.cos(way+by),math.sin(way+by),0.))
    for n in range(1,19):
        step=math.radians(5*n)
        sign=next((s for s in (1,-1) if abs(off+s*step)<=max(HIP_ROTATION,abs(off)) and allowed(turned(s*step)[0])),0)
        if not sign: continue
        low,high=step-math.radians(5),step
        for _ in range(12):
            mid=(low+high)/2
            low,high=(low,mid) if allowed(turned(sign*mid)[0]) else (mid,high)
        return turned(sign*high)
    # Shorten the requested excursion towards a grounded stance. Re-solve
    # both segments so a joint limit cannot separate the ankle from the knee.
    rest=leg_target(hip,(hip[0],hip[1],floor),floor,upper,lower,forward)
    knee,end=solve(rest)
    # (The first that is allowed on the way there: past it may lie more that are not.)
    reach=lambda share: solve(tuple(a+share*(b-a) for a,b in zip(rest,ankle)))
    low=next((k/16 for k in range(15,0,-1) if allowed(reach(k/16)[0])),0.); high=low+1/16
    for _ in range(14):
        mid=(low+high)/2
        candidate,foot=reach(mid)
        if allowed(candidate):
            low=mid
            knee,end=candidate,foot
        else:
            high=mid
    return knee,end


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
    from dataclasses import replace
    shin_axis=tuple(k-e for k,e in zip(knee,end))
    pitch,roll=ankle_tilt(shin_axis,forward,1.,1.,side,fallen[0] if fallen else None)
    if fallen is not None:
        _,held,loose=fallen
        shin_pitch=-math.atan2(sum(a*b for a,b in zip(shin_axis,forward[:2])),shin_axis[2])
        # Toes half pointed once nothing presses on the sole.
        given,_,*on_shin=foot_pitch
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


# Upper arm sphere height in ball.standing_contact_zones' layout (stature units).
ARM_SPHERE = .77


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


# How thick each part is, as a share of stature, on an average footballer's
# 23.4 kg/m^2, and the power of weight for height it grows with: girths of
# 1,807 men under 36 of 18.5-28 kg/m^2 (ANSUR II, 2012), which 179
# professional players' own agree with (chest 96.7, mid-thigh 54.0, calf 36.7
# cm, PMC6332936). Of two men as heavy for their height the taller is slimmer,
# by this power of stature (-.3 to -.5 for all but the head) round the mean.
# A limb is as thick all along as fills about the volume it has: between the
# mean girth of its ends and its middle's. The trunk's depth is twice its
# radius; what is left of its girth is its half breadth beyond that.
AVERAGE_BUILD, AVERAGE_STATURE, SLIMMER = 23.4, 1.76, -.4
THICK = dict(head=(.0515, .09), neck=(.0341, .32), shoulders=(.0265, .64), chest=(.0650, .63), ribs=(.0616, .67), waist=(.0582, .72), pelvis=(.0628, .66),
             upper=(.0265, .64), fore=(.0205, .30), thigh=(.0445, .58), shin=(.0255, .37), hand=(.0175, .13))
# The ribs' girth and the arms' taper are of 1,774 men (ANSUR 1988): below the chest
# 92.6 cm round to its 99.1.
GIRTH = dict(chest=(.5534, .50), ribs=(.5171, .56), waist=(.4713, .67), pelvis=(.5400, .46))
# Shoulder joints sit this far from the midline: half the shoulders' breadth
# over the arms (.2745 of stature, ANSUR II) less an arm's own thickness.
LAYOUT_SHOULDER, SHOULDER_JOINT = .135, .1108
# A shin is this much thicker than that at the knee and thinner at the ankle, and
# comes down this far (stature) to the inside of the ankle's joint: 91 scanned
# feet reach 43 mm to its inside and 30 to its outside, 70-110 mm over the sole
# (Schuster et al., doi 10.48610/a559c92).
SHIN_TAPER, SHIN_INSIDE = .22, .0036
# A thigh is this much thicker than that at the hip and thinner at the knee: 57.9
# cm round under the crotch and 38.7 above the knee at 1.80 m and 76 kg (ANSUR II).
THIGH_TAPER = .27
# A forearm likewise from elbow to wrist: professionals' are 27.2 cm round at
# their thickest and 16.8 at the wrist (JSMT 2019, aid1047).
FORE_TAPER = .30
# An upper arm from the armpit, 33.5 cm round, to the elbow, 27.7 (ANSUR 1988).
UPPER_TAPER = .12
# Heights the trunk's parts lie across at (stature), and how far the skull
# goes on either side of its middle beyond its radius, from chin to crown (.128).
TRUNK_LEVELS = dict(pelvis=.55, waist=.62, ribs=.70, chest=.78)
SKULL = .0125


# How much a limb's thickness still varies between men of one height and weight
# (standard deviation, of the thickness), and how a big upper arm goes with a big
# forearm: 1,464 men under 36 of 20-27 kg/m^2 (ANSUR II).
LIMB_SPREAD = dict(thigh=.031, shin=.039, upper=.051, fore=.040)
FOREARM_WITH_ARM = .66


def own_limbs(key):
    """How thick a player's own limbs are for its size, times the norm's, as in
    ``LIMB_SPREAD``: drawn once, within two standard deviations."""
    import random
    rng = random.Random(f'{key}:limbs')
    z = {part: max(-2., min(2., rng.gauss(0., 1.))) for part in LIMB_SPREAD}
    z['fore'] = max(-2., min(2., FOREARM_WITH_ARM*z['upper']+math.sqrt(1-FOREARM_WITH_ARM**2)*z['fore']))
    return tuple(1+spread*z[part] for part,spread in LIMB_SPREAD.items())


@functools.lru_cache(maxsize=256)
def build(height, mass, limbs=(1.,)*4):
    """{part: (radius, half breadth beyond it)} of a body of that size, m."""
    heavy = mass/height**2/AVERAGE_BUILD
    slim = height*(height/AVERAGE_STATURE)**SLIMMER
    own = dict(zip(LIMB_SPREAD, limbs))
    size = {part: slim*share*heavy**power*own.get(part, 1.) for part,(share,power) in THICK.items()}
    wide = {part: (slim*share*heavy**power-math.tau*size[part])/4 for part,(share,power) in GIRTH.items()}
    return {part: (radius, wide.get(part, 0.)) for part,radius in size.items()}


def _bar(like, one, other, radius, zone=None, taper=0.):
    """A part like ``like`` with its bone from ``one`` end to the ``other``:
    ``dataclasses.replace`` here took a tenth of a tick."""
    return type(like)(like.player, tuple((a+b)/2 for a,b in zip(one, other)), like.velocity, radius, zone or like.zone,
                      like.active_until, like.swing_velocity, like.active_from, like.control_quality, like.action,
                      tuple((a-b)/2 for a,b in zip(one, other)), like.turn, like.swing_turn, taper)


def shin_inside(side, knee, ankle, boot, height):
    """From an ankle's joint to the end of the shin inside of it. It faces as
    the toes do, the boot's part furthest from the ankle."""
    up = _unit(tuple(k-a for k,a in zip(knee, ankle)))
    toes = max((tuple(c-a for c,a in zip(z.centre, ankle)) for z in boot), key=lambda v: sum(x*x for x in v))
    return tuple(SHIN_INSIDE*height*(1 if side == 'right' else -1)*v for v in _cross(up, _unit(_square(toes, up))))


def bones(zones, height, mass, limbs=(1.,)*4):
    """A posed body's collision parts: a capsule round each bone, across the
    body for the trunk's, as thick as its owner is. Boots keep their own
    parts; a hand is its wrist until ``with_hands``."""
    from dataclasses import replace
    size = build(height, mass, limbs); by = {}
    for z in zones: by.setdefault(z.zone, []).append(z)
    out = []
    def bone(like, upper, lower, part, zone=None, taper=0.):
        out.append(_bar(like, upper, lower, size[part][0], zone, taper*size[part][0]))
    arms = {side: arm_joints(zones, side) for side in ('left', 'right')}
    left, right = arms['left'][0], arms['right'][0]
    throat = tuple((a+b)/2 for a,b in zip(left, right))
    skull = by['head'][0]; up = tuple(h-t for h,t in zip(skull.centre, throat)); long = math.hypot(*up)
    # Its crown is where the player's height is measured to.
    middle = tuple(c+((1-SKULL-.94)*height-size['head'][0])*u/long for c,u in zip(skull.centre, up))
    bone(skull, *(tuple(c+s*SKULL*height*u/long for c,u in zip(middle, up)) for s in (1, -1)), 'head')
    bone(skull, middle, throat, 'neck', 'neck')
    # The layout's spheres lie at these shares of the bone from its lower end.
    def ends(side, part, low, high):
        a, b = (z.centre for z in by[side+'_'+part])
        return [tuple(x+(share-low)/(high-low)*(y-x) for x,y in zip(a, b)) for share in (1., 0.)]
    thighs = {side: ends(side, 'thigh', .18, .61) for side in ('left', 'right')}
    # At the hip a thigh is deeper than wide: as a round bar it lies further in,
    # so that it stands out no wider than the pelvis.
    hips = thighs['left'][0], thighs['right'][0]; apart = math.dist(*hips)
    in_ = max(0., apart/2+(1+THIGH_TAPER)*size['thigh'][0]-sum(size['pelvis']))/apart
    for (hip, other),side in zip((hips, hips[::-1]), thighs): thighs[side][0] = tuple(a+in_*(b-a) for a,b in zip(hip, other))
    for side in ('left', 'right'):
        out.extend(by[side+'_foot'])
        top, end = ends(side, 'shin', .35, .78)
        bone(by[side+'_shin'][0], top, tuple(e+i for e,i in zip(end, shin_inside(side, top, end, by[side+'_foot'], height))), 'shin', taper=SHIN_TAPER)
        bone(by[side+'_thigh'][0], *thighs[side], 'thigh', taper=THIGH_TAPER)
        shoulder, elbow, wrist = arms[side]
        bone(by[side+'_arm'][0], shoulder, elbow, 'upper', taper=UPPER_TAPER)
        bone(by[side+'_arm'][0], elbow, wrist, 'fore', taper=FORE_TAPER)
        out.extend(replace(z, radius=size['hand'][0]) for z in by[side+'_hand'])
    # From the hips up, between the three pairs the layout gives the trunk.
    torso, chest = [z.centre for z in by['torso']], [z.centre for z in by['chest']]
    levels = ((.55, torso[0], torso[2]), (.65, torso[1], torso[3]), (.76, *chest))
    for level,at in TRUNK_LEVELS.items():
        (low, *a), (high, *b) = levels[:2] if at < .65 else levels[1:]
        ends = [tuple(x+(at-low)/(high-low)*(y-x) for x,y in zip(p, q)) for p,q in zip(a, b)]
        apart = math.dist(*ends); wide = size[level][1]/apart
        bone(by['torso' if at < .65 else 'chest'][0], *(tuple((x+y)/2+s*wide*(x-y) for x,y in zip(*ends)) for s in (1, -1)), level)
    bone(by['chest'][0], left, right, 'shoulders')
    return tuple(out)


# Each part's share of the mass, how far down it its centre lies, and its radii of
# gyration across and along it, of its length (100 young men, de Leva 1996).
LIMBS = dict(upper=(.0271, .5772, .285, .158), fore=(.0162, .4574, .276, .121),
             thigh=(.1416, .4095, .329, .149), shin=(.0433, .4395, .251, .102))
HEAD_MASS, HAND_MASS, FOOT_MASS = .0694, .0061, .0137
# The trunk's lower, middle and upper thirds: mass, and radii about an upright
# axis and across it, of stature. They lie between its capsules, from the hips up.
TRUNK_MASS = (.1117, .049, .046), (.1633, .058, .060), (.1596, .046, .050)


def _masses(zones, height):
    """[(share of the mass, x, y, z, its own inertia about the upright axis and
    about a level one, m^2)] of a posed body's bones."""
    by = {}
    for z in zones: by.setdefault(z.zone, []).append(z)
    parts = []
    def bone(z, name):
        share, down, across, along = LIMBS[name]
        square = 4*sum(a*a for a in z.axis); up = 4*z.axis[2]**2/square
        parts.append((share, *(c+(1-2*down)*a for c,a in zip(z.centre, z.axis)),
                      square*(across**2*(1-up)+along**2*up), square*across**2))
    for side in ('left', 'right'):
        for z,name in zip(by[side+'_arm'], ('upper', 'fore')): bone(z, name)
        for name in ('thigh', 'shin'): bone(by[side+'_'+name][0], name)
        parts.append((HAND_MASS, *by[side+'_hand'][0].centre, 0., 0.))
        foot = by[side+'_foot']; own = (.25*FOOT*height)**2
        parts.append((FOOT_MASS, *(sum(z.centre[k] for z in foot)/len(foot) for k in range(3)), own, own))
    parts.append((HEAD_MASS, *by['head'][0].centre, (.045*height)**2, (.055*height)**2))
    pelvis, waist, ribs, chest = (z.centre for z in (*by['torso'], *by['chest'][:2]))
    for (share, round_, over), one, other in zip(TRUNK_MASS, (pelvis, waist, chest), (pelvis, ribs, chest)):
        parts.append((share, *((a+b)/2 for a,b in zip(one, other)), (round_*height)**2, (over*height)**2))
    return parts


def weigh(zones, height):
    """(centre of mass (x, y, z), inertia about the upright axis through it,
    and about a level one, both m² (per kg)) of a posed body's bones."""
    parts = _masses(zones, height)
    whole = sum(p[0] for p in parts)
    x, y, z = (sum(p[0]*p[k] for p in parts)/whole for k in (1, 2, 3))
    turn = level = 0.
    for share, a, b, c, own, across in parts:
        flat = (a-x)**2+(b-y)**2
        turn += share*(own+flat); level += share*(across+flat/2+(c-z)**2)
    return (x, y, z), turn/whole, level/whole


def swung(was, now, height, turned=0.):
    """How far (rad) a body with nothing to hold on to turns about its long
    axis as its limbs go from one pose to the next while its trunk turned that
    far: together they turn no more than they did, so the trunk goes the other way."""
    poses = [_masses(zones, height) for zones in (was, now)]; whole = sum(p[0] for p in poses[0])
    middles = [[sum(p[0]*p[k] for p in parts)/whole for k in (1, 2)] for parts in poses]
    turns = inertia = 0.; c, s = math.cos(turned), math.sin(turned)
    for one, two in zip(*poses):
        (x, y), (u, v) = ([p[k]-m[k-1] for k in (1, 2)] for p,m in zip((one, two), middles))
        x, y = c*x-s*y, s*x+c*y
        turns += one[0]*(x*v-y*u); inertia += one[0]*(one[4]+x*x+y*y)
    return -turns/inertia


# How hard each part is to press in, N/m (ISO/TS 15066:2016, table A.3), and the
# muscle on the inside of a limb (forearms, DGUV IFA 5160). Bone right under the
# skin, at the points of the elbow and the knee, as on the skull (estimate).
FIRM = dict(head=150e3, neck=50e3, shoulders=35e3, chest=25e3, ribs=25e3, waist=10e3, pelvis=25e3,
            upper=30e3, fore=40e3, hand=75e3, thigh=50e3, shin=60e3, foot=75e3)
BONE, FACE, FLESH = 150e3, 75e3, 21e3
# How far those spots reach, of stature: a kneecap is 44 mm across (PMC2311467),
# an elbow's point about 25; the hollows behind them, the calf and the face (estimates).
KNEECAP_SPOT, ELBOW_SPOT, HOLLOW, CALF, FACED = .0125, .007, .02, .025, .031


def firmness(zones, height, forward, face=None):
    """What tells how hard (N/m) a posed body is under the skin of one of its
    bones (``zones``) nearest to a point."""
    by = {}
    for z in zones: by.setdefault(z.zone, []).append(z)
    base = {id(z): FIRM[z.zone.rpartition('_')[2]] for z in zones if z.zone in ('head', 'neck') or z.zone.endswith(('hand', 'thigh', 'shin', 'foot'))}
    for z,name in zip((*by['torso'], *by['chest']), ('pelvis', 'waist', 'ribs', 'chest', 'shoulders')): base[id(z)] = FIRM[name]
    spots = {}
    def spot(z, s, way, reach, hard):
        spots.setdefault(id(z), []).append((tuple(c+s*a+(z.radius+s*z.taper)*w for c,a,w in zip(z.centre, z.axis, way)), reach*height, hard))
    def inside(one, joint, other, straight):
        # The side a joint folds to; straight, the one it would.
        return _unit(tuple(a+b+.02*c for a,b,c in zip(*(_unit(tuple(p-q for p,q in zip(end, joint))) for end in (one, other)), straight)))
    skull = by['head'][0]
    spot(skull, -1., _unit(_square(face or forward, _unit(skull.axis))), FACED, FACE)
    for side in ('left', 'right'):
        upper, fore = by[side+'_arm']; base[id(upper)], base[id(fore)] = FIRM['upper'], FIRM['fore']
        joints = arm_joints(zones, side)
        fold = inside(*joints, forearm_frame(joints, side, forward)[2])
        thigh, shin = by[side+'_thigh'][0], by[side+'_shin'][0]
        hip, knee, ankle = (tuple(c+s*a for c,a in zip(z.centre, z.axis)) for z,s in ((thigh, 1), (shin, 1), (shin, -1)))
        across = shin_inside(side, knee, ankle, by[side+'_foot'], height)
        # A knee is a hinge: it folds as the toes point, not sideways.
        back = _unit(_square(inside(hip, knee, tuple(a-i for a,i in zip(ankle, across)), tuple(-f for f in forward)), _unit(across)))
        for z,s,way,reach in ((upper, -1., fold, ELBOW_SPOT), (fore, 1., fold, ELBOW_SPOT), (thigh, -1., back, KNEECAP_SPOT), (shin, 1., back, KNEECAP_SPOT)):
            spot(z, s, tuple(-w for w in way), reach, BONE); spot(z, s, way, HOLLOW, FLESH)
        for s in (.6, .2): spot(shin, s, _unit(_square(back, _unit(shin.axis))), CALF, FLESH)
    def firm(z, point):
        hard, on, thick = base[id(z)], z.centre, z.radius
        if z.axis is not None:
            s = sum((p-c)*a for p,c,a in zip(point, z.centre, z.axis))/sum(a*a for a in z.axis)
            s = min(1., max(-1., s)); on = tuple(c+s*a for c,a in zip(z.centre, z.axis)); thick += s*z.taper
        far = math.dist(point, on) or 1.
        skin = tuple(o+thick*(p-o)/far for o,p in zip(on, point))
        for at,reach,there in spots.get(id(z), ()):
            # All of it as far as it reaches, none from half as far again.
            hard += (1-_smooth(2*(math.dist(skin, at)/reach-1)))*(there-hard)
        return hard
    return firm


# A football presses in like a spring of 35.4 kN/m and springs back with .8 of
# its speed (Tierney et al. 2021; Townend 1988).
BALL_FIRM, BALL_SPRINGS = 35.4e3, .8


def rebound(firm):
    """The share of its speed a ball keeps off a body that hard: the two are
    squashed by the same push, and only the ball gives back what went into it.
    .72 off a forehead, where players' own headers gave .7 +- .11."""
    return BALL_SPRINGS*math.sqrt(firm/(firm+BALL_FIRM))


def _between(origin, one, other, share):
    """The end of a bone ``share`` of the way from pointing at ``one`` to ``other``."""
    a, b = (tuple(p-o for p,o in zip(point, start)) for point,start in zip((one, other), origin))
    turn = math.acos(max(-1., min(1., sum(u*v for u,v in zip(a, b))/math.hypot(*a)/math.hypot(*b))))
    if math.sin(turn) < 1e-3: return tuple((1-share)*u+share*v for u,v in zip(a, b)) if turn < 1 else (a if share < .5 else b)
    # At an even rate, however far apart the two are.
    return tuple((math.sin((1-share)*turn)*u+math.sin(share*turn)*v)/math.sin(turn) for u,v in zip(a, b))


# The middle of where hands reach: (ahead, outward, up) from the shoulder. No
# arm goes to its other end, up behind the back; they stop about this far
# round, which is straight up (the shoulder flexes 180°, AAOS).
OUT_FRONT, REACH_ROUND = (.81, .41, -.42), 1.95
# How an elbow hangs below an arm held out: down, a little out and back.
ELBOW_HANGS = (-.3, .6, -1.)


def in_front(point, side):
    """A hand's place (ahead, left, up) from its shoulder, brought round to where arms go."""
    first = (OUT_FRONT[0], OUT_FRONT[1]*(1 if side == 'left' else -1), OUT_FRONT[2])
    size = max(1e-9, math.hypot(*point))
    along = max(-1., min(1., sum(p*f for p,f in zip(point, first))/size))
    if math.acos(along) <= REACH_ROUND: return tuple(point)
    across = tuple(p/size-along*f for p,f in zip(point, first)); wide = max(1e-9, math.hypot(*across))
    return tuple(size*(math.cos(REACH_ROUND)*f+math.sin(REACH_ROUND)*a/wide) for f,a in zip(first, across))


# An open hand's length (ANSUR II), where its knuckles are and how long the
# parts of its fingers are, as shares of that (thumb to little; Buryanov &
# Kotiuk 2010), and each finger's place across it, from the thumb's side.
HAND_LENGTH = .1092
KNUCKLES = .51
FINGERS = ((.17, .17, .13), (.21, .12, .10), (.235, .14, .115), (.22, .135, .11), (.17, .095, .10))
ACROSS = (.17, .14, .045, -.05, -.14)
# How far their three joints bend open, at rest (Lee & Jung 2014) and in a fist.
CURLS = ((0., 5., 0.), (45., 40., 10.), (85., 100., 70.))
# How far out of line each goes to spread (a knuckle gives about 25 degrees,
# none once it is bent; Physiopedia).
SPREADS = tuple(map(math.radians, (25, 20, 5, -10, -25)))
# How far a wrist bends back, forward, to the thumb and to the little finger
# (circled, it stays in the oval these make); how far a forearm twists either
# way; and how far off what the hand lies flat on that leaves the wrist.
WRIST_RANGE = tuple(map(math.radians, (80, 75, 20, 31)))
TWIST = math.radians(90)
WRIST_OFF = THICK['hand'][0]+.0625*math.cos(WRIST_RANGE[0])
# A hand swings from its wrist like a weight this far off (share of stature:
# .0034 kg m^2 for .46 kg), held by muscles of 1.2 N m/rad when loose and 26
# locked, over that inertia; its damping, of critical (.2 measured loose, the
# other an estimate); how fast it tenses, eases, twists and closes, 1/s; and
# the fastest it turns, rad/s.
HAND_SWINGS, HAND_HELD, HAND_DAMPING = .06, (353., 7650.), (.2, .5)
TENSES, EASES, TWISTS, CLOSES, WRIST_RATE = 8., 4., 10., 6., 25.


def _unit(v):
    size = math.hypot(*v)
    return tuple(a/size for a in v)


def _square(v, along):
    """``v`` less what of it goes ``along``."""
    part = sum(a*b for a,b in zip(v, along))
    return tuple(a-part*b for a,b in zip(v, along))


def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def forearm_frame(joints, side, forward, twist=0.):
    """(along the forearm, the way the back of the hand faces, the thumb's
    way): untwisted the thumb is on the side the elbow bends to, as when a
    hand hangs palm in or shakes another."""
    shoulder, elbow, wrist = joints
    along = _unit(tuple(b-a for a,b in zip(elbow, wrist))); upper = _unit(tuple(b-a for a,b in zip(shoulder, elbow)))
    # A straight arm bends no way: the straighter, the more it points ahead, or up.
    thumb = _unit(_square(tuple(-u+.5*(f+k) for u,f,k in zip(upper, forward, (0., 0., 1.))), along))
    back = _cross(thumb, along) if side == 'left' else _cross(along, thumb)
    c, s = math.cos(twist), math.sin(twist)
    return along, tuple(c*b+s*t for b,t in zip(back, thumb)), tuple(c*t-s*b for b,t in zip(back, thumb))


def _hand_way(frame, bend):
    """Where a hand bent (back, to the thumb) points."""
    along, back, thumb = frame; angle = math.hypot(*bend)
    if not angle: return along
    c, s = math.cos(angle), math.sin(angle)/angle
    return tuple(c*a+s*(bend[0]*b+bend[1]*t) for a,b,t in zip(*frame))


def _hand_bend(frame, way):
    """(back, to the thumb) of a hand that points ``way``."""
    on, back, tilt = (sum(a*b for a,b in zip(way, axis)) for axis in frame); off = math.hypot(back, tilt)
    angle = math.atan2(off, on)
    return (angle*back/off, angle*tilt/off) if off > 1e-9 else (0., 0.)


def _off_turf(way, wrist, height, thick, long, forward):
    """The same unless the turf is there: then flat enough on it, the fingers going ``forward``."""
    least = max(-1., min(1., (thick-wrist[2])/long))
    if way[2] >= least: return way
    along = way[0]*forward[0]+way[1]*forward[1]
    more = math.sqrt(max(0., along*along+1-least*least-way[0]**2-way[1]**2))-along
    return way[0]+more*forward[0], way[1]+more*forward[1], least


def finger_bends(curl):
    """Radians a finger's three joints are bent."""
    low, high, share = (*CURLS[:2], 2*curl) if curl < .5 else (*CURLS[1:], 2*curl-1)
    return tuple(math.radians(a+share*(b-a)) for a,b in zip(low, high))


def hand_reach(curl):
    """How far from the wrist the furthest of a hand is (share of stature)."""
    at, turned, most = KNUCKLES, 0., KNUCKLES
    for long,bent in zip(FINGERS[2], finger_bends(curl)):
        turned += bent; at += long*math.cos(turned); most = max(most, at)
    return HAND_LENGTH*most+THICK['hand'][0]*min(1., 2*curl)*.4


def lay_hand(joints, side, forward, palm, fingers):
    """(twist, bend) that lays a hand flat with its palm to ``palm`` and its
    fingers to ``fingers``, as nearly as forearm and wrist go."""
    along, back, thumb = forearm_frame(joints, side, forward)
    up = _square(tuple(f-p for f,p in zip(fingers, palm)), along)
    twist = max(-TWIST, min(TWIST, math.atan2(sum(a*b for a,b in zip(up, thumb)), sum(a*b for a,b in zip(up, back)))))
    bend = _hand_bend(forearm_frame(joints, side, forward, twist), fingers)
    over = math.hypot(bend[0]/WRIST_RANGE[bend[0] < 0], bend[1]/WRIST_RANGE[2+(bend[1] < 0)])
    return twist, tuple(b/max(1., over) for b in bend)


def move_wrist(wrist, joints, side, height, forward, wants, dt):
    """A ``Wrist`` a tick later. The hand has its own weight: it is left
    behind as the forearm swings, and muscles, stiffer the more they are
    tensed, bring it back to where it is wanted: ``wants`` is (twist, bend,
    curl, tense, spread)."""
    from dataclasses import replace
    def near(now, goal, up, down=None): return max(now-(down or up)*dt, min(now+up*dt, goal))
    twist, bend, curl, tense, spread = wants
    twist = near(wrist.twist, max(-TWIST, min(TWIST, twist)), TWISTS)
    tense = near(wrist.tense, tense, TENSES, EASES)
    frame = forearm_frame(joints, side, forward, twist); at = joints[2]
    rest = _hand_way(frame, bend)
    kept = dict(twist=twist, tense=tense, curl=near(wrist.curl, curl, CLOSES), spread=near(wrist.spread, spread, CLOSES), rest=rest, at=at)
    if wrist.way is None:
        return replace(wrist, bend=bend, way=rest, **kept)
    goes = tuple((a-b)/dt for a,b in zip(at, wrist.at))
    held = HAND_HELD[0]+(HAND_HELD[1]-HAND_HELD[0])*tense
    damped = 2*math.sqrt(held)*(HAND_DAMPING[0]+(HAND_DAMPING[1]-HAND_DAMPING[0])*tense)
    # What the wrist's own jolt does to it, and its muscles (they carry its
    # weight already where it rests).
    jolt = tuple((b-a)/dt/(HAND_SWINGS*height) for a,b in zip(goes, wrist.goes))
    way = wrist.way
    push = _square(tuple(j+held*(r-w)-damped*(v-(r-q)/dt) for j,r,w,v,q in zip(jolt, rest, way, wrist.rate, wrist.rest)), way)
    rate = tuple(v+a*dt for v,a in zip(wrist.rate, push)); fast = math.hypot(*rate)
    if fast > WRIST_RATE: rate = tuple(v*WRIST_RATE/fast for v in rate)
    way = free = _unit(tuple(w+v*dt for w,v in zip(way, rate)))
    # The joint stops it at the edge of its range, the turf above itself.
    now = _hand_bend(frame, way)
    over = math.hypot(now[0]/WRIST_RANGE[now[0] < 0], now[1]/WRIST_RANGE[2+(now[1] < 0)])
    if over > 1: now = tuple(b/over for b in now); way = _hand_way(frame, now)
    thick = THICK['hand'][0]*height; flat = _off_turf(way, at, height, thick, hand_reach(kept['curl'])*height-thick, forward)
    if flat != way: way = flat; now = _hand_bend(frame, way)
    if way != free: rate = tuple((a-b)/dt for a,b in zip(way, wrist.way)) if math.dist(way, wrist.way) < WRIST_RATE*dt else (0., 0., 0.)
    return replace(wrist, bend=now, way=way, rate=_square(rate, way), goes=goes, **kept)


def with_hands(zones, height, forward, wrists):
    """The body with its hands: each a bone from its wrist to as far as its
    fingers go, held as its ``Wrist`` says and never through the turf."""
    from dataclasses import replace
    out = []
    for z in zones:
        side, _, part = z.zone.partition('_')
        if part != 'hand': out.append(z); continue
        joints = arm_joints(zones, side); wrist = wrists[side == 'right']
        long = hand_reach(wrist.curl)*height-z.radius
        way = _off_turf(_hand_way(forearm_frame(joints, side, forward, wrist.twist), wrist.bend), joints[2], height, z.radius, long, forward)
        out.append(replace(z, centre=tuple(w+long/2*v for w,v in zip(joints[2], way)), axis=tuple(-long/2*v for v in way)))
    return tuple(out)


def fingers(zones, side, height, forward, curl, twist=0., fan=0., spread=0.):
    """A posed hand's thumb and four fingers, each its joints from knuckle to
    tip, each finger curled ``fan`` more than the one before (at rest)."""
    joints = arm_joints(zones, side); hand = next(z for z in zones if z.zone == side+'_hand')
    long = HAND_LENGTH*height; spread *= 1-curl; way = _unit(tuple(-a for a in hand.axis)); wrist = joints[2]
    along, back, thumb = forearm_frame(joints, side, forward, twist)
    # The hand's own back and thumb, as the wrist's bend carried them.
    turn = _cross(along, way); on = sum(a*b for a,b in zip(along, way))
    def carried(v): return tuple(on*a+b+c*sum(p*q for p,q in zip(turn, v))/(1+on) for a,b,c in zip(v, _cross(turn, v), turn))
    back, thumb = carried(back), carried(thumb)
    out = []
    for n,(parts,across) in enumerate(zip(FINGERS, ACROSS)):
        if n: at, ahead, bends = tuple(w+long*(KNUCKLES*h+across*t) for w,h,t in zip(wrist, way, thumb)), tuple(math.cos(SPREADS[n]*spread)*h+math.sin(SPREADS[n]*spread)*t for h,t in zip(way, thumb)), finger_bends(max(0., min(1., curl+fan*(n-2)*4*curl*(1-curl))))
        else:
            # The thumb leaves the palm near the wrist, out and a little in front of it.
            at = tuple(w+long*(.16*h+.1*t) for w,h,t in zip(wrist, way, thumb))
            ahead = _unit(tuple(h+(.75-.45*curl+.5*spread)*t-.5*curl*b for h,t,b in zip(way, thumb, back))); bends = (0., .5*curl, .6*curl)
        finger, turned = [at], 0.
        down = _unit(_square(tuple(-b for b in back), ahead))
        for length,bent in zip(parts, bends):
            turned += bent
            at = tuple(a+long*length*(math.cos(turned)*h+math.sin(turned)*d) for a,h,d in zip(at, ahead, down)); finger.append(at)
        out.append(finger)
    return out


def shoulder_joint(zones, side, height):
    """Where the arm of a body not yet given its bones hangs from: above the
    layout's shoulder sphere along the trunk's own axis (so trunk lean
    carries it) and, like the thighs, further in."""
    top = next(z.centre for z in zones if z.zone == side+'_arm')
    chest = [z.centre for z in zones if z.zone == 'chest']; apart = math.dist(*chest)
    inward = ((b-a)/apart*(1 if side == 'left' else -1) for a,b in zip(*chest))
    return tuple(c+(SHOULDER-ARM_SPHERE)*height*u+(LAYOUT_SHOULDER-SHOULDER_JOINT)*height*i for c,u,i in zip(top, trunk_axis(zones), inward))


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
    from dataclasses import replace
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
        if aside and side in aside:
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
        out[indices[1]] = replace(zones[indices[1]], centre=tuple((a+b)/2 for a,b in zip(shoulder,elbow)))
        out[indices[2]] = replace(zones[indices[2]], centre=tuple((a+b)/2 for a,b in zip(elbow,wrist)))
        out[hand] = replace(zones[hand], centre=wrist)
    return tuple(out)


# --- Locomotion (experimental). The gait phase advances only with the movement
# model's own state, never on a separate animation clock.
from utils import GRAVITY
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
# Sideways that holds fully (curve sprinting); in the line of running,
# accelerating footballers still land close under the body (touchdown .12
# of stature in the first steps against .24 at top speed, ISBS 2022), so
# only part of it, and braking steps reach further out (an estimate).
PLACE_ACCELERATING, PLACE_BRAKING = .2, .6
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
# AAOS hip internal and external rotation, 45° each.
HIP_ROTATION = math.radians(45)


MAX_STEP_RATE = 5.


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
    still = tuple(-hip*(PLACE_ACCELERATING*x+(1-PLACE_ACCELERATING)*b) for x,b in zip(a, brace))
    if not speed:
        return still
    unit = tuple(v/speed for v in velocity)
    along = sum(x*u for x,u in zip(a, unit))
    if along > 0:
        shift = -PLACE_ACCELERATING*hip*along
    else:
        _, period, duty = gait_timing(speed, height, style)
        ahead = duty*period*speed*touchdown_share(speed, height, style)
        shift = min(-PLACE_BRAKING*hip*along, max(0., speed*math.sqrt(hip/GRAVITY)-ahead))
    against = sum(b*u for b,u in zip(brace, unit))
    shift -= (1-(PLACE_ACCELERATING if against > 0 else PLACE_BRAKING))*hip*against
    low = hip+(_running(speed, height, style)*min(0., rise[0]) if rise else 0.)
    moving = tuple(shift*u-low*(x-along*u) for x,u in zip(a, unit))
    # Barely moving, the direction of travel is noise: the same in every
    # direction until 1 m/s.
    return tuple(s+min(1., speed)*(m-s) for s,m in zip(still, moving))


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


from dataclasses import dataclass, replace


def flight_time(speed, height, style=None):
    """Seconds of each step with no foot down: none walking."""
    _, period, duty = gait_timing(speed, height, style)
    return max(0., period/2-duty*period) if speed else 0.


@dataclass(frozen=True)
class Foot:
    """A planted foot holds its pitch point; a swinging one is in the air."""
    anchor: tuple                 # (x, y) where it is (or was last) planted
    lift: float | None = None     # stride phase at lift-off; None while planted
    land: float | None = None     # stride phase at which it lands
    yaw: float | None = None      # heading the boot points while planted
    landed: float | None = None   # clock time it last met the turf, if seen
    pitch: float | None = None    # boot pitch it left or met the turf with, if seen,
    bend: float | None = None     # and how far its ankle was bent (toes up, from square to the shin)
    eased: float | None = None    # when it began to roll flat from there, if not as it landed
    # A swing something stopped: how high the foot was when it was caught, at
    # ``anchor``. From there it swings on as far as its time still lets it.
    caught: float | None = None
    # A knock or a stop changes at once how far a swinging foot has to go, not
    # where the leg is taking it: how far (x, y, m) it is still off where it
    # should land, and how fast that changes.
    astray: tuple = (0., 0.)
    astray_rate: tuple = (0., 0.)
    # It slid on the turf, until it next lands: (since when, its velocity x, y,
    # how far it has slid).
    slip: tuple | None = None
    heel: float = 0.              # planted, the pitch its heel is still held up at (hold_heels)


@dataclass(frozen=True)
class Style:
    """One player's persistent way of moving, as departures from the norm.

    Each scales or replaces a value of the shared gait model, so it carries
    through walking, running, sprinting, speeding up, braking and turning.
    """
    arm_swing: float = 1.         # shoulder swing range, times the norm
    arm_asymmetry: float = 0.     # (left-right)/larger swing; positive: left swings more
    walk_elbow: float = math.radians(35)
    run_elbow: float = math.radians(92)
    arm_width: float = math.radians(5)   # forearm turned in towards the midline
    shoulder_width: float = 0.
    elbow_difference: float = 0.
    arm_phase: float = 0.
    stride: float = 1.
    pelvis: float = 1.            # pelvis rotation and list, times the norm
    # Step and contact length for the direction of travel (set each tick
    # from the body's heading; 1 running forwards). Not a personal trait.
    reach: float = 1.
    # How much the arms work to keep balance, times the norm: set from the
    # player's balance (a well-balanced player needs smaller corrections).
    arm_balance: float = 1.
    # How it holds its hands when they have nothing to do: how firm on the
    # run (0 floppy, 1 locked), how closed, how far back and palm down.
    hand_tone: float = .35
    hand_curl: float = .45
    hand_back: float = math.radians(16)
    hand_turn: float = math.radians(20)
    # How closed they go as it braces (some open them, some make fists), how
    # much more closed the left is than the right, how much more each finger
    # curls than the one before, and how much all that wanders.
    hand_brace: float = .45
    hand_uneven: float = 0.
    hand_fan: float = .08
    hand_wander: float = .06
    # Its arms in the air: how far up they come from hanging, how much higher
    # the left than the right, how bent, how far forward.
    air_lift: float = math.radians(68)
    air_uneven: float = 0.
    air_bend: float = math.radians(85)
    air_ahead: float = math.radians(15)
    limbs: tuple = (1.,)*4        # how thick its limbs are for its size; see own_limbs


STYLE = Style()

# Spread between people, as (norm, standard deviation, hard limit in SD).
# Arm swing range 25.9 ± 10.3° walking (Punt et al. 2015, PLoS One); the
# asymmetry index averages 12.5 ± 24 with left-dominant swing about twice as
# common, above 50 counts as abnormal (Kuhtz-Buschbeck et al. 2008; Killeen
# et al. 2018), so athletes keep within ±25; elbow 0.61 ± 0.07 rad walking
# and 1.61 ± 0.27 rad running (Pontzer et al. 2019); pelvis rotation range
# about 10-16° in running men (IMU study, Sensors 2023), ±20%. Arm width has
# no published spread: an estimate of 5 ± 3°, never across the body.
STYLE_SPREAD = dict(
    arm_swing=(1., .3, 2.), arm_asymmetry=(.06, .12, 2.),
    walk_elbow=(math.radians(35), math.radians(4), 2.),
    run_elbow=(math.radians(92), math.radians(12), 2.),
    arm_width=(math.radians(5), math.radians(3), 1.6), pelvis=(1., .2, 2.),
    # Provisional estimates, not measured population ranges.
    shoulder_width=(math.radians(8), math.radians(4), 2.),
    elbow_difference=(0., math.radians(4), 2.),
    arm_phase=(0., .015, 2.), stride=(1., .04, 2.),
    # Runners' hands are open, half closed or in a loose fist, firm or
    # flopping, as each one likes; seen in photos, nowhere measured. Only
    # the wrist's rest is (16 back; Lee & Jung 2014).
    hand_tone=(.35, .12, 2.), hand_curl=(.45, .15, 2.),
    hand_back=(math.radians(16), math.radians(10), 2.), hand_turn=(math.radians(20), math.radians(20), 2.),
    hand_brace=(.45, .2, 2.), hand_uneven=(0., .08, 2.), hand_fan=(.08, .035, 2.), hand_wander=(.06, .025, 2.),
    # Arms in headers "differ from player to player" (Kristensen et al. 2004)
    # and are for balance and protection; the angles are read off match photos.
    air_lift=(math.radians(68), math.radians(16), 1.5), air_uneven=(0., math.radians(15), 2.),
    air_bend=(math.radians(85), math.radians(15), 2.), air_ahead=(math.radians(15), math.radians(12), 2.))
MAX_ASYMMETRY = .25


# Fifteen ways athletes run, each a centre in the spread above (in standard
# deviations) that the player's own variation scatters around. Every one is
# the same gait model inside the same limits: no style is a caricature.
GAIT_STYLES = dict(
    textbook={},
    long_strider=dict(stride=1.5, arm_swing=-.5, hand_curl=-1.),
    quick_stepper=dict(stride=-1.5, arm_swing=.5, hand_tone=-1., hand_curl=-1.),
    pumping_arms=dict(arm_swing=1.4, run_elbow=1., hand_tone=1.2, hand_curl=-1.5, hand_turn=-1.),
    compact_arms=dict(arm_swing=-1.3, shoulder_width=-1., hand_curl=.8),
    loose_elbows=dict(run_elbow=-1.3, arm_swing=.8, shoulder_width=.8,
                      hand_tone=-1.8, hand_curl=-.6, hand_back=-1.3, hand_turn=1.),
    wide_carriage=dict(shoulder_width=1.5, arm_width=.8, hand_curl=-1.2, hand_back=1., hand_turn=1.5),
    tucked=dict(shoulder_width=-1.3, arm_width=-1., run_elbow=.8, hand_curl=1.),
    rolling_hips=dict(pelvis=1.5, hand_tone=-1.2, hand_turn=.8),
    stiff_hips=dict(pelvis=-1.3, stride=.7, hand_tone=1.2, hand_curl=.8),
    left_dominant=dict(arm_asymmetry=1.2),
    right_dominant=dict(arm_asymmetry=-1.5),
    off_beat=dict(arm_phase=1.5, arm_asymmetry=.5),
    uneven_elbows=dict(elbow_difference=1.5),
    powerful=dict(stride=1.2, arm_swing=1.2, pelvis=1., shoulder_width=.5, hand_tone=1.5, hand_curl=1.6))
# Around a named style a player varies by this much of the population spread.
STYLE_VARIATION = .6


def movement_style(key, preset=None, balance=None):
    """A player's persistent style: each trait drawn once from a normal
    spread, cut at two standard deviations, so most sit near the norm.
    A named preset moves the centre; the player still varies around it."""
    import random
    rng = random.Random(f'{key}:movement')
    centre = GAIT_STYLES.get(preset) if preset else None
    values = {}
    for name, (norm, spread, limit) in STYLE_SPREAD.items():
        z = rng.gauss(0., 1.)
        if centre is not None:
            z = centre.get(name, 0.)+STYLE_VARIATION*z
        values[name] = norm+spread*max(-limit, min(limit, z))
    values['arm_asymmetry'] = max(-MAX_ASYMMETRY, min(MAX_ASYMMETRY, values['arm_asymmetry']))
    if balance is not None:
        values['arm_balance'] = ARM_BALANCE[0]+(ARM_BALANCE[1]-ARM_BALANCE[0])*min(1., max(0., balance/99))
    return Style(**values, limbs=own_limbs(key))


@dataclass(frozen=True)
class Gait:
    phase: float                  # strides; left lands at whole, right at half
    left: Foot
    right: Foot
    velocity: tuple = (0., 0.)    # body velocity when the gait last stepped
    lean: tuple = (0., 0.)        # trunk lean (forward, right), radians
    arms: tuple | None = None     # (left shoulder, right shoulder, left elbow, right elbow), radians
    style: Style = STYLE          # the player's style, reach set for the heading
    pelvis: tuple | None = None   # (rotation, list) now, radians; see pelvis_turn
    lean_rate: tuple = (0., 0.)   # how fast the trunk lean changes, rad/s
    # The body's vertical state: (pelvis height above standing, its speed,
    # ground force on the feet in body weights, height the legs aim for).
    rise: tuple | None = None
    pelvis_rate: tuple | None = None    # how fast the pelvis and arm angles
    arm_rate: tuple | None = None       # change, rad/s
    brace: tuple = (0., 0.)       # (x, y) push over g of the feet that meets another body,
    brace_rate: tuple = (0., 0.)  # and how fast it changes, 1/s
    # The posture the player holds by choice (movement.BodyPose): trunk lean
    # (forward, right), how far each foot stands from its usual place (left
    # foot forward and left, right foot forward and left) and how much lower
    # the hips are, m; and how fast each changes.
    posture: tuple = (0.,)*7
    posture_rate: tuple = (0.,)*7
    swing: float = MAX_SWING      # longest its feet stay in the air now, s
    # How far it is being thrown off balance (forward, right), 1 when no step
    # can save it, as its arms answer it; and how fast that changes, 1/s.
    thrown: tuple = (0., 0.)
    thrown_rate: tuple = (0., 0.)
    aloft: float = 0.             # how far its arms are held as in a jump, not as in a fall
    air: tuple | None = None      # how it holds them this time (jump_arms)
    # Going over something it saw coming: (speed its push-off is to give, how
    # high it draws its feet, m; when it took off, once it has).
    hop: tuple | None = None
    # The heading it is turning to, as its feet aim for it, and how fast that
    # changes; how fast the body turns, as its trunk and arms answer it, rad/s,
    # and how fast that changes.
    aim: float | None = None
    aim_rate: float = 0.
    # How far the waist is turned to put an arm between it and another body, + left.
    guard: float = 0.
    guard_rate: float = 0.
    spin: float = 0.
    spin_rate: float = 0.
    # The sideways lean its own push asks for and as the chest follows it, and
    # how fast each changes: the hips go into a cut first (trunk_tilt).
    chest: tuple = (0.,)*4


# Runners carry the trunk about 5-10° forward at a steady speed.
RUNNING_LEAN = math.radians(7)
# The trunk follows a change of acceleration within about a step. It has
# rotational inertia, so its lean turns critically damped: a sudden change
# of push sets it turning gradually, never at once, and it is 63% of the way
# there after LEAN_TIME, as a first-order follow would be.
LEAN_TIME = .15
LEAN_STIFFNESS = 2.146/LEAN_TIME        # rad/s: 1-(1+x)e^-x = .63 at x = 2.146
# Sideways the hips lean with the push but the chest comes after them: in a 90
# degree cut it stays within about 10 degrees of upright (PMC12952934), the waist bent
# about 20 (PMC8766617), where round a curve the whole body leans as one. The
# time it takes is an estimate, longer than a cut's one contact of about .3 s.
CHEST_TIME = .5


def trunk_lean(velocity, acceleration, facing, height, style=STYLE):
    """Trunk lean (forward, right) that keeps the body over its push.

    The body tilts with the ground force it needs: forward by atan(a/g)
    when speeding up, back when braking, and into a turn by atan(a/g) of
    the sideways (centripetal) acceleration; running adds a slight forward lean.
    """
    forward, left = _frame(facing)
    ahead = sum(a*f for a,f in zip(acceleration, forward))
    across = sum(a*l for a,l in zip(acceleration, left))
    speed = math.hypot(*velocity)
    _, period, duty = gait_timing(speed, height, style)
    flight = period/2-duty*period
    running = min(1., flight/(.2*period/2)) if speed and flight > 0 else 0.
    return bounded_lean((math.atan2(ahead, GRAVITY)+running*RUNNING_LEAN, -math.atan2(across, GRAVITY)))


SIDES = (('left', 0.), ('right', .5))


def _frame(facing):
    c, s = math.cos(facing), math.sin(facing)
    return (c, s), (-s, c)        # forward, left


# The feet stand about hip breadth apart and close in on the line of travel
# as the body moves ahead: ankles 8-9.5 cm apart walking, 3.6 ± 2.6 cm at
# 3 m/s (Arellano & Kram 2011) and about 1.5 cm at top speed (PLOS ONE 2014,
# 0115637). Half that distance is LINE + (STAND-LINE) exp(-v) in stature
# units, v in m/s: 9.5, 3.1 and 1.4 cm apart at 1.4, 3 and 9 m/s for 1.8 m.
FEET_STANDING, FEET_LINE = .095, .004


def _foot_line(velocity, facing):
    """How far beside the midline the feet land, in stature units. Only
    travel ahead narrows it: a shuffle or backpedal keeps its base."""
    forward, left = _frame(facing)
    ahead, across = (sum(v*x for v,x in zip(velocity, axis)) for axis in (forward, left))
    return FEET_LINE+(FEET_STANDING-FEET_LINE)*math.exp(-max(0., ahead-abs(across)))


def _foot_offset(side, facing, height, velocity):
    """A foot's place beside the body, from the midline (metres, x and y)."""
    _, left = _frame(facing)
    lateral = _foot_line(velocity, facing)*(height if side == 'left' else -height)
    return tuple(lateral*l for l in left)


def jumping(gait):
    """Whether it is in the air of a jump, not of a hop over something."""
    return bool(gait.hop) and len(gait.hop) > 2 and not gait.hop[1] and None not in (gait.left.lift, gait.right.lift)


def leads(gait, speed):
    """The phase the first foot lands at out of a jump: from standing, both."""
    return (min if speed > WALKS_IN else max)(gait.left.land, gait.right.land)


def _rate(gait, speed, height, only=None):
    """Strides per second; a foot in the air always lands within gait.swing.

    With ``only`` a side, the rate that foot's own swing needs: another
    foot's hurry ends when it lands, so it does not bring this one down sooner.
    In a jump the leading foot swings for as long as the body is in the air.
    """
    _, period, _ = gait_timing(speed, height, gait.style)
    rate = 1/period if speed else 0.
    for side, _ in SIDES:
        foot = getattr(gait, side)
        if foot.lift is not None and only in (None, side):
            rate = max(rate, (foot.land-foot.lift)/gait.swing)
    if jumping(gait):
        z, v, *_ = gait.rise
        # It is there just before the turf is.
        first = leads(gait, speed)
        due = first if only is None else max(first, getattr(gait, only).land)
        left = max(1/240, (v+math.sqrt(max(0., v*v+2*GRAVITY*z)))/GRAVITY-.03)
        return max(0., due-gait.phase)/(left+(due-first)/rate)
    return rate


# Moving sideways, athletes shuffle: the lead foot steps out, the trailing
# one closes in, and the feet never cross; each stays on its own side of
# the body, far enough from the midline (their radius, and a centimetre for
# the pelvis swaying) for the shins to clear.
STANCE_NARROWEST = .054
# How low players carry the hips over their steps, even braking or cutting:
# the centre of mass comes down to about .45 of stature from .56 standing
# (an estimate from change-of-direction studies). Feet that would land
# further out than the legs reach from there land closer (``touchdown``).
LOWEST_HIPS = .11
# Nor does a foot land where the body would leave it behind out of the leg's
# sideways reach before the contact is over: hip abduction carries it about
# .63 of the hip's height above the ankle out (leg_target), at its lowest.
STANCE_WIDEST = HIP_JOINT+.63*(HIP-ANKLE-LOWEST_HIPS)


def _narrowest(velocity, facing):
    """Least distance of a foot from the midline, in stature units: the
    shuffle's, down to the midline itself for a sprinter's narrow line."""
    return min(STANCE_NARROWEST, _foot_line(velocity, facing)-FEET_LINE)


def leaned(gait, velocity, facing, height):
    """How far left (m) of the body its midline meets the turf: a runner leans
    into a curve from the feet, which both land outside it; a shuffler, whose
    feet must not cross, keeps them under it."""
    speed = math.hypot(*velocity)
    if not speed:
        return 0.
    shift = placement(gait.lean, facing, velocity, height, gait.style, gait.brace, gait.rise)
    forward, left = _frame(facing)
    ahead = max(0., sum(v*f for v,f in zip(velocity, forward)))/speed
    return ahead**2*_running(speed, height, gait.style)*sum(s*l for s,l in zip(shift, left))


def own_side(point, side, position, velocity, facing, height, line, least=0.):
    """Keep a foot's turf point on its own side of the body's midline, which
    meets the turf ``line`` to its left (``leaned``), within reach."""
    _, left = _frame(facing)
    sign = 1. if side == 'left' else -1.
    across = sum((p-q)*l for p,q,l in zip(point, position, left))
    out = min(STANCE_WIDEST*height, max(max(least, _narrowest(velocity, facing))*height+sign*line, sign*across))
    return tuple(p+(out-sign*across)*sign*l for p,l in zip(point, left))


def crosses(point, side, position, velocity, facing, height, line, running=0.):
    """Whether the body's midline (``leaned``) is past a foot's turf point, onto its other side.

    A body travelling sideways towards the foot needs room for the shins; one
    running ahead may have it as near its midline as its line of travel puts it.
    A runner's other leg is in the air: only what the leg reaches ends its step.
    """
    _, left = _frame(facing)
    sign = 1. if side == 'left' else -1.
    across, towards = (sign*sum(a*l for a,l in zip(v, left)) for v in (tuple(p-q for p,q in zip(point, position)), velocity))
    speed = math.hypot(*velocity)
    sideways = _smooth(2*towards/speed) if speed else 0.
    return across < sideways*_narrowest(velocity, facing)*height+sign*line-(1-sideways)*running*STANCE_WIDEST*height


def landing_point(gait, side, position, velocity, facing, height, remaining):
    """Where a swinging foot lands: its touchdown share of the contact ahead
    of the hip, shifted as the body inclines to speed up, brake or turn and
    as its player means to stand."""
    point, after = _landing_aim(gait, side, position, velocity, facing, height, remaining)
    # It lands on its own side of the body as it is now and as it will be
    # when this contact ends, so drifting sideways over it does not cross it.
    line = leaned(gait, velocity, facing, height)
    point = own_side(own_side(point, side, position, velocity, facing, height, line), side, after, velocity, facing, height, line)
    return tuple(p+a for p,a in zip(point, getattr(gait, side).astray))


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


def _landing_aim(gait, side, position, velocity, facing, height, remaining):
    """(where a foot should land to stay under the body, where the body is
    when that contact ends), whether or not the leg can go there."""
    speed = math.hypot(*velocity)
    style, lean, brace = gait.style, gait.lean, gait.brace
    _, period, duty = gait_timing(speed, height, style)
    ahead = remaining+(duty*period*touchdown_share(speed, height, style) if speed else 0.)
    offset = _foot_offset(side, facing, height, velocity)
    there = gait.posture[2:4] if side == 'left' else gait.posture[4:6]
    offset = tuple(o+there[0]*f+there[1]*l for o,f,l in zip(offset, *_frame(facing)))
    shift = placement(lean, facing, velocity, height, style, brace, gait.rise)
    point = tuple(p+v*ahead+o+s for p,v,o,s in zip(position,velocity,offset,shift))
    # A turning body goes round an arc meanwhile.
    stay = remaining+duty*period if speed else 0.
    along, aside = stay, 0.
    if speed:
        # The part of its push that meets another body turns nothing.
        a = tuple(x-b for x,b in zip(push(lean, facing, speed, height, style), brace))
        turning = GRAVITY*(velocity[0]*a[1]-velocity[1]*a[0])/speed**2
        turn = max(-math.pi, min(math.pi, turning*stay))
        if abs(turn) > 1e-9:
            along, aside = stay*math.sin(turn)/turn, stay*(1-math.cos(turn))/turn
    after = (position[0]+velocity[0]*along-velocity[1]*aside, position[1]+velocity[1]*along+velocity[0]*aside)
    return point, after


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
            then = tuple(p-v*(time-foot.landed) for p,v in zip(position, velocity))
            aim, _ = _landing_aim(gait, side, then, velocity, facing, height, 0.)
            speed = math.hypot(*velocity)
            _, period, duty = gait_timing(speed, height, gait.style)
            stride = duty*period*touchdown_share(speed, height, gait.style) if speed else math.inf
            more = max(0., 1-1/(rate*stride)) if stride else 0.
            return tuple(a-b+more*c for a,b,c in zip(aim, foot.anchor, getattr(before, side).astray))
    return None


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


def within_reach(gait, side, point, position, velocity, facing, height, drop):
    """The turf point nearest ``point`` that the leg reaches with the pelvis
    ``drop`` below standing."""
    leg = stance_leg(math.hypot(*velocity), height, gait.style)
    pelvis = current_pelvis(gait, math.hypot(*velocity), height)
    hip = (*_hip(side, position, facing, height, pelvis), HIP*height+BOOT_SOLE+_hip_rise(side, pelvis, height)-drop)
    yaw = foot_yaw(gait, side, facing)     # as its boot points, which in a stagger is not where the body faces
    def margin(t):
        at = tuple(h+t*(p-h) for h,p in zip(hip, point))
        return _top(hip, at, yaw, height, side, leg=leg)-hip[2]
    # A landing the body already drops to meet sits at the edge of reach;
    # a body still too high to meet the turf even under the hip falls that
    # far anyway, so only the reach lost to distance shortens the landing.
    under = min(0., margin(0.))
    reaches = lambda t: margin(t) >= under-1e-4
    if reaches(1.):
        return point
    low, high = 0., 1.
    for _ in range(16):
        mid = (low+high)/2
        low, high = (mid, high) if reaches(mid) else (low, mid)
    return tuple(h+low*(p-h) for h,p in zip(hip, point))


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


def meeting_rise(gait, side, position, velocity, facing, height):
    """The highest pelvis (as Gait.rise) from which that leg meets the turf."""
    pelvis = current_pelvis(gait, math.hypot(*velocity), height)
    stands = HIP*height+BOOT_SOLE+_hip_rise(side, pelvis, height)
    hip = (*_hip(side, position, facing, height, pelvis), stands+gait.rise[0])
    leg = meeting_leg(gait, math.hypot(*velocity), height)
    return _reach(hip, hip[:2], facing, 0., height, side, leg=leg)-stands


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
    level = -running_level(gait, position, velocity, facing, height, braking(gait.lean, velocity, facing, height, gait.style), leg)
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


def trunk_tilt(gait):
    """The trunk's own lean (forward, right), with the posture held by choice."""
    ahead, right = (a+b for a,b in zip(gait.lean, gait.posture))
    return ahead, right+gait.chest[1]-gait.chest[0]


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


# Arm swing, opposite the legs: each shoulder flexes furthest near the other
# foot's heel strike. Walkers swing about 25-30° of shoulder range with a
# nearly straight elbow (about 20°); runners hold the elbow near 90° (Pontzer
# et al. 2019: 1.5-1.6 rad) and swing wider as they speed up.
WALK_SWING, RUN_SWING, SPRINT_SWING = map(math.radians, (14, 30, 50))


# Arms keep balance as well as swinging: free arm movement improves balance,
# most in the hardest tasks (meta-analysis of 25 studies, PLoS One 2025), as
# counterweights and against the body's rotation. Turning, the arm on the
# outside of the turn lifts out from the side, the inside one less; braking
# both come out. They lift in proportion to the push the body resists, up
# to about 45° at the trunk's sideways limit (an estimate: studies give the
# pattern, not angles). Balance sets how much a player needs: from 1.3 times
# the norm at no balance to .7 at the most.
BALANCE_ARM = math.radians(45)
ARM_BALANCE = (1.3, .7)
# Losing its balance altogether, a body throws its arms out and forward with
# the elbows opening, most on the side away from the fall (shoulder muscles
# within .1 s, larger opposite the tripped side, Pijnappels et al. 2010; the
# arms take up 13% of the body's rotation, Roos et al. 2007). The angles are
# estimates from falls on film: (away side out, near side out, forward).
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


# The trunk turns into a curve ahead of the hips, towards where the body is
# heading: by the heading change of about a step (an estimate; football
# sprints are mostly curved and mostly run with trunk rotation, EPL video
# analysis, PLoS One 2022), within the thoracolumbar spine's rotation of
# about 30° each way.
TRUNK_LEAD = .2
TRUNK_ROTATION = math.radians(30)


def _on_the_spot(speed):
    """How far (0-1) a body moves its feet to turn rather than to travel."""
    return 1-min(1., speed)


# The shoulders are carried round by the arms, .4 of their swing, which makes
# the 23 degrees in all men's turn in a run (22.6 +- 3.5, Ford et al. 2013; 23.8 at
# 3 m/s, Pontzer et al. 2009). The back twists 43 degrees each way at most, a fifth
# of it below the ribs, and bends 55 of the 98 a body bends forward, the hips
# the rest (22 healthy adults, J Biomech 2018).
SHOULDERS_SWING, SPINE_TWIST, LOW_TWIST, BACK_BENDS = .4, math.radians(43), .2, 55/98
# The neck turns 71 +- 10 degrees each way and bends 57 forward, 59 back and 42 sideways
# (300 young adults, JTSS 2023). Past NECK_EASY the ribs help it round, and at
# its end they go with it. The eyes
# do the first EYES of a look (estimates). A head bobs and leans less than the
# trunk under it: half of the neck's bending back upright is below it (estimate).
NECK_TURN, NECK_EASY, EYES = map(math.radians, (71, 50, 20))
NECK_LOOKS, NECK_LEVELS = (math.radians(-45), math.radians(45)), .5


def shoulders_turn(gait, height, look=0.):
    """How far the ribs and shoulders face to the left of the hips' heading:
    with a turn, with the arms, and to help the neck to ``look`` that far round."""
    arms = arm_swing(gait, height)
    helps = math.copysign(max(0., abs(look)-NECK_EASY), look)
    turn = trunk_turn(gait)-SHOULDERS_SWING*(arms['left'][0]-arms['right'][0])/2+helps
    return max(-SPINE_TWIST, min(SPINE_TWIST, max(look-NECK_TURN, min(look+NECK_TURN, turn))))


def spine(zones, height, facing, pelvis, turn, bend, gaze, upright=1.):
    """A leaning layout's trunk bent and twisted between its joints: the pelvis
    lies across the hips (its ``pelvis`` rotation and list), the ribs ``turn`` about
    their own line, the back rounds by its share of the ``bend`` forward from
    the hips, and the neck holds the head up and to its ``gaze`` (heading, down)."""
    from dataclasses import replace
    forward, left = ((*v, 0.) for v in _frame(facing))
    torso = [z.centre for z in zones if z.zone == 'torso']
    hips = tuple((a+b)/2 for a,b in zip(torso[0], torso[2])); up = trunk_axis(zones)
    back = _unit(_square(tuple(-f for f in forward), up))
    # Hips and neck stay on the line it leans along; between, the low back
    # bends evenly up to the ribs, which are straight.
    ribs, neck = .10, SHOULDER+.01-.55
    bow = BACK_BENDS/(1-BACK_BENDS/2)*bend/2*ribs*(1-ribs/neck)*height
    turned, tilted = pelvis
    across = tuple(math.cos(tilted)*(math.cos(turned)*l+math.sin(turned)*f)+math.sin(tilted)*u for l,f,u in zip(left, forward, (0., 0., 1.)))
    def moved(z, at, share):
        v = tuple(a-b for a,b in zip(z.centre, hips)); high = sum(a*b for a,b in zip(v, up))
        flat = tuple(a-high*u for a,u in zip(v, up)); c, s = math.cos(share*turn), math.sin(share*turn)
        side = (up[1]*flat[2]-up[2]*flat[1], up[2]*flat[0]-up[0]*flat[2], up[0]*flat[1]-up[1]*flat[0])
        out = bow*max(0., (neck-at)/(neck-ribs))
        return replace(z, centre=tuple(h+high*u+c*f+s*q+out*b for h,u,f,q,b in zip(hips, up, flat, side, back)))
    out, seen = [], 0
    for z in zones:
        if z.zone == 'torso':
            low = seen%2 == 0; seen += 1
            if low:
                wide = math.dist(torso[0], torso[2])/2*(1 if seen < 3 else -1)
                z = replace(z, centre=tuple(h+wide*a for h,a in zip(hips, across)))
            else: z = moved(z, ribs, LOW_TWIST)
        elif z.zone == 'chest': z = moved(z, .21, 1.)
        elif z.zone.endswith(('_arm', '_hand')): z = moved(z, .22, 1.)
        out.append(z)
    joint = tuple(h+neck*height*u for h,u in zip(hips, up)); line = trunk_axis(out)
    line = _unit(tuple(a+upright*NECK_LEVELS*(b-a) for a,b in zip(line, (0., 0., 1.))))
    heading, down = gaze
    # (the skull nods on top of the neck: half of it moves the head.)
    ahead = _unit(_square((math.cos(heading), math.sin(heading), 0.), line)); c, s = math.cos(upright*down/2), math.sin(upright*down/2)
    return tuple(replace(z, centre=tuple(j+math.dist(z.centre, joint)*(c*a+s*b) for j,a,b in zip(joint, line, ahead)))
                 if z.zone == 'head' else z for z in out)


def trunk_turn(gait):
    """Trunk yaw relative to the hips, positive to the left."""
    across = -math.tan(gait.lean[1])*GRAVITY    # sideways acceleration, to the left
    speed = math.hypot(*gait.velocity)
    rate = across/max(1., speed)+_on_the_spot(speed)*gait.spin
    return max(-TRUNK_ROTATION, min(TRUNK_ROTATION, TRUNK_LEAD*rate+gait.guard))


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
    outside, inside = turning, .4*turning
    left, right = (inside, outside) if across+limit*round_ > 0 else (outside, inside)
    scale = BALANCE_ARM*gait.style.arm_balance
    return (scale*min(1., max(left, .6*stopping)), scale*min(1., max(right, .6*stopping)))


def jump_arms(style, launched_at, control):
    """(lift, how much higher the left, bend, ahead) of the arms in one jump:
    the player's own way, and off it by chance the more the less ``control``
    (0-1) it has. No two of its jumps are alike."""
    import random
    rng = random.Random(f'{launched_at:.3f}:{style.air_lift:.6f}')
    lift, uneven, bend, ahead = (own+(1-control)*wild*max(-2., min(2., rng.gauss(0., 1.)))
                                 for own,wild in zip((style.air_lift, style.air_uneven, style.air_bend, style.air_ahead), AIR_MESS))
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
        ahead, across = gait.thrown; style = gait.style
        lift, higher, bend, before = gait.air or (style.air_lift, style.air_uneven, style.air_bend, style.air_ahead)
        air = (0., 0., ARMS_BACK) if ahead < 0 else (lift, lift,
                                                       before+AIR_SWING*max(-1., min(1., (gait.rise[1] if gait.rise else 0.)/AIR_SPEED)))
        size = min(1., math.hypot(ahead, across))
        away, near, forward = ((1-gait.aloft)*a+gait.aloft*b for a,b in zip(THROWN_ARMS, air))
        right_share = (1-across/math.hypot(ahead, across))/2    # 1: thrown to its left
        out_left = max(out_left, size*(away+right_share*(near-away)))
        out_right = max(out_right, size*(near+right_share*(away-near)))
        if ahead > 0:
            uneven = size*gait.aloft*higher/2; out_left += uneven; out_right -= uneven
        left, right = (a+size*(.5+.5*abs(ahead))*(forward-a) for a in (left, right))
        bent = gait.aloft*(ahead > 0)       # in a jump the elbows stay bent, the forearms in front
        elbow, other_elbow = (e+size*(bent*(bend-e)-(1-bent)*.6*e) for e in (elbow, other_elbow))
    # Held out, the forearm goes with the upper arm rather than hang from it.
    return {'left': (left, elbow, width*(1-size), gait.style.shoulder_width+out_left, (1-size*bent)*out_left),
            'right': (right, other_elbow, width*(1-size), gait.style.shoulder_width+out_right, (1-size*bent)*out_right)}


def _arm_angles(gait, height):
    """(left shoulder, right shoulder, left elbow, right elbow) for the gait's speed and phase."""
    speed = math.hypot(*gait.velocity)
    _, period, duty = gait_timing(speed, height, gait.style)
    flight = period/2-duty*period
    running = min(1., flight/(.2*period/2)) if speed and flight > 0 else 0.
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


# A step opens the hip out as far as it turns, but toes a foot in less: past
# about this the knee swings across the other leg (estimate).
TOE_IN = math.radians(30)


def turn_ahead(gait, side, facing):
    """How far ahead of the hips a boot lands: towards the heading the body is
    turning to, as far as the hip turns that way."""
    left = 0. if gait.aim is None else math.remainder(gait.aim-facing, math.tau)
    low, high = (-TOE_IN, HIP_ROTATION) if side == 'left' else (-HIP_ROTATION, TOE_IN)
    return max(low, min(high, left))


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


def foot_yaw(gait, side, facing):
    """Heading of one boot: held while planted, turned with the swing."""
    foot = getattr(gait, side)
    held = facing if foot.yaw is None else foot.yaw
    if foot.lift is None:
        return held
    s = min(1., max(0., (gait.phase-foot.lift)/(foot.land-foot.lift)))
    return held+s*s*(3-2*s)*math.remainder(facing+turn_ahead(gait, side, facing)-held, math.tau)


# A swinging foot rises about a tenth of the stride (an estimate) and meets
# the turf coming down at a quarter of the running speed: sprinters' feet
# land at 2.0-2.5 m/s vertically at 9-10 m/s (Nemtsev; PMC8580521).
SWING_HEIGHT, LANDING_SPEED = .1, .25


# Fastest a leg swings a crossed foot back over to its own side (m/s; an estimate).
CROSS_SPEED = 8.


def foot_point(gait, side, position, velocity, facing, height, radius, time=None):
    """Ankle target of one foot now: on the pitch or in its swing.

    ``radius`` is the ankle's standing height above the turf.
    """
    foot = getattr(gait, side)
    if foot.lift is None:
        return (*foot.anchor, radius)
    speed = math.hypot(*velocity)
    s = min(1., max(0., (gait.phase-foot.lift)/(foot.land-foot.lift)))
    rate = _rate(gait, speed, height, side)
    target = landing_point(gait, side, position, velocity, facing, height, (foot.land-gait.phase)/rate if rate else 0.)
    blend = s*s*(3-2*s)
    stride, _, duty = gait_timing(speed, height, gait.style)
    # Stepping on the spot, a foot's stride is as far as its toes go.
    turns = 0. if foot.yaw is None else abs(math.remainder(facing+turn_ahead(gait, side, facing)-foot.yaw, math.tau))
    sweep = math.dist(foot.anchor, target)+FOOT*height*turns
    stride += _on_the_spot(speed)*max(0., sweep-stride)
    # The heel comes up early in the swing and the foot then eases down to
    # the turf: a second harmonic sets how fast it lands (LANDING_SPEED).
    high = SWING_HEIGHT*stride
    if foot.caught is not None:
        # Starting again from where it was stopped, it has less time to rise.
        high *= min(1., (foot.land-foot.lift)/(1-duty))
    early = (high-LANDING_SPEED*stride*(foot.land-foot.lift)/math.pi)/2
    lift = high*math.sin(math.pi*s)+early*math.sin(2*math.pi*s)+(foot.caught or 0.)*(1-s*s)
    # Through the swing too the foot keeps to its own side of the body, and
    # passes the planted leg under its own hip. A foot the body had already
    # passed when it left the turf comes back over there as it swings.
    # How far something has thrown it off that way is on top, as it lands.
    line = tuple(a+blend*(b-o-a) for a,b,o in zip(foot.anchor, target, foot.astray))
    # Stepping round, it goes round the standing leg with the body, not across.
    wide = HIP_JOINT+_on_the_spot(speed)*min(1., turns/HIP_ROTATION)*(FEET_STANDING-HIP_JOINT)
    beside = own_side(line, side, position, velocity, facing, height, leaned(gait, velocity, facing, height), wide*math.sin(math.pi*s))
    # From far across, it takes the time a leg swings over in.
    over = 1.5*math.dist(line, beside)*rate/((foot.land-foot.lift)*CROSS_SPEED)
    away = _smooth(s/max(.1, min(1., over)))
    point = tuple(p+away*(q-p)+blend*o for p,q,o in zip(line, beside, foot.astray))
    return (*point, radius+lift)


# The pelvis turns with the legs (Saunders' determinants of gait): the hip
# of the leg reaching forward comes forward, about 4° each way walking and
# 8° running, furthest at that foot's heel strike.
PELVIS_TURN = tuple(map(math.radians, (4, 8)))


# It also tilts (list): the hip over the stance leg rides higher than the
# swinging side, most at mid-stance, about 5° walking and 7° running.
PELVIS_LIST = tuple(map(math.radians, (5, 7)))


def pelvis_range(speed, height, style=STYLE):
    """(rotation amplitude, list amplitude, left mid-stance phase)."""
    _, period, duty = gait_timing(speed, height, style)
    flight = period/2-duty*period
    running = min(1., flight/(.2*period/2)) if speed and flight > 0 else 0.
    walking = min(1., speed/1.4)
    turn = walking*PELVIS_TURN[0]+running*(PELVIS_TURN[1]-PELVIS_TURN[0])
    tilt = walking*PELVIS_LIST[0]+running*(PELVIS_LIST[1]-PELVIS_LIST[0])
    middle = duty*touchdown_share(speed, height, style)      # left mid-stance
    return turn*style.pelvis, tilt*style.pelvis, middle


def pelvis_turn(phase, speed, height, style=STYLE):
    """(rotation, list) of the pelvis, each positive with the left hip
    forward or up."""
    turn, tilt, middle = pelvis_range(speed, height, style)
    return (turn*math.cos(2*math.pi*phase), tilt*math.cos(2*math.pi*(phase-middle)))


def current_pelvis(gait, speed, height):
    """The pelvis (rotation, list) the gait carries now."""
    turn, tilt = gait.pelvis if gait.pelvis is not None else pelvis_turn(gait.phase, speed, height, gait.style)
    return turn, tilt+pelvis_lean(gait, speed, height)


def pelvis_lean(gait, speed, height):
    """How far the pelvis inclines with the trunk: a runner leans into a curve
    from the feet, so the outside hip rides above the inside one."""
    return _running(speed, height, gait.style)*gait.lean[1]


def _hip(side, position, facing, height, pelvis=(0., 0.)):
    """Hip joint (x, y) and its height above the pelvis centre."""
    sign = 1. if side == 'left' else -1.
    turn, tilt = pelvis
    forward, left = _frame(facing)
    ahead, lateral = sign*HIP_JOINT*height*math.sin(turn), sign*HIP_JOINT*height*math.cos(turn)
    return tuple(p+ahead*f+lateral*l for p,f,l in zip(position, forward, left))


def _hip_rise(side, pelvis, height):
    return (1. if side == 'left' else -1.)*HIP_JOINT*height*math.sin(pelvis[1])


def roll_ankle(anchor, yaw, pitch, height, side):
    """Ankle of a planted boot pitched on the turf.

    The boot rolls about the ball of the foot (pitch < 0, heel up) or its
    heel (pitch > 0, toes up), which stays where it touches the turf.
    """
    parts = boot_parts(height, side)
    x, _, z = parts[0][0] if pitch < 0 else parts[5][1]
    c, s = math.cos(pitch), math.sin(pitch)
    ahead = x-(x*c-z*s)
    return (anchor[0]+ahead*math.cos(yaw), anchor[1]+ahead*math.sin(yaw),
            ankle_height(height)+z-(x*s+z*c))


# A boot pitches within the ankle's range: ahead of the hip it rolls on its
# heel, toes up to the AAOS 20° dorsiflexion (heel strike); behind it, on
# the ball of the foot, heel up as far as the flat toes bend: their 70°
# (TOE_EXTENSION), about the slanting line of the ball, lets the boot pitch
# 67°. The shank leans forward by then, so the ankle itself is well short of
# its 50° plantarflexion.
HEEL_RISE = math.radians(67)
# Bearing weight, the ankle bends further than the AAOS 20°: 22.5-26° running
# (Fukuchi et al. 2017), about 47° at most in a lunge. The heel leaves the
# turf in between (estimate).
HEEL_LIFTS = math.radians(30)
# Swinging, the ankle comes back to about level on its shin by mid-swing and
# stays there until it sets the boot for the turf (Fukuchi et al. 2017).
SWING_ANKLE = math.radians(3)


def _pitches(hip, anchor, yaw, height):
    ahead = (anchor[0]-hip[0])*math.cos(yaw)+(anchor[1]-hip[1])*math.sin(yaw)
    limit = ANKLE_DORSIFLEXION if ahead > 0 else -HEEL_RISE
    # A foot under the hip stands flat; the roll opens up over a foot length.
    limit *= min(1., abs(ahead)/(FOOT*height))
    return tuple(limit*i/8 for i in range(9))


# The knee never straightens fully on the ground: about 10° walking and, at a
# runner's touchdown and push-off, 17° jogging to 23° sprinting (17.1 ± 2.8°
# at 2.78 m/s to 22.7 ± 3.5° at 8.33 m/s, Willer et al. 2024).
STANCE_KNEE = tuple(map(math.radians, (10, 17, 23)))


# Push-off: the thigh's extension behind the vertical at toe-off rises
# with speed and levels off: 15.5, 18.1, 21.6 and 24.7° at 2.78-4.44 m/s
# (treadmill running, ISBS 2008), 28.7 ± 3.6° in maximal sprinting
# (Frontiers 2019). 29°·(1-exp(-v/2.9 m/s)) passes within about 2.4° of
# each with no threshold between gaits. It bounds single support only:
# walking's push-off ends at the other foot's heel strike, and its rhythm
# then ends contact (``overextended``).
TOE_OFF_THIGH, TOE_OFF_SPEED = math.radians(29), 2.9


def toe_off_thigh(speed):
    """Thigh extension behind the vertical at toe-off, at this speed."""
    return TOE_OFF_THIGH*(1-math.exp(-max(0., speed)/TOE_OFF_SPEED))


def push_off_behind(speed, height, leg):
    """How far behind the hip the ankle pushes off: the thigh at its
    toe-off extension, the knee bent to the stance leg's length ``leg``."""
    upper, lower = THIGH*height, SHIN*height
    bend = math.acos(max(-1., min(1., (leg*leg-upper*upper-lower*lower)/(2*upper*lower))))
    thigh = toe_off_thigh(speed)
    return upper*math.sin(thigh)+lower*math.sin(thigh+bend)


def stance_leg(speed, height, style=STYLE):
    """Hip-to-ankle length of the stance leg at this speed's least knee bend."""
    _, period, duty = gait_timing(speed, height, style)
    flight = period/2-duty*period
    running = min(1., flight/(.2*period/2)) if speed and flight > 0 else 0.
    # Standing still the knees straighten; walking brings in the first 10°.
    walk, jog, sprint = STANCE_KNEE
    fast = min(1., max(0., (speed-JOG_SPEED)/(SPRINT_SPEED-JOG_SPEED)))
    bend = min(1., speed/1.)*walk+running*(jog+fast*(sprint-jog)-walk)
    upper, lower = THIGH*height, SHIN*height
    return math.sqrt(upper*upper+lower*lower+2*upper*lower*math.cos(bend))


def meeting_leg(gait, speed, height):
    """The leg a foot in the air is put down with: as this speed's stance has
    it, but out of a jump its knee is bent as a runner's (19-24° at landing
    after headers, Mancini 2022)."""
    leg = stance_leg(speed, height, gait.style)
    return min(leg, stance_leg(JOG_SPEED, height, gait.style)) if gait.hop and len(gait.hop) > 2 else leg


def _reach(hip, anchor, yaw, pitch, height, side, lift=0., leg=None):
    # Highest hip the stance leg allows over a boot at this pitch and lift.
    leg = leg or (THIGH+SHIN)*height
    ankle = roll_ankle(anchor, yaw, pitch, height, side)
    d = math.dist(hip[:2], ankle[:2])
    return ankle[2]+lift+math.sqrt(max(0., leg*leg-d*d))


def _top(hip, anchor, yaw, height, side, lift=0., leg=None):
    return max(_reach(hip, anchor, yaw, p, height, side, lift, leg) for p in _pitches(hip, anchor, yaw, height))


def stance_pitch(hip, anchor, yaw, height, side, lift=0., leg=None):
    """Least boot pitch that lets the leg reach a hip at this height.

    A foot under the body stays flat; it rolls onto its heel ahead of the
    body or its ball behind it only as far as the leg needs.
    """
    if _reach(hip, anchor, yaw, 0., height, side, lift, leg) >= hip[2]:
        return 0.
    best = max(_pitches(hip, anchor, yaw, height), key=lambda p: _reach(hip, anchor, yaw, p, height, side, lift, leg))
    low, high = 0., best
    for _ in range(16):
        mid = (low+high)/2
        low, high = (low, mid) if _reach(hip, anchor, yaw, mid, height, side, lift, leg) >= hip[2] else (mid, high)
    return high


def shin_lean(hip, ankle, yaw, height):
    """How far the shin leans forward over a boot heading ``yaw``."""
    forward = (math.cos(yaw), math.sin(yaw), 0.)
    knee, ankle = solve_limb(hip, ankle, forward, THIGH*height, SHIN*height, max_bend=KNEE_FLEXION)
    return math.atan2(sum((k-a)*f for k,a,f in zip(knee, ankle, forward)), knee[2]-ankle[2])


def heel_up(pitch, hip, anchor, yaw, height, side):
    """``pitch``, or as far up on the ball of the foot from there as the ankle
    needs where the shin leans further over the boot than it bends."""
    def bends(p):
        return p+shin_lean(hip, roll_ankle(anchor, yaw, p, height, side), yaw, height) <= HEEL_LIFTS
    if bends(pitch):
        return pitch
    low, high = pitch, -HEEL_RISE
    for _ in range(16):
        mid = (low+high)/2
        low, high = (low, mid) if bends(mid) else (mid, high)
    return high


# Legs take this long (s) to fold up under a hop, and again to come down (estimate).
HOP_FOLDS = .15
# In a jump the toes hang this far (18-22° at landing after headers, Mancini
# 2022, Weinhandl 2024).
JUMP_ANKLE = math.radians(-20)
# and its feet are this far (stature) up under it: knees at about 65° (estimate).
JUMP_TUCK = .085
# To spring from standing or walking it first drops at this share of g, then
# drives up at these net shares off one foot and off two: about 1.8 and 2.3
# body weights of push, as in jumps with a dip (estimates).
SPRINGS = .7, .8, 1.3


# It dips no further than this (stature; knees at about 90-100°, as they are at
# the deepest of a jump, 70-97°): to go higher it drives harder.
SPRING_DIP = .14


# Walking into it, it springs while the foot it stands on goes from about half
# this (m) ahead of it to half this behind (estimate); slower, off both feet.
SPRING_TRAVEL, WALKS_IN = .6, .5


def _spring_time(up, drive):
    fall = SPRINGS[0]*GRAVITY
    return up/math.sqrt(1+drive/fall)*(1/fall+1/drive)+up/drive


def spring_drive(up, feet, height, speed=0.):
    """The net push (m/s²) that body gives off one or two feet to leave at
    ``up`` m/s, moving at ``speed``."""
    drive = max(SPRINGS[feet]*GRAVITY, up*up/2/(SPRING_DIP*height))
    while speed > WALKS_IN and drive < (LEG_FORCE-1)*GRAVITY and _spring_time(up, drive)*speed > SPRING_TRAVEL:
        drive *= 1.1
    return drive


def running_spring(speed, height, style=None):
    """The fastest a runner's leg throws it up (m/s) in the contact it has: a
    half sine's mean of its hardest push, and no more than over the few
    centimetres a running leg straightens (2.8 m/s, .4 m, as this gait has it
    at 3-5 m/s). Slower than that it dips first."""
    _, period, duty = gait_timing(speed, height, style)
    return min(2.8, (LEG_FORCE*2/math.pi-1)*GRAVITY*duty*period) if _running(speed, height, style) else math.inf


def spring_time(up, feet, height, speed=0.):
    """Seconds a body dips and drives, off one or two feet, to leave at ``up`` m/s."""
    return _spring_time(up, spring_drive(up, feet, height, speed))


def spring_carry(up, height, speed=0., style=None):
    """How long (s) at the speed its push along the turf ends up giving is as
    far as a body goes while its legs give that push, evenly but for the last
    tenth (movement.SPRUNG). A running contact is too short for it to matter."""
    if _running(speed, height, style): return 0.
    drive = spring_drive(up, 2 if speed <= WALKS_IN else 1, height, speed)
    return ((up/math.sqrt(1+drive/(SPRINGS[0]*GRAVITY))+.9*up)/2+.1*up)/drive


# People keep their steps to a beat up to 30% slower and 15% quicker than their
# own (doi 10.1371/journal.pone.0127894); jumpers fit the steps they have left
# to the time they have left (doi 10.1016/j.humov.2005.07.002).
STEP_PACE = .70, 1.15


def step_pace(gait, wait, speed, height):
    """How much quicker than usual a walker steps for a foot to land in ``wait`` s."""
    _, period, _ = gait_timing(speed, height, gait.style)
    to = min((at-gait.phase) % 1 for _,at in SIDES)*period
    paces = [(to+n*period/2)/wait for n in range(1+max(0, math.ceil((wait-to)*2/period)+1))]
    return min((min(STEP_PACE[1], max(STEP_PACE[0], p)) for p in paces if p), key=lambda p: (min(abs(p-q) for q in paces), abs(math.log(p))))


def springs_from(gait, position, velocity, facing, height, up):
    """Whether a standing or walking body can spring now to leave at ``up``
    m/s: walking, a foot has to stay under it for as long as that takes."""
    speed = math.hypot(*velocity)
    if speed <= WALKS_IN: return True
    ahead = max(sum((a-p)*v for a,p,v in zip(foot.anchor, position, velocity))/speed for foot in (gait.left, gait.right) if foot.lift is None)
    return ahead+SPRING_TRAVEL/2 >= speed*spring_time(up, 1, height, speed)


def in_flight(gait, rise, hop):
    """``gait`` with the body in the air, as a look ahead sees a jump."""
    def up(foot):
        return foot if foot.lift is not None else replace(foot, lift=gait.phase-.1, land=gait.phase+.3)
    return replace(gait, left=up(gait.left), right=up(gait.right), rise=(*rise, 0., None), hop=hop)


def hop_share(since, left):
    """How far (0-1) feet are drawn up ``since`` s after a hop's take-off and
    ``left`` s before its legs reach the turf: in a short one, hardly."""
    return _smooth(since/HOP_FOLDS)*_smooth(left/HOP_FOLDS)


def hop_times(gait, position, velocity, facing, height, time):
    """Seconds since a hop's take-off and until its legs reach the turf, or None."""
    if not gait.hop or len(gait.hop) < 3: return None
    high = gait.rise[0]-meeting_rise(gait, 'left', position, velocity, facing, height)
    return time-gait.hop[2], max(0., gait.rise[1]+math.sqrt(max(0., gait.rise[1]**2+2*GRAVITY*high)))/GRAVITY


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


def _smooth(x):
    x = min(1., max(0., x))
    return x*x*(3-2*x)


# Where two pelvis preferences cross, the body does not switch from one to
# the other within a tick: a soft maximum rounds the corner over about this
# many metres of difference (never lower than either).
SOFT_DROP = .01


def _soft_max(a, b, e):
    return (a+b+math.sqrt((a-b)*(a-b)+e*e))/2 if e else max(a, b)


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
    speed = math.hypot(*velocity)
    if not speed:
        return 0.
    _, _, duty = gait_timing(speed, height, gait.style)
    land, leave = contact_travel(gait, velocity, facing, height, slowing, leg)
    level = 0.
    for side, at in SIDES:
        base = tuple(p+o for p,o in zip(position, _foot_offset(side, facing, height, velocity)))
        # Touchdown, then push-off a duty factor of the stride later.
        for reach, phase in ((land, at), (leave, at+duty)):
            turn, tilt = pelvis_turn(phase, speed, height, gait.style)
            pelvis = turn, tilt+pelvis_lean(gait, speed, height)
            hip = _hip(side, position, facing, height, pelvis)
            anchor = own_side(tuple(h+r for h,r in zip(base, reach)), side, position, velocity, facing, height, leaned(gait, velocity, facing, height))
            level = max(level, HIP*height+BOOT_SOLE+_hip_rise(side, pelvis, height)-_top(hip, anchor, facing, height, side, leg=leg))
    return min(LOWEST_HIPS*height, level)


# The most one leg pushes the ground with: peak vertical forces reach 3.6 BW
# running and 4.2 BW hopping on one leg at top speed (Weyand et al. 2010).
LEG_FORCE = 4.5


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
    leg = stance_leg(speed, height, gait.style)
    level = running_level(gait, position, velocity, facing, height, braking(gait.lean, velocity, facing, height, gait.style), leg)
    # Every step the hips also dip a little as the leg takes the landing.
    low = -gait.rise[0]-level-GRAVITY*(time-contact)/2*contact/2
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


# --- Feet and boots (experimental). Proportions of the foot, as fractions of
# foot length FL from the back of the heel unless stated:
# foot length .152 of stature (Drillis & Contini; 15.1% in adult men, Robbins
# 1986); breadth at the ball .38 FL and heel breadth .26 FL (ANSUR II men's
# medians 10.2 and 7.2 cm on a 27.1 cm foot); ankle joint .23 FL, first and
# fifth metatarsal heads .72 and .63 FL (3D foot scans, Bioengineering 2023;
# ANSUR II heel-to-ball 20.1 cm); joint heights from the ankle landmark above.
FOOT, BALL_BREADTH, HEEL_BREADTH = .152, .38, .26
ANKLE_FROM_HEEL, FIRST_MTP, FIFTH_MTP = .23, .72, .63
# AAOS: the big toe extends up to 70° at the ball of the foot.
TOE_EXTENSION = math.radians(70)
# A boot is two sizes (2 x 8.47 mm) longer than the foot (ISO/TS 19407). Its
# upper is 1.75-2.6 mm of leather (doi 10.1088/1757-899X/50/1/012028) over a
# sock; its sole's 12 mm of plate and insole are an estimate. The studs of a
# firm-ground boot, 10-12 mm (PMC5480019), sink into the turf, so
# the outsole meets the surface; off it they stand out from the sole.
TOE_ROOM, BOOT_SOLE, BOOT_UPPER = 2*8.47e-3, .012, .003
STUDS, STUD_TIP = .012, .005


def shoe_size(height, foot=FOOT):
    """Estimated boot size from stature, by the ISO/TS 19407 conversions."""
    length = foot*height*1000
    half = lambda x: round(2*x)/2
    uk = half((length+2*8.47)/8.47-25)
    return dict(foot_mm=round(length), mondopoint=5*round(length/5),
                uk=uk, us=uk+1, eu=half((length+2*6.67)/6.67))


def ankle_height(height):
    """Ankle joint above the turf when standing in boots."""
    return ANKLE*height+BOOT_SOLE


@functools.lru_cache(maxsize=256)
def boot_parts(height, side):
    """The boot's collision parts in the foot frame, the ankle joint at the origin.

    x runs from heel to toe, y towards the foot's own left, z up. Each row is
    a bar: (one end, the other, radius, is_toe, is_stud). The toe rows turn
    about the line through their roots at the first and fifth metatarsal heads.

    Along from the heel, across towards the little toe, radius and, for an end
    not on the sole, height over it are shares of foot length. They are fitted
    to what a ball and a limb meet, from all sides, of the mean of 91 feet
    scanned under full body weight (Schuster et al., doi 10.48610/a559c92) in
    a boot: a ball met with a level foot lies 1.5 mm off, where one foot is
    about 4 mm off another. The inside bar leaves the sole behind the ball of the foot,
    for the arch.
    """
    fl = FOOT*height
    out = 1. if side == 'left' else -1.     # towards the little toe
    sole = -ankle_height(height)
    def bar(radius, *ends, toe=False):
        r = radius*fl+BOOT_UPPER
        return (*(((at-ANKLE_FROM_HEEL)*fl, out*across*fl, sole+(BOOT_SOLE+up[0]*fl if up else r))
                  for at,across,*up in ends), r, toe, False)
    def studs(*ends, toe=False):
        return (*(((at-ANKLE_FROM_HEEL)*fl, out*across*fl, sole-STUDS+STUD_TIP) for at,across in ends), STUD_TIP, toe, True)
    return (bar(.096, (FIRST_MTP, -.086), (.452, -.030, .076)),     # inside, up into the arch
            bar(.075, (.650, .108), (.125, .045)),                  # outside
            bar(.061, (1-.061+TOE_ROOM/fl, -.118), (FIRST_MTP, -.125), toe=True),       # big toe
            bar(.055, (.858, .089), (FIFTH_MTP, .134), toe=True),   # little toes
            bar(.119, (.537, -.033, .102), (.231, -.017, .251)),    # instep
            bar(.106, (.333, -.042, .126), (.106, -.005)),          # heel, and up under the ankle
            bar(.058, (.997, -.074), (.843, .096), toe=True),       # toe cap, from the big toe round to the little ones
            studs((.12, -.06), (.12, .05)),
            studs((.70, -.13), (.60, .13)),
            studs((.87, -.14), (.87, .06), toe=True))


def _mtp_axis(rows):
    (x1,y1,z1), (x5,y5,z5) = rows[2][1], rows[3][1]     # the roots of the big and little toes
    # Oriented towards the foot's own left on either foot, so a positive
    # turn about it bends the toes the same way on both.
    sign = math.copysign(1/math.dist((x1,y1,z1), (x5,y5,z5)), y1-y5)
    return (x5,y5,z5), ((x1-x5)*sign, (y1-y5)*sign, (z1-z5)*sign)


def _rotate(v, axis, angle):
    # Rodrigues rotation of v about a unit axis.
    c, s = math.cos(angle), math.sin(angle)
    d = sum(a*b for a,b in zip(v,axis))
    cross = (axis[1]*v[2]-axis[2]*v[1], axis[2]*v[0]-axis[0]*v[2], axis[0]*v[1]-axis[1]*v[0])
    return tuple(a*c+b*s+k*d*(1-c) for a,b,k in zip(v,cross,axis))


@functools.lru_cache(maxsize=256)
def _toes(height, side, toe):
    """The boot's toe rows, bent up by ``toe`` at the ball of the foot."""
    rows = boot_parts(height, side)
    point, axis = _mtp_axis(rows)
    bend = lambda end: tuple(p+q for p,q in zip(point, _rotate(tuple(a-b for a,b in zip(end, point)), axis, -toe)))
    return tuple((bend(a), bend(b), *rest) for a,b,*rest in rows if rest[1])


def on_edge(ankle, forward, pitch, roll, height, side):
    """Where the ankle of a boot goes as it tips by ``roll``, the edge of the
    sole it tips onto staying where it is at the ball of the foot."""
    rows = boot_parts(height, side)
    # (The toes bend out of the way, all but the roots of the first two bars.)
    ends = [(*end, r) for a,b,r,toe,stud in rows if not toe and not stud for end in (a, b)]+[(*b, r) for _,b,r,toe,_ in rows if toe][:2]
    cp, sp, cr, sr = math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    def lowest(cr, sr): return min(x*sp+(y*sr+z*cr)*cp-r for x,y,z,r in ends)
    _, y, z = min((rows[0][0], rows[1][0]), key=lambda end: end[1]*roll)
    ahead, across = (y*sr+z*cr-z)*sp, y-(y*cr-z*sr)
    return (ankle[0]+ahead*forward[0]-across*forward[1], ankle[1]+ahead*forward[1]+across*forward[0], ankle[2]+lowest(1., 0.)-lowest(cr, sr))


def pose_boot(ankle, forward, pitch, roll, toe, height, side):
    """World (one end, the other, radius) of each part of the boot.

    pitch > 0 lifts the toes, roll > 0 lifts the foot's right edge, as in
    ankle_tilt; toe > 0 bends the toes up at the ball of the foot.
    """
    cp, sp, cr, sr = math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    (ax, ay, az), (fx, fy, *_) = ankle, forward
    def place(end):
        x, y, z = end
        across, up = y*cr-z*sr, y*sr+z*cr
        axial = x*cp-up*sp
        return (ax+axial*fx-across*fy, ay+axial*fy+across*fx, az+x*sp+up*cp)
    toes = iter(_toes(height, side, toe) if toe else ())
    return [(place(a), place(b), r) for a,b,r,*_ in (next(toes) if toe and row[3] else row for row in boot_parts(height, side))]


def rests_at(zone, s=0.):
    """How high above the turf a part's bone lies at ``s`` along it when it rests there: no stud holds a body up, it sinks in."""
    return -math.inf if zone.radius == STUD_TIP else zone.radius+s*zone.taper


def fit_boot(ankle, forward, pitch, roll, ground, height, side):
    """Turn the boot as the ankle asks, but never into the turf.

    The foot gives up pitch and roll towards level until its heel, midfoot
    and ball clear the ground and the toes can too, bent up at the ball of
    the foot within their 70° limit; then the toes bend only as far as needed.
    Its studs sink in.
    """
    floor = ground-ankle[2]-1e-12
    foot, flat = ([row[:3] for row in boot_parts(height, side) if row[3] == toe and not row[4]] for toe in (False, True))
    def clears(rows, scale):
        cp, sp, cr, sr = math.cos(scale*pitch), math.sin(scale*pitch), math.cos(scale*roll), math.sin(scale*roll)
        return all(x*sp+(y*sr+z*cr)*cp-r >= floor for a,b,r in rows for x,y,z in (a, b))
    most = [row[:3] for row in _toes(height, side, TOE_EXTENSION) if not row[4]]
    fits = lambda scale: clears(foot, scale) and clears(most, scale)
    scale = 1.
    if not fits(1.):
        low, high = 0., 1.
        for _ in range(30):
            mid = (low+high)/2
            low, high = (mid, high) if fits(mid) else (low, mid)
        scale = low
    # Turning about the axis, an end of a toe part rises as a cosine of the bend:
    # it bends to where that first has it on the turf. The roots are on the axis.
    toe, (point, axis) = 0., _mtp_axis(boot_parts(height, side))
    cp, sp, cr, sr = math.cos(scale*pitch), math.sin(scale*pitch), math.cos(scale*roll), math.sin(scale*roll)
    height_of = lambda x, y, z: x*sp+(y*sr+z*cr)*cp
    roots = [row[1] for row in flat[:2]]
    for tip,r in ((end,r) for *ends,r in flat for end in ends if end not in roots):
        if height_of(*tip)-r >= floor: continue
        off = [p-q for p,q in zip(tip, point)]; along = sum(p*q for p,q in zip(off, axis))
        still = height_of(*(p+along*q for p,q in zip(point, axis)))-r-floor
        turns = height_of(*(p-along*q for p,q in zip(off, axis)))
        rises = -height_of(axis[1]*off[2]-axis[2]*off[1], axis[2]*off[0]-axis[0]*off[2], axis[0]*off[1]-axis[1]*off[0])
        toe = max(toe, math.atan2(rises, turns)-math.acos(max(-1., min(1., -still/math.hypot(rises, turns))))+1e-9)
    toe = min(toe, TOE_EXTENSION)
    return pose_boot(ankle, forward, scale*pitch, scale*roll, toe, height, side)
