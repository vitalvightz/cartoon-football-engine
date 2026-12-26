"""Ball contacts: impulses, joint contacts, first touch, body parts (native/ball/contact.cpp)."""
import ctypes
import math
import struct
from dataclasses import dataclass
from native import library
from utils import replace
from .air import BALL_RADIUS
from .ground import BALL, world_row

SURFACE=struct.Struct('9d')
CONTACTS=64     # at one moment, at the most
_double=ctypes.c_double


def swept_contact(start,end,centre,radius):
    """First contact fraction along a segment against a sphere."""
    share=library().ball_sweep((_double*6)(*start,*end),(_double*3)(*centre),_double(radius))
    return None if share!=share else share


def _surface(velocity,spin,normal,surface_velocity=(0,0,0),restitution=.55,friction=.2,body_mass=math.inf):
    if not (0<=restitution<=1 and math.isfinite(friction) and friction>=0 and body_mass>0):
        raise ValueError("Invalid contact coefficients or body mass")
    if any(len(v)!=3 or not all(math.isfinite(x) for x in v) for v in (velocity,spin,normal,surface_velocity)) or not math.isclose(math.hypot(*normal),1,rel_tol=0,abs_tol=1e-9):
        raise ValueError("Contact requires finite 3D vectors and a unit normal")
    return SURFACE.pack(*normal,*surface_velocity,restitution,friction,body_mass)


def _met(velocity,spin): return ctypes.create_string_buffer(BALL.pack(0.,0.,0.,*velocity,*spin,0.,1.),BALL.size)


def contact_impulse(velocity,spin,normal,surface_velocity=(0,0,0),restitution=.55,friction=.2,tangential_restitution=0.,body_mass=math.inf):
    """Rigid thin-shell sphere, Coulomb-limited tangential impulse.
    Unit normal points from surface toward ball. Coefficients provisional.
    Body mass is translational effective mass; infinity represents a fixed surface.
    Tangential restitution is opt-in pending surface measurements.
    """
    if not 0<=tangential_restitution<=1: raise ValueError("Invalid contact coefficients or body mass")
    ball=_met(velocity,spin); library().ball_strike(ball,_surface(velocity,spin,normal,surface_velocity,restitution,friction,body_mass),_double(tangential_restitution))
    v=BALL.unpack(ball); return v[3:6],v[6:9]


def solve_contacts(velocity,spin,contacts,*,tolerance=1e-12,max_iterations=1000):
    """Resolve every simultaneous ball contact together.

    ``contacts`` are mappings with the arguments ``contact_impulse`` takes:
    ``normal`` (unit, surface toward ball), ``surface_velocity``,
    ``restitution``, ``friction`` and ``body_mass`` (infinity is a fixed
    surface). Each surface is a free body of its effective mass during the
    solve, exactly as in ``contact_impulse``; its prescribed velocity is not
    changed afterwards. Returns ``(velocity, spin, info)``; ``info`` reports
    iterations, convergence and the accumulated impulses so callers can audit
    momentum and energy.
    """
    if len(contacts)>CONTACTS: raise ValueError(f"At most {CONTACTS} contacts at once")
    ball=_met(velocity,spin); many=len(contacts); out=(_double*(4*CONTACTS+4))()
    library().ball_strike_all(ball,b''.join(_surface(velocity,spin,**contact) for contact in contacts),many,_double(tolerance),max_iterations,out)
    v=BALL.unpack(ball); iterations,converged,residual,scale=out[4*CONTACTS:]
    return v[3:6],v[6:9],dict(iterations=int(iterations),converged=bool(converged),residual=residual,restitution_scale=scale,normal=tuple(out[:many]),
                              tangent=tuple(tuple(out[CONTACTS+3*i:CONTACTS+3*i+3]) for i in range(many)))


def player_contact_restitution(event):
    # Provisional cushioning coefficient of a sole and of a keeper's hands. A foot,
    # thigh or chest that receives a ball cushions it by moving (plan_receiving_control).
    return .55*(1-event['control_quality']) if event.get('action') in ('sole_control','hand_save') else .55


def player_contact_response(state,event,body_mass,*,restitution=None,friction=.2,surface=None):
    """Resolve an actual contact.

    Other surfaces touching the ball at that instant (the pitch under a ball
    on the ground, and any limb the event lists as a companion) are resolved
    in the same solve. When the primary contact alone already leaves the ball
    moving off every one of them, the joint solution is that single result.
    """
    row=lambda met,mass: _surface(state.velocity,state.spin,met['normal'],met['surface_velocity'],player_contact_restitution(met) if restitution is None else restitution,friction,mass)
    masses=event.get('body_mass_range')
    share=0. if not masses or masses[1]==masses[0] else (body_mass-masses[0])/(masses[1]-masses[0])
    rows=[row(event,body_mass)]
    for other in event.get('companions',())[:CONTACTS-2]:
        lo,hi=other['body_mass_range']
        rows.append(row(other,lo+share*(hi-lo)))
    if state.position[2]<=BALL_RADIUS+1e-9 and state.velocity[2]<=0:
        world=world_row(surface); rows.append(SURFACE.pack(0,0,1,0,0,0,library().ball_rebound(world,_double(abs(state.velocity[2]))),surface.friction if surface else .2,math.inf))
    ball=_met(state.velocity,state.spin); library().ball_answer(ball,b''.join(rows),len(rows))
    v=BALL.unpack(ball); return v[3:6],v[6:9]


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
        vectors=(self.centre,self.velocity,self.swing_velocity) if self.axis is None else (self.centre,self.velocity,self.swing_velocity,self.axis,self.turn,self.swing_turn)
        # A sum of three finite floats is finite; any NaN or infinity propagates.
        if not self.player or not isinstance(self.zone,str) or not self.zone or not math.isfinite(self.radius) or self.radius<=0 or not math.isfinite(self.active_from) or not 0<=self.active_from<self.active_until or any(
            not isinstance(v,tuple) or len(v)!=3 or not math.isfinite(v[0]+v[1]+v[2]) for v in vectors):
            raise ValueError("Invalid moving contact zone")
        if self.control_quality is not None and (self.zone.split('_')[-1] not in ('foot','thigh','chest','head','hand') or
                not math.isfinite(self.control_quality) or not 0<=self.control_quality<=1):
            raise ValueError("Invalid deliberate receiving contact")
        if self.action is not None and (self.control_quality is None or CONTACT_ACTION_ZONES.get(self.action)!=self.zone.split('_')[-1]):
            raise ValueError("Invalid contact action")


def along_bone(point,centre,axis,taper=0.):
    """Where on a bone ``point`` is nearest its surface, from -1 to 1 (its ``axis`` end)."""
    three=_double*3
    return library().ball_along_bone(three(*point),three(*centre),three(*axis),_double(taper))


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
EFFECTIVE_MASS_RANGES={'neck':(4.,6.),'head':(8.,12.),'torso':(25.,40.),'chest':(10.,25.),'foot':(1.,5.),'shin':(2.,6.),'thigh':(3.,12.),
                       'arm':(1.,5.),'hand':(.5,3.)}     # (in the order the C++ has them: native/movement/player.hpp, Zone)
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
