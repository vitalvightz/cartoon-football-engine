"""Centre-back evidence only. Run from repo, PYTHONPATH=. python3 probe.py [diag].
Optional temporary diagnostic observes immutable scene copies; no engine changes.
"""
import ctypes as C, itertools, json, pathlib, shutil, sys, tempfile, subprocess
import numpy as np
from practice import lab, replay
from practice.movement_replay import TEAM

HERE=pathlib.Path(__file__).resolve().parent
DIAG='diag' in sys.argv[1:]
OBSERVER=2
def setup(case,geom,variant,mirror):
    p=np.array([(4,34),(14,53),(12,42),(12,26),(12,12),(24,49),(25,34),(25,19),(43,54),(40,34),(43,14),
      (100,34),(59,55),(60,42),(60,26),(59,13),(39,54),(37,31),(40,14),(25,20),(21,43),(14,35)],float)
    v=np.zeros_like(p)
    if case=='A':
        configs=[((20,46),(14,36),(12,43),(18,41)),((23,31),(15,39),(13,43),(19,35)),((15,52),(13,41),(11,44),(14,46.5))]
        holder,runner,cb,screen=map(np.array,configs[geom])
        p[20],p[21],p[2]=holder,runner,cb
        # The partner either screens the initial passing lane or looks after
        # the other attacker, with the CB and current holder unchanged.
        p[3]=screen if variant else (17,26)
        p[1]=(12,58); p[4]=(11,10)
    else:
        p[20]=[(16,34),(16,46),(47,44)][geom]
        p[2]=[(12,41),(10,46),(38,43)][geom]
        p[3]=[(13,22),(13,25),(38,24)][geom]
        p[21]=[(19,23),(17,27),(45,30)][geom]
        # Set on goal line of shot, displaced laterally, advanced along same
        # line (not automatically bad), and moving back from displaced.
        x,y=p[20]; d=np.linalg.norm([x,y-34]); out=min(.6*d,3+.07*min(d,30)+.28*max(0,d-30)); home=np.array([x/d*out,34+(y-34)/d*out])
        p[0]=home if variant==0 else (home+np.array([0,10]) if variant in (1,3) else np.array([x*.55,34+(y-34)*.55]))
        if variant==3: v[0]=(0,-4)
    if mirror:p[:,1]=68-p[:,1];v[:,1]*=-1
    return p,v,p[20].copy()

def describe(info,mirror):
    if not info or info.notes.holder!=20:return None
    n=info.notes; y=lambda a:68-a if mirror else a
    o=[[int(q.kind),int(q.who),q.x,y(q.y),q.pace,q.worth,q.gain,q.price,q.effort,n.felt[i]] for i,q in enumerate(n.options[:n.n])]
    row=dict(t=info.t,holder=n.holder,choice=n.chosen,opts=o,ball=[n.ball_x,y(n.ball_y)],
        saw=[[a,y(b)] for a,b in zip(n.x,n.y)],age=list(n.age),unsure=list(n.unsure),sight=list(n.sight),
        forecasts=[[[n.next_x[h*22+j],y(n.next_y[h*22+j])] for j in range(22)] for h in range(2)],
        next=list(n.next_holder),future=[n.future_holder,n.future_weight],risk=list(n.risk),
        risk_xy=[[a,y(b)] for a,b in zip(n.risk_x,n.risk_y)])
    if DIAG:
        zz=list((C.c_float*2048).in_dll(lab.lib(),'cb_data'))
        assert int(zz[0])==n.n and abs(zz[1]-info.t)<1e-5
        row['diag']=dict(summary=zz[:24], options=[zz[24+i*12:24+(i+1)*12] for i in range(n.n)])
    return row

def live(case,geom,var,mirror,seed):
    p,v,b=setup(case,geom,var,mirror); team=lab.side(**TEAM,keeping=75)
    r=lab.Run(team,team,seed,lab.start(p.tolist(),tuple(b),20),sees_all=False)
    r._lib(); replay.lib().pitch_moving(r.w,np.ascontiguousarray(v).ctypes.data); r.go(2.5)
    F,T,E,_=r.told()
    return dict(case=case,geometry=geom,variant=var,mirror=mirror,seed=seed,positions=p.tolist(),vel=v.tolist(),
      traces=[describe(r.inside(OBSERVER,t),mirror) for t in (0,.5,1.2)],
      frames=[[f.t,f.x[OBSERVER],68-f.y[OBSERVER] if mirror else f.y[OBSERVER],f.bx,68-f.by if mirror else f.by,f.holder] for f in F],
      events=[[e.t,lab.EVENTS[e.what],e.who,e.to] for e in E])

def tracked(geom,variant,mirror,seed):
    # Original actual track, not retrospective World::look_into.
    p,v,b=setup('A',geom,0,mirror); end=setup('A',geom,1,mirror)[0][3]; team=lab.side(**TEAM,keeping=75)
    x=np.repeat(p[None],16,axis=0)
    for i in range(16):
        if variant:x[i,3]=p[3]+(end-p[3])*min(1,max(0,(i*.2-.2)/1.4))
    ball=np.c_[np.repeat(b[None],16,axis=0),np.full(16,.11)]
    track=np.ascontiguousarray(np.c_[x[:,11:].reshape(16,22),ball,np.full(16,9),np.zeros(16)],dtype=np.float32)
    mates=np.ascontiguousarray(x[:,:11].reshape(16,22),dtype=np.float32)
    speed=np.ascontiguousarray(v,dtype=np.float64)
    out=[]
    for t in (0,.6,1.2,1.8,2.4):
        r=lab.Run(team,team,seed,lab.start(p.tolist(),tuple(b),20),sees_all=False)
        r._lib();replay.lib().pitch_track(r.w,track.ctypes.data,16,speed.ctypes.data,mates.ctypes.data,OBSERVER)
        info=lab.Inside();actual=np.zeros(47,dtype=np.float32)
        if not capture().capture(r.w,t,366,C.byref(info),actual.ctypes.data):out.append(None);continue
        qt=min(info.t*5,15);i=min(int(qt),14);f=qt-i; expected=x[i]*(1-f)+x[i+1]*f; observed=actual[3:].reshape(22,2)
        mask=np.arange(22)!=OBSERVER
        assert int(actual[0])==20 and np.max(np.abs(observed[mask]-expected[mask]))<.001 and np.max(abs(actual[1:3]-b))<.001
        row=describe(info,mirror)
        if row:row['actual_cb']=observed[2].tolist();row['actual_screen']=observed[3].tolist()
        out.append(row)
    return dict(geometry=geom,variant=variant,mirror=mirror,seed=seed,traces=out)

# Reuse the goalkeeper audit's genuine original-run capture helper. Its
# Python wrapper is keeper-specific; the capture C ABI uses world.only.
sys.path.insert(0,str(pathlib.Path(lab.__file__).resolve().parent.parent/'docs/experiments/goalkeeper'))
from tracked_probe import lib as capture

def diagnostic_lib():
    temp=pathlib.Path(tempfile.mkdtemp()); p=temp/'practice'
    # Copy only compilation inputs, never tracking data.
    for src in lab.HERE.glob('**/*.[ch]pp'):
        dest=p/src.relative_to(lab.HERE); dest.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(src,dest)
    path=p/'mind/think.cpp'; s=path.read_text()
    mark='static void without_it(Mind&'
    s=s.replace(mark,'extern "C" { float cb_data[2048]; }\n'+mark,1)
    mark='    if (explains && attacking && best.kind == Kind::go)'
    assert s.count(mark)==1
    s=s.replace(mark,(HERE/'observe.inc').read_text()+'\n'+mark,1)
    path.write_text(s); lab.HERE=p
    lab.lib()
if __name__=='__main__':
    if DIAG:diagnostic_lib()
    rows=[live(case,g,va,m,s) for case in 'AB' for g,va,m,s in itertools.product(range(3),range(2 if case=='A' else 4),(False,True),range(88001,88005))]
    revision=[tracked(g,v,m,s) for g,v,m,s in itertools.product(range(2),range(2),(False,True),range(88001,88003))]
    print(json.dumps(dict(starts=rows,revision=revision),separators=(',',':')))
