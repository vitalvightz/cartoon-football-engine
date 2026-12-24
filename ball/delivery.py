"""Passes, clearances and crosses."""
import ctypes
import math
from native import library
from utils import clamp
from .air import BALL_RADIUS, DEFAULT_ATMOSPHERE
from .ground import DEFAULT_SURFACE, ground_launch_speed, world_row
from .motion import NO_TARGET, PLANE, TOO_MANY, BallState, _events, _row, _state, zone_rows

def trace_pass(state, direction, distance, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, properties=None):
    """Follow a pass to its target plane, a whole-ball exit or a stopped ball."""
    ux,uy=direction
    target=(ux,uy,ux*state.position[0]+uy*state.position[1]+distance)
    if distance<=0: return state,None
    state,event,_=trace_shot(state,target,surface=surface,atmosphere=atmosphere,properties=properties)
    return state,event

def aim_speed(distance, direction, elevation, height, spin, atmosphere, properties):
    """Bounded nominal speed for a descending delivery, before execution error.
    Uses the flight forces without pitch collisions. The real trace still resolves
    boundaries and contacts. The 60 Hz aiming probe is not the live integrator.
    """
    return library().ball_aim_speed(world_row(None,atmosphere,properties),*map(ctypes.c_double,(distance,direction,elevation,height)),(ctypes.c_double*3)(*spin))


def flight_at(distance, speed, elevation, side=0., top=0., rise=0., direction=0., atmosphere=DEFAULT_ATMOSPHERE, properties=None):
    """(sideways, height) of a ball struck along ``direction`` when it is
    ``distance`` out, on the 60 Hz aiming probe; None if it never is."""
    out=(ctypes.c_double*2)(); library().ball_flight_at(world_row(None,atmosphere,properties),*map(ctypes.c_double,(distance,speed,elevation,side,top,rise,direction)),out)
    return None if out[0]!=out[0] else tuple(out)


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
    ball=_row(state)
    if not library().ball_trace(ball,world_row(surface,atmosphere,properties),NO_TARGET if target is None else PLANE.pack(*target),landing,zone_rows(players),len(players)): raise RuntimeError(TOO_MANY)
    events=_events(players); last=events[-1]['kind'] if events else None
    if last in (None,'goal_frame') or last=='ground' and not landing: return _state(ball),None,events
    return _state(ball),events[-1],events if landing and last=='ground' else events[:-1]
