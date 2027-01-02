import itertools, json, sys
import numpy as np
from practice import lab,replay

def run(geom,state,phase,drift,mirror):
    # Original CB B controls anchor layout and variation, not professional source.
    p=np.array([(4,34),(14,53),(12,42),(12,26),(12,12),(24,49),(25,34),(25,19),(43,54),(40,34),(43,14),
      (100,34),(59,55),(60,42),(60,26),(59,13),(39,54),(37,31),(40,14),(25,20),(21,43),(14,35)],float)
    v=np.zeros_like(p)
    x,y=[(16.,34.),(16.,46.),(42.,44.)][geom]
    p[20]=(x,y);p[21]=[(19,23),(17,27),(45,30)][geom]
    p[2]=[(12,41),(10,46),(38,43)][geom]
    p[3]=[(13,22),(13,25),(38,24)][geom]
    # Relevant keeper state; opponent keeper similarly positioned around his goal
    # to test own attacking counterfactuals when play changes.
    def setpoint(a,b):
        d=max(1,np.hypot(a,b-34));z=min(.6*d,3+.07*min(d,30)+.28*max(0,d-30))
        return np.array([max(.5,a/d*z),34+(b-34)/d*z])
    for keeper,sgn,bx,by in [(0,1,x,y),(11,-1,105-p[2,0],68-p[2,1])]:
        k=setpoint(bx,by)
        q=k if state==0 else (k+np.array([0,9 if geom!=1 else -9]) if state==1 else np.array([bx*.53,34+(by-34)*.53]))
        vv=np.zeros(2) if state==0 else (k-q)/max(1,np.linalg.norm(k-q))*(3 if drift==0 else -3)
        if sgn<0:q=np.array([105,68])-q;vv=-vv
        p[keeper]=q;v[keeper]=vv
    h=20 if phase==0 else 2 if phase==1 else -1
    b=p[20].copy() if phase!=1 else p[2].copy()
    if phase==2:b-=np.array([2.,1.])
    if mirror:
        p[:,1]=68-p[:,1];b[1]=68-b[1];v[:,1]*=-1
    seed=251001+mirror
    a=lab.side(level=60 if drift==0 else 85,keeping=60 if drift==0 else 85,formation='4-3-3')
    r=lab.Run(a,a,seed,lab.start(p.tolist(),tuple(b),h),sees_all=False)
    r._lib();replay.lib().pitch_moving(r.w,np.ascontiguousarray(v).ctypes.data)
    r.go(4);F,T,E,C=r.told()
    # first scheduled thought per player; modest sample of complete thought trajectories
    def opt(o):return [int(o.kind),int(o.who),o.x,o.y,o.pace,o.worth,o.gain,o.price,o.effort]
    return dict(key=[geom,state,phase,drift,mirror],seed=seed,initial=p.tolist(),velocity=v.tolist(),ball=b.tolist(),holder=h,
      thoughts=[[t.t,t.who,t.holder,opt(t.chose),opt(t.nearly),t.place_x,t.place_y]for t in T],
      frames=[[f.t,f.bx,f.by,f.bz,f.holder,list(f.x),list(f.y)]for f in F],events=[[e.t,e.what,e.who,e.to,e.kind,e.x,e.y,e.tx,e.ty]for e in E],n=C.thoughts)
if __name__=='__main__':
    from pathlib import Path
    lab.lib()
    jobs=[(run,*a)for a in itertools.product(range(3),range(3),range(3),range(2),range(2))]
    result=lab.many(jobs)
    Path(sys.argv[1]).write_text(json.dumps(result,separators=(',',':')))
