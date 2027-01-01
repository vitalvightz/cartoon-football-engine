"""Independent controlled geometries, same seed and existing normal lab inspector."""
import sys,json,itertools
from pathlib import Path
import numpy as np
from practice import lab,replay
ROOT=Path(__file__).resolve().parent
TEAM=dict(level=75,formation='4-3-3',height=.15,keeping=75)
def setup(case,mirror):
    # Our goal x=0, self central CB 2; partner/backs near useful common depth.
    p=np.array([(4,34),(21,53),(16,34),(20,20),(22,10),(31,48),(30,31),(31,19),(48,52),(46,34),(48,15),(100,34),(57,55),(58,42),(56,25),(56,13),(42,52),(40,30),(41,16),(24,22),(32,36),(19,40)],float)
    v=np.zeros_like(p)
    if case=='recovering':v[[1,3,4],0]=-5
    elif case=='ball-behind':
        p[20]=(9,38);p[21]=(12,30);p[2]=(15,34)
    elif case=='runner':
        p[21]=(18,36);v[21,0]=-5;p[20]=(29,34)
    elif case=='pressure':
        p[21]=(18,36);v[21,0]=-5;p[20]=(29,34);p[6]=(27.5,34)
    elif case=='peer-deep':p[3]=(5,25)
    elif case=='keeper-displaced':p[0]=(5,47)
    if mirror:p[:,1]=68-p[:,1];v[:,1]*=-1
    return p,v,p[20].copy()
def note(q,mirror):
    if not q:return None
    n=q.notes;yy=lambda y:68-y if mirror else y
    return dict(t=q.t,holder=n.holder,future=[n.future_holder,n.future_weight],ball=[n.ball_x,yy(n.ball_y)],
        saw=[[x,yy(y),u] for x,y,u in zip(n.x,n.y,n.unsure)],next=list(n.next_holder),risk=list(n.risk),pressure=list(n.press),
        opts=[[o.kind,o.who,o.x,yy(o.y),o.pace,o.worth,o.gain,o.price,o.effort,n.felt[i]] for i,o in enumerate(n.options[:n.n])],choice=n.chosen)
def run(case,mirror,seed):
    p,v,b=setup(case,mirror);a=lab.side(**TEAM)
    r=lab.Run(a,a,seed,lab.start(p.tolist(),tuple(b),20),sees_all=False)
    r._lib();replay.lib().pitch_moving(r.w,np.ascontiguousarray(v).ctypes.data);r.go(2.5)
    F,T,E,_=r.told()
    return dict(case=case,mirror=mirror,seed=seed,start=p.tolist(),traces=[note(r.inside(2,t),mirror) for t in (0,.5,1.2)],frames=[[f.t,f.x[2],68-f.y[2] if mirror else f.y[2],f.bx,68-f.by if mirror else f.by,f.holder] for f in F],events=[[e.t,lab.EVENTS[e.what],e.who,e.to] for e in E])
if __name__=='__main__':
    lab.lib();rows=lab.many([(run,c,m,s) for c,m,s in itertools.product(('supported','recovering','ball-behind','runner','pressure','peer-deep','keeper-displaced'),(False,True),range(8975001,8975005))]);(ROOT/(sys.argv[1]+'-controls.json')).write_text(json.dumps(rows,separators=(',',':')))
