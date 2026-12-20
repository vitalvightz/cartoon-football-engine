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

def swept_bodies(players,start,end,limits,*,time_origin=0.):
    """Linear body-zone sweeps over one tick, including rotation and jump."""
    dt=end-start
    if dt<=0: return ()
    contacts=[]
    for key,player in players.items():
        future=player.advance(start,end,**limits)
        def zones(p,time):
            z,vz=p.jump.sample(time) if p.jump else (0.,0.)
            pose=replace(p.pose,facing=p.facing) if p.pose else p.facing
            return standing_contact_zones(key,(*p.position,z),(*p.state[2:],vz),pose)
        for a,b in zip(zones(player,start),zones(future,end)):
            velocity=tuple((y-x)/dt for x,y in zip(a.centre,b.centre))
            centre=tuple(x-v*(start-time_origin) for x,v in zip(a.centre,velocity))
            contacts.append(MovingContact(key,centre,velocity,a.radius,a.zone,end-time_origin,active_from=start-time_origin))
    return tuple(contacts)



def trace_contact_response(ball, players, contact, *, body_mass, limits,
                           time_origin=0., exclude=(), max_ticks=120):
    """Apply one player impulse, then shadow the ball to its next interaction.

    The supplied player snapshots are already advanced to the contact instant.
    This forks a candidate response at a specified effective mass; it does not
    mutate the caller's state or award possession. The finite tick horizon is
    a diagnostic guard, not a control threshold.
    """
    if contact is None or contact.get('kind')!='player_contact':
        raise ValueError('A player-contact event is required')
    if type(max_ticks) is not int or max_ticks<=0:
        raise ValueError('Contact continuation requires a positive tick limit')
    velocity,spin=contact_impulse(
        ball.velocity,ball.spin,contact['normal'],contact['surface_velocity'],
        body_mass=body_mass)
    state=replace(ball,velocity=velocity,spin=spin)
    impacts=[]
    contacted_player=contact.get('player')
    for _ in range(max_ticks):
        if (not any(state.velocity) and state.position[2]<=BALL_RADIUS
                and not any(state.spin[:2])):
            break
        # The body is represented by overlapping proxy spheres. Suppress the
        # just-contacted player's proxies until the ball has cleared all of
        # that player's zones; this prevents adjacent spheres from double-
        # counting one physical touch while allowing later re-contact.
        excluded=set(exclude)
        if contacted_player is not None:
            player=players.get(contacted_player)
            if player is None:
                contacted_player=None
            else:
                height=1.8
                jump_height,jump_velocity=player.jump.sample(time_origin+state.elapsed) if player.jump else (0.,0.)
                pose=replace(player.pose,facing=player.facing) if player.pose else player.facing
                zones=standing_contact_zones(
                    contacted_player,(*player.position,jump_height),
                    (*player.state[2:],jump_velocity),pose,height)
                cleared=all(math.dist(state.position,zone.centre)>BALL_RADIUS+zone.radius+1e-9
                            for zone in zones)
                if cleared:
                    contacted_player=None
                else:
                    excluded.add(contacted_player)
        state,players,tick_events=advance_tick(
            state,players,limits=limits,body_contacts=True,exclude=tuple(excluded),
            time_origin=time_origin)
        impacts.extend(tick_events)
        terminal=next((event for event in tick_events
                       if event['kind'] not in ('ground','goal_frame')),None)
        if terminal is not None:
            return state,players,terminal,tuple(impacts)
    return state,players,None,tuple(impacts)


def trace_live_pass(ball, players, *, limits, time_origin, passer, max_ticks=1920):
    """Advance a launched pass until contact, exit, rest or the safety horizon."""
    for _ in range(max_ticks):
        if not any(ball.velocity) and ball.position[2]<=BALL_RADIUS:
            break
        ball,players,events=advance_tick(ball,players,limits=limits,body_contacts=True,
                                        exclude=(passer,),time_origin=time_origin)
        for event in events:
            if event['kind'] not in ('ground','goal_frame'):
                return ball,players,event
    return ball,players,None
