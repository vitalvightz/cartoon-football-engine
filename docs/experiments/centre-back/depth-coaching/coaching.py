"""Paired short live coaching starts. Existing native practice pitch + lab.many.
All inputs are reproducible; no match result is used to select favourable starts."""
import sys,json,math,os,gzip
from pathlib import Path
import numpy as np
from practice import lab,replay
ROOT=Path(__file__).resolve().parent
OLD=Path(os.environ.get('DEPTH_CAPTURE_DIR', ROOT.parents[1]/'cb-defensive-depth'/'evidence'))
FAMILIES=('covered','unsupported','runner-covered','runner-free','last-man','keeper-out','retreat','step')
def fixture(family,k):
    rng=np.random.default_rng(763000+k)
    # Half-space threat, central defender at own x=14..18; other back-line players
    # initially 4–10m higher. Opponents in their own team shape, 2 attackers near play.
    p=np.array([(4,34),(21,54),(15,34),(21,20),(22,9),(32,51),(31,35),(32,18),(48,54),(47,34),(47,14),
       (100,34),(58,55),(59,42),(57,25),(59,10),(40,54),(40,32),(42,17),(30,44),(27,34),(25,21)],float)
    # Controlled geometric changes: same seed gives common variation in all lesson families.
    shift=rng.uniform(-3,4); p[1:11,0]+=shift; p[12:,0]+=shift
    p[12:]+=rng.uniform(-1.25,1.25,(10,2));p[1:11]+=rng.uniform(-1,1,(10,2))
    v=np.zeros((22,2)); p[20]=(27+shift,34+rng.uniform(-3,3));v[20]=(-rng.uniform(.6,2.6),rng.uniform(-.4,.4))
    # Runner on same side of ball, initially legal except where intentionally
    # already behind the line (he can carry/receive only if rule permits).
    p[21]=(23+shift,21+rng.uniform(-2,2));v[21]=(-rng.uniform(1,3),rng.uniform(-.4,.4))
    if family in ('covered','runner-covered'):
        p[6]=p[20]+(-2.0,1.0);v[6]=(-1.3,-.2) # visible defender in carrier's path
        if family=='runner-covered':p[3]=p[21]+(-2.2,-.7);v[3]=v[21]
        else: p[21]+=(6,-3);v[21]=(.6,0)
    elif family in ('unsupported','runner-free'):
        # same peer depth, but no timely central screen. An overlapping attacker
        # runs behind the nearest peer; the deepest man may be needed.
        p[6]=(29+shift,48);v[6]=(1.5,0)
        if family=='runner-free':p[21]=(20+shift,30+rng.uniform(-2,2));v[21]=(-4.4,.2)
    elif family=='last-man':
        p[20]=(11+shift,34+rng.uniform(-3,3));v[20]=(-3.4,0)
        p[2]=(8+shift,35);p[21]=(17+shift,24);v[1:5,0]=-1.8
        v[2]=(-2.4,0)
    elif family=='keeper-out':
        p[0]=(12+shift,50);p[20]=(23+shift,32);v[20]=(-3.2,0);p[21]=(19+shift,28);v[21]=(-3,0);p[6]=(30+shift,50)
    elif family=='retreat':
        p[20]=(34+shift,32);v[20]=(-4.2,0);p[21]=(25+shift,24);v[21]=(-4.2,0)
        v[1:5,0]=-3.5;p[2]=(17+shift,34);p[6]=(39+shift,46)
    elif family=='step':
        p[20]=(30+shift,33);v[20]=(2.8,0);p[21]=(27+shift,25);v[21]=(2.5,0)
        p[6]=(29+shift,34);v[6]=(2.2,0);v[1:5,0]=1.6
    # Mirror each scenario; skill and manager vary only across pairs.
    if k%2:p[:,1]=68-p[:,1];v[:,1]*=-1
    level=(60,75,90)[(k//2)%3];height=(.15,.5,.8)[(k//6)%3]
    return dict(family=family,k=k,p=p.tolist(),v=v.tolist(),ball=p[20].tolist(),holder=20,player=2,formation='4-3-3',level=level,height=height,seed=763000+k,seconds=6)
def from_capture(source,at,side,who,k,formation):
    if source.startswith('wasm'):
        arr=np.fromfile(OLD/(source+'.F'),dtype=lab.Frame)
    else:
        label,seed=source.split(':');arr=np.load(OLD/label/f'game-{seed}.npz')['frames']
    i=int(np.argmin(abs(arr['t']-at)));f=arr[i];q=arr[max(i-2,0)];r=arr[min(i+2,len(arr)-1)]
    p=np.c_[f['x'],f['y']].astype(float);v=np.c_[r['x']-q['x'],r['y']-q['y']]/float(r['t']-q['t'])
    b=np.array([f['bx'],f['by']],float);holder=int(f['holder'])
    if side:
        p=np.array([105,68])-p[np.r_[11:22,0:11]];v=-v[np.r_[11:22,0:11]];b=np.array([105,68])-b;holder=(holder+11)%22 if holder>=0 else -1;who=(who+11)%22
    # Opponent-held exact replay start geometry; fresh brain memory, not the original thought.
    if k%2:p[:,1]=68-p[:,1];v[:,1]*=-1;b[1]=68-b[1]
    return dict(family=source+':'+str(at),k=k,p=p.tolist(),v=v.tolist(),ball=b.tolist(),holder=holder,player=who,formation=formation,level=75,height=.5,seed=764000+k,seconds=6)
def starts(n):
    out=[fixture(f,k) for f in FAMILIES for k in range(n)]
    for source,t,side,who,formation in [('wasm-base',16.0,1,13,'3-5-2'),('wasm-long',105.9,1,14,'3-5-2'),('base:8970171',30.3,1,15,'4-3-3'),('candidate:8970171',30.3,1,15,'4-3-3'),('candidate:8970070',29.7,1,15,'4-3-3'),('candidate:8970108',20.1,1,14,'4-3-3')]:
        for k in range(4):out.append(from_capture(source,t,side,who,k,formation))
    return out
def option(q):return [int(q.kind),int(q.who),float(q.x),float(q.y),float(q.pace),float(q.worth),float(q.gain),float(q.price),float(q.effort)]
def run(q,inspect=False,weights={}):
    p=np.asarray(q['p']);v=np.ascontiguousarray(q['v'],dtype=np.float64); me=q['player']
    a=dict(level=q['level'],formation=q['formation'],height=q['height'],keeping=75)
    home=lab.side(**a);away=lab.side(level=q['level'],formation='4-3-3',keeping=75)
    r=lab.Run(home,away,q['seed'],lab.start(p.tolist(),tuple(q['ball']),q['holder']),weights,keeps=inspect,sees_all=False)
    r._lib();replay.lib().pitch_moving(r.w,v.ctypes.data);r.go(q['seconds']);F,T,E,_=r.told()
    f=np.frombuffer(F,dtype=lab.Frame);ts=[t for t in T if t.who==me]
    # Full-team positions twice a second; actual option changes each thought.
    rows=dict(family=q['family'],k=q['k'],seed=q['seed'],player=me,frames=[[float(z['t']),z['x'].tolist(),z['y'].tolist(),float(z['bx']),float(z['by']),int(z['holder'])] for z in f[::5]],
        thoughts=[[float(t.t),int(t.holder),float(t.place_x),float(t.place_y),option(t.chose),option(t.nearly)] for t in ts],
        events=[[float(e.t),int(e.what),int(e.who),int(e.to),int(e.kind),float(e.x),float(e.y),float(e.tx),float(e.ty)] for e in E])
    if inspect:
        notes=[]
        for at in (0,.6,1.4,2.4,3.6,4.8):
            inside=r.inside(me,at)
            if inside is None:continue
            n=inside.notes;notes.append(dict(t=float(inside.t),holder=int(n.holder),ball=[float(n.ball_x),float(n.ball_y)],peer=list(n.x[:11]),py=list(n.y[:11]),uncertain=list(n.unsure),future=[n.future_holder,n.future_weight],risk=list(n.risk),pressure=list(n.press),
                options=[option(o) for o in n.options[:n.n]],choice=int(n.chosen),felt=list(n.felt[:n.n])))
        rows['notes']=notes
    return rows
if __name__=='__main__':
    label=sys.argv[1];n=int(sys.argv[2]);q=json.loads(gzip.open(sys.argv[3],'rt').read()) if len(sys.argv)>3 else starts(n); lab.lib()
    (ROOT/'starts.json').write_text(json.dumps(q,separators=(',',':')))
    rows=lab.many([(run,x,False) for x in q]);(ROOT/(label+'.json')).write_text(json.dumps(rows,separators=(',',':')))
    print(label,len(rows),'6s live exercises completed',flush=True)
