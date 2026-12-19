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

def foul_type(has, discipline_rng, eff, p, k,v,severity,straight,caution):
    physical=1+has(k,'physical'); aggressive=1+has(k,'aggressive')
    if straight:
        return discipline_rng.choices(['dangerous studs-up tackle','excessive-force scissor tackle','excessive-force late tackle'],[5,2*aggressive,4])[0]
    if caution and severity>.85:
        return discipline_rng.choices(['reckless late tackle','reckless sliding tackle','reckless trip'],[4,3*aggressive,3])[0]
    return discipline_rng.choices(['shirt pull','trip','push','holding','late tackle'],[2+max(0,eff(v,'pace')-eff(k,'pace'))/15,5,2*physical,2,4+(100-p(k)['fitness'])/20])[0]

