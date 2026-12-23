"""Ball contacts: impulses, joint contacts, first touch, body parts."""
import math
from dataclasses import dataclass
from utils import replace
from .air import BALL_MASS, BALL_RADIUS, restitution_at
from .ground import DEFAULT_SURFACE

def swept_contact(start,end,centre,radius):
    """First contact fraction along a segment against a sphere."""
    delta=tuple(b-a for a,b in zip(start,end))
    offset=tuple(a-b for a,b in zip(start,centre))
    c=sum(v*v for v in offset)-radius*radius
    if c<=0: return 0.0
    a=sum(v*v for v in delta)
    if not a: return None
    b=sum(u*v for u,v in zip(offset,delta))
    disc=b*b-a*c
    if disc<0: return None
    t=(-b-math.sqrt(disc))/a
    return t if 0<=t<=1 else None

def contact_impulse(velocity,spin,normal,surface_velocity=(0,0,0),restitution=.55,friction=.2,tangential_restitution=0.,body_mass=math.inf,restitution_table=None):
    """Rigid thin-shell sphere, Coulomb-limited tangential impulse.
    Unit normal points from surface toward ball. Coefficients provisional.
    Body mass is translational effective mass; infinity represents a fixed surface.
    Tangential restitution is opt-in pending surface measurements.
    """
    if not (0<=restitution<=1 and 0<=tangential_restitution<=1 and math.isfinite(friction) and friction>=0 and body_mass>0):
        raise ValueError("Invalid contact coefficients or body mass")
    if any(len(v)!=3 or not all(math.isfinite(x) for x in v) for v in (velocity,spin,normal,surface_velocity)) or not math.isclose(math.hypot(*normal),1,rel_tol=0,abs_tol=1e-9):
        raise ValueError("Contact requires finite 3D vectors and a unit normal")
    def cross(a,b):
        return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
    arm=tuple(-BALL_RADIUS*n for n in normal)
    slip=tuple(v+w-u for v,w,u in zip(velocity,cross(spin,arm),surface_velocity))
    inward=sum(v*n for v,n in zip(slip,normal))
    if inward>=0: return velocity,spin
    inertia=2*BALL_MASS*BALL_RADIUS**2/3
    if restitution_table is not None:
        restitution=restitution_at(-inward,restitution_table)
    inverse_mass=1/BALL_MASS+1/body_mass
    normal_impulse=-(1+restitution)*inward/inverse_mass
    tangent=tuple(v-inward*n for v,n in zip(slip,normal))
    speed=math.hypot(*tangent)
    tangent_mass=1/(inverse_mass+BALL_RADIUS**2/inertia)
    magnitude=min(friction*normal_impulse,(1+tangential_restitution)*speed*tangent_mass)
    impulse=tuple(normal_impulse*n-magnitude*t/speed if speed else normal_impulse*n for n,t in zip(normal,tangent))
    return (tuple(v+j/BALL_MASS for v,j in zip(velocity,impulse)),
            tuple(w+j/inertia for w,j in zip(spin,cross(arm,impulse))))

def solve_contacts(velocity,spin,contacts,*,tolerance=1e-12,max_iterations=1000):
    """Resolve every simultaneous ball contact together (projected Gauss-Seidel).

    ``contacts`` are mappings with the arguments ``contact_impulse`` takes:
    ``normal`` (unit, surface toward ball), ``surface_velocity``,
    ``restitution``, ``friction`` and ``body_mass`` (infinity is a fixed
    surface). Each surface is a free body of its effective mass during the
    solve, exactly as in ``contact_impulse``; its prescribed velocity is not
    changed afterwards. A surface the ball merely touches (not approaching)
    takes part with zero rebound, so a limb can press the ball into the pitch
    and the pitch pushes back in the same solve. Normal impulses are
    non-negative and the Coulomb cone limits the tangential impulse against
    the accumulated normal impulse, including the spin the friction changes.

    One approaching contact reproduces ``contact_impulse``. Returns
    ``(velocity, spin, info)``; ``info`` reports iterations, convergence and
    the accumulated impulses so callers can audit momentum and energy.
    """
    if not contacts: return velocity,spin,dict(iterations=0,converged=True,normal=(),tangent=(),residual=0.)
    def cross(a,b):
        return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
    inertia=2*BALL_MASS*BALL_RADIUS**2/3
    rows=[]
    for c in contacts:
        normal=tuple(c['normal']); surface=tuple(c.get('surface_velocity',(0,0,0)))
        e=c.get('restitution',.55); f=c.get('friction',.2); mass=c.get('body_mass',math.inf)
        if c.get('tangential_restitution',0.):
            raise ValueError("Joint contacts support no tangential restitution")
        if not (0<=e<=1 and math.isfinite(f) and f>=0 and mass>0):
            raise ValueError("Invalid contact coefficients or body mass")
        if any(len(x)!=3 or not all(math.isfinite(y) for y in x) for x in (velocity,spin,normal,surface)) or not math.isclose(math.hypot(*normal),1,rel_tol=0,abs_tol=1e-9):
            raise ValueError("Contact requires finite 3D vectors and a unit normal")
        rows.append(dict(n=normal,u=surface,e=e,f=f,inv=0. if mass==math.inf else 1/mass,arm=tuple(-BALL_RADIUS*x for x in normal)))
    def run(scale):
        v=list(velocity); w=list(spin)
        def slip(r,body):
            s=cross(w,r['arm'])
            return tuple(v[i]+s[i]-r['u'][i]-body[i] for i in range(3))
        for r in rows:
            r['body']=[0.,0.,0.]; r['jn']=0.; r['jt']=[0.,0.,0.]
            inward=sum(a*b for a,b in zip(slip(r,r['body']),r['n']))
            r['target']=-scale*r['e']*inward if inward<0 else 0.
        def push(r,impulse):
            for i in range(3):
                v[i]+=impulse[i]/BALL_MASS; r['body'][i]-=impulse[i]*r['inv']
            spun=cross(r['arm'],impulse)
            for i in range(3): w[i]+=spun[i]/inertia
        converged=False; residual=math.inf
        for iteration in range(1,max_iterations+1):
            change=0.
            for r in rows:
                n=r['n']; kn=1/BALL_MASS+r['inv']
                vn=sum(a*b for a,b in zip(slip(r,r['body']),n))
                new=max(0.,r['jn']+(r['target']-vn)/kn); dj=new-r['jn']; r['jn']=new
                if dj: push(r,tuple(dj*x for x in n)); change=max(change,abs(dj)/BALL_MASS)
                s=slip(r,r['body']); inward=sum(a*b for a,b in zip(s,n))
                tangent=tuple(a-inward*b for a,b in zip(s,n))
                kt=1/(1/BALL_MASS+r['inv']+BALL_RADIUS**2/inertia)
                wanted=tuple(j-kt*x for j,x in zip(r['jt'],tangent))
                length=math.hypot(*wanted); limit=r['f']*r['jn']
                if length>limit: wanted=tuple(x*limit/length for x in wanted) if length else wanted
                dp=tuple(a-b for a,b in zip(wanted,r['jt'])); r['jt']=list(wanted)
                if any(dp): push(r,dp); change=max(change,math.hypot(*dp)/BALL_MASS)
            residual=change
            if change<=tolerance: converged=True; break
        return v,w,iteration,converged,residual
    def energy_change(v,w):
        """Ball plus every finite surface as a free body of its effective mass."""
        gain=.5*BALL_MASS*(sum(x*x for x in v)-sum(x*x for x in velocity))+.5*inertia*(sum(x*x for x in w)-sum(x*x for x in spin))
        for r in rows:
            if r['inv']:
                d=[-(r['jn']*n+t)*r['inv'] for n,t in zip(r['n'],r['jt'])]
                gain+=sum(.5*(x*x)/r['inv']+u*x/r['inv'] for x,u in zip(d,r['u']))
        return gain
    scale=1.
    v,w,iterations,converged,residual=run(scale)
    # Newton restitution applied at several contacts at once can return more
    # energy than went in (a ball squeezed between two rebounding surfaces).
    # Restitution coefficients are upper bounds: take the largest common scale
    # that does not create energy. One contact never needs it.
    budget=1e-9*(1+.5*BALL_MASS*sum(x*x for x in velocity)+.5*inertia*sum(x*x for x in spin))
    if len(rows)>1 and energy_change(v,w)>budget:
        lo,hi=0.,1.
        for _ in range(40):
            mid=(lo+hi)/2
            out=run(mid)
            if energy_change(out[0],out[1])>budget: hi=mid
            else: lo=mid
        scale=lo
        v,w,iterations,converged,residual=run(scale)
    return (tuple(v),tuple(w),dict(iterations=iterations,converged=converged,residual=residual,restitution_scale=scale,
            normal=tuple(r['jn'] for r in rows),tangent=tuple(tuple(r['jt']) for r in rows)))


def player_contact_restitution(event):
    # Provisional cushioning coefficient of a sole and of a keeper's hands. A foot,
    # thigh or chest that receives a ball cushions it by moving (plan_receiving_control).
    return .55*(1-event['control_quality']) if event.get('action') in ('sole_control','hand_save') else .55


def _slip_normal(velocity,spin,normal,surface_velocity):
    arm=tuple(-BALL_RADIUS*n for n in normal)
    w=spin
    s=(w[1]*arm[2]-w[2]*arm[1],w[2]*arm[0]-w[0]*arm[2],w[0]*arm[1]-w[1]*arm[0])
    return sum((v+x-u)*n for v,x,u,n in zip(velocity,s,surface_velocity,normal))


def player_contact_response(state,event,body_mass,*,restitution=None,friction=.2,surface=None):
    """Resolve an actual contact.

    Other surfaces touching the ball at that instant (the pitch under a ball
    on the ground, and any limb the event lists as a companion) are resolved
    in the same solve. When the primary contact alone already leaves the ball
    moving off every one of them, the joint solution is that single result.
    """
    primary=dict(normal=event['normal'],surface_velocity=event['surface_velocity'],
                 restitution=player_contact_restitution(event) if restitution is None else restitution,
                 friction=friction,body_mass=body_mass)
    velocity,spin=contact_impulse(state.velocity,state.spin,primary['normal'],primary['surface_velocity'],
                                  restitution=primary['restitution'],friction=friction,body_mass=body_mass)
    others=[]
    masses=event.get('body_mass_range')
    share=0. if not masses or masses[1]==masses[0] else (body_mass-masses[0])/(masses[1]-masses[0])
    for other in event.get('companions',()):
        lo,hi=other['body_mass_range']
        others.append(dict(normal=other['normal'],surface_velocity=other['surface_velocity'],
                           restitution=player_contact_restitution(other) if restitution is None else restitution,
                           friction=friction,body_mass=lo+share*(hi-lo)))
    surface=surface or DEFAULT_SURFACE
    if state.position[2]<=BALL_RADIUS+1e-9 and state.velocity[2]<=0:
        others.append(dict(normal=(0,0,1),surface_velocity=(0,0,0),restitution=surface.rebound(abs(state.velocity[2])),friction=surface.friction,body_mass=math.inf))
    if all(_slip_normal(velocity,spin,o['normal'],o['surface_velocity'])>=-1e-12 for o in others):
        return velocity,spin
    velocity,spin,_=solve_contacts(state.velocity,state.spin,[primary]+others,tolerance=1e-10)
    return velocity,spin


def contact_impulse_envelope(state,event,*,restitution=None,friction=.2):
    """Return a deterministic impulse sensitivity envelope for a player contact.

    The player's provisional effective-mass interval is evaluated at both bounds.
    This is diagnostic shadow data: it does not mutate the player or claim control.
    """
    if event is None or event.get('kind')!='player_contact':
        raise ValueError("A player-contact event is required")
    if restitution is None:
        restitution=player_contact_restitution(event)
    mass_range=event.get('body_mass_range')
    if (not isinstance(mass_range,tuple) or len(mass_range)!=2
            or not all(math.isfinite(m) and m>0 for m in mass_range)
            or mass_range[0]>mass_range[1]):
        raise ValueError("Player contact requires a valid effective-mass interval")
    normal=event.get('normal')
    surface_velocity=event.get('surface_velocity')
    if normal is None or surface_velocity is None:
        raise ValueError("Player contact requires a normal and surface velocity")
    results=[]
    for mass in mass_range:
        velocity,spin=player_contact_response(state,event,mass,restitution=restitution,friction=friction)
        results.append(dict(body_mass=mass,velocity=velocity,spin=spin))
    return dict(min_mass=results[0],max_mass=results[1],
                mass_range=mass_range,model='provisional_effective_mass_bounds')



def first_touch_assessment(state,event,first_touch):
    """Measure receiving mechanics at both effective-mass bounds.

    No rating-to-mass or rating-to-restitution conversion is assumed. The
    first-touch rating is recorded alongside measurable incoming approach and
    post-contact rebound quantities for later calibration.
    """
    if not isinstance(first_touch,(int,float)) or not math.isfinite(first_touch) or not 1<=first_touch<=99:
        raise ValueError("First-touch rating must be finite and between 1 and 99")
    envelope=contact_impulse_envelope(state,event)
    body_velocity=event.get('body_velocity',event.get('surface_velocity'))
    surface_velocity=event.get('surface_velocity')
    swing_velocity=event.get('swing_velocity',(0.,0.,0.))
    normal=event.get('normal')
    if (body_velocity is None or surface_velocity is None or normal is None
            or any(len(v)!=3 or not all(math.isfinite(x) for x in v)
                   for v in (body_velocity,surface_velocity,swing_velocity,normal))):
        raise ValueError("First-touch assessment requires finite contact velocities and normal")
    incoming=tuple(v-u for v,u in zip(state.velocity,surface_velocity))
    incoming_normal=sum(v*n for v,n in zip(incoming,normal))
    body_approach=max(0.,sum(v*n for v,n in zip(body_velocity,normal)))
    limb_approach=max(0.,sum(v*n for v,n in zip(swing_velocity,normal)))
    responses={}
    for label in ('min_mass','max_mass'):
        result=envelope[label]
        relative=tuple(v-u for v,u in zip(result['velocity'],surface_velocity))
        normal_component=sum(v*n for v,n in zip(relative,normal))
        tangent=tuple(v-normal_component*n for v,n in zip(relative,normal))
        responses[label]=dict(
            body_mass=result['body_mass'],
            velocity=result['velocity'],
            spin=result['spin'],
            relative_speed=math.hypot(*relative),
            horizontal_relative_speed=math.hypot(*relative[:2]),
            upward_relative_speed=max(0.,relative[2]),
            normal_rebound_speed=max(0.,normal_component),
            tangential_speed=math.hypot(*tangent))
    return dict(first_touch_rating=float(first_touch),contact_zone=event.get('zone'),
                incoming_normal_speed=max(0.,-incoming_normal),
                body_approach_speed=body_approach,limb_approach_speed=limb_approach,
                responses=responses,mass_range=envelope['mass_range'],
                model='diagnostic_first_touch_demand')

def contact_velocity(velocity,normal,surface_velocity=(0,0,0),restitution=.55,friction=.2):
    """Reflect relative normal velocity and reduce tangential velocity."""
    relative=tuple(v-u for v,u in zip(velocity,surface_velocity))
    inward=sum(v*n for v,n in zip(relative,normal))
    if inward>=0: return velocity
    return tuple(u+(v-inward*n)*(1-friction)-restitution*inward*n
                 for u,v,n in zip(surface_velocity,relative,normal))

@dataclass(frozen=True)
class MovingContact:
    """Opt-in contact zone, moving linearly from trace time zero: a sphere, or
    with an ``axis`` a capsule round the bone from ``centre-axis`` to
    ``centre+axis`` (its joint nearer the trunk), which changes by ``turn`` a second.
    Radius is body-zone radius, not including the ball. No reach or skill model.
    """
    player: str
    centre: tuple
    velocity: tuple
    radius: float
    zone: str = 'body'
    active_until: float = math.inf
    swing_velocity: tuple = (0.,0.,0.)
    active_from: float = 0.
    control_quality: float | None = None
    action: str | None = None
    axis: tuple | None = None
    turn: tuple = (0.,0.,0.)
    swing_turn: tuple = (0.,0.,0.)     # and of that, by its own swing
    taper: float = 0.   # how much thicker than ``radius`` a bone is at its ``axis`` end, and thinner at its other

    def __post_init__(self):
        vectors=self.centre,self.velocity,self.swing_velocity
        if self.axis is not None: vectors+=self.axis,self.turn,self.swing_turn
        sound=True
        for v in vectors:
            if not isinstance(v,tuple) or len(v)!=3 or not math.isfinite(v[0]+v[1]+v[2]): sound=False
        # A sum of three finite floats is finite; any NaN or infinity propagates.
        if not self.player or not isinstance(self.zone,str) or not self.zone or not math.isfinite(self.radius) or self.radius<=0 or not math.isfinite(self.active_from) or not 0<=self.active_from<self.active_until or not sound:
            raise ValueError("Invalid moving contact zone")
        if self.control_quality is not None and (self.zone.split('_')[-1] not in ('foot','thigh','chest','head','hand') or
                not math.isfinite(self.control_quality) or not 0<=self.control_quality<=1):
            raise ValueError("Invalid deliberate receiving contact")
        if self.action is not None and (self.control_quality is None or CONTACT_ACTION_ZONES.get(self.action)!=self.zone.split('_')[-1]):
            raise ValueError("Invalid contact action")


def along_bone(point,centre,axis,taper=0.):
    """Where on a bone ``point`` is nearest its surface, from -1 to 1 (its ``axis`` end)."""
    x,y,z=axis; dx,dy,dz=point[0]-centre[0],point[1]-centre[1],point[2]-centre[2]; square=x*x+y*y+z*z
    s=(dx*x+dy*y+dz*z)/square
    # A sloping side is met square to it, so nearer the thick end.
    if taper: s+=taper*math.sqrt(max(0.,dx*dx+dy*dy+dz*dz-s*s*square)/(square*(square-taper*taper)))
    return min(1.,max(-1.,s))


def thick(zone,s):
    """A zone's radius at ``s`` along its bone."""
    return zone.radius+s*zone.taper


def part_at(zone,s):
    """The sphere of a capsule at ``s`` along its bone, moving as it does there."""
    return replace(zone,centre=tuple(c+s*a for c,a in zip(zone.centre,zone.axis)),radius=thick(zone,s),taper=0.,
                   velocity=tuple(v+s*t for v,t in zip(zone.velocity,zone.turn)),
                   swing_velocity=tuple(v+s*t for v,t in zip(zone.swing_velocity,zone.swing_turn)),axis=None,turn=(0.,0.,0.),swing_turn=(0.,0.,0.))


def nearest_part(zone,point):
    """The sphere of a zone nearest to ``point``: itself, unless it is a capsule."""
    return zone if zone.axis is None else part_at(zone,along_bone(point,zone.centre,zone.axis,zone.taper))


def room(zone,point):
    """How far ``point`` is from a zone's surface; negative inside it."""
    if zone.axis is None: return math.dist(point,zone.centre)-zone.radius
    s=along_bone(point,zone.centre,zone.axis,zone.taper)
    return math.dist(point,tuple(c+s*a for c,a in zip(zone.centre,zone.axis)))-thick(zone,s)


# Provisional effective collision masses (kg), not anatomical segment masses.
# Foot and head are informed by kick/heading studies; others are sensitivity ranges.
EFFECTIVE_MASS_RANGES={'foot':(1.,5.),'shin':(2.,6.),'thigh':(3.,12.),'head':(8.,12.),
                       'neck':(4.,6.),'hand':(.5,3.),'arm':(1.,5.),'torso':(25.,40.),'chest':(10.,25.)}
CONTACT_ACTION_ZONES={'kick':'foot','foot_control':'foot','sole_control':'foot','ground_receive':'foot','shin_block':'shin','thigh_control':'thigh',
                      'dribble_touch':'foot','tackle_contact':'foot','header':'head','braced_header':'head','hand_save':'hand','arm_block':'arm',
                      'chest_control':'chest','chest_block':'chest','body_block':'torso'}


def effective_mass_range(zone,action=None):
    """Provisional bounds by struck anatomy and optional compatible action.

    A header's measured mass (about 10 kg, Kristensen) exceeds the head's own: the neck
    and trunk are behind it.
    """
    part=zone.split('_')[-1]
    if action is not None and CONTACT_ACTION_ZONES.get(action)!=part:
        raise ValueError('Contact action does not match body zone')
    return EFFECTIVE_MASS_RANGES.get(part)


def bone_contact(start,end,elapsed,dt,lo,hi,bone):
    """(time, sphere it meets) at which a ball first touches a moving capsule, or None.

    It steps on by the gap that is left over the fastest it can close, so it
    never steps past the first touch."""
    flight=tuple((b-a)/dt for a,b in zip(start,end))
    fastest=math.dist(flight,bone.velocity)+math.hypot(*bone.turn)
    t=lo
    for _ in range(200):
        point=tuple(a+v*(t-elapsed) for a,v in zip(start,flight))
        centre=tuple(c+v*t for c,v in zip(bone.centre,bone.velocity))
        axis=tuple(a+v*t for a,v in zip(bone.axis,bone.turn))
        s=along_bone(point,centre,axis,bone.taper)
        left=math.dist(point,tuple(c+s*a for c,a in zip(centre,axis)))-BALL_RADIUS-thick(bone,s)
        if left<1e-10: return t,part_at(bone,s)
        if not fastest: return None
        t+=left/fastest
        if t>hi: return None
    return None     # grazing past
