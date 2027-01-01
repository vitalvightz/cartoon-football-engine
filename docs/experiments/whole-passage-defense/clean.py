"""Six-second small-sided defensive coaching, existing C++ practice pitch."""
from pathlib import Path
import json,sys,ctypes
import numpy as np
from practice import lab,replay
CASES=('support','runner_moves','press_exchange','breakthrough','last_man','wide')
def fixture(case,k):
    p=np.array([(5,34),(17,62),(28.2,30.5),(30.0,35.2),(39,7),(43,54),(39,34),(43,14),(60,54),(58,34),(60,14),
       (100,34),(83,55),(83,42),(83,25),(83,10),(62,54),(62,32),(62,17),(49,53),(31,30),(29.0,43)],float)
    v=np.zeros((22,2));v[2]=(1.2,-.2);v[20]=(-.8,0);v[21]=(-.5,.5)
    # The runner starts legitimately onside (second-deepest active defender).
    if case=='runner_moves':v[21]=(-.2,-2.5);v[3]=(0,1.5)
    if case=='press_exchange':p[[2,3]]=p[[3,2]];v[[2,3]]=v[[3,2]]
    if case=='breakthrough':p[20]=(24.2,30);v[20]=(-3.5,0);p[21]=(25.6,43);p[3]=(22.5,38.5)
    if case=='last_man':p[0]=(10,47);p[20]=(14,34);v[20]=(-3,0);p[2]=(7,34);p[3]=(18,40);p[21]=(15,45);v[2]=(-1.5,0);v[3]=(-1,1)
    if case=='wide':p[20]=(31,52);p[21]=(33,34);p[2]=(29,50);p[3]=(30,41);v[20]=(-1,0);v[21]=(-.6,0)
    if k%2:p[:,1]=68-p[:,1];v[:,1]*=-1
    if case!='press_exchange' and p[2,1]<p[3,1]:p[[2,3]]=p[[3,2]];v[[2,3]]=v[[3,2]]
    return p,v
def opt(o):return [int(o.kind),int(o.who),float(o.x),float(o.y),float(o.pace),float(o.worth),float(o.gain),float(o.price),float(o.effort)]
def run(case,k,strict=.5,full=False,cue="ordinary"):
    p,v=fixture(case,k)
    if cue=="moving":v[20]=(-4.5,0)
    home=lab.side(level=75,formation='4-3-3',keeping=75,strict=strict);away=lab.side(level=75,formation='4-3-3',keeping=75,strict=strict)
    active=(0,2,3,11,20,21)
    changes=tuple(lab.change(0,'off',i) for i in range(22) if i not in active) if not full else ()
    r=lab.Run(home,away,9901000+k,lab.start(p.tolist(),tuple(p[20]),20),changes=changes,keeps=True,sees_all=(cue=="perfect"))
    L=r._lib(); L.pitch_coach_start.argtypes=[ctypes.c_void_p]; L.pitch_coach_start(r.w);v=np.ascontiguousarray(v,dtype=np.float64);replay.lib().pitch_moving(r.w,v.ctypes.data);r.go(8)
    F,T,E,_=r.told();frame=[dict(t=float(f.t),x=list(f.x),y=list(f.y),ball=[float(f.bx),float(f.by),float(f.bz)],holder=int(f.holder)) for f in F]
    thoughts=[];notes=[]
    for t in T:
        if t.who not in active:continue
        thoughts.append(dict(t=float(t.t),who=int(t.who),holder=int(t.holder),chosen=opt(t.chose),nearly=opt(t.nearly),place=[float(t.place_x),float(t.place_y)]))
        if t.who not in (2,3) or t.holder<11:continue
        z=r.inside(t.who,t.t)
        if z is None:continue
        n=z.notes;notes.append(dict(t=float(z.t),playing=list(n.playing),who=int(t.who),holder=int(n.holder),ball=[n.ball_x,n.ball_y],seen=list(zip(n.x,n.y)),age=list(n.age),unsure=list(n.unsure),gaze=float(z.gaze),sight=list(n.sight),forecast=list(zip(n.next_x,n.next_y)),risk=list(n.risk),future=[n.future_holder,n.future_weight],options=[opt(o) for o in n.options[:n.n]],choice=int(n.chosen),felt=list(n.felt[:n.n]),doubt=n.doubt,sure=n.sure,kept=bool(n.kept)))
    events=[[float(e.t),int(e.what),int(e.who),int(e.to),int(e.kind),float(e.x),float(e.y),float(e.tx),float(e.ty)] for e in E]
    return dict(case=case,mirror=k,strict=strict,full=full,cue=cue,frames=frame,thoughts=thoughts,notes=notes,events=events)
if __name__=='__main__':
    lab.lib();cases=sys.argv[2:] or CASES
    rows=lab.many([(run,c,k,.5,False,cue) for c in cases for k in range(2) for cue in ("ordinary","moving","perfect")])
    Path(sys.argv[1]).write_text(json.dumps(rows,separators=(',',':')))
    print(len(rows),'8s autonomous small-sided coaching passages')
