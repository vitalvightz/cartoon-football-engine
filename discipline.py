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


def handball_offence(*, deliberate=False, unjustified_enlargement=False, scorer_direct_or_immediate=False):
    """Law 12 outfield-handball consequence, not a hand-contact detector.

    Applies also to the keeper outside their own penalty area.

    The latter flag concerns the scorer's own hand/arm contact, not a mate's.
    Whether an arm position was justified by body motion remains judgement.
    """
    return deliberate or unjustified_enlargement or scorer_direct_or_immediate


def keeper_illegal_handling(*, released_without_other_touch=False, teammate_kick=False,
                            direct_teammate_throw=False, attempted_clearance=False):
    """Handling in the keeper's own area after an already-established event.

    A clear kick/attempt to release into play can excuse the kick/throw-in
    restriction, but not handling again after releasing from the hands.
    """
    return released_without_other_touch or ((teammate_kick or direct_teammate_throw) and not attempted_clearance)


def law12_decision(team, position, kind, *, severity=None, opportunity=None,
                   challenge_for_ball=False, advantage=False, goal_scored=False, ball_in_play=True):
    """Restart and sanction from classified on-field Law 12 facts (2026/27).

    Caller identifies the offender's team, actual offence position, offence
    type, manner, and any SPA/DOGSO or successful advantage. No roll and no
    inference of foul, intent, severity, chance quality or advantage here.
    For an unrealised advantage, pass advantage=False: original restart wins.
    Misconduct with ball out of play cannot replace the existing restart.
    """
    from ball import in_box
    direct=('direct_foul','deliberate_handball','non_deliberate_handball')
    indirect=('indirect_foul','keeper_handling')
    if kind not in (*direct,*indirect,'keeper_time'):
        raise ValueError(f'Unsupported Law 12 offence: {kind}')
    if opportunity not in (None,'spa','dogso') or (goal_scored and not advantage):
        raise ValueError('Invalid opportunity/advantage evidence')
    card={None:None,'careless':None,'reckless':'yellow','excessive':'red'}[severity]
    penalty=kind in direct and in_box(position,team)
    restart=('penalty' if penalty else 'direct_free_kick' if kind in direct else
             'indirect_free_kick' if kind in indirect else 'corner',1-team)
    # The keeper's ordinary unlawful handling/timeout within the area does not
    # itself earn a card. Restart double-touch or other misconduct is separate.
    if kind in ('keeper_handling','keeper_time'):
        card=None
    elif card!='red':
        mitigated=penalty and (kind=='non_deliberate_handball' or
                              (kind=='direct_foul' and challenge_for_ball))
        if opportunity=='dogso':
            if advantage:
                if not goal_scored: card='yellow'
            else:
                card='yellow' if mitigated else 'red'
        elif opportunity=='spa' and not advantage and not mitigated:
            card='yellow'
    return dict(restart=restart if ball_in_play and not advantage else None,card=card)


def minimum_players_met(active_counts, *, temporarily_excused=(0,0)):
    """Law 3: seven eligible players per side; only permitted temporary exceptions.

    The caller supplies absences covered by temporary dismissal or the
    applicable temporary substitution/treatment protocols, not sent-off players.
    """
    return all(n+excused>=7 for n,excused in zip(active_counts,temporarily_excused,strict=True))


def _sanction(incident, severity, time_origin, defending_team):
    decision=law12_decision(defending_team,incident['position'],'direct_foul',severity=severity)
    return dict(time=incident['time']-time_origin,player=incident['player'],victim=incident['victim'],
                position=incident['position'],ball_position=incident['ball_position'],severity=severity,**decision)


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
