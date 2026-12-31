"""One bounded C probe. Run on D and C: PYTHONPATH=. python .../keeper_shooter.py."""
import itertools,json
import numpy as np
from practice import lab,replay
from practice.movement_replay import TEAM
from keeper_probe import scene,inspect

def setup(geometry,screen,mirror):
    p,v,_,h=scene('C',0,0,False)
    if geometry==0:                 # short pass can arrive within existing horizon
        p[20]=(14,25);p[21]=(11,36);p[2]=(10,23)
    elif geometry==1:               # current holder has central shooting angle
        p[20]=(12,34);p[21]=(16,24);p[2]=(9,35)
    else:                           # original longer pass is a horizon control
        p[20]=(14,19);p[21]=(11,39);p[2]=(10,20)
    midpoint=(p[20]+p[21])*.5
    p[3]=midpoint if screen else midpoint+(5,4)
    if mirror:p[:,1]=68-p[:,1];v[:,1]*=-1;midpoint[1]=68-midpoint[1]
    return p,v,p[20].copy(),h,midpoint

def live(geometry,screen,mirror,seed):
    p,v,b,h,_=setup(geometry,screen,mirror)
    a=lab.side(**TEAM,keeping=75)
    r=lab.Run(a,a,seed,lab.start(p.tolist(),tuple(b),h),sees_all=False)
    r._lib();replay.lib().pitch_moving(r.w,np.ascontiguousarray(v).ctypes.data)
    r.go(2.5)
    F,T,E,_=r.told(); y=lambda y:68-y if mirror else y
    return dict(geometry=geometry,screen=screen,mirror=mirror,seed=seed,
        position=[[float(x),y(float(yy))] for x,yy in p],trace=inspect(r,0,mirror,p),
        frames=[[f.t,f.x[0],y(f.y[0]),f.bx,y(f.by),f.holder] for f in F],
        events=[[e.t,lab.EVENTS[e.what],e.who,e.to] for e in E])

def closure(mirror,seed,close,abandon=False):
    p,v,b,h,target=setup(0,False,mirror)
    x=np.repeat(p[None],16,axis=0)
    for i in range(16):
        if close:
            if abandon:
                # The nominated receiver runs away from the goal and outside
                # the existing short-pass horizon; the holder never releases.
                end=np.array([23,21 if mirror else 47])
                x[i,21]=p[21]+(end-p[21])*min(1,max(0,(i*.2-.2)/2.4))
            else:x[i,3]=p[3]+(target-p[3])*min(1,max(0,(i*.2-.2)/1.4))
    ball=np.c_[np.repeat(b[None],16,axis=0),np.full(16,.11)]
    q=(x[:,:11],x[:,11:],ball,np.full(16,h-11),np.zeros(16),v[:11])
    r=replay.defend(q,seed=seed,only=0,inspect=True,sees_all=False,ratings={'keeping':75})
    return dict(mirror=mirror,seed=seed,close=close,abandon=abandon,trace=[inspect(r,t,mirror,p) for t in (0,.6,1.2,1.8,2.4,2.8)])

if __name__=='__main__':
    rows=[live(*a) for a in itertools.product(range(3),(False,True),(False,True),range(87001,87005))]
    traces=[closure(*a) for a in itertools.product((False,True),range(87001,87005),(False,True))]
    abandoned=[closure(m,s,True,True) for m,s in itertools.product((False,True),range(87001,87005))]
    print(json.dumps(dict(starts=rows,closure=traces,abandoned=abandoned),separators=(',',':')))
