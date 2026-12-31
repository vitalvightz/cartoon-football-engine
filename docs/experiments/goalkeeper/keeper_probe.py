"""Offline Section 7.4 controls. No engine modifications or reserved data.
Run from repo: PYTHONPATH=. python /path/keeper_probe.py > results.json.
All variants retain same seed, rating, mirror and keeper start. Inspect first
decision and natural 2.5 s continuation; raw values before choice noise.
"""
import itertools,json
import numpy as np
from practice import lab,replay
from practice.movement_replay import TEAM

def scene(case, variant, geometry, mirror):
    p=np.array([(5.,34.),(17,15),(12,29),(15,43),(20,53),(29,21),(30,34),(32,47),(48,14),(47,34),(48,53),
                (100,34),(65,12),(65,27),(65,42),(65,56),(36,18),(31,36),(37,52),(18,20),(14,27),(19,45)],float)
    v=np.zeros_like(p); h=20
    if case=='A':
        p[0]=(5,34); p[20]=(14+geometry*4,27+geometry*7)
        p[2]=p[20]+((-2,1) if variant==0 else (2,-1))
        v[2]=(-1,0) if variant==0 else (1,0)
    elif case=='B':
        p[0]=(5+geometry*3,34); p[20]=(13,34); p[2]=(17,27)
        p[3]=(17,43); p[19]=(21,20)
        h=20 if variant==0 else -1
    elif case=='C':
        p[0]=(5,32); p[20]=(14+geometry*3,19); p[21]=(11+geometry*2,39)
        p[2]=(10,20)
        # Screen sits on the first pass, not directly in front of the shooter.
        p[3]=(12.5+geometry*2.5,29) if variant==1 else (20,43)
    else:
        h=2; p[0]=(7,34); p[2]=(20+geometry*5,25)
        p[20]=(13+geometry*2,29.5) if variant==1 else (13+geometry*2,18)
        p[19]=(24+geometry*5,24); p[3]=(19,43)
    b=p[20 if case!='D' else 2].copy()
    if case=='B' and variant==1: b[0]-=2.4
    if mirror: p[:,1]=68-p[:,1]; b[1]=68-b[1]; v[:,1]*=-1
    return p,v,b,h
def inspect(r,t,mirror,p):
    return describe(r.inside(0,t),mirror)

def describe(info,mirror):
    if info is None:return None
    n=info.notes
    def option(i):
        o=n.options[i]
        return [int(o.kind),int(o.who),o.x,68-o.y if mirror else o.y,o.pace,o.worth,o.gain,o.price,o.effort,n.felt[i]]
    return dict(t=info.t,holder=n.holder,choice=n.chosen,opts=[option(i) for i in range(n.n)],
                next_holder=list(n.next_holder),future=[n.future_holder,n.future_weight],
                risk=list(n.risk),risk_xy=[[x,68-y if mirror else y] for x,y in zip(n.risk_x,n.risk_y)],
                press=list(n.press),uncertainty=list(n.unsure),age=list(n.age),sight=list(n.sight),
                ball=[n.ball_x,68-n.ball_y if mirror else n.ball_y],comes=n.comes,
                perceived=[[x,68-y if mirror else y] for x,y in zip(n.x,n.y)],
                predicted=[[n.next_x[i],68-n.next_y[i] if mirror else n.next_y[i]] for i in range(44)],
                doubt=n.doubt,sure=n.sure,reaction=info.reaction)
def trial(case,variant,geometry,mirror,seed):
    p,v,b,h=scene(case,variant,geometry,mirror)
    a=lab.side(**TEAM,keeping=75)
    r=lab.Run(a,a,seed,lab.start(p.tolist(),tuple(b),h),sees_all=False)
    r._lib(); replay.lib().pitch_moving(r.w,np.ascontiguousarray(v).ctypes.data)
    r.go(2.5)
    F,T,E,_=r.told()
    y=lambda y:68-y if mirror else y
    return dict(case=case,variant=variant,geometry=geometry,mirror=mirror,seed=seed,
                position=[[float(x),y(float(yy))] for x,yy in p],ball=[b[0],y(b[1])],holder=h,
                traces=[inspect(r,t,mirror,p) for t in (0,.4,1.0)],
                frames=[[f.t,f.x[0],y(f.y[0]),f.bx,y(f.by),f.holder] for f in F],
                events=[[e.t,lab.EVENTS[e.what],e.who,e.to,e.x,y(e.y)] for e in E])
if __name__=='__main__':
    rows=[trial(*args) for args in itertools.product('ABCD',range(2),range(2),(False,True),range(87001,87005))]
    print(json.dumps(rows,separators=(',',':')))
