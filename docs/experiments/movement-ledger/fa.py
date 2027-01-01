"""Opening attack only of Adam Dunleavy's FA 2v2 attack vs defence.
Use the existing isolated pair-coaching roster hook. The waiting pair never
enters the first attack. Stop the evaluation at the handover to that pair.
"""
import ctypes,json,sys,gzip
import numpy as np
from practice import lab,replay
from clean import fixture,opt

def opening(seed,mirror,width,depth):
    p,v=fixture('support',0)
    p[[0,2,3,11,20,21]]=[(5,34),(52.5-depth,39),(52.5-depth,29),(100,34),(52.5,34-width/2),(52.5,34+width/2)]
    if mirror:
        p[:,1]=68-p[:,1]
        p[[2,3]]=p[[3,2]]
    v.fill(0)
    side=lab.side(level=75,formation='4-3-3',keeping=75,strict=.5)
    active=(0,2,3,11,20,21)
    inactive=tuple(lab.change(0,'off',i) for i in range(22) if i not in active)
    r=lab.Run(side,side,seed,lab.start(p.tolist(),tuple(p[20]),20),changes=inactive,keeps=True)
    L=r._lib()
    L.pitch_coach_start.argtypes=[ctypes.c_void_p]
    L.pitch_coach_start(r.w)
    replay.lib().pitch_moving(r.w,v.ctypes.data)
    F,T,E,_=r.go(30).told()
    end=next((e for e in E if e.what in (6,7,8,9,10,11) or (e.what in (2,4) and 0<=e.who<11)),None)
    t=end.t if end else 30
    frames=[[f.t,f.holder,f.bx,f.by,f.bz,*[z for k in active for z in (f.x[k],f.y[k])]] for f in F if f.t<=t]
    thoughts=[[u.t,u.who,opt(u.chose),opt(u.nearly)] for u in T if u.t<=t and u.who in (2,3)]
    events=[[e.t,lab.EVENTS[e.what],e.who,e.to,e.kind] for e in E if e.t<=t and e.what!=13]
    return dict(seed=seed,mirror=mirror,width=width,depth=depth,end=t,reason=lab.EVENTS[end.what] if end else 'time',frames=frames,thoughts=thoughts,events=events)

if __name__=='__main__':
    lab.lib()
    rows=lab.many([(opening,seed,m,w,d) for seed in range(944401,944409) for m in (0,1) for w in (10,20) for d in (5,10)])
    with gzip.open(sys.argv[1],'wt') as f:
        json.dump(rows,f,separators=(',',':'))
