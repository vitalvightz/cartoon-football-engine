"""Shared ball/player clock. No tactical decisions or contact response."""
from dataclasses import replace
from ball import BALL_RADIUS, PHYSICS_DT, step_ball_with_events, standing_contact_zones, MovingContact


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
