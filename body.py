"""Connected two-segment limb geometry. No independent physics or animation clock."""
import math

# Nominal stature ratios; upper-body values are provisional reference lengths.
THIGH, SHIN = .232, .247
UPPER_ARM, FOREARM, TRUNK = .172, .157, .30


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


def connected_leg(zones, neutral, side, forward):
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
    hip=tuple(a+.0383333333333333*height*b for a,b in zip(thighs[-1],axis))
    knee,end=solve_limb(hip,target,(*forward[:2],0.),upper,lower,max_bend=math.radians(135))
    from dataclasses import replace
    # Foot pitch is relative to the shin, not the world. Prefer a level foot
    # where the ankle range permits it; retain existing sphere spacing.
    shin_pitch=-math.atan2(sum((k-e)*f for k,e,f in zip(knee,end,forward)),knee[2]-end[2])
    pitch=shin_pitch+max(math.radians(-45),min(math.radians(20),-shin_pitch))
    out=[]
    for z in zones:
        if z.zone==foot:
            offset=tuple(p-t for p,t in zip(z.centre,target))
            along=sum(a*b for a,b in zip(offset,forward))
            centre=tuple(end[i]+offset[i]+forward[i]*(along*(math.cos(pitch)-1)-offset[2]*math.sin(pitch)) for i in range(2))+(end[2]+along*math.sin(pitch)+offset[2]*math.cos(pitch),)
        elif z.zone in (shin,thigh):
            a,b=(end,knee) if z.zone==shin else (knee,hip)
            # Preserve the original ordering and relative spacing of spheres.
            fraction=(.35 if z.zone==shin else .18) if z.centre==next(n.centre for n in neutral if n.zone==z.zone) else (.78 if z.zone==shin else .61)
            centre=tuple(x+fraction*(y-x) for x,y in zip(a,b))
        else:
            out.append(z); continue
        out.append(replace(z,centre=centre))
    return tuple(out)


def connected_arms(zones, forward):
    """Repose existing arm spheres from shoulder, elbow and hand targets."""
    from dataclasses import replace
    out = list(zones)
    for side in ('left', 'right'):
        indices = [i for i,z in enumerate(zones) if z.zone == side+'_arm']
        hand = next(i for i,z in enumerate(zones) if z.zone == side+'_hand')
        shoulder = zones[indices[0]].centre
        height = zones[hand].radius/.04
        bend = tuple(a-b for a,b in zip(zones[indices[1]].centre, shoulder))
        # Prefer the original outward elbow direction; forward breaks a straight-pose tie.
        if math.hypot(*bend) < 1e-12:
            bend = forward
        elbow, wrist = solve_limb(shoulder, zones[hand].centre, bend,
                                  UPPER_ARM*height, FOREARM*height,
                                  max_bend=math.radians(145))
        out[indices[1]] = replace(zones[indices[1]], centre=tuple((a+b)/2 for a,b in zip(shoulder,elbow)))
        out[indices[2]] = replace(zones[indices[2]], centre=tuple((a+b)/2 for a,b in zip(elbow,wrist)))
        out[hand] = replace(zones[hand], centre=wrist)
    return tuple(out)
