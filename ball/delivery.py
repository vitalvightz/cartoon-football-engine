"""Passes, clearances and crosses, and who can cut them out."""
import math
from dataclasses import dataclass, replace
from utils import clamp
from .air import BALL_RADIUS, DEFAULT_ATMOSPHERE
from .ground import DEFAULT_SURFACE, ground_launch_speed
from .contact import swept_contact
from .controls import standing_contact_zones
from .motion import BallState, advance_ball, step_ball_with_events

@dataclass(frozen=True)
class Interception:
    time: float
    ball_position: tuple
    player_state: tuple
    facing: float
    body_part: str
    contact_point: tuple
    jump: object = None


def find_interception(player, state, facing, active, pending, path, horizon, *,
                      height=1.8, jump=None, limb=None, **limits):
    """Earliest swept contact for one supplied movement/jump plan, not optimal pursuit.
    Reaction timing belongs to the supplied intents. No live state is mutated.
    """
    from movement import _movement_samples
    start=path.initial.elapsed
    end=min(horizon,path.end_time)
    if end<=start:
        return None
    samples=iter(_movement_samples(state,facing,active,pending,start,end,**limits))
    previous=next(samples)
    index=0
    for current in samples:
        t0,p0,f0,_=previous
        t1,p1,f1,_=current
        z0,v0=jump.sample(t0) if jump else (0.,0.)
        z1,v1=jump.sample(t1) if jump else (0.,0.)
        def zones(p,z,v,f,at):
            origin=(*p[:2],z)
            velocity=(*p[2:],v)
            neutral=standing_contact_zones(player,origin,velocity,f,height)
            if limb is None: return neutral
            elapsed=min(limb.duration,max(0.,at-start))
            swept=standing_contact_zones(player,origin,velocity,f,height,limb=limb)
            endpoints=[zone for zone in swept if zone.zone==limb.zone and zone.active_from<=elapsed and (elapsed<zone.active_until or elapsed==limb.duration==zone.active_until)]
            if not endpoints: return neutral
            from dataclasses import replace
            iterator=iter(endpoints)
            return tuple(replace(zone,centre=tuple(c+s*elapsed for c,s in zip(endpoint.centre,endpoint.swing_velocity)))
                         if zone.zone==limb.zone and (endpoint:=next(iterator,None)) is not None else zone
                         for zone in neutral)
        zones0=zones(p0,z0,v0,f0,t0)
        zones1=zones(p1,z1,v1,f1,t1)
        best=None
        while index<len(path.segments):
            s,e,a,b=path.segments[index]
            if s>=t1: break
            lo,hi=max(s,t0),min(e,t1)
            if hi>lo:
                def lerp(a,b,f):
                    return tuple(x+f*(y-x) for x,y in zip(a,b))
                ba,bb=lerp(a,b,(lo-s)/(e-s)),lerp(a,b,(hi-s)/(e-s))
                for u,v in zip(zones0,zones1):
                    ca,cb=lerp(u.centre,v.centre,(lo-t0)/(t1-t0)),lerp(u.centre,v.centre,(hi-t0)/(t1-t0))
                    fraction=swept_contact(tuple(x-y for x,y in zip(ba,ca)),tuple(x-y for x,y in zip(bb,cb)),(0,0,0),BALL_RADIUS+u.radius)
                    if fraction is None: continue
                    at=lo+fraction*(hi-lo)
                    if best is not None and at>=best.time: continue
                    bp,centre=lerp(ba,bb,fraction),lerp(ca,cb,fraction)
                    distance=math.dist(bp,centre)
                    point=lerp(bp,centre,min(1.,BALL_RADIUS/distance)) if distance else bp
                    f=(at-t0)/(t1-t0)
                    angle=math.atan2(math.sin(f1-f0),math.cos(f1-f0))
                    best=Interception(at,bp,lerp(p0,p1,f),f0+f*angle,u.zone,point,jump)
            if e>t1: break
            index+=1
        if best is not None: return best
        previous=current
    return None


def trace_pass(state, direction, distance, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, properties=None):
    """Follow a pass to its target plane, a whole-ball exit or a stopped ball."""
    ux,uy=direction
    target=(ux,uy,ux*state.position[0]+uy*state.position[1]+distance)
    if distance<=0: return state,None
    state,event,_=trace_shot(state,target,surface=surface,atmosphere=atmosphere,properties=properties)
    return state,event

def aim_speed(distance, direction, elevation, height, spin, atmosphere, properties):
    """Bounded nominal speed for a descending delivery, before execution error.
    Use the flight forces without pitch collisions. The real trace still resolves
    boundaries and contacts. The 60 Hz aiming probe is not the live integrator.
    """
    ux,uy=math.cos(direction),math.sin(direction)
    ce,se=math.cos(elevation),math.sin(elevation)
    dt=1/60
    def descending_range(speed):
        position=(0.,0.,BALL_RADIUS)
        velocity=(speed*ce*ux,speed*ce*uy,speed*se)
        for tick in range(8*60):
            end,velocity=advance_ball(position,velocity,spin,dt,tick*dt,atmosphere=atmosphere,properties=properties)
            if position[2]>=height>end[2]:
                fraction=(position[2]-height)/(position[2]-end[2])
                return sum((a+fraction*(b-a))*u for a,b,u in zip(position,end,(ux,uy)))
            if end[2]<=BALL_RADIUS:
                break
            position=end
        return 0.

    low,high=0.,35.
    if descending_range(high)<distance:
        return high
    for _ in range(12):
        speed=(low+high)/2
        if descending_range(speed)<distance: low=speed
        else: high=speed
    return (low+high)/2


def flight_at(distance, speed, elevation, side=0., top=0., rise=0., direction=0., atmosphere=DEFAULT_ATMOSPHERE, properties=None):
    """(sideways, height) of a ball struck along ``direction`` when it is
    ``distance`` out, on the 60 Hz aiming probe; None if it never is."""
    # The wind as it blows seen along the strike.
    c,s=math.cos(direction),math.sin(direction)
    atmosphere=replace(atmosphere,**{k:(w[0]*c+w[1]*s,w[1]*c-w[0]*s,w[2]) for k,w in (('wind',atmosphere.wind),('gust',atmosphere.gust))}) if atmosphere!=DEFAULT_ATMOSPHERE else atmosphere
    position=(0.,0.,rise); velocity=(speed*math.cos(elevation),0.,speed*math.sin(elevation)); dt=1/60
    for tick in range(8*60):
        # Aimed as an unhindered flight, so the turf does not catch it.
        end,velocity=advance_ball((*position[:2],position[2]+100.),velocity,(0.,top,side),dt,tick*dt,atmosphere=atmosphere,properties=properties)
        end=(*end[:2],end[2]-100.)
        if end[0]>=distance:
            f=(distance-position[0])/(end[0]-position[0])
            return tuple(a+f*(b-a) for a,b in zip(position[1:],end[1:]))
        if velocity[0]<=0: return None
        position=end
    return None


def launch_clearance(origin, displacement, lofted, atmosphere=DEFAULT_ATMOSPHERE, properties=None):
    """Provisional launch from a legacy intended displacement, not a measured kick."""
    dx,dy=displacement
    distance=math.hypot(dx,dy)
    state=BallState((*origin,BALL_RADIUS))
    if not distance: return state
    ux,uy=dx/distance,dy/distance
    if not lofted:
        # Provisional driven clearance: retain 8 m/s at the intended contest plane.
        speed=ground_launch_speed(distance,8.,DEFAULT_SURFACE)
        return BallState(state.position,(speed*ux,speed*uy,0))
    elevation=math.radians(30)
    speed=aim_speed(distance,math.atan2(dy,dx),elevation,BALL_RADIUS,(0.,0.,0.),atmosphere,properties)
    horizontal=speed*math.cos(elevation)
    state=BallState(state.position,(horizontal*ux,horizontal*uy,speed*math.sin(elevation)))
    return state


def trace_clearance(origin, displacement, lofted, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, properties=None, *, initial=None):
    state=initial if initial is not None else launch_clearance(origin,displacement,lofted,atmosphere,properties)
    distance=math.hypot(*displacement)
    if not distance: return state,None
    if not lofted:
        return trace_pass(state,tuple(v/distance for v in displacement),distance,surface,atmosphere,properties)
    state,event,_=trace_shot(state,landing=True,surface=surface,atmosphere=atmosphere,properties=properties)
    return state,event

def delivery_height(kind, distance, elevation):
    """Aimed arrival height at the target. A pass to a receiver lands at them, dropping
    through foot, thigh and chest height; a cross arrives at a descending, playable
    height (short ones have less room to rise)."""
    if kind in ('chipped','switch'): return BALL_RADIUS
    return min(1.6,BALL_RADIUS+.5*distance*math.tan(elevation))

def launch_delivery(origin, target, kind, skill, pressure, rng, team, atmosphere=DEFAULT_ATMOSPHERE, properties=None, max_speed=math.inf):
    """One delivery strike for ground passes, chipped passes and crosses."""
    dx,dy=(b-a for a,b in zip(origin,target))
    distance=math.hypot(dx,dy)
    direction=math.atan2(dy,dx)
    skill=clamp(skill,0,1); pressure=clamp(pressure,0,1)
    angle=direction+rng.gauss(0,.025+.10*(1-skill)+.06*pressure)
    elevation={'lofted_cross':30,'early_cross':25,'whipped_cross':22,'driven_cross':5,'chipped':30,'switch':25}.get(kind,0)
    aerial=kind in ('lofted_cross','early_cross','whipped_cross','chipped','switch')
    spin=(0.,0.,math.copysign(18,-dy*(1 if team==0 else -1))) if kind=='whipped_cross' else (0.,0.,0.)
    if elevation:
        e=math.radians(elevation)
        height=delivery_height(kind,distance,e) if aerial else BALL_RADIUS
        speed=aim_speed(distance,direction,e,height,spin,atmosphere,properties)
        if any(spin):
            # Struck off line by what it bends, with the pace for that longer way.
            ahead,turn=distance,0.
            for _ in range(3):
                bend=(flight_at(ahead,speed,e,spin[2],0.,BALL_RADIUS,direction-turn,atmosphere,properties) or (0.,0.))[0]
                ahead=math.sqrt(max(0.,distance**2-bend**2)); turn=math.atan2(bend,ahead)
                speed=aim_speed(ahead,direction-turn,e,height,spin,atmosphere,properties)
            angle-=turn
    else:
        e=0.
        speed=ground_launch_speed(distance,8.,DEFAULT_SURFACE)
    speed=min(max_speed,speed*max(.5,1+rng.gauss(0,.035+.09*(1-skill)+.05*pressure)))
    horizontal=speed*math.cos(e)
    initial=BallState((*origin,BALL_RADIUS),(horizontal*math.cos(angle),horizontal*math.sin(angle),speed*math.sin(e)),spin)
    return initial,speed


def trace_cross(origin, target, kind, skill, pressure, rng, team, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, properties=None, *, launch=None):
    """Legacy reception-plane trace uses exactly the same delivery launch."""
    initial,speed=launch if launch is not None else launch_delivery(origin,target,kind,skill,pressure,rng,team,atmosphere,properties)
    dx,dy=(b-a for a,b in zip(origin,target))
    distance=math.hypot(dx,dy)
    direction=math.atan2(dy,dx)
    aerial=kind in ('lofted_cross','early_cross','whipped_cross')
    ux,uy=math.cos(direction),math.sin(direction)
    state,terminal=trace_pass(initial,(ux,uy),distance,surface,atmosphere,properties)
    x,y,z=state.position
    lateral=-(x-origin[0])*uy+(y-origin[1])*ux
    reachable=(terminal is not None and terminal['kind']=='target' and
               abs(lateral)<=(1.6 if aerial else 1.2) and
               (.6<=z<=2.6 if aerial else z<=1.5))
    elapsed=state.elapsed
    execution=dict(launch_speed_ms=round(speed,2),arrival_speed_ms=round(math.hypot(*state.velocity),2),
                   flight_seconds=round(elapsed,2),lateral_error_m=round(lateral,2),
                   reachable=reachable,end_xyz=list(state.position),arrival_velocity=list(state.velocity),terminal=terminal)
    return state,execution


def trace_shot(state, target=None, landing=False, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, players=(), properties=None):
    """Trace moving ball to a target, moving player contact or boundary, retaining solid contacts."""
    contacts=[]
    while state.elapsed<30 and (state.position[2]>BALL_RADIUS or math.hypot(*state.velocity)>0):
        state,events=step_ball_with_events(state,target=target,landing=landing,surface=surface,atmosphere=atmosphere,players=players,properties=properties)
        for event in events:
            if event['kind'] not in ('ground','goal_frame'):
                return state,event,contacts
            contacts.append(event)
            if landing and event['kind']=='ground': return state,event,contacts
    return state,None,contacts
