"""Runs the practice pitch: builds it, puts two of the game's clubs on it and measures what they do. README.md explains it."""
import base64, ctypes as C, functools, json, math, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import mean, pstdev
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parent))
import engine
from squads import assign
from tactics import START_SHAPES, formation_slots, player_fit

SIDE,ALL=11,22
DIALS='directness tempo width risk on_win height press on_loss steer strict'.split()
ATTRS=('pace acceleration agility balance stamina strength anticipation decision vision positioning off_the_ball teamwork work_rate passing dribbling '
       'finishing first_touch composure technique defend shot_power keeping concentration marking').split()
KINDS='go win pass cross carry shoot'.split()
EVENTS=' kicked got lost tackled beaten saved caught goal wide out offside blocked shouted'.split(' ')
f,d,i8,i32=C.c_float,C.c_double,C.c_int8,C.c_int
def struct(name,fields): return type(name,(C.Structure,),{'_fields_':fields})
Shape=struct('Shape',[('dx',f*SIDE),('dy',f*SIDE)])
Plan=struct('Plan',[(n,f) for n in DIALS])
TeamPlan=struct('TeamPlan',[('plan',Plan),('with_ball',Shape),('without',Shape)])
Attributes=struct('Attributes',[(n,d) for n in ATTRS])
Side=struct('Side',[('plan',TeamPlan),('who',Attributes*SIDE),('knows',f*SIDE)])
Start=struct('Start',[('x',d*ALL),('y',d*ALL),('ball_x',d),('ball_y',d),('tired',d*ALL),('holder',i32),('kick_off',C.c_bool)])
Switches=struct('Switches',[('sees_all',C.c_bool),('silent',C.c_bool)])
Frame=struct('Frame',[('t',f),('bx',f),('by',f),('bz',f),('x',f*ALL),('y',f*ALL),('holder',i8),('side',i8),('tired',i8*ALL),('gaze',i8*ALL)])
Option=struct('Option',[('kind',i8),('who',i8),('x',f),('y',f),('pace',f),('worth',f),('gain',f),('price',f),('effort',f)])
Thought=struct('Thought',[('t',f),('who',i8),('holder',i8),('side_on_ball',i8),('drew',i8),('chose',Option),('nearly',Option),('stay',Option),('place_x',f),('place_y',f),('followed',f),('alone',f),('mates',f),('sees',C.c_int16*46)])
Notes=struct('Notes',[('n',i32),('chosen',i32),('holder',i32),('next_holder',i32*2),('kept',C.c_bool),('playing',C.c_bool*ALL),('options',Option*64),('felt',f*64),('x',f*ALL),('y',f*ALL),('age',f*ALL),('ball_x',f),('ball_y',f),('when',f*2),('next_x',f*(2*ALL)),('next_y',f*(2*ALL)),
    ('press',f*SIDE),('risk',f*SIDE),('risk_x',f*SIDE),('risk_y',f*SIDE),('doubt',f),('sure',f),('look_x',f),('look_y',f),('looks_at',i32),('unsure',f*(ALL+1)),('matters',f*(ALL+1)),('ball_age',f),('takes_in',f),('wandered',f),('comes',f),('sight',i8*(ALL+1)),('future_holder',i32),('future_weight',f),('future_candidate',i32),('candidate_weight',f)])
Inside=struct('Inside',[('notes',Notes),('t',f),('gaze',f),('reaction',f)])
Change=struct('Change',[('x',d),('y',d),('tick',i32),('what',i32),('who',i32),('sides',Side*2)]); CHANGES=' sides place ball give tired off on'.split(' ')
Event=struct('Event',[('t',f),('what',i8),('who',i8),('to',i8),('kind',i8),('x',f),('y',f),('tx',f),('ty',f)])
Counts=struct('Counts',[('frames',i32),('thoughts',i32),('events',i32),('thinking',d),('seconds',d),('ran',f*ALL),('fast',f*ALL),('fitness',f*ALL)])
Limits=struct('Limits',[(n,d) for n in 'top accel brake turn_rate side_speed back_speed lateral_accel turn_slow brake_taper'.split()])
Ball=struct('Ball',[(n,d) for n in 'x y z vx vy vz'.split()]+[('rolls',C.c_bool),('rolls_at',d),('back',d)])

Weights=struct('Weights',[(n,f) for n in 'here now ground leaving running own men sure hurried later duel turning follows ball takes_in'.split()])

_lib=None
def lib():
    """The C++ built for this machine, once for each version of the source."""
    global _lib
    if _lib is None:
        import hashlib
        parts=sorted(HERE.glob('**/*.[ch]pp')); key=hashlib.sha1(b''.join(p.read_bytes() for p in [*parts,Path(__file__)])).hexdigest()[:12]
        out=Path(tempfile.gettempdir())/f'practice-{os.getuid()}-{key}.so'
        if not out.exists():
            made=out.with_suffix(f'.{os.getpid()}'); subprocess.run(['g++','-std=c++17','-O3','-ffast-math','-fno-associative-math','-march=x86-64-v3','-fPIC','-shared',*[str(p) for p in parts if p.suffix=='.cpp'],'-o',str(made)],check=True); made.replace(out)
        _lib=C.CDLL(str(out)); _lib.usual=bytes(Weights.in_dll(_lib,'_ZN4mind1WE')); _lib.pitch_open.restype=C.c_void_p; _lib.pitch_inside.restype=C.c_bool
        _lib.pitch_open.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p,C.c_uint64,C.c_void_p,i32,C.c_bool]; _lib.pitch_go.argtypes=[C.c_void_p,d,C.c_void_p]; _lib.pitch_edit.argtypes=[C.c_void_p,C.c_void_p,i32,C.c_void_p]; _lib.pitch_inside.argtypes=[C.c_void_p,i32,d,C.c_void_p]; _lib.pitch_read.argtypes=[C.c_void_p]*5; _lib.pitch_free.argtypes=[C.c_void_p]
        _lib.legs.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p,d,d,C.c_void_p,d,i32]; _lib.ball_runs.argtypes=[C.c_void_p,d,i32]
    return _lib

def moment(ours,theirs,holder):
    """What the brain makes of one moment: (worth in goals to the side with the ball, chance it is soon lost). ours, theirs: eleven (x, y) or (x, y, vx, vy), m and m/s,
    keeper first; `ours` has the ball and attacks x = 105. For later layers to check what a player can see the point of."""
    v=[q for m in [*ours,*theirs] for q in (*m,0.,0.)[:4]]; out=(C.c_float*2)(); lib().moment_worth((C.c_float*88)(*v),holder,out); return tuple(out)

# Managers, as layer 1's dials. Made up to be unlike each other, to see whether the football is.
PLANS=dict(
    balanced=dict(directness=.5,tempo=.5,width=.5,risk=.5,on_win=.5,height=.5,press=.5,on_loss=.5,steer=.5,strict=.5),
    keep_ball=dict(directness=.15,tempo=.3,width=.7,risk=.5,on_win=.2,height=.75,press=.75,on_loss=.9,steer=.5,strict=.7),
    counter=dict(directness=.8,tempo=.8,width=.4,risk=.35,on_win=.95,height=.15,press=.25,on_loss=.1,steer=.5,strict=.7),
    all_out=dict(directness=.6,tempo=.8,width=.9,risk=.95,on_win=.7,height=.85,press=.9,on_loss=.9,steer=.5,strict=.4))

def shape(slots,wide,deep):
    """The ten outfield places of a formation, as steps from their own middle. wide: m from side to side of the back four, the next three and the front three.
    deep: standard deviation up the pitch, m."""
    s=Shape(); X,Y=[x for _,x,_ in slots],[d for *_,d in slots]; x0,y0=mean(X),mean(Y); v=deep/pstdev(Y); back=sorted(range(10),key=lambda k:Y[k])
    for line,w in zip((back[:4],back[4:7],back[7:]),wide):
        across=[X[k] for k in line]; u=w/((max(across)-min(across)) or 1e9)
        for k in line: s.dx[k+1]=(Y[k]-y0)*v; s.dy[k+1]=-(X[k]-x0)*u
    return s

@functools.cache
def _players(): return engine.new()['players']
@functools.cache
def squad(name,formation=None):
    """The club's first eleven in its formation, keeper first, in the order of the formation's places."""
    P=_players(); keys=[k for k in P if k.startswith(name+'/')]; formation=formation or START_SHAPES[name]; slots=formation_slots(formation)
    placed=assign(P,keys,formation); men=[max((k for k in keys if P[k]['pos']=='GK'),key=lambda k:P[k]['ovr'])]; left=dict(placed)
    for slot in slots:
        k=next(k for k,v in left.items() if v==slot); men.append(k); del left[k]
    return [P[k] for k in men],slots

def side(name='Omnitrix',plan='balanced',formation=None,knows=1.,level=None,**more):
    """A club set up to play. level: give every outfielder this rating at everything instead of his own. more: single attributes or dials to change."""
    men,slots=squad(name,formation); dials={**PLANS[plan],**{k:v for k,v in more.items() if k in DIALS}}; s=Side()
    s.plan.plan=Plan(**dials); w=1+.4*(dials['width']-.5); s.plan.with_ball=shape(slots,(40*w,46*w,38*w),12); s.plan.without=shape(slots,(33,23,22),10.4)      # real sides, once settled (real.py): lines 33, 23, 22 m wide without the ball, and 36, 39, 33 with it but 46 over all, for they don't line up, so here a little wider
    for k,(m,slot) in enumerate(zip(men,[('GK',0,0),*slots])):
        for a in ATTRS:
            v=m['finish' if a=='finishing' else a] if level is None or a=='keeping' else level
            setattr(s.who[k],a,more.get(a,v)/99)
        s.knows[k]=knows*(player_fit(m,slot[0]) if level is None else 1.)
        if k and knows<1:                       # he remembers his place a few metres out
            for n,shp in enumerate((s.plan.with_ball,s.plan.without)): shp.dx[k]+=9*(1-knows)*math.sin(k*2.4+n); shp.dy[k]+=9*(1-knows)*math.cos(k*3.7+n)
    return s

def start(positions=None,ball=(52.5,34),holder=-1,tired=0.):
    """tired: 0 to 1, one for everybody or one each."""
    s=Start(kick_off=positions is None,holder=holder,tired=(d*ALL)(*(tired if hasattr(tired,'__len__') else [tired]*ALL)),ball_x=ball[0],ball_y=ball[1])
    for k,(x,y) in enumerate(positions or [(0,0)]*ALL): s.x[k]=x; s.y[k]=y
    return s

def change(t,what,who=0,x=0.,y=0.,sides=None):
    """Something altered t seconds in: one of CHANGES. sides: both, for new ratings or tactics."""
    q=Change(x=x,y=y,tick=round(t*120),what=CHANGES.index(what),who=who)
    if sides: q.sides[0],q.sides[1]=sides
    return q
class Run:
    """A run that can be carried on, gone back into and looked into. keeps: what the last two need."""
    def __init__(self,home,away,seed=1,begin=None,weights={},changes=(),keeps=True,**switches):
        L=lib(); self.weights=Weights.from_buffer_copy(L.usual); [setattr(self.weights,k,v) for k,v in weights.items()]; self.c=Counts()
        self.w=L.pitch_open(C.byref((Side*2)(home,away)),C.byref(begin or start()),C.byref(Switches(**switches)),seed,(Change*len(changes))(*changes),len(changes),keeps)
    def _lib(self): C.memmove(C.byref(Weights.in_dll(lib(),'_ZN4mind1WE')),C.byref(self.weights),C.sizeof(Weights)); return lib()      # one brain in memory: each run puts its own weights in
    def go(self,until): self._lib().pitch_go(self.w,float(until),C.byref(self.c)); return self
    def edit(self,changes): lib().pitch_edit(self.w,(Change*len(changes))(*changes),len(changes),C.byref(self.c)); return self
    def inside(self,who,t):
        """What was in his head the first time he thought from t on, or None."""
        q=Inside(); return q if self._lib().pitch_inside(self.w,who,t,C.byref(q)) else None
    def told(self,seen=(0,0,0)):
        """seen: how many frames, thoughts and events are already known."""
        c=self.c; F,T,E=(Frame*(c.frames-seen[0]))(),(Thought*(c.thoughts-seen[1]))(),(Event*(c.events-seen[2]))(); lib().pitch_read(self.w,(i32*3)(*seen),F,T,E); return F,T,E,c
    def __del__(self):
        if getattr(self,'w',None): lib().pitch_free(self.w)

def play(home,away,seconds=60,seed=1,begin=None,weights={},changes=(),**switches):
    """Everything that happened: frames, thoughts, events and counts. weights: to try others than mind.hpp's. changes: see change()."""
    return Run(home,away,seed,begin,weights,changes,False,**switches).go(seconds).told()

def many(jobs):
    """Run func(*args) for each job on every core."""
    with ProcessPoolExecutor() as pool: return list(pool.map(_call,jobs))
def _call(job): return job[0](*job[1:])

def spread(F,team,ours):
    """What a side's ten look like while it has, or hasn't, the ball: width, length, middle, ball. One row a second."""
    rows=[]
    for q in F[::10]:
        if q.side<0 or (q.side==team)!=ours: continue
        xs=[q.x[k] if team==0 else 105-q.x[k] for k in range(team*SIDE+1,team*SIDE+SIDE)]; ys=[q.y[k] if team==0 else 68-q.y[k] for k in range(team*SIDE+1,team*SIDE+SIDE)]
        rows.append((max(ys)-min(ys),max(xs)-min(xs),mean(xs),mean(ys),q.bx if team==0 else 105-q.bx,q.by if team==0 else 68-q.by,sorted(xs)[1],q.t))
    return rows

def slope(xs,ys):
    a,b=mean(xs),mean(ys); v=sum((x-a)**2 for x in xs); return sum((x-a)*(y-b) for x,y in zip(xs,ys))/v if v else 0.

def summary(F,T,E,c):
    """A match in numbers, one dict a side."""
    out=[]; secs=F[len(F)-1].t; later=F[300:] if secs>45 else F       # shapes from half a minute in: a kick-off puts everyone in his own half
    for t in (0,1):
        mine=[e for e in E if e.who>=0 and e.who//SIDE==t]; passes=done=0; long=0
        for n,e in enumerate(E):
            if e.what==1 and e.who//SIDE==t and e.kind in (2,3) and e.to>=0:
                passes+=1; got=next((g for g in E[n+1:n+30] if g.what in (2,7,10,8,11)),None); done+=bool(got and got.what in (2,7) and got.who//SIDE==t); long+=e.kind==3
        have,not_=spread(later,t,True),spread(later,t,False); m=mean
        out.append(dict(ball=sum(q.side==t for q in F)/len(F),passes=passes*5400/secs,clearances=sum(e.what==1 and e.kind in (2,3) and e.to<0 for e in mine)*5400/secs,complete=done/max(1,passes),long=long/max(1,passes),
            shots=sum(e.what==1 and e.kind==5 for e in mine)*5400/secs,goals=sum(e.what==8 and e.to==t for e in E)*5400/secs,tackles=sum(e.what==4 for e in mine)*5400/secs,
            km=m(c.ran[t*SIDE+1:t*SIDE+SIDE])/1000*5400/secs,fast_km=m(c.fast[t*SIDE+1:t*SIDE+SIDE])/1000*5400/secs,
            wide=m(r[0] for r in have) if have else 0,long_m=m(r[1] for r in have) if have else 0,wide_off=m(r[0] for r in not_) if not_ else 0,long_off=m(r[1] for r in not_) if not_ else 0,
            slid=[(r[5]-34,q[3]-34) for r,q in zip(not_,not_[2:]) if q[7]-r[7]<2.5],back=m(r[6] for r in not_ if 40<r[4]<70) if any(40<r[4]<70 for r in not_) else math.nan))
    return out

def names(name='Omnitrix',formation=None):
    men,slots=squad(name,formation); return [[m['name'],slot[0]] for m,slot in zip(men,[('GK',0,0),*slots])]

def _raw(a): return base64.b64encode(bytes(a)).decode()
def layout():
    """Where the page finds each number in what the C++ hands over."""
    def kind(t):
        if t in (Option,Notes): return ['o' if t is Option else 'N',1]
        n=getattr(t,'_length_',0); return ['o',n] if getattr(t,'_type_',0) is Option else [{f:'f',i8:'b',C.c_bool:'b',C.c_int16:'h',i32:'i'}[t._type_ if n else t],n or 1]
    def at(s): return {n:[getattr(s,n).offset]+kind(t) for n,t in s._fields_}
    return dict(at=dict(F=at(Frame),T=at(Thought),E=at(Event),o=at(Option),N=at(Notes),I=at(Inside)),size=dict(F=C.sizeof(Frame),T=C.sizeof(Thought),E=C.sizeof(Event),o=C.sizeof(Option),I=C.sizeof(Inside)))

# Everything one run is made from, as the sandbox page writes it: the same structs, so the page and the experiments ask the same C++.
Ask=struct('Ask',[('sides',Side*2),('start',Start),('on',Switches),('weights',Weights),('seed',d)])
def asked(ask,changes):
    a=Ask.from_buffer_copy(ask); return Run(a.sides[0],a.sides[1],int(a.seed),a.start,{n:getattr(a.weights,n) for n,_ in Weights._fields_},read_changes(changes),sees_all=a.on.sees_all,silent=a.on.silent)
def read_changes(b): return (Change*(len(b)//C.sizeof(Change))).from_buffer_copy(b) if b else ()
def version():
    """Which brain this is: the last commit that changed it, the commit it was built from, and whether files were changed since."""
    git=lambda *a: subprocess.run(['git',*a],cwd=HERE,capture_output=True,text=True).stdout.strip()
    brain,_,day=git('log','-1','--format=%h %cs','--','mind').partition(' '); return dict(brain=brain,day=day,built=git('log','-1','--format=%h'),changed=bool(git('status','--porcelain','--','.')))
def sandbox(wasm=None):
    """The page where everything can be changed. wasm: the pitch built for a browser; without it the page asks play.py to run it."""
    from tactics import FORMATIONS
    clubs={}; r=lambda v:[round(x,3) for x in v]
    for club in START_SHAPES:
        men,shapes={},{}
        for name in FORMATIONS:
            who,slots=squad(club,name); s,n,w=(side(club,formation=name,width=q) for q in (.5,0,1)); k=max(range(1,SIDE),key=lambda k:abs(s.plan.with_ball.dy[k]))
            for p,a in zip(who,s.who): men[p['name']]=[round(99*getattr(a,q)) for q in ATTRS]
            shapes[name]=dict(who=[p['name'] for p in who],at=['GK',*[q[0] for q in slots]],knows=r(s.knows),dx=r(s.plan.with_ball.dx),dy=r(s.plan.with_ball.dy),ox=r(s.plan.without.dx),oy=r(s.plan.without.dy),
                wide=[round(q.plan.with_ball.dy[k]/s.plan.with_ball.dy[k],4) for q in (n,w)])      # how much a narrow and a wide plan change it
        clubs[club]=dict(usual=START_SHAPES[club],men=men,shapes=shapes)
    usual=Weights.from_buffer_copy(lib().usual); off=lambda s:{n:getattr(s,n).offset for n,_ in s._fields_}
    sim=dict(clubs=clubs,attrs=ATTRS,dials=DIALS,plans=PLANS,weights={n:round(getattr(usual,n),6) for n,_ in Weights._fields_},ask={**off(Ask),'size':C.sizeof(Ask),'side':C.sizeof(Side),'who':Side.who.offset,'knows':Side.knows.offset,'counts':C.sizeof(Counts),'change':{**off(Change),'size':C.sizeof(Change)},'changes':CHANGES,**{'start_'+n:v for n,v in off(Start).items()}},
        version=version(),wasm=base64.b64encode(wasm).decode() if wasm else None)
    return (HERE/'watch.html').read_text().replace('/*DATA*/null',json.dumps(dict(**layout(),runs=[],sim=sim)))
def page(out,runs):
    """One page to watch runs on: [(title, words, home names, away names, (frames, thoughts, events, counts))]."""
    data=dict(**layout(),runs=[dict(title=t,words=w,home=h,away=a,F=_raw(r[0]),T=_raw(r[1]),E=_raw(r[2])) for t,w,h,a,r in runs])
    Path(out).write_text((HERE/'watch.html').read_text().replace('/*DATA*/null',json.dumps(data)))
