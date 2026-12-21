"""Connected two-segment limb geometry. No independent physics or animation clock."""
import math

# Joint landmark heights above the floor as fractions of stature: Drillis and
# Contini (1966), as tabulated in Winter (2009), Fig. 4.1. Segment lengths are
# their differences, so the limb chain is consistent by construction.
ANKLE, KNEE, HIP, WRIST, ELBOW, SHOULDER = .039, .285, .530, .485, .630, .818
THIGH, SHIN = HIP-KNEE, KNEE-ANKLE
UPPER_ARM, FOREARM, TRUNK = SHOULDER-ELBOW, ELBOW-WRIST, SHOULDER-HIP
# Upper thigh sphere height in ball.standing_contact_zones' layout (stature units).
THIGH_SPHERE = .45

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


def ankle_tilt(shin, forward, clearance, half_length, side):
    pitch = -math.atan2(sum(a*b for a,b in zip(shin, forward[:2])), shin[2])
    roll = -math.atan2(shin[1]*forward[0]-shin[0]*forward[1], shin[2])
    pitch += max(math.radians(-45), min(math.radians(20), -pitch))
    # Brockett and Chapman (2016): about 23° inversion and 12° eversion.
    sign=1 if side=='left' else -1
    roll += sign*max(math.radians(-23), min(math.radians(12), -sign*roll))
    limit = math.asin(min(1., max(0., clearance) / half_length))
    return max(-limit, min(limit, pitch)), roll


def leg_target(hip, target, floor, upper, lower, forward):
    """Keep the ankle below the hip and inside the reachable ground slice."""
    x,y,z = (t-h for h,t in zip(hip,target))
    z = max(floor-hip[2], min(-.35*upper, z))
    ahead = max(.55*z, min(-1.4*z, x*forward[0]+y*forward[1]))
    across = max(.63*z, min(-.63*z, -x*forward[1]+y*forward[0]))
    span = math.hypot(ahead, across)
    reach = math.sqrt(max(0., (upper+lower)**2-z*z))
    scale = min(1., reach/span) if span else 1.
    return (hip[0]+scale*(ahead*forward[0]-across*forward[1]),
            hip[1]+scale*(ahead*forward[1]+across*forward[0]), hip[2]+z)


def hip_angles(hip, knee, forward, side):
    x,y,z = (b-a for a,b in zip(hip,knee))
    ahead=x*forward[0]+y*forward[1]
    across=(y*forward[0]-x*forward[1])*(1 if side=='left' else -1)
    return math.atan2(ahead,-z), math.atan2(across,math.hypot(ahead,z))




def solve_leg(hip, target, floor, upper, lower, forward, side):
    ankle=leg_target(hip,target,floor,upper,lower,forward)
    bend=(*forward[:2],0.)

    def solve(at):
        return solve_limb(hip,at,bend,upper,lower,max_bend=KNEE_FLEXION)

    def allowed(knee):
        flex,abduction=hip_angles(hip,knee,forward,side)
        return HIP_FLEXION[0]<=flex<=HIP_FLEXION[1] and HIP_ABDUCTION[0]<=abduction<=HIP_ABDUCTION[1]

    knee,end=solve(ankle)
    if allowed(knee):
        return knee,end
    # Shorten the requested excursion towards a grounded stance. Re-solve
    # both segments so a joint limit cannot separate the ankle from the knee.
    rest=leg_target(hip,(hip[0],hip[1],floor),floor,upper,lower,forward)
    knee,end=solve(rest)
    low,high=0.,1.
    for _ in range(18):
        mid=(low+high)/2
        trial=tuple(a+mid*(b-a) for a,b in zip(rest,ankle))
        candidate,foot=solve(trial)
        if allowed(candidate):
            low=mid
            knee,end=candidate,foot
        else:
            high=mid
    return knee,end


def connected_leg(zones, neutral, side, forward, *, ground=0.):
    """Pose existing leg spheres from the same hip, knee and foot target.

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
    radius=next(z.radius for z in neutral if z.zone==foot)
    knee,end=solve_leg(hip,target,ground+radius,upper,lower,forward,side)
    from dataclasses import replace
    shin_axis=tuple(k-e for k,e in zip(knee,end))
    pitch,roll=ankle_tilt(shin_axis,forward,end[2]-ground-radius,.035*height,side)
    cp,sp,cr,sr=math.cos(pitch),math.sin(pitch),math.cos(roll),math.sin(roll)
    out=[]
    fractions={shin: iter((.35,.78)), thigh: iter((.18,.61))}
    for z in zones:
        if z.zone==foot:
            offset=tuple(p-t for p,t in zip(z.centre,target))
            along=sum(a*b for a,b in zip(offset,forward))
            lateral=-offset[0]*forward[1]+offset[1]*forward[0]
            across=lateral*cr-offset[2]*sr
            up=lateral*sr+offset[2]*cr
            axial=along*cp-up*sp
            centre=(end[0]+axial*forward[0]-across*forward[1],
                    end[1]+axial*forward[1]+across*forward[0],
                    end[2]+along*sp+up*cp)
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
    """Unit vector from the torso spheres to the chest spheres."""
    def mean(name):
        points = [z.centre for z in zones if z.zone == name]
        return tuple(sum(p[i] for p in points)/len(points) for i in range(3))
    delta = tuple(b-a for a,b in zip(mean('torso'), mean('chest')))
    length = math.hypot(*delta)
    return tuple(v/length for v in delta)


def connected_arms(zones, forward):
    """Repose existing arm spheres from shoulder, elbow and hand targets."""
    from dataclasses import replace
    out = list(zones)
    for side in ('left', 'right'):
        indices = [i for i,z in enumerate(zones) if z.zone == side+'_arm']
        hand = next(i for i,z in enumerate(zones) if z.zone == side+'_hand')
        height = zones[hand].radius/.04
        # The glenohumeral joint sits above the shoulder collider sphere,
        # along the trunk's own axis (so trunk lean carries it).
        up = trunk_axis(zones)
        shoulder = tuple(c+(SHOULDER-ARM_SPHERE)*height*u for c,u in zip(zones[indices[0]].centre, up))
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
        def solve(at):
            return solve_limb(shoulder, at, bend, upper, lower, max_bend=ELBOW_FLEXION)
        def allowed(elbow):
            flexion, abduction = hip_angles(shoulder, elbow, forward, side)
            return SHOULDER_FLEXION[0] <= flexion <= SHOULDER_FLEXION[1] and abduction >= SHOULDER_ABDUCTION
        elbow, wrist = solve(target)
        if not allowed(elbow):
            # As at the hip: shorten the reach towards the resting arm until
            # the shoulder is back inside its range.
            hanging = tuple(s+.999*(upper+lower)*r for s,r in zip(shoulder, rest))
            low, high = 0., 1.
            elbow, wrist = solve(hanging)
            for _ in range(18):
                mid = (low+high)/2
                candidate = solve(tuple(a+mid*(b-a) for a,b in zip(hanging, target)))
                if allowed(candidate[0]):
                    low = mid
                    elbow, wrist = candidate
                else:
                    high = mid
        out[indices[1]] = replace(zones[indices[1]], centre=tuple((a+b)/2 for a,b in zip(shoulder,elbow)))
        out[indices[2]] = replace(zones[indices[2]], centre=tuple((a+b)/2 for a,b in zip(elbow,wrist)))
        out[hand] = replace(zones[hand], centre=wrist)
    return tuple(out)
