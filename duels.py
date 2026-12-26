import math
import movement
from utils import clamp, mean

def aerial_skill(eff, k):
    return .65*eff(k,'aerial')+.20*eff(k,'strength')+.15*eff(k,'decision')

def aerial_duel(contest_foul, aerial_rng, stats, minute, aerial_events, x,y,context,chance):
    if contest_foul(x,y,'aerial',.06): return None,None
    winner=x if aerial_rng.random()<chance else y
    loser=y if winner==x else x
    stats[x]['aerial_attempts']+=1; stats[y]['aerial_attempts']+=1
    stats[winner]['aerials']+=1
    stats[x]['aerial_duels']+=1; stats[y]['aerial_duels']+=1
    stats[winner]['aerial_duels_won']+=1
    event=dict(minute=minute,winner=winner,loser=loser,context=context)
    aerial_events.append(event)
    return winner,event

def tackle_adjust(eff, k,attacker,kind):
    attr={'standing':'decision','sliding':'defend','recovery':'pace','shoulder':'strength','poke':'decision','block':'strength'}[kind]
    return (eff(k,attr)-eff(k,'defend'))/350

def ground_duel(stats, minute, tackle_events, k,attacker,kind,outcome):
    st=stats[k]; st['ground_duels']+=1; stats[attacker]['ground_duels']+=1
    if outcome in ('won','lost','missed','foul'): st['tackle_attempts']+=1
    if outcome in ('won','lost'): st['tackle_contacts']+=1; st['tackles_total']+=1
    if outcome=='won': st['tackles']+=1; st['ground_duels_won']+=1
    elif outcome=='lost': st['tackles_lost']+=1; stats[attacker]['ground_duels_won']+=1
    elif outcome=='missed': st['missed_tackles']+=1; stats[attacker]['ground_duels_won']+=1
    elif outcome=='foul': stats[attacker]['ground_duels_won']+=1
    elif outcome=='contained': st['containments']+=1; st['ground_duels_won']+=1
    elif outcome!='unresolved': stats[attacker]['ground_duels_won']+=1
    tackle_events.append(dict(minute=minute,defender=k,attacker=attacker,technique=kind,outcome=outcome))



def carry_routes(frame, carrier, defenders, marker, touch_xy, dribbling, cue, jump_speeds, limits, clock):
    """Carry opportunities in every direction, raced against opponents like a delivery.

    The ball travels with the carrier's own predicted movement to a touch target;
    opponents use the same reach search as for a pass. A route is a take-on
    ('dribble') only when it is aimed past the nearest opponent's body.
    """
    from ball import BallState, BallPath, PHYSICS_DT, SEGMENT
    from passing import contest
    from movement import player_arrival_time
    player=frame.players[carrier]
    reach=2+dribbling/25
    origin=frame.ball.position
    routes={}
    for n in range(8):
        angle=player.facing+n*math.pi/4
        target=(clamp(touch_xy[0]+reach*math.cos(angle),.2,104.8),clamp(touch_xy[1]+reach*math.sin(angle),.2,67.8))
        intent=player.target(target,angle,clock)
        arrival=player_arrival_time(intent.state,intent.facing,intent.active,intent.pending,clock,clock+2.,target,.3,**limits)
        if arrival is None: continue
        duration=max(PHYSICS_DT,arrival-clock)
        end=(*target,origin[2])
        path=BallPath(BallState(origin),BallState(end,ticks=math.ceil(duration/PHYSICS_DT)),SEGMENT.pack(0.,duration,*origin,*end),())
        race=contest(BallState(origin),path,dict(frame.players,**{carrier:intent}),carrier,defenders,cue,jump_speeds,limits,clock,arrival)
        # The duel is with the opponent the race says threatens this route.
        rival=race['rival'] or marker
        # Take-on intent: the route runs across that opponent's body, not merely near it.
        body=frame.players[rival].position
        dx,dy=target[0]-origin[0],target[1]-origin[1]
        length=math.hypot(dx,dy)
        along=((body[0]-origin[0])*dx+(body[1]-origin[1])*dy)/length
        across=abs((body[0]-origin[0])*dy-(body[1]-origin[1])*dx)/length
        kind='dribble' if 0<along<length+1. and across<1. else 'carry'
        routes[carrier+'#'+str(n),kind]=dict(race,target=target,distance=length,defender=rival,controlled=True)
    return routes
