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
    event=dict(minute=minute,winner=winner,loser=loser,context=context)
    aerial_events.append(event)
    return winner,event

def tackle_adjust(eff, k,attacker,kind):
    attr={'standing':'decision','sliding':'defend','recovery':'pace','shoulder':'strength','poke':'decision','block':'strength'}[kind]
    return (eff(k,attr)-eff(k,'defend'))/350

def ground_duel(stats, minute, tackle_events, k,attacker,kind,outcome):
    st=stats[k]; st['ground_duels']+=1; stats[attacker]['ground_duels']+=1
    if outcome in ('won','lost','missed','foul'): st['tackle_attempts']+=1
    if outcome in ('won','lost'): st['tackle_contacts']+=1
    if outcome=='won': st['tackles']+=1; st['ground_duels_won']+=1
    elif outcome=='lost': st['tackles_lost']+=1; stats[attacker]['ground_duels_won']+=1
    elif outcome in ('missed','foul'): st['missed_tackles']+=1; stats[attacker]['ground_duels_won']+=1
    elif outcome=='contained': st['containments']+=1; st['ground_duels_won']+=1
    else: stats[attacker]['ground_duels_won']+=1
    tackle_events.append(dict(minute=minute,defender=k,attacker=attacker,technique=kind,outcome=outcome))



def ground_intention(frame, carrier, team, defenders, defender, space, pass_target, dribbling, directness, running, touch_xy, tactical_value=None, pass_value=None):
    """Choose a ground route, or release to the available safe pass target."""
    player=frame.players[carrier]
    x,y=frame.ball.position[:2]
    sign=1 if team==0 else -1
    # Compare progress over a local touch with the available passing lane.
    reach=2+dribbling/25
    def value(target):
        dx,dy=target[0]-x,target[1]-y
        distance=max(.01,math.hypot(dx,dy))
        room=min(math.dist(target,(p.state[0]+p.state[2]*.5,p.state[1]+p.state[3]*.5))
                 for p in (frame.players[k] for k in defenders))
        alignment=(dx*math.cos(player.facing)+dy*math.sin(player.facing))/distance
        # Forecast the carrier's ability to accelerate or brake into this route.
        px,py,vx,vy=movement.step_player(*player.state,*target,*running,.5)
        if tactical_value is not None:
            return tactical_value((px,py),(vx,vy),room)
        advance=((px-player.position[0])*dx+(py-player.position[1])*dy)/distance
        return sign*dx+min(room,reach)-min(space,reach)+alignment+advance
    routes=[(clamp(touch_xy[0]+sign*reach*math.cos(angle),.2,104.8),
             clamp(touch_xy[1]+reach*math.sin(angle),.2,67.8)) for angle in (-1.,0.,1.)]
    target=max(routes,key=value)
    if pass_target is not None and (pass_value if tactical_value is not None else sign*(pass_target[0]-x)+directness*reach+max(0,reach-space))>=value(target):
        return None
    return ('dribble' if space<reach else 'carry'),target,defender
