"""What a player does with a limb: sweeps, foot and body control."""
import math
from ctypes import c_double
from dataclasses import dataclass
from movement import BodyPose, body_frame
from native import library
from utils import clamp
from .contact import CONTACT_ACTION_ZONES, MovingContact

@dataclass(frozen=True)
class LimbSweep:
    """One explicit foot/hand path: local forward/right/up offsets (m).

    Offsets are relative to the neutral limb pose. Duration limits its sweep;
    max_speed bounds swing relative to body velocity, not world velocity.
    Waypoints are equally timed samples of a curved path; each segment has its own velocity.
    """
    zone: str
    start: tuple
    end: tuple
    duration: float
    max_speed: float
    waypoints: tuple = ()

    def __post_init__(self):
        if self.zone not in ('left_foot','right_foot','left_hand','right_hand') or not isinstance(self.waypoints,tuple) or any(not isinstance(v,tuple) or len(v)!=3 or not all(math.isfinite(x) for x in v) for v in (self.start,*self.waypoints,self.end)) or not all(math.isfinite(v) and v>0 for v in (self.duration,self.max_speed)):
            raise ValueError('Invalid limb sweep')
        points=(self.start,*self.waypoints,self.end)
        if any(math.dist(a,b)>self.max_speed*self.duration/(len(points)-1)+1e-12 for a,b in zip(points,points[1:])):
            raise ValueError('Limb path exceeds swing-speed limit')

    @classmethod
    def curved(cls,zone,start,control,end,duration,max_speed,segments=8):
        """Sample a quadratic swing curve; contact is swept over every segment."""
        if not isinstance(segments,int) or segments<2 or any(not isinstance(v,tuple) or len(v)!=3 or not all(math.isfinite(x) for x in v) for v in (start,control,end)) or not all(math.isfinite(v) and v>0 for v in (duration,max_speed)) or 2*max(math.dist(start,control),math.dist(control,end))>max_speed*duration+1e-12:
            raise ValueError('Invalid curved limb path or speed')
        points=tuple(tuple((1-t)**2*a+2*(1-t)*t*b+t*t*c for a,b,c in zip(start,control,end))
                     for t in (i/segments for i in range(1,segments)))
        return cls(zone,start,end,duration,max_speed,points)


@dataclass(frozen=True)
class FootControl:
    """A timed foot or hand action, not a guaranteed reception.

    Quality is a provisional contact capability (0–1), not a success chance.
    Every sweep begins and ends in the neutral pose so activation cannot teleport a limb.
    """
    sweep: LimbSweep
    ready_at: float
    quality: float
    action: str = 'foot_control'
    second: LimbSweep | None = None
    lean: tuple = (0.,0.)
    crouch: float = 0.

    def __post_init__(self):
        if (CONTACT_ACTION_ZONES.get(self.action)!=self.sweep.zone.split('_')[-1] or self.sweep.start!=(0,0,0)
                or self.sweep.end!=(0,0,0) or not math.isfinite(self.ready_at)
                or not math.isfinite(self.quality) or not 0<=self.quality<=1):
            raise ValueError("Invalid receiving action")
        if self.second is not None and (self.action!='hand_save' or self.second.zone==self.sweep.zone or not self.second.zone.endswith('_hand') or self.second.duration!=self.sweep.duration or self.second.start!=(0,0,0) or self.second.end!=(0,0,0) or len(self.second.waypoints)!=len(self.sweep.waypoints)):
            raise ValueError("Invalid paired hand sweep")
        if len(self.lean)!=2 or not all(math.isfinite(x) for x in self.lean) or math.hypot(*self.lean)>=math.pi/2 or not 0<=self.crouch<=.45 or (self.action not in ('hand_save','tackle_contact') and (any(self.lean) or self.crouch)):
            raise ValueError("Invalid keeper stance")

    @property
    def end_at(self):
        return self.ready_at+self.sweep.duration


@dataclass(frozen=True)
class BodyControl:
    """Timed lean of the upper body or one leg, around the hip.

    The triangular angle cue returns to the neutral pose. It is a provisional
    kinematic model, not a separate collider or a guaranteed reception.
    """
    zone: str
    ready_at: float
    duration: float
    quality: float
    lean: tuple

    def __post_init__(self):
        if (self.zone not in ('chest','head','left_thigh','right_thigh') or
                not all(math.isfinite(v) for v in (self.ready_at,self.duration,self.quality,*self.lean))
                or len(self.lean)!=2 or not 0<self.duration or not 0<=self.quality<=1
                or math.hypot(*self.lean)>=math.pi/2):
            raise ValueError("Invalid body receiving action")

    @property
    def end_at(self):
        return self.ready_at+self.duration

    def sample(self,time):
        fraction=clamp((time-self.ready_at)/self.duration,0,1)
        return tuple(v*(1-abs(2*fraction-1)) for v in self.lean)


def foot_anchor(origin,facing,side,height=1.8):
    """Hip joint and maximum leg reach shared by foot actions and retention."""
    _,right,_=body_frame(facing)
    lateral=(-1 if side=='left' else 1)*.095*height
    x,y,z=origin
    return (x+lateral*right[0],y+lateral*right[1],z+.55*height),.55*height


def limb_anchor(zones, origin, facing, zone, height=1.8):
    side,part=zone.split('_')
    return foot_anchor(origin,facing,side,height) if part=='foot' else (
        next(z.centre for z in zones if z.zone==side+'_arm'),.40*height)


STANDING_ZONES=('head',*(name for side in ('left','right') for name in (
    *(f'{side}_{part}' for part in ('foot','foot','shin','shin','thigh','thigh','arm','arm','arm','hand')),
    'torso','torso','chest')))


def standing_contact_zones(player, origin, velocity, facing, height=1.8,*,limb=None,leg_lean=None,crouch=0.,bounded=True):
    """Approximate upright body as moving spheres; origin is the sole midpoint.

    Facing is in radians or a BodyPose; geometry scales with height (metres). The nominal
    proportions are anthropometric approximations, not fitted collision radii.
    Callers can supply individual MovingContact zones for other limb poses.
    An optional LimbSweep replaces only the named endpoint for its duration;
    callers must refresh that endpoint at the next segment, not trace it forever.
    It must stay within reach unless ``bounded`` is off, for a connected body,
    whose own joints limit it.
    Supply jump displacement and vertical velocity in origin/velocity.
    Hands/arms exist for every player; legality is a separate decision.
    """
    pose=facing if isinstance(facing,BodyPose) else None
    if pose is not None: facing=pose.facing
    if len(origin)!=3 or not all(math.isfinite(x) for x in (*origin,facing,height)) or height<=0:
        raise ValueError("Invalid body pose")
    forward,right,_=body_frame(facing)
    side,lowered=leg_lean if leg_lean is not None else (None,(0.,0.))
    leg={'left':0.,'right':1.}.get(side,math.nan)
    stance=(c_double*12)(*origin,*forward[:2],height,*(pose.lean if pose else (0.,0.)),crouch,leg,*lowered)
    many=len(STANDING_ZONES)
    layout=(c_double*(4*many))()
    library().physics_standing_layout(stance,layout)
    zones=tuple(MovingContact(player,tuple(layout[3*i:3*i+3]),velocity,layout[3*many+i],zone)
                for i,zone in enumerate(STANDING_ZONES))
    if limb is None: return zones
    # Replace the existing endpoint spheres; do not add an invisible reach collider.
    anchor,reach=limb_anchor(zones,origin,facing,limb.zone,height)
    def world(offset):
        return (offset[0]*forward[0]+offset[1]*right[0],offset[0]*forward[1]+offset[1]*right[1],offset[2])
    points=tuple(map(world,(limb.start,*limb.waypoints,limb.end)))
    dt=limb.duration/(len(points)-1)
    out=[]
    for zone in zones:
        if zone.zone==limb.zone:
            for i,(start,end) in enumerate(zip(points,points[1:])):
                t0,t1=i*dt,(i+1)*dt
                a=tuple(p+d for p,d in zip(zone.centre,start))
                b=tuple(p+d for p,d in zip(zone.centre,end))
                if bounded and (max(math.dist(a,anchor),math.dist(b,anchor))>reach+1e-12 or min(a[2]+velocity[2]*t0,b[2]+velocity[2]*t1)<zone.radius-1e-12):
                    raise ValueError('Limb outside reach or below pitch')
                swing=tuple((b-a)/dt for a,b in zip(start,end))
                centre=tuple(p-s*t0 for p,s in zip(a,swing))
                out.append(MovingContact(player,centre,tuple(v+s for v,s in zip(velocity,swing)),zone.radius,zone.zone,t1,swing,t0))
        else: out.append(zone)
    return tuple(out)
