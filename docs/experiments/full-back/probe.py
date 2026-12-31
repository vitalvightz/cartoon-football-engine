"""Fullback evidence only: original live and original-run tracked thought capture.
Run from repository root with PYTHONPATH=. python3 .../probe.py [diag].
Diagnostic library is temporary and only copies C++ compilation inputs.
"""
import ctypes as C,itertools,json,pathlib,shutil,sys,tempfile
import numpy as np
from practice import lab,replay
from practice.movement_replay import TEAM
HERE=pathlib.Path(__file__).resolve().parent
DIAG='diag' in sys.argv[1:]
# Same left/right slots in both 4-3-3 sides. Involution restores canon labels.
SWAP=np.array([0,4,3,2,1,7,6,5,10,9,8,11,15,14,13,12,18,17,16,21,20,19])
IDENT=np.arange(22)
def setup(case,g,v,mirror):
    if case=='A':
        p=np.array([(7,34),(35,53),(25,42),(25,26),(30,12),(32,46),(42,34),(34,18),(52,43),(58,34),(49,15),
                    (99,34),(64,13),(64,25),(64,43),(64,55),(47,18),(47,32),(47,47),(29,31),(37,25),(53,57)],float)
        if g:
            p[1:11,0]+=12;p[12:,0]+=10;p[7]=(49,30);p[6]=(54,39);p[1]=(47,54);p[5]=(44,48)
        if v==1: p[19]=(p[7]+p[1])*.5 # direct switch interfered with
        if v==2: p[8,1]=61 # winger already occupies width
        if v==3: p[5]=(p[5][0]+12,p[5][1]-12) # no nearby replacement protection
        holder=7
        speed=np.zeros_like(p)
    elif case=='W':
        p=np.array([(8,34),(43,45),(32,42),(32,26),(35,12),(40,49),(48,31),(43,35),(59,44),(61,34),(56,16),
                    (100,34),(67,12),(67,27),(67,41),(67,56),(48,21),(49,36),(52,46),(46,47),(40,33),(61,59)],float)
        if g:p[1]=(43,60);p[19]=(45,49)
        if v:p[8,1]=61
        holder=7;speed=np.zeros_like(p)
    else:
        p=np.array([(5,34),(18,51),(15,43),(15,29),(16,12),(30,49),(30,34),(30,18),(43,54),(43,34),(43,14),
                    (100,34),(60,13),(60,27),(60,41),(60,55),(38,20),(36,36),(36,48),(23,58),(29,23),(19,63)],float)
        if g:
            p[1:11,0]+=8;p[16:,0]+=8;p[19,1]=54;p[21,1]=62;p[1,1]=48
        if v==0:p[21]=(p[19][0]+13,62) # distant supporting winger, no imminent overlap
        if v in (2,3):p[2]=(p[21][0]-3,p[21][1]-4) # credible nearest additional wide cover
        if v==3:p[20]=(p[19][0]-2,36) # much more central onside threat
        if v in (4,5):p[2]=p[19]+(-1.2,-1.0) # partner already goal-side of holder
        if v==5:p[5]=p[21]+(-2,-2) # extra midfielder covering the overlapping opponent
        holder=19;speed=np.zeros_like(p)
        if v!=0:speed[21]=(-2,0)
    order=SWAP if mirror else IDENT
    if mirror:p=p[order].copy();p[:,1]=68-p[:,1];speed=speed[order].copy();speed[:,1]*=-1
    return p,speed,p[order[holder]].copy(),int(order[holder]),int(order[1]),order
def describe(info,mirror,holder):
    if info is None or info.notes.holder!=holder:return None
    n=info.notes; order=SWAP if mirror else IDENT; y=lambda v:68-v if mirror else v
    def who(j):return int(order[j]) if j>=0 else -1
    out=dict(t=info.t,holder=who(n.holder),chosen=n.chosen,
        opts=[[int(o.kind),who(o.who),o.x,y(o.y),o.pace,o.worth,o.gain,o.price,o.effort,n.felt[i]] for i,o in enumerate(n.options[:n.n])],
        saw=[[n.x[j],y(n.y[j])] for j in order],age=[n.age[j] for j in order],unsure=[n.unsure[j] for j in order]+[n.unsure[22]],sight=[int(n.sight[j]) for j in order],
        ball=[n.ball_x,y(n.ball_y)],future=[who(n.future_holder),n.future_weight],next=[who(j) for j in n.next_holder],
        forecasts=[[[n.next_x[h*22+j],y(n.next_y[h*22+j])] for j in order] for h in range(2)],
        risk=[n.risk[j-11] for j in order[11:]],press=[n.press[j] for j in order[:11]],comes=n.comes)
    if DIAG:
        z=list((C.c_float*2048).in_dll(lab.lib(),'fb_data'))
        assert int(z[0])==n.n and abs(z[1]-info.t)<1e-5
        summary=z[:32]; opt=[z[32+i*24:32+(i+1)*24] for i in range(n.n)]
        for i in (3,6): summary[i]=y(summary[i]) if summary[i]>=0 else summary[i]
        for q in opt:
            if q[0]:q[2]=y(q[2])
        out['diag']={'summary':summary,'options':opt}
    return out
def live(case,g,var,mirror,seed):
    p,v,b,h,obs,order=setup(case,g,var,mirror);side=lab.side(**TEAM,keeping=75)
    r=lab.Run(side,side,seed,lab.start(p.tolist(),tuple(b),h),sees_all=False)
    r._lib();replay.lib().pitch_moving(r.w,np.ascontiguousarray(v).ctypes.data);r.go(2.5)
    F,T,E,_=r.told(); y=lambda v:68-v if mirror else v
    return dict(case=case,geometry=g,variant=var,mirror=mirror,seed=seed,positions=[[p[j,0],y(p[j,1])] for j in order],
        traces=[describe(r.inside(obs,t),mirror,h) for t in (0,.5,1.2)],
        frames=[[f.t,f.x[obs],y(f.y[obs]),f.bx,y(f.by),int(order[f.holder]) if f.holder>=0 else -1] for f in F],
        events=[[e.t,lab.EVENTS[e.what],int(order[e.who]) if e.who>=0 else -1,int(order[e.to]) if e.to>=0 else -1] for e in E])
# Generic original World capture function from #152, not retrospective track reconstruction.
sys.path.insert(0,str(pathlib.Path(lab.__file__).resolve().parent.parent/'docs/experiments/goalkeeper'))
from tracked_probe import lib as capture
def tracked(g,var,mirror,seed):
    p,v,b,h,obs,order=setup('C',g,0,mirror);target=setup('C',g,1,mirror)[0][order[21]]
    x=np.repeat(p[None],16,axis=0);runner=int(order[21])
    for i in range(16):
        if var:x[i,runner]=p[runner]+(target-p[runner])*min(1,max(0,(i*.2-.2)/2.0))
    ball=np.c_[np.repeat(b[None],16,axis=0),np.full(16,.11)]
    track=np.ascontiguousarray(np.c_[x[:,11:].reshape(16,22),ball,np.full(16,h-11),np.zeros(16)],dtype=np.float32)
    mates=np.ascontiguousarray(x[:,:11].reshape(16,22),dtype=np.float32);side=lab.side(**TEAM,keeping=75);out=[]
    for t in (0,.6,1.2,1.8,2.4):
        r=lab.Run(side,side,seed,lab.start(p.tolist(),tuple(b),h),sees_all=False)
        r._lib();replay.lib().pitch_track(r.w,track.ctypes.data,16,np.ascontiguousarray(v).ctypes.data,mates.ctypes.data,obs)
        info=lab.Inside();actual=np.zeros(47,dtype=np.float32)
        if not capture().capture(r.w,t,366,C.byref(info),actual.ctypes.data):out.append(None);continue
        qt=min(info.t*5,15);i=min(int(qt),14);f=qt-i;expected=x[i]*(1-f)+x[i+1]*f;observed=actual[3:].reshape(22,2)
        mask=np.arange(22)!=obs
        assert int(actual[0])==h and np.max(np.abs(observed[mask]-expected[mask]))<.001 and np.max(abs(actual[1:3]-b))<.001
        row=describe(info,mirror,h)
        if row:
            # Validate raw engine coordinates above; export the same canonical reflection as describe().
            y=lambda v:68-v if mirror else v
            row['actual_fb']=[float(observed[obs,0]),float(y(observed[obs,1]))]
            row['actual_runner']=[float(observed[runner,0]),float(y(observed[runner,1]))]
        out.append(row)
    return dict(geometry=g,variant=var,mirror=mirror,seed=seed,traces=out)
def diagnostic():
    temp=pathlib.Path(tempfile.mkdtemp());p=temp/'practice'
    for src in lab.HERE.glob('**/*.[ch]pp'):
        dst=p/src.relative_to(lab.HERE);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
    path=p/'mind/think.cpp';s=path.read_text();m='static void without_it(Mind&'
    s=s.replace(m,'extern "C" { float fb_data[2048]; }\n'+m,1)
    m='    if (explains && attacking && best.kind == Kind::go)'
    assert s.count(m)==1;s=s.replace(m,(HERE/'observe.inc').read_text()+'\n'+m);path.write_text(s);lab.HERE=p;lab.lib()
if __name__=='__main__':
    if DIAG:diagnostic()
    if 'covered' in sys.argv:
        rows=[live(*args) for args in itertools.product('C',range(2),(4,5),(False,True),range(89001,89003))];revision=[]
    elif 'short' in sys.argv:
        rows=[live(*args) for args in itertools.product('W',range(2),range(2),(False,True),range(89001,89005))];revision=[]
    else:
        rows=[live(*args) for args in itertools.product('AC',range(2),range(4),(False,True),range(89001,89005))]
        revision=[tracked(*a) for a in itertools.product(range(2),range(2),(False,True),range(89001,89003))]
    print(json.dumps(dict(starts=rows,revision=revision),separators=(',',':')))
