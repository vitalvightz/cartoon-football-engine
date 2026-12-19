import math
from utils import clamp, mean
from tactics import MANAGERS, formation_slots, player_fit
from ratings import match_rating
from collections import Counter

def assign(P, keys,name):
    remaining=[k for k in keys if P[k]['pos']!='GK']; result={}; slots=formation_slots(name)
    # Assign exact roles first, then best available compatible players.
    while remaining and slots:
        k,slot=max(((k,slot) for k in remaining for slot in slots),key=lambda pair:(player_fit(P[pair[0]],pair[1][0]),P[pair[0]]['ovr']))
        result[k]=slot; remaining.remove(k); slots.remove(slot)
    return result

def refresh(shapes, phase_assignments, assignments, assign, line, P, phase_shapes, t):
    base=shapes[t]
    phase_assignments[t]['base']=assignments[t]
    attack={'4-3-3':'3-4-3','4-2-3-1':'3-4-2-1','3-5-2':'3-4-1-2','5-3-2':'3-5-2','5-4-1':'3-4-2-1'}.get(base,base)
    defend={'4-3-3':'4-5-1','4-2-3-1':'4-4-2','3-5-2':'5-3-2','3-4-1-2':'5-3-2','3-4-3':'5-4-1'}.get(base,base)
    for phase,name in [('attack',attack),('defend',defend)]:
        a=assign(line[t],name)
        if mean([player_fit(P[k],v[0]) for k,v in a.items()] or [1])<.78: name=base; a=assign(line[t],base)
        phase_shapes[t][phase]=name; phase_assignments[t][phase]=a

def eff(p, score, variation, entered, minute, role, k,attr):
    q=p(k); tr=q['traits']; pressure=abs(score[0]-score[1])<=1
    modifier=variation[k]- (2 if k in entered and minute-entered[k]<3 and attr in ('decision','passing','defend') else 0)+(1 if pressure and 'composed' in tr else 0)-(2 if pressure and 'nervous' in tr else 0)
    if attr=='decision' and 'distracted' in tr: modifier-=1
    if attr in ('decision','passing','defend'): modifier-=8*(1-player_fit(q,role(k)))
    if attr=='keeping' and 'reflexes' in tr: modifier+=2
    return clamp(q[attr]*(.72+.28*q['fitness']/100 if attr in ('pace','acceleration','strength','jumping_reach','agility','balance','finish','long_shots','shot_power','passing','long_passing','technique','first_touch','dribbling','defend','marking','heading','delivery','free_kicks','penalty','keeping','gk_reflexes','gk_handling','gk_positioning','gk_diving','gk_kicking','decision','anticipation','concentration','positioning','off_the_ball','composure','work_rate') else 1)+q['form']+modifier+(.12*(q['important_matches']-10) if pressure else 0)+(.08*(q['adaptability']-10) if minute>60 else 0),5,100)

def substitute(used, minute, windows, p, sides, benches, score, detail, stats, instructions, line, entered, variation, r, events, i,k,forced=False):
    if used[i]>=5 or (minute!=46 and minute not in windows[i] and len(windows[i])>=3): return False
    pos=p(k)['pos']; tactical,judgement,adaptability,risk,decisiveness=MANAGERS[sides[i]]
    groups=[('CB','LB','RB'),('CM','DM','AM'),('LW','RW','LM','RM','ST')]
    options=[b for b in benches[i] if p(b)['pos']==pos or any(pos in g and p(b)['pos'] in g for g in groups)]
    if not options: return False
    losing=score[i]<score[1-i]; winning=score[i]>score[1-i]
    def value(b):
        q=p(b); return q['ovr']*(.72+.28*q['fitness']/100)+q['form']+5*(q['pos']==pos)+(q['finish']-q['defend'])*.06*risk/10 if losing else q['ovr']*(.72+.28*q['fitness']/100)+q['form']+5*(q['pos']==pos)+(.06*q['defend'] if winning else 0)
    b=max(options,key=lambda b:value(b)+detail.uniform(-1,1)*(20-judgement)/2)
    fatigue=p(k)['fitness']; rating=match_rating(stats[k],pos,score[i],score[1-i]); booked=stats[k]['yellow']>0
    reasons={'fatigue':max(0,85-fatigue)*1.3, 'discipline':booked*(3+stats[k]['fouls']*1.5), 'performance':max(0,6.3-rating)*9, 'tactical':max(0,value(b)-value(k))*.65+3*losing}
    reason='injury' if forced else max(reasons,key=reasons.get)
    urgency=sum(reasons.values())
    threshold=(22 if minute==46 else max(6,22-(minute-46)*.38))-(decisiveness-10)*.25-(tactical-10)*.15-(adaptability-10)*.1*(losing or winning)
    if not forced and (urgency<threshold or value(b)<value(k)-12): return False
    if instructions[i] and instructions[i][0]==k:
        instructions[i]=None
    line[i][line[i].index(k)]=b; benches[i].remove(b); used[i]+=1
    if minute!=46: windows[i].add(minute)
    stats[b]=Counter(minutes=0); entered[b]=minute; variation[b]=r.gauss(0,5.5-.15*p(b)['consistency'])
    events.append([minute,'substitution',sides[i],p(k)['name'],p(b)['name'],reason]); return True

