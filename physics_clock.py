"""Shared ball/player clock and diagnostic post-contact continuation."""
from dataclasses import replace
import math
from ball import BALL_RADIUS, PHYSICS_DT, contact_impulse, step_ball_with_events, standing_contact_zones, MovingContact


def advance_tick(ball, players, *, limits, contacts=(), body_contacts=False, exclude=(), time_origin=0., **ball_options):
    """Advance immutable snapshots to the same instant, including terminal contacts.

    Optional body sweeps use predicted endpoints on the same tick.
    Ball elapsed time is the authoritative clock.
    """
    start=ball.elapsed
    absolute_start=time_origin+start
    if body_contacts:
        end=ball.ticks*PHYSICS_DT if ball.tick_fraction<1 else (ball.ticks+1)*PHYSICS_DT
        contacts=(*contacts,*swept_bodies({k:v for k,v in players.items() if k not in exclude},absolute_start,time_origin+end,limits,time_origin=time_origin))
    updated,events=step_ball_with_events(ball,players=contacts,**ball_options)
    end=updated.elapsed
    if end<start or end-start>PHYSICS_DT+1e-10:
        raise ValueError('Invalid shared physics interval')
    return updated,{key:player.advance(absolute_start,time_origin+end,**limits) for key,player in players.items()},events

def body_zones(key, player, time):
    z,vz=player.jump.sample(time) if player.jump else (0.,0.)
    pose=replace(player.pose,facing=player.facing) if player.pose else player.facing
    return standing_contact_zones(key,(*player.position,z),(*player.state[2:],vz),pose)


def overlapping(ball, players, excluded, time):
    return {key for key in excluded if key in players and
            any(math.dist(ball.position,zone.centre)<=BALL_RADIUS+zone.radius+1e-9
                for zone in body_zones(key,players[key],time))}


def swept_bodies(players,start,end,limits,*,time_origin=0.):
    """Linear body-zone sweeps over one tick, including rotation and jump."""
    dt=end-start
    if dt<=0: return ()
    contacts=[]
    for key,player in players.items():
        future=player.advance(start,end,**limits)
        for a,b in zip(body_zones(key,player,start),body_zones(key,future,end)):
            velocity=tuple((y-x)/dt for x,y in zip(a.centre,b.centre))
            centre=tuple(x-v*(start-time_origin) for x,v in zip(a.centre,velocity))
            contacts.append(MovingContact(key,centre,velocity,a.radius,a.zone,end-time_origin,active_from=start-time_origin))
    return tuple(contacts)



def trace_contact_response(ball, players, contact, *, mass_bound, limits,
                           time_origin=0., exclude=(), max_ticks=120):
    """Resolve successive passive touches on one clock, at one mass bound.

    The returned snapshots never award control. A boundary terminates the trace;
    exhaustion of the tick budget leaves the ball and players in their live state.
    """
    if contact is None or contact.get('kind')!='player_contact':
        raise ValueError('A player-contact event is required')
    if type(max_ticks) is not int or max_ticks<=0:
        raise ValueError('Contact continuation requires a positive tick limit')
    if mass_bound not in ('min_mass','max_mass'):
        raise ValueError('Unknown contact mass bound')
    excluded=set(exclude)
    impacts=[]
    state=ball
    # Contact events can split a tick. Both sensitivity branches must have
    # the same physical horizon, irrespective of how many contacts occur.
    end_tick=ball.ticks+max_ticks-int(ball.tick_fraction<1)
    for _ in range(max_ticks*(len(players)+1)+1):
        excluded=overlapping(state,players,excluded,time_origin+state.elapsed)
        if contact is not None:
            mass=contact['body_mass_range'][mass_bound=='max_mass']
            velocity,spin=contact_impulse(
                state.velocity,state.spin,contact['normal'],contact['surface_velocity'],
                body_mass=mass)
            state=replace(state,velocity=velocity,spin=spin)
            excluded.add(contact['player'])
            contact=None
        if (state.ticks>=end_tick and state.tick_fraction==1 or
                not any(state.velocity) and state.position[2]<=BALL_RADIUS and not any(state.spin[:2])):
            break
        state,players,tick_events=advance_tick(
            state,players,limits=limits,body_contacts=True,exclude=excluded,
            time_origin=time_origin)
        impacts.extend(tick_events)
        terminal=next((event for event in tick_events
                       if event['kind'] not in ('ground','goal_frame')),None)
        if terminal is not None:
            if terminal['kind']!='player_contact':
                return state,players,terminal,tuple(impacts)
            contact=terminal
    else:
        raise RuntimeError('Contact continuation exceeded its event budget')
    return state,players,None,tuple(impacts)


def trace_live_pass(ball, players, *, limits, time_origin, passer, max_ticks=1920):
    """Advance a launched pass until contact, exit, rest or the safety horizon."""
    excluded={passer}
    for _ in range(max_ticks):
        if not any(ball.velocity) and ball.position[2]<=BALL_RADIUS:
            break
        excluded=overlapping(ball,players,excluded,time_origin+ball.elapsed)
        ball,players,events=advance_tick(ball,players,limits=limits,body_contacts=True,
                                        exclude=excluded,time_origin=time_origin)
        for event in events:
            if event['kind'] not in ('ground','goal_frame'):
                return ball,players,event
    return ball,players,None
