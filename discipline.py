import math
from utils import clamp, mean

def caution_player(stats, p, events, minute, sides, line, k,t,reason):
    st=stats[k]; q=p(k); st['yellow']+=1
    events.append([minute,'yellow',sides[t],q['name'],reason])
    if st['yellow']==2:
        st['second_yellow']+=1; st['red']+=1; q['ban']=max(q['ban'],1)
        q['yellows']=max(0,q['yellows']-1)
        events.append([minute,'red',sides[t],q['name'],'second yellow: '+reason]); line[t].remove(k)
        return True
    q['yellows']+=1
    return False

def dismiss(stats, p, events, minute, sides, line, k,t,reason,ban=3):
    stats[k]['straight_red']+=1; stats[k]['red']+=1; p(k)['ban']=max(p(k)['ban'],ban)
    events.append([minute,'red',sides[t],p(k)['name'],reason]); line[t].remove(k)

def misconduct_risk(p, stats, k):
    q=p(k)
    return (.5+q['dirtiness']/20)*(1.5-q['professionalism']/20)*(1.5-q['temperament']/20)*(.65 if stats[k]['yellow'] else 1)

# Breaking the rules on purpose: what it can gain, how likely a referee is to
# see it, and how much of it is temper rather than calculation, all 0-1
# (estimates).
BREACHES = {'tactical trip': (.9, .95, .2), 'shirt pull': (.7, .7, .3), 'holding': (.6, .6, .2),
            'obstruction': (.5, .6, .1), 'deliberate handball': (.8, .9, 0.), 'simulation': (.6, .5, 0.),
            'off-ball holding': (.3, .25, .4), 'off-ball retaliation': (0., .7, .8), 'time wasting': (.5, .5, 0.)}

def temptation(q, kind, *, judgement, composure, booked=False, stake=0., own_box=False):
    """How willing a player is to do ``kind`` on purpose, about .7 on average.

    It sets only what he means to do: his body carries it out, and the referee
    judges what he sees without knowing who is dirty. Dirtiness is the
    appetite and professionalism the conscience; temperament and aggression
    are the temper. Decisions weigh the gain against being caught, which costs
    more on a yellow card or in his own box. As more hangs on the match
    (``stake`` 0-1) the gain grows, and without composure the risk is forgotten.
    """
    gain, seen, hot = BREACHES[kind]
    cold = (.5+q['dirtiness']/20)*(1.5-q['professionalism']/20)
    temper = (1.5-q['temperament']/20)*(.5+q['aggression']/99)
    fear = seen*(1+booked+.5*own_box)*(1-stake*(1-composure))
    return cold**(1-hot)*temper**hot*math.exp(judgement*(gain*(1+.5*stake)-fear))

def sees(kind, strictness, roll):
    """Whether the referee sees a deliberate breach; nothing about who did it."""
    return roll < min(1., BREACHES[kind][1]*strictness)

def foul_type(has, discipline_rng, eff, p, k,v,severity,straight,caution):
    physical=1+has(k,'physical'); aggressive=1+has(k,'aggressive')
    if straight:
        return discipline_rng.choices(['dangerous studs-up tackle','excessive-force scissor tackle','excessive-force late tackle'],[5,2*aggressive,4])[0]
    if caution and severity>.85:
        return discipline_rng.choices(['reckless late tackle','reckless sliding tackle','reckless trip'],[4,3*aggressive,3])[0]
    return discipline_rng.choices(['shirt pull','trip','push','holding','late tackle'],[2+max(0,eff(v,'pace')-eff(k,'pace'))/15,5,2*physical,2,4+(100-p(k)['fitness'])/20])[0]



def physical_challenge(incident, touches, *, time_origin, defending_team):
    """Provisional Law 12 judgement using contact evidence, never a success roll.

    Speed bands are explicit model assumptions, not IFAB force limits. A glancing
    ball-first touch or fair side-on challenge can be legal; danger overrides order.
    Whoever steps into an opponent's way may do so to shield a ball within
    playing distance, and otherwise impedes them (evidence ``moved_in``).
    """
    at=incident['time']
    ball_first=any(e.get('action')=='tackle_contact' and e['player']==incident['player']
                   and incident['swing_start']-1e-9<=time_origin+e['time']<=at+1e-9 for e in touches)
    speed=incident['closing_speed']
    shoulder=incident['technique']=='shoulder'
    # Approximate playing distance, not a collider or an automatic ball touch.
    near=math.dist(incident['position'][:2],incident['ball_position'][:2])<=1.3
    if incident.get('moved_in'):
        return None if near else dict(_sanction(incident,'careless',time_origin,defending_team),ball_first=False,offence='impeding')
    if speed>=5:
        severity='excessive'
    elif speed>=3 or (not shoulder and incident['zone'].endswith('_thigh') and speed>=2):
        severity='reckless'
    elif shoulder:
        severity='careless' if speed>=.5 and (not near or incident['lateral']<.7) else None
    else:
        severity='careless' if speed>=.5 and (not ball_first or speed>=2) else None
    if severity is None:
        return None
    return dict(_sanction(incident,severity,time_origin,defending_team),ball_first=ball_first)


def arm_challenge(incident, *, time_origin, defending_team):
    """Provisional Law 12 judgement of what a player's hands did to another.

    Holding is an offence once it impedes, whatever its manner; a push once it
    is careless. Both are judged by the speed the hands took or gave, on the
    bands of physical_challenge: model assumptions, not IFAB limits.
    """
    if incident['held_back']>=.3:
        return dict(_sanction(incident,'careless',time_origin,defending_team),offence='holding')
    speed=incident['pushed_off']
    severity='excessive' if speed>=5 else 'reckless' if speed>=3 else 'careless' if speed>=.5 else None
    return severity and dict(_sanction(incident,severity,time_origin,defending_team),offence='pushing')


def _sanction(incident, severity, time_origin, defending_team):
    from ball import in_box
    return dict(time=incident['time']-time_origin,player=incident['player'],victim=incident['victim'],
                position=incident['position'],ball_position=incident['ball_position'],severity=severity,
                card={'careless':None,'reckless':'yellow','excessive':'red'}[severity],
                restart=('penalty' if in_box(incident['position'],defending_team) else 'direct_free_kick',1-defending_team))


def physical_advantage(foul, result, final_ball, attacking_players, attacking_team):
    """Conservative advantage candidate: retained possession and forward progress.

    Never infer an advantage from an unresolved loose ball, penalty or serious
    foul play. The live referee must still confirm and administer the sanction.
    """
    return (foul['card']!='red' and foul['restart'][0]!='penalty'
            and result['terminal'] is None and result['controlled_by'] in attacking_players
            and not any(e['time']>=foul['time'] and e['player'] is not None
                        and e['player'] not in attacking_players for e in result['possession'])
            and (1 if attacking_team==0 else -1)*(final_ball.position[0]-foul['ball_position'][0])>0)
