import random
from collections import Counter
from players import ROSTERS, FIRST

def fixtures():
    # Circle rotation, with the established first round fixed.
    pairs=[(x[0],x[1]) for x in FIRST]
    extra=[t for t in ROSTERS if all(t not in pair for pair in pairs)]
    pairs+=list(zip(extra[::2],extra[1::2]))
    a=[x[0] for x in pairs]+[x[1] for x in pairs][::-1]; rounds=[]
    for i in range(len(a)-1):
        rounds.append([(a[j],a[-1-j]) if (i+j)%2==0 or i==0 else (a[-1-j],a[j]) for j in range(len(a)//2)])
        a=[a[0],a[-1],*a[1:-1]]
    return rounds+[[(b,a) for a,b in r] for r in rounds]
def table(s):
    t={k:dict(club=k,P=0,W=0,D=0,L=0,GF=0,GA=0,GD=0,Pts=0) for k in ROSTERS}
    for m in s['history']:
        for i,k in enumerate([m['home'],m['away']]):
            x,y=m['score'][i],m['score'][1-i]; z=t[k]; z['P']+=1; z['GF']+=x; z['GA']+=y; z['GD']+=x-y; z['W']+=x>y; z['D']+=x==y; z['L']+=x<y; z['Pts']+=3 if x>y else int(x==y)
    return sorted(t.values(),key=lambda z:(-z['Pts'],-z['GD'],-z['GF'],z['club']))
def player_totals(s):
    totals={k:Counter() for k in s['players']}
    for m in s['history']:
        for k,st in m.get('stats',{}).items():
            if k in totals: totals[k].update(st)
    return {k:dict(v, historical_goals=s['players'][k]['goals'], historical_apps=s['players'][k]['apps']) for k,v in totals.items()}
def advance(s):
    from engine import match
    if s['day']>=len(fixtures()): return []
    r=random.Random(s['seed']+s['day']); pending=[(h,a) for h,a in fixtures()[0] if not any(m['day']==1 and m['home']==h and m['away']==a for m in s['history'])] if s['day']==1 else []
    if pending:
        ms=[match(s,h,a,r) for h,a in pending]
        for m in ms: m['day']=1
        s['history']+=ms
        return ms
    ms=[match(s,h,a,r) for h,a in fixtures()[s['day']]]; s['history']+=ms; s['day']+=1; return ms
