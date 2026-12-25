import math
from collections import Counter
from players import ROSTERS
from utils import clamp

TACTICS=dict(zip(ROSTERS,[(.58,.65),(.65,.7),(.35,.4),(.38,.3),(.55,.65),(.4,.45),(.62,.55),(.7,.55),(.48,.55),(.6,.6),(.45,.95),(.58,.75),(.55,.75),(.7,.65),(.58,.78),(.58,.72),(.43,.68),(.62,.65),(.40,.48),(.35,.38)])) # possession preference, pressing
# Tactical intelligence, judgement, adaptability, risk appetite, decisiveness.
MANAGERS=dict(zip(ROSTERS,[(18,18,18,13,16),(17,16,17,15,16),(13,13,12,10,13),(18,18,17,10,17),(15,14,14,12,14),(16,16,14,12,15),(19,18,18,14,18),(17,16,16,12,15),(16,16,15,11,15),(19,18,19,14,17),(20,19,19,20,20),(20,19,19,19,19),(19,18,18,15,18),(19,19,18,16,18),(18,17,19,16,18),(18,18,17,14,17),(19,14,17,19,17),(18,20,19,9,18),(16,18,15,8,16),(15,11,8,17,18)]))

# Formation rows run from defence to attack; each role occupies one slot.
FORMATIONS={
 '4-3-3':'LB CB CB RB/CM AM CM/LW ST RW',
 '4-2-3-1':'LB CB CB RB/DM DM/LW AM RW/ST',
 '4-4-2':'LB CB CB RB/LM CM CM RM/ST ST',
 '4-4-2 Diamond':'LB CB CB RB/DM/CM CM/AM/ST ST',
 '4-1-4-1':'LB CB CB RB/DM/LM CM CM RM/ST',
 '4-5-1':'LB CB CB RB/LM CM CM CM RM/ST',
 '4-2-4':'LB CB CB RB/CM CM/LW ST ST RW',
 '4-3-2-1':'LB CB CB RB/CM DM CM/AM AM/ST',
 '4-2-2-2':'LB CB CB RB/DM DM/AM AM/ST ST',
 '3-4-3':'CB CB CB/LM CM CM RM/LW ST RW',
 '3-5-2':'CB CB CB/LM CM AM CM RM/ST ST',
 '3-4-1-2':'CB CB CB/LM CM CM RM/AM/ST ST',
 '3-4-2-1':'CB CB CB/LM CM CM RM/AM AM/ST',
 '3-6-1':'CB CB CB/LM DM DM RM/AM AM/ST',
 '5-3-2':'LB CB CB CB RB/CM DM CM/ST ST',
 '5-4-1':'LB CB CB CB RB/LM CM CM RM/ST',
 '5-2-3':'LB CB CB CB RB/CM CM/LW ST RW'}
START_SHAPES=dict(zip(ROSTERS,['3-4-1-2','3-5-2','4-5-1','4-3-3','4-3-3','4-4-2','4-3-3','4-2-3-1','4-3-3','4-3-3','4-3-3','4-2-3-1','4-4-2','4-3-3','4-2-3-1','4-3-3','4-3-3','4-3-3','4-4-2','4-4-2']))
def familiarity(a,b):
    if a==b: return 1.
    if any(a in g and b in g for g in [('CB','LB','RB'),('CM','DM','AM'),('LW','LM','LB'),('RW','RM','RB'),('ST','LW','RW','AM')]): return .85
    return .55

def player_fit(q,role):
    if q['pos']==role: return 1.
    if 'GK' in (q['pos'],role): return 0.
    base=familiarity(q['pos'],role)
    return min(.98,base+.10*(q['adaptability']-10)/10+.20*(1-math.exp(-q.get('role_minutes',{}).get(role,0)/900)))

def formation_slots(name):
    rows=FORMATIONS[name].split('/'); slots=[]
    for i,row in enumerate(rows):
        roles=row.split(); depth=.25+.63*i/max(1,len(rows)-1)
        for j,role in enumerate(roles):
            x=0 if len(roles)==1 else (2*j/(len(roles)-1)-1)*.75
            if role in ('LB','LM','LW'): x=-.75
            if role in ('RB','RM','RW'): x=.75
            slots.append((role,x,depth))
    return slots

def diagnose(own,opponent,minute,margin,turnovers=()):
    """Recent shot evidence; opponent lanes are mirrored into our coordinates."""
    own=[(z,q) for m,z,q in own if minute-20<=m<minute]
    opponent=[(-z,q) for m,z,q in opponent if minute-20<=m<minute]
    if abs(margin)>=3: return None,0
    conceded=sum(q for z,q in opponent); created=sum(q for z,q in own)
    for zone in (-1,1):
        chances=[q for z,q in opponent if z==zone]
        if len(chances)>=3 and sum(chances)>=.40 and sum(chances)>=.55*conceded:
            return 'exposed_zone',zone
    central=[q for z,q in opponent if z==0]
    if len(central)>=3 and sum(central)>=.40 and conceded>created+.30:
        return 'central_control',0
    losses=Counter(z for m,z in turnovers if minute-20<=m<minute)
    if losses[0]>=5 and losses[0]>=.6*sum(losses.values()): return "central_control",0
    if margin<0 and minute>=61 and len(own)<=2 and created<.25:
        return 'limited_attack',0
    return None,0

ENABLE_INSTRUCTIONS=True

def protect_result(minute,margin,quality_gap,rank_gap,points_gap,day):
    if minute<65 or margin<0: return 0
    urgency=((minute-64)/26)**1.5
    # Early tables are noisy; later standings carry more weight.
    confidence=min(1,day/9)
    underdog=clamp(.55*quality_gap/15+confidence*(.30*rank_gap/9+.15*points_gap/12),-1,1)
    value=(.85+.35*underdog if margin==1 else .28 if margin==2 else .06 if margin>2 else max(0,underdog)*.95)
    return urgency*value
