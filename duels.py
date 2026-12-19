import math
from utils import clamp, mean

def aerial_skill(eff, k):
    return .55*eff(k,'jumping_reach')+.15*eff(k,'anticipation')+.10*eff(k,'strength')+.10*eff(k,'balance')+.10*eff(k,'bravery')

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

