"""Shots, keeper contact and shot blocking."""
import math
from utils import GRAVITY, clamp
from .air import AIR_DRAG, BALL_RADIUS, DEFAULT_ATMOSPHERE
from .ground import DEFAULT_SURFACE, striking_speed
from .strikes import STRIKES, strike_velocity
from .contact import contact_impulse
from .bounds import boundary_restart
from .motion import BallState
from .delivery import flight_at, trace_shot

def launch_shot(origin, team, kind, power, technique, placement, composure, balance, pressure, rng, foot=1, incoming=(0,0,0)):
    """Aim at the goal before applying strike execution error. Coefficients provisional."""
    sign=1 if team==0 else -1
    goal_x=105 if team==0 else 0
    aim_y=34+sign*rng.choice((-1,1))*rng.uniform(.4,3.2)
    aim_z=rng.uniform(.25,2.1)
    if kind in ('tap_in','backheel','driven','half_volley'): aim_z=rng.uniform(.15,.65)
    if kind in ('chip','panenka','dipping'): aim_z=rng.uniform(1.3,2.1)
    dx,dy=goal_x-origin[0],aim_y-origin[1]
    distance=max(.2,math.hypot(dx,dy))
    speed=STRIKES[kind][0]*striking_speed(power)
    # First approximation to drag-adjusted flight time and required elevation,
    # then corrected by the flight itself, with the strike's nominal spin.
    duration=math.expm1(AIR_DRAG*min(distance,80))/(AIR_DRAG*speed)
    elevation=math.degrees(math.atan2(aim_z-origin[2]+.5*GRAVITY*duration**2,distance))
    direction=math.atan2(dy,dx)
    turn=0.
    _,_,side,top=STRIKES[kind]
    for correct in (True,True,True,False):
        if kind in ('chip','panenka'): elevation=max(elevation,30)
        elevation=clamp(elevation,-35,55)
        reached=flight_at(distance,speed,math.radians(elevation),2*math.pi*foot*side,2*math.pi*top,origin[2])
        if reached is None: break
        turn=math.atan2(reached[0],distance)
        if correct: elevation+=math.degrees(math.atan2(aim_z-reached[1],distance))
    direction-=turn
    velocity,spin=strike_velocity(kind,direction,power,technique,rng,foot,placement,composure,balance,pressure,incoming,elevation)
    return BallState(origin,velocity,spin),(goal_x,aim_y,aim_z)


def keeper_contact(state, team, start_y, reflexes, diving, handling, positioning, rng):
    """Provisional keeper reach and contact model at the interception plane.

    Team is the shooter. The keeper has finite reaction time and movement range.
    A touch is not a guaranteed save: the deflected ball can still cross the line.
    """
    t=state.elapsed
    x,y,z=state.position
    speed=math.hypot(*state.velocity)
    lateral=abs(y-start_y)
    reach=.70+min(2.5,max(0,t-(.35-.002*reflexes))*(2+diving/40))
    vertical=1.1+min(1.7,max(0,t-.12)*(1.2+diving/60))
    if lateral>reach or z>vertical: return None,state
    stretch=max(lateral/reach,z/vertical)
    control=clamp((handling+positioning)/200-.012*speed-.002*math.hypot(*state.spin)-.32*stretch,.03,.85)
    if rng.random()<control:
        kind='collected' if z<.5 and speed<14 else 'caught'
        return kind,BallState(state.position,ticks=state.ticks,tick_fraction=state.tick_fraction)
    side=math.copysign(1,y-start_y or state.velocity[1] or 1)
    sign=1 if team==0 else -1
    kind=rng.choices(('parried_safe','parried_danger','fumble','fingertip','punch','foot_save','body_block'),
        (3*handling/100,2,1-control,3*stretch if z>.7 else 0,2 if z>1.5 else 0,2 if z<.65 else 0,2 if lateral<.65 else 0))[0]
    nx,ny,nz,e,f={
        'parried_safe':(-.65,.76,.10,.55,.3), 'parried_danger':(-.98,.12,.08,.42,.3),
        'fumble':(-1,0,0,.08,.65), 'fingertip':(-.28,.65,.71,.40,.12),
        'punch':(-.80,.25,.54,.75,.2), 'foot_save':(-.88,.38,.28,.65,.25),
        'body_block':(-1,0,0,.32,.4),
    }[kind]
    length=math.hypot(nx,ny,nz)
    normal=(sign*nx/length,side*ny/length,nz/length)
    velocity,spin=contact_impulse(state.velocity,state.spin,normal,restitution=e,friction=f)
    if velocity==state.velocity and spin==state.spin: return None,state
    return kind,BallState(state.position,velocity,spin,state.ticks,state.tick_fraction)


def shot_flight_outcome(event):
    """Report the existing geometric goal-line classification without rerolling it."""
    if event is None: return 'stopped'
    if event['kind']=='goal_line': return 'over' if event['position'][2]>2.44-BALL_RADIUS else 'wide'
    return event['kind']


def shot_shadow(initial, aim, team, rng, keeper=None, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, properties=None):
    """Compare unopposed flight and a separate keeper-only trajectory, never live scoring."""
    target=None
    if keeper:
        sign=1 if team==0 else -1
        goal=105 if team==0 else 0
        plane=goal-sign*min(1.5,max(.05,sign*(goal-initial.position[0])/2))
        if sign*(plane-initial.position[0])>0: target=(sign,0,sign*plane)
    state,terminal,contacts=trace_shot(initial,target,surface=surface,atmosphere=atmosphere,properties=properties)
    save=None
    if terminal and terminal['kind']=='target':
        contact=state
        state,terminal,after=trace_shot(state,surface=surface,atmosphere=atmosphere,properties=properties)
        contacts+=after
        kind,rebound=keeper_contact(contact,team,*keeper,rng)
        if kind:
            result,event,hits=(rebound,None,[]) if kind in ('caught','collected') else trace_shot(rebound,surface=surface,atmosphere=atmosphere,properties=properties)
            save=dict(kind=kind,contact_xyz=contact.position,arrival_velocity=contact.velocity,
                      arrival_spin=contact.spin,outgoing_velocity=rebound.velocity,outgoing_spin=rebound.spin,
                      end_xyz=result.position,terminal=event,contacts=hits,
                      restart=boundary_restart(event,1-team) if event else None)
    return dict(aim=aim,launch_xyz=initial.position,launch_velocity=initial.velocity,launch_spin=initial.spin,
                launch_speed_ms=math.hypot(*initial.velocity),end_xyz=state.position,terminal=terminal,
                outcome=shot_flight_outcome(terminal),keeper_outcome=shot_flight_outcome(save['terminal'] if save else terminal),contacts=contacts,keeper=save)
