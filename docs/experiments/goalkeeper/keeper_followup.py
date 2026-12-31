"""One controlled lane-closure check, and static shared pass/shot diagnostics.
No runtime change. Held ball replay isolates revised perception from new passes.
"""
import itertools,json,ctypes as C
import numpy as np
from practice import replay,lab
from keeper_probe import scene,inspect
def closing(mirror,seed,close):
    p,v,b,h=scene('C',0,0,mirror)
    x=np.repeat(p[None],16,axis=0)
    target=np.array([12.5,39 if mirror else 29])
    if close:
        for i in range(16): x[i,3]=p[3]+(target-p[3])*min(1,max(0,(i*.2-.2)/2.4))
    ball=np.c_[np.repeat(b[None],16,axis=0),np.full(16,.11)]
    q=(x[:,:11],x[:,11:],ball,np.full(16,h-11),np.zeros(16),v[:11])
    r=replay.defend(q,seed=seed,only=0,inspect=True,sees_all=False,ratings={'keeping':75})
    return [inspect(r,t,mirror,p) for t in (0,1.0,2.0,2.5)]
def statics():
    out=[]
    for case,g,v in itertools.product('CD',range(2),range(2)):
        p,vel,b,h=scene(case,v,g,False)
        if case=='C':
            p=[105,68]-np.r_[p[11:],p[:11]];vel=-np.r_[vel[11:],vel[:11]];b=[105,68]-b;h-=11;k=10
        else:k=0
        for move in (False,True):
            a=p.copy()
            if move:a[0 if case=='D' else 11]=(13,30) if case=='D' else np.array([100,31])
            w=replay.ways(np.c_[a,vel],h,b)
            out.append(dict(case=case,g=g,v=v,move=move,target=w[k*4:k*4+2].tolist(),other=w[12:14].tolist()))
    return out
# Read the existing shot function directly, with the exact Scene layout in guess.hpp.
F=C.c_float
class Scene(C.Structure):
    _fields_=[(x,F*22) for x in ('x','y','vx','vy','unsure')]+[('ball_x',F),('ball_y',F),('holder',C.c_int),('safe',C.c_bool),('late',F),('stays',F),('since',F)]
def shot(p,holder):
    f=lab.lib()._ZN4mind4shotERKNS_5SceneEffffPf
    f.argtypes=[C.POINTER(Scene),F,F,F,F,C.c_void_p];f.restype=F
    a=[105,68]-np.r_[p[11:],p[:11]];q=holder-11
    s=Scene(x=(F*22)(*a[:,0]),y=(F*22)(*a[:,1]),ball_x=a[q,0],ball_y=a[q,1],holder=q,stays=1)
    return f(C.byref(s),s.ball_x,s.ball_y,.75,0,None)
def shot_controls():
    rows=[]
    for g,v in itertools.product(range(2),range(2)):
        p,_,_,_=scene('C',v,g,False)
        for y in (32,37):
            p[0]=(5,y)
            rows.append(dict(case='C',g=g,v=v,keeper=p[0].tolist(),current=shot(p,20),next=shot(p,21)))
    p,v,b,h=scene('D',1,1,False);p[3]=(14,30.5)
    for x,y in ((5,33),(13,30),(20,30)):
        p[0]=(x,y);w=replay.ways(np.c_[p,v],h,b)
        post=p.copy();post[20]=w[12,1:3]
        rows.append(dict(case='D',keeper=[x,y],loss_at=w[12,1:3].tolist(),pass_row=w[12].tolist(),shot=shot(post,20)))
    return rows
if __name__=='__main__':
    rows=[dict(mirror=m,seed=s,close=c,trace=closing(m,s,c)) for m,s,c in itertools.product((False,True),range(87001,87005),(False,True))]
    print(json.dumps(dict(closure=rows,static=statics(),shot=shot_controls()),separators=(',',':')))
