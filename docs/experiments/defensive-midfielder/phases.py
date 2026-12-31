"""Historical exploratory phase selector (not a validated possession timeline).
No selection by action. It emitted zero rows in the recorded run; preceding
frames can miss the first thought after a regain and Frame.side is last touch.
Do not use this to establish genuine phase eligibility or absence of episodes.
Preserved solely to reproduce the recorded zero-row exploratory output.
"""
import json,sys,ctypes as C
import numpy as np
from practice import lab
from probe import diagnostic,DIAG
if DIAG:diagnostic()
a=lab.side(level=75,formation='4-1-4-1',keeping=75);b=lab.side(level=75,formation='4-2-3-1',keeping=75)
rows=[]
for seed in range(89111,89119):
    r=lab.Run(a,b,seed,sees_all=False).go(45)
    F,T,E,_=r.told();f=list(F);side=[x.side for x in f];holder=[x.holder for x in f]
    rest=[e.t for e in E if lab.EVENTS[e.what] in ('goal','wide','out','offside')]
    episode=-1
    for t in T:
        if t.who!=5 or t.holder!=5 or t.t<15:continue
        i=min(int(t.t*10+1e-5),len(f)-1)
        if holder[i]!=5:continue
        j=i
        while j and holder[j-1]==5:j-=1
        if j==episode:continue
        episode=j
        k=i
        while k and side[k-1]==0:k-=1
        if not k or side[k-1]!=1 or any(f[k].t-.1<=x<=t.t for x in rest):continue
        elapsed=t.t-f[k].t
        phase='settled' if elapsed>=4 and 35<=f[i].bx<70 else 'regain' if elapsed<=2 and f[i].bx<35 else None
        if not phase:continue
        q=r.inside(5,t.t)
        if not q or q.notes.holder!=5:continue
        n=q.notes
        row=dict(seed=seed,phase=phase,elapsed=elapsed,t=q.t,ball=[n.ball_x,n.ball_y],chosen=n.chosen,
            saw=[[n.x[j],n.y[j]] for j in range(22)],age=list(n.age),press=list(n.press),opts=[[int(o.kind),int(o.who),o.x,o.y,o.pace,o.worth,o.gain,o.price,o.effort,n.felt[j]] for j,o in enumerate(n.options[:n.n])])
        if DIAG:
            z=list((C.c_float*2048).in_dll(lab.lib(),'cdm_data'));assert int(z[0])==n.n and abs(z[1]-q.t)<1e-5
            row['diag']=dict(summary=z[:32],options=[z[32+j*24:32+(j+1)*24] for j in range(n.n)])
        rows.append(row)
print(json.dumps(rows,separators=(',',':')))
