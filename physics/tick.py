"""One tick of the shared clock (advance_tick)."""
import math
from ball import BALL_RADIUS, PHYSICS_DT, step_ball_with_events
from . import settings
from .zones import with_gait
from .touch import swept_bodies
from .contacts import press_players, touching_companions

def advance_tick(ball, players, *, limits, contacts=(), body_contacts=False, exclude=(), exclude_zones=(), time_origin=0., cull=True, **ball_options):
    """Advance immutable snapshots to the same instant, including terminal contacts.

    Optional body sweeps use predicted endpoints on the same tick.
    Ball elapsed time is the authoritative clock.
    """
    start=ball.elapsed
    absolute_start=time_origin+start
    if settings.CONNECTED_LEG_GEOMETRY:
        players={key:with_gait(key,player,absolute_start) for key,player in players.items()}
    if body_contacts:
        end=ball.ticks*PHYSICS_DT if ball.tick_fraction<1 else (ball.ticks+1)*PHYSICS_DT
        fixed=contacts
        available={k:v for k,v in players.items() if k not in exclude}
        cached={}
        def candidates(a,b):
            # Twice nominal stature conservatively encloses every legal limb,
            # lean and dive about the hip, including the zone radius.
            result=list(fixed)
            for key,player in available.items():
                margin=2*player.height+BALL_RADIUS+max((player.capacity or limits)['top'],math.hypot(*player.state[2:]))*(end-start)
                if cull and any(x<min(lo,hi)-margin or x>max(lo,hi)+margin
                                for x,lo,hi in zip(player.position,a,b)):
                    continue
                if key not in cached:
                    cached[key]=tuple(zone for zone in swept_bodies({key:player},absolute_start,time_origin+end,limits,time_origin=time_origin)
                                      if (zone.player,zone.zone) not in exclude_zones)
                result.extend(cached[key])
            return result
        contacts=candidates
    updated,events=step_ball_with_events(ball,players=contacts,**ball_options)
    end=updated.elapsed
    if end<start or end-start>PHYSICS_DT+1e-10:
        raise ValueError('Invalid shared physics interval')
    if body_contacts:
        for event in events:
            if event['kind']=='player_contact':
                companions=touching_companions(event,players,limits,time_origin)
                if companions: event['companions']=companions
    snapshots={key:player.advance(absolute_start,time_origin+end,**limits)
               for key,player in players.items()}
    if settings.CONNECTED_LEG_GEOMETRY and body_contacts and end>start:
        snapshots=press_players(snapshots,time_origin+end,end-start,players,limits,updated.position)
    return updated,snapshots,events
