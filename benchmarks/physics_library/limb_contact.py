"""A push made into a limb's movement: limb_spring.cpp's contact held against MuJoCo's jointed limb under the same contact law       -> results/limb_contact.json

    python benchmarks/physics_library/limb_contact.py            (requirements.txt; about 5 min, nothing else running for the timing) and limb_contact.png
    python benchmarks/physics_library/limb_contact.py builds     anyone's arm or leg, with friction and joints that end, by the same limits        -> results/limb_builds.json

A ball strikes an arm: a body running past clips it (brush), another arm meets it (bump), a body leans on it with its own trunk behind (pinned, leaned). Pinned has it dead centre between two
balls, from where it may slip out either way: no fair test of either side, kept because it was the first. Leaned, added after seeing that, has a broad trunk and the push 3 cm off centre.
Limits fixed before the first run (engineering limits, provisional; the reference is a simulator, so this checks the mathematics and not realism):
    offset      RMS error over .4 s within 15% of the reference's peak, for hands moved no more than .2 m
    impulse     what the striker has lost, and what the arm's body has been pushed, 50 and 100 ms after they meet: within 15% of the most the striker loses
    overlap     the deepest within 1 cm of the reference's
    energy      never over 1% above what there was, at 120 and 240 ticks a second
    cost        under 3% of the engine's tick with every arm of 22 players pressed
Flesh: 20 N/mm, about what Fraunhofer IFF measured on forearms and upper arms once pressed (20.9 and 23.7 N/mm; 6.4 and 7.6 for the first 7 and 4 mm; a 14 mm square, volunteers struck by
a pendulum: www.dguv.de/medien/ifa/en/fac/kollaborierende_roboter/ifa-skl_final_report.pdf). ASSUMED: that it holds for a wider area, and damping in the trunk's proportion (push_apart)."""
import ctypes,functools,itertools,json,math,multiprocessing,sys
import mujoco,numpy as np
import limb_spring as L
from limb_spring import B,HERE,HZ,V,size
FINE=32; TICKS=96; RADII=(B['radii']['upper'],B['radii']['fore'])
class Presser(ctypes.Structure): _fields_=[('at',V),('goes',V),('mass',ctypes.c_double),('radius',ctypes.c_double)]
class Flesh(ctypes.Structure): _fields_=[('stiffness',ctypes.c_double),('damping',ctypes.c_double),('settled',ctypes.c_double),('allows',ctypes.c_double),('grip',ctypes.c_double)]
def flesh(stiffness=2e4,grip=0.): return stiffness,stiffness*700/15000,.03,0.,grip      # the trunk's damping to its stiffness (physics/constants.py)
HARD=(1e9,0.,.03,.02,0.)       # as the engine moves limbs: out of all but the flesh's give
NONE=((0,0,0),(0,0,0),0,0)
PARTS=2         # a tick with something near is taken in two


def ours(library,l,by,trunk=NONE,law=None,today=False,hz=HZ,ticks=None,radii=RADII,parts=PARTS):
    limbs=L.given(l); ticks=ticks or TICKS*hz//HZ; out=np.zeros((ticks,18)); ball=lambda b: Presser(V(*b[0]),V(*b[1]),b[2],b[3])
    f=library.limb_contact_run
    f.argtypes=[ctypes.POINTER(L.Limb),ctypes.c_int,ctypes.c_double*2,Presser,Presser,ctypes.POINTER(Flesh),ctypes.c_int,ctypes.c_int,ctypes.c_double,ctypes.c_int,ctypes.c_void_p]; f.restype=ctypes.c_int
    done=f(limbs,len(limbs),(ctypes.c_double*2)(*radii),ball(by),ball(trunk),ctypes.byref(Flesh(*(law or flesh()))),int(today),parts,1/hz,ticks,out.ctypes.data); lost=by[2]*(np.array(by[1])-out[:,3:6]); return dict(done=done==ticks,off=out[:,:3],lost=lost,push=out[:,6:9],deep=out[:,9],energy=out[:,10],force=out[:,11],at=[(np.array(l[0]['root'] if isinstance(l,list) else l['root']),*p) for p in out[:,12:].reshape(-1,2,3)])


# Where the joints end: the engine's own ranges (native/constants.hpp: SHOULDER_, ELBOW_, HIP_, KNEE_), degrees. Forwards; out to the side; bent.
ENDS=dict(arm=((-60,180),(-40,90),(0,150)),leg=((-30,120),(-30,45),(0,135)))
STOPS=250.      # N m/rad past the end: at the hip 5 a radian times 50 N m (passive moments grow by e^5.1 a radian there: Silder 2007, PMC pmid 17359981, table 4). ASSUMED for the other joints
def ending(l,kind,pose):
    """The limb with ends to its joints. Where the pose is past one already, the pose is right."""
    (back,fore),(inn,out),(straight,bent)=ENDS[kind]; now=math.radians(L.POSES.get(pose,pose)[2]); low,high=now-math.radians(bent),now-math.radians(straight); r=math.radians; way=(l['middle']-l['root'])/np.linalg.norm(l['middle']-l['root'])
    ways=[(math.cos(r(back)),0,math.sin(r(back))),(-math.cos(r(fore)),0,-math.sin(r(fore))),(0,1,0),(0,-1,0)]; least=[min(a,float(way@w)) for a,w in zip((0,0,math.sin(r(inn)),-math.sin(r(out))),np.array(ways,float))]
    l['edges']=dict(ways=ways,least=least,either=int(fore-back>180),bends=(min(0,-high),max(0,-low)) if kind=='arm' else (min(0,low),max(0,high)),stops=STOPS); return l


SWING=(35,15,1.4)       # a running arm: shoulder and elbow swing so far each way (degrees), so often a second. ASSUMED, as limb_spring.py has it
RUNS=dict(arm=((5,35),(90,15)),leg=((20,30),(60,45)))       # the middle and size of the swing at shoulder and elbow, hip and knee: ASSUMED
def pose_at(kind,turns): return (RUNS[kind][0][0]+RUNS[kind][0][1]*math.sin(2*math.pi*turns),0.,RUNS[kind][1][0]+RUNS[kind][1][1]*math.sin(2*math.pi*turns))
def swung(phase,state,lead=0,ticks=TICKS,make=None,kind='arm',hertz=SWING[2]):
    """The limb of a runner, posed at each tick from ``lead`` ticks before."""
    make=make or (lambda pose: L.limb(kind,pose,(1.8,76.),state)); return [make(pose_at(kind,phase+hertz*n/HZ)) for n in range(-lead,ticks)]


stop=lambda past,closing: STOPS*past+STOPS*700/15000*min(1.,past/.05)*closing      # as limb_spring.cpp has it
def theirs(l,by,trunk=NONE,law=None,ticks=TICKS,phase=None,kind='arm',hertz=SWING[2],radii=RADII,ball=True):
    """MuJoCo's limb, the ball and the contact between them stepped 32 times a tick. With a phase the limb swings by its own torques, its springs about the moving pose.
    Its root is a ball, sprung against the one turn that takes it back (as limb_spring.cpp has it); ``ball`` False: three hinges in a chain, whose spring depends on which comes first."""
    k,c,settled,_,grip=law or flesh(); edges=l.get('edges'); full_=np.zeros((4,4)); m,d,full,_=L.jointed(l,False,() if ball else ((0,1,0),(1,0,0),(0,0,1)) if phase is not None else ((1,0,0),(0,1,0),(0,0,1))); hinge=m.jnt_qposadr[-1]; dt=1/HZ/FINE; m.opt.timestep=dt; still=d.qfrc_bias.copy(); lower,upper=m.body('lower').id,m.body('upper').id; long=np.linalg.norm(l['middle']-l['root']),l['end']-l['middle']; J=np.zeros((3,m.nv)); at,goes,mass,r=np.array(by[0],float),np.array(by[1],float),by[2],by[3]
    balls=[(None,r)]+([(np.array(trunk[0],float),trunk[3])] if trunk[3] else []); start=goes.copy(); had=np.zeros(3); rows=[]; deepest=most=0.
    if ball: hold=np.array([l['holds'][0]]*3+[l['holds'][1]]); damp=m.dof_damping.copy(); m.dof_damping[:]=0; m.jnt_stiffness[:]=0; quat=np.zeros(4); turn_=np.zeros(3); eye=np.eye(3)
    if phase is not None:
        if not ball: hold,damp=m.jnt_stiffness.copy(),m.dof_damping.copy(); m.jnt_stiffness[:]=0; m.dof_damping[:]=0
        plan=mujoco.MjData(m); wide=np.radians([RUNS[kind][0][1],RUNS[kind][1][1]])*(-1,1 if kind=='arm' else -1); turn=2*math.pi*hertz; began=math.sin(2*math.pi*phase); swings=1 if ball else 0        # (which of its speeds turns it about y)
        def means(step):
            t=2*math.pi*phase+turn*step*dt; far=wide*(math.sin(t)-began); plan.qpos[:]=0; plan.qvel[:]=0; plan.qacc[:]=0; plan.qvel[[swings,3]]=wide*turn*math.cos(t); plan.qacc[[swings,3]]=-wide*turn*turn*math.sin(t); plan.qpos[hinge]=far[1]
            if ball: plan.qpos[:4]=math.cos(far[0]/2),0,math.sin(far[0]/2),0
            else: plan.qpos[0]=far[0]
            mujoco.mj_inverse(m,plan); mujoco.mj_kinematics(m,plan); return plan
        means(0); d.qpos[:]=plan.qpos; d.qvel[:]=plan.qvel
    if ball: posed=np.eye(3),still[:3].copy(),np.zeros(3),still[3],0.,0.       # the pose: how the upper bone is turned, the torque that holds it there, how fast it turns; the hinge's torque, angle and speed
    for step in range(ticks*FINE):
        if phase is not None:
            means(step)
            if ball: R=plan.xmat[upper].reshape(3,3); posed=R.copy(),R@plan.qfrc_inverse[:3],R@plan.qvel[:3],plan.qfrc_inverse[3],plan.qpos[hinge],plan.qvel[3]
            else: still=plan.qfrc_inverse-hold*(d.qpos-plan.qpos)-damp*(d.qvel-plan.qvel)
        mujoco.mj_forward(m,d)
        if ball:
            R=d.xmat[upper].reshape(3,3); mujoco.mju_mat2Quat(quat,(R@posed[0].T).ravel()); mujoco.mju_quat2Vel(turn_,quat,1.); w=turn_; q=w@w; r=math.sqrt(q); W=np.array(((0,-w[2],w[1]),(w[2],0,-w[0]),(-w[1],w[0],0)))
            c1,c2,c3=(math.sin(r)/r,(1-math.cos(r))/q,(r-math.sin(r))/q/r) if r>1e-3 else (1-q/6,.5-q/24,1/6); Jl=eye+c2*W+c3*W@W; goes_=np.linalg.solve(Jl,R@d.qvel[:3]-(eye+c1*W+c2*W@W)@posed[2])
            still=np.append(R.T@np.linalg.solve(Jl.T,posed[1]-hold[:3]*w-damp[:3]*goes_),posed[3]-hold[3]*(d.qpos[hinge]-posed[4])-damp[3]*(d.qvel[3]-posed[5]))
        root,middle=d.xpos[upper].copy(),d.xpos[lower].copy(); end=middle+d.xmat[lower].reshape(3,3)@long[1]; d.qfrc_applied[:]=still; ends=root,middle,end; pushed=np.zeros(3); sum_=0.
        for where,radius in balls:
            centre=at if where is None else where
            for n,body in enumerate((upper,lower)):
                along=ends[n+1]-ends[n]; t=min(1.,max(0.,(centre-ends[n])@along/(along@along))); line=ends[n]+t*along-centre; far=math.sqrt(line@line); depth=radii[n]+radius-far
                if depth<=0: continue
                normal=line/far; point=ends[n]+t*along; mujoco.mj_jac(m,d,J,None,point,body); slips=(goes if where is None else 0*goes)-J@d.qvel; closing=slips@normal; force=max(0.,k*depth+c*min(1.,depth/settled)*closing); acts=force*normal; slips=slips-closing*normal; fast=math.sqrt(slips@slips)
                if grip and fast>1e-9: across=slips/fast; Jt=across@J; mujoco.mj_fullM(m,d,full_); acts=acts+min(grip*force,fast/dt/((1/mass if where is None else 0)+Jt@np.linalg.solve(full_,Jt)))*across       # no more than stops it
                mujoco.mj_applyFT(m,d,acts,np.zeros(3),point,body,d.qfrc_applied)
                if where is None: pushed+=acts; sum_+=force; deepest=max(deepest,depth)
        if edges:
            way=(middle-root)/np.linalg.norm(middle-root); turning=np.array(d.cvel[upper][:3]); deep=[math.asin(a)-math.asin(max(-1.,min(1.,float(way@w)))) for a,w in zip(edges['least'],np.array(edges['ways'],float))]
            for e,w in enumerate(np.array(edges['ways'],float)):
                if deep[e]>0 and (not edges['either'] or e>1 or deep[e]<deep[1-e]): about=np.cross(way,w); about/=np.linalg.norm(about); mujoco.mj_applyFT(m,d,np.zeros(3),max(0.,stop(deep[e],-turning@about))*about,root,upper,d.qfrc_applied)
            for past,sign in ((edges['bends'][0]-d.qpos[hinge],1),(d.qpos[hinge]-edges['bends'][1],-1)):
                if past>0: d.qfrc_applied[3]+=sign*max(0.,stop(past,-sign*d.qvel[3]))
        mujoco.mj_step(m,d); goes=goes-dt/mass*pushed; at=at+dt*goes; had+=dt*pushed; most=max(most,sum_)
        if step%FINE==FINE-1:
            mujoco.mj_forward(m,d); mujoco.mj_subtreeVel(m,d); rows.append(np.concatenate((d.xpos[lower]+d.xmat[lower].reshape(3,3)@long[1]-l['end'],mass*(start-goes),had-m.body_subtreemass[upper]*d.subtree_linvel[upper],d.xpos[lower],d.xpos[lower]+d.xmat[lower].reshape(3,3)@long[1])))
    rows=np.array(rows); return dict(off=rows[:,:3],lost=rows[:,3:6],push=rows[:,6:9],deep=deepest,force=most,at=[(l['root'],*p) for p in rows[:,9:].reshape(-1,2,3)])


def meeting(l,where,way,how,much,radii=RADII):
    """The ball, and the trunk if there is one. where: upper arm, forearm or hand; way: what it is pushed towards."""
    ends=l['root'],l['middle'],l['end']; n,t=dict(upper=(0,.6),fore=(1,.5),hand=(1,.95)).get(where,where); along=(ends[n+1]-ends[n])/np.linalg.norm(ends[n+1]-ends[n]); point=ends[n]+t*(ends[n+1]-ends[n]); to=np.array(way,float); to-=(to@along)*along; to/=np.linalg.norm(to)
    if how=='brush': speed,clips=much; r=.12; reach=r+radii[n]; past=np.cross(along,to); lead=math.sqrt(reach**2-(reach-clips)**2)+.01; return (point-(reach-clips)*to-lead*past,speed*past,60.,r),NONE
    if how=='bump': r=.05; return (point-(r+radii[n]+.01)*to,much*to,3.,r),NONE
    r=.12; broad,off=(.15,0.) if how=='pinned' else (1.,.03); return (point-(r+radii[n]+.01)*to+off*np.cross(along,to),much*to,60.,r),(point+(broad+radii[n]+.01)*to,(0,0,0),0.,broad)


HOW=dict(brush=[(v,e) for v in (1.,3.,6.) for e in (.05,.1)],bump=[2.,4.],pinned=[.5,1.],leaned=[.5,1.]); WAYS=dict(back=(-1,0,0),aside=(0,1,0)); POSES=('hanging','running','reaching')
CASES=[(pose,state,where,way,how,much) for pose,state,where,way in itertools.product(POSES,('relaxed','braced'),('upper','fore','hand'),WAYS) for how in HOW for much in HOW[how] if not (pose=='reaching' and way=='back')]       # (a reaching arm is not struck along itself)
CASES+=[(phase,state,where,way,how,much) for phase,state,where,way in itertools.product((0.,.25,.5,.75),('relaxed','braced'),('upper','fore','hand'),WAYS) for how,much in (('brush',(3.,.05)),('brush',(3.,.1)),('bump',2.))]      # in the middle of its swing


def held(a,b):
    """How far one of ours (a) is from the reference (b)."""
    peak=size(b['off']).max(); whole=max(size(b['lost']).max(),1e-9); had=max(float(a['energy'][0]),1e-9); met=int(np.argmax(size(b['lost'])>.01*whole)); at={ms:min(TICKS-1,met+round(ms*.24)) for ms in (50,100)}
    return dict(offset=float(np.sqrt(np.mean(size(a['off']-b['off'])**2))/peak),peak=float(size(a['off']).max()),deep=float(a['deep'].max()),force=float(a['force'].max()),energy=float(a['energy'].max()/had),done=a['done'],**{w:{ms:float(size(a[w]-b[w])[n]/whole) for ms,n in at.items()} for w in ('lost','push')})


def case(c):
    library,_=L.build(); pose,state,where,way,how,much=c; swings=not isinstance(pose,str); l=swung(pose,state,ticks=1)[0] if swings else L.limb('arm',pose,(1.8,76.),state); by,trunk=meeting(l,where,WAYS[way],how,much); b=theirs(l,by,trunk,phase=pose if swings else None)
    if swings: idle=alone(state,pose); b['off']=b['off']-idle['off']; b['push']=b['push']-idle['push']; l=swung(pose,state,2,TICKS)
    return dict(zip(('pose','state','where','way','how','much'),c),swings=swings,peak_m=float(size(b['off']).max()),lost=float(size(b['lost']).max()),deep=float(b['deep']),force=float(b['force']),
        soft=held(ours(library,l,by,trunk),b),placed=held(ours(library,l,by,trunk,HARD),b),today=held(ours(library,l,by,trunk,HARD,True),b))
@functools.cache
def alone(state,phase): return theirs(swung(phase,state,ticks=1)[0],((9,9,9),(0,0,0),1.,.01),phase=phase)      # nothing near it


REAL=dict(height=(1.62,1.98),bmi=(20,27),longer=(.92,1.08),heavier=(.85,1.2),damped=(.1,.6),ball_kg=dict(brush=(50,100),bump=(1,12),leaned=(50,100)),ball_ms=dict(brush=(1,9),bump=(1,12),leaned=(.3,2)))
def anyone(n):
    """Case n of the wide test: a player, limb, pose or stride, strength, striker, place and direction of its own, drawn evenly over the ranges above (a limb's length and weight apart from its owner's)."""
    rng=np.random.default_rng((7,n)); pick=lambda v: v[rng.integers(len(v))]; within=lambda k: rng.uniform(*k)
    while True:
        kind,how,runs=pick(('arm','leg')),pick(('brush','bump','leaned')),rng.random()<.5; height=within(REAL['height']); mass=within(REAL['bmi'])*height**2; longer,heavier=within(REAL['longer']),within(REAL['heavier']); hertz,phase=pick((1.4,2.2)),rng.random(); damped=within(REAL['damped'])
        slack,tense=(np.array(L.HOLDS[kind][k]) for k in ('relaxed','braced')); holds=slack/2*(4*tense/slack)**rng.random()        # from half the slackest to twice the tensest
        (back,fore),(inn,out),(straight,bent)=ENDS[kind]; pose=pose_at(kind,phase) if runs else (rng.uniform(max(back,-40)+5,min(fore,120)-10),rng.uniform(0,min(out,80)-5),rng.uniform(3,bent-15))
        def make(p):
            l=L.limb(kind,p,(height,mass),'relaxed',damped); stretch=lambda v: l['root']+longer*(v-l['root'])
            for b in l['bones']: b[0]*=heavier; b[1]=stretch(b[1]); b[2]*=heavier*longer**2; b[3]*=heavier*heavier/longer
            l.update(middle=stretch(l['middle']),end=stretch(l['end']),holds=tuple(holds)); return ending(l,kind,p)
        l=make(pose); names=('upper','fore') if kind=='arm' else ('thigh','shin'); radii=tuple(B['radii'][k]*height/1.8*math.sqrt(heavier/longer) for k in names); bone=int(rng.integers(2)); way=rng.normal(size=3); speed=within(REAL['ball_ms'][how]); grip=pick((0.,.45,.7))
        by,trunk=meeting(l,(bone,rng.uniform(.15 if bone else .4,1.)),way,how,(speed,rng.uniform(.02,.12)) if how=='brush' else speed,radii); by=(by[0],by[1],within(REAL['ball_kg'][how]),by[3])
        if max(overlap(l,by,radii),overlap(l,trunk,radii) if trunk[3] else -1)<=0: break
    return dict(kind=kind,how=how,runs=bool(runs),hertz=hertz if runs else 0,phase=phase,height=height,mass=mass,longer=longer,heavier=heavier,strength=float(holds[0]/slack[0]),damped=damped,bone=bone,speed=speed,ball=by[2],grip=grip),make,l,by,trunk,radii


def wide(n):
    """That case, ours against the reference's: a running limb against the same one not struck."""
    library,_=L.build(); told_,make,l,by,trunk,radii=anyone(n); law=flesh(grip=told_['grip']); kind,runs=told_['kind'],told_['runs']; more=dict(phase=told_['phase'],kind=kind,hertz=told_['hertz']) if runs else dict(kind=kind); b=theirs(l,by,trunk,law,radii=radii,**more)
    if runs: idle=theirs(l,((9,9,9),(0,0,0),1.,.01),law=law,radii=radii,**more); b['off']-=idle['off']; b['push']-=idle['push']; l=swung(told_['phase'],None,2,TICKS,make,kind,told_['hertz'])
    a=ours(library,l,by,trunk,law,radii=radii); return dict(told_,peak_m=float(size(b['off']).max()),lost=float(size(b['lost']).max()),deep=float(b['deep']),force=float(b['force']),swings=runs,soft=held(a,b))


def rates(library=None):
    """Every still case again at other tick rates: the hardest push against the reference's, and energy."""
    library=library or L.build()[0]
    return {hz:[(a['force'].max(),float(a['energy'].max()/a['energy'][0])) for a in (ours(library,L.limb('arm',c[0],(1.8,76.),c[1]),*meeting(L.limb('arm',c[0],(1.8,76.),c[1]),c[2],WAYS[c[3]],c[4],c[5]),hz=hz) for c in CASES if isinstance(c[0],str))] for hz in (120,240,480,960)}


def overlap(l,ball,radii=RADII):
    """How deep a ball is in the limb as posed."""
    ends=l['root'],l['middle'],l['end']; found=[-1.]
    for n in (0,1):
        along=ends[n+1]-ends[n]; t=min(1.,max(0.,(np.array(ball[0])-ends[n])@along/(along@along))); found.append(radii[n]+ball[3]-float(np.linalg.norm(ends[n]+t*along-ball[0])))
    return max(found)


def stability(library=None,cases=3000):
    """Limbs, flesh, grips, balls, speeds and clocks of every kind, their joints ending, half of them with the trunk behind, none touching anything at the start (what is pressed in already has energy to give)."""
    library=library or L.build()[0]; rng=np.random.default_rng(1); out={f'{a}_{b}':dict(cases=0,failed=0,over_1_percent=0,largest_energy_rise=0.) for a in ('at_120_240','at_other_rates') for b in ('one_ball','two')}; done=0
    while done<cases:
        kind,pose=str(rng.choice(('arm','leg'))),str(rng.choice(POSES)); l=ending(L.limb(kind,pose,(1.8,76.),'relaxed',damped=rng.uniform(0,1)),kind,pose); light=10**rng.uniform(-1.5,.3); l['holds']=(10**rng.uniform(1.6,4),10**rng.uniform(1.2,4))
        for b in l['bones']: b[0]*=light; b[2]*=light; b[3]*=light
        way=rng.normal(size=3); two=rng.random()<.5; by,trunk=meeting(l,str(rng.choice(('upper','fore','hand'))),way,'leaned' if two else 'bump',rng.uniform(.2,10)); by=(by[0],by[1],10**rng.uniform(0,2),by[3]); law,hz=flesh(10**rng.uniform(3,6),float(rng.choice((0,.45,.7)))),int(rng.choice((30,60,120,240,480,960)))
        if overlap(l,by)>0 or two and overlap(l,trunk)>0: continue
        r=ours(library,l,by,trunk,law,hz=hz,ticks=200); here=out[f"{'at_120_240' if hz in (120,240) else 'at_other_rates'}_{'two' if two else 'one_ball'}"]; done+=1; here['cases']+=1
        if not r['done'] or not np.isfinite(r['energy']).all(): here['failed']+=1; continue
        rise=float(r['energy'].max()/(.5*by[2]*float(np.dot(by[1],by[1])))-1); here['over_1_percent']+=rise>.01; here['largest_energy_rise']=max(here['largest_energy_rise'],rise)
    return out


def softness(library=None):
    """How much the flesh's stiffness, the least sure number here, matters: medians over the still cases against 20 N/mm."""
    library=library or L.build()[0]
    def run(k): return [(float(size(a['off']).max()),float(size(a['lost']).max()),float(a['force'].max()),float(a['deep'].max())) for c in CASES if isinstance(c[0],str) and c[4]!='pinned' for l in (L.limb('arm',c[0],(1.8,76.),c[1]),) for a in (ours(library,l,*meeting(l,c[2],WAYS[c[3]],c[4],c[5]),flesh(k)),)]
    base=np.array(run(2e4)); return {k:dict(zip(('hand_moves','striker_loses','peak_force','overlap'),(round(float(x),2) for x in np.median(np.array(run(k))/base,axis=0)))) for k in (2000,6500,10000,40000)}


def ends_matter(n):
    """How far the end of case n's limb moves, and what its striker loses, with joints that end four times as softly and as hard, against as they are; None if it reaches no end."""
    library,_=L.build(); told_,_,l,by,trunk,radii=anyone(n); run=lambda k: (lambda a: (float(size(a['off']).max()),float(size(a['lost']).max())))(ours(library,dict(l,edges=dict(l['edges'],stops=k)),by,trunk,flesh(grip=told_['grip']),radii=radii))
    none,soft,now,hard=(run(k) for k in (0,STOPS/4,STOPS,STOPS*4)); return None if told_['runs'] or now[1]<.2 or abs(none[0]-now[0])<.001 else (np.array((soft,hard))/now).tolist()


def told(rows,form,least=0,most=.2):
    near=[r for r in rows if least<=r['peak_m']<=most]
    if not near: return None
    share=lambda f: round(sum(map(f,near))/len(near),3); mid=lambda f: round(float(np.median([f(r) for r in near])),3); g=lambda r: r[form]
    return dict(cases=len(near),offset=dict(typical=mid(lambda r: g(r)['offset']),worst=round(max(g(r)['offset'] for r in near),3),ok=share(lambda r: g(r)['offset']<=.15)),**{w:{ms:dict(typical=mid(lambda r: g(r)[w][ms]),worst=round(max(g(r)[w][ms] for r in near),3),ok=share(lambda r: g(r)[w][ms]<=.15)) for ms in (50,100)} for w in ('lost','push')},
        overlap=dict(worst_over_cm=round(100*max(abs(g(r)['deep']-r['deep']) for r in near),2),ok=share(lambda r: abs(g(r)['deep']-r['deep'])<=.01)),energy_still=max((round(g(r)['energy'],4) for r in rows if not r['swings']),default=None),not_done=sum(not g(r)['done'] for r in rows))


def figure(library):
    """How far the hand goes, three ways -> results/limb_contact.png"""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,3,figsize=(12,3.9),sharey=True); ink,soft='#1f1f1e','#6b6a66'; ms=np.arange(1,TICKS+1)*1000/HZ
    for ax,(title,state,how,much) in zip(axes,(('Clipped at 10.8 km/h, relaxed','relaxed','brush',(3.,.05)),('Clipped at 10.8 km/h, braced','braced','brush',(3.,.05)),('Leaned on at 3.6 km/h, relaxed','relaxed','leaned',1.))):
        l=L.limb('arm','hanging',(1.8,76.),state); by,trunk=meeting(l,'fore',WAYS['aside'],how,much)
        for r,color,style,name in ((theirs(l,by,trunk),ink,(0,(4,2)),'MuJoCo, jointed arm'),(ours(library,l,by,trunk),'#2a78d6','-','Prototype'),(ours(library,l,by,trunk,HARD,True),'#eb6834','-',"Today's rule, imitated")): ax.plot(ms,100*size(r['off']),color=color,ls=style,lw=2,label=name)
        ax.set_title(title,fontsize=10.5,color=ink,loc='left'); ax.set_xlabel('ms',color=soft); ax.grid(axis='y',color='#e4e3df',lw=.7); ax.set_axisbelow(True); ax.tick_params(colors=soft,length=0); ax.spines[['top','right','left']].set_visible(False)
    axes[0].set_ylabel('hand moved, cm',color=soft); axes[0].legend(frameon=False,fontsize=9,labelcolor=ink); fig.tight_layout(); fig.savefig(HERE/'results'/'limb_contact.png',dpi=110)


def everyone(cases=600):
    """Any player, limb, strength, stride and striker (wide), by each thing that differs   -> results/limb_builds.json"""
    with multiprocessing.Pool(6) as pool: ends=pool.map_async(ends_matter,range(cases),chunksize=8); rows=[r for r in pool.map(wide,range(cases),chunksize=8) if r['lost']>.2]; ends=np.array([r for r in ends.get() if r])
    groups={'moved up to 20 cm':told(rows,'soft'),'moved further':told(rows,'soft',.2,9)}
    for k in ('kind','how','runs','grip','bone'): groups.update({f'{k} {v}':told([r for r in rows if r[k]==v],'soft',0,9) for v in sorted({r[k] for r in rows})})
    for k in ('height','mass','longer','heavier','strength','damped','speed','ball'):
        low,high=np.quantile([r[k] for r in rows],(1/3,2/3)); groups.update({f'{k} under {low:.3g}':told([r for r in rows if r[k]<low],'soft',0,9),f'{k} over {high:.3g}':told([r for r in rows if r[k]>high],'soft',0,9)})
    out=dict(ranges=REAL,joint_ends_4_times=dict(reached_in=len(ends),**{w:{m:[round(float(np.quantile(ends[:,k,i],q)),3) for q in (.05,.5,.95)] for i,m in enumerate(('hand_moves','striker_loses'))} for k,w in enumerate(('softer','harder'))}),groups=groups,rows=rows)
    (HERE/'results'/'limb_builds.json').write_text(json.dumps(out)); print(json.dumps(out['joint_ends_4_times']))
    for k,v in groups.items(): print(f"{k:22}{v['cases']:4} offset {v['offset']['typical']:.3f} worst {v['offset']['worst']:.2f} ok {v['offset']['ok']:.3f} | striker {v['lost'][50]['ok']:.3f} {v['lost'][100]['ok']:.3f} | body {v['push'][50]['ok']:.3f} {v['push'][100]['ok']:.3f} | overlap {v['overlap']['ok']:.3f} | energy {v['energy_still']}")


if __name__=='__main__':
    library,program=L.build(); (HERE/'results').mkdir(exist_ok=True)
    if sys.argv[1:]==['builds']: everyone(); sys.exit()
    with multiprocessing.Pool(8) as pool: other=[pool.apply_async(f) for f in (rates,stability,softness)]; rows=[r for r in pool.map(case,CASES,chunksize=6) if r['lost']>.2]; by_rate,steady,soft=(o.get() for o in other)       # a swinging arm may be gone before the ball is there
    still=[r for r in rows if not r['swings']]; fair=[r for r in rows if r['how']!='pinned']; groups={'all but pinned':fair,'everything':rows,**{how:[r for r in still if r['how']==how] for how in HOW},'in a running swing':[r for r in rows if r['swings']],**{s:[r for r in fair if r['state']==s] for s in ('relaxed','braced')},'hand moves under 10 cm':[r for r in fair if r['peak_m']<=.1],'hand moves 10-20 cm':[r for r in fair if .1<r['peak_m']<=.2]}
    out={form:{k:told(v,form) for k,v in groups.items()} for form in ('soft','placed')}; out['today']={k:v and v['offset'] for k,v in ((k,told(v,'today')) for k,v in groups.items())}        # (its pushes come from elsewhere, push_apart: not judged here)
    first=np.array([r['force'] for r in still]); out['rates']={hz:dict(peak_force_typical=round(float(np.median([a[0]/b for a,b in zip(v,first)])),3),peak_force_from_to=[round(float(np.quantile([a[0]/b for a,b in zip(v,first)],q)),3) for q in (.05,.95)],energy_most=round(max(a[1] for a in v),5)) for hz,v in by_rate.items()} if len(first)==sum(isinstance(c[0],str) for c in CASES) else None
    out['stability']=steady; out['softness']=soft; cost=L.timed(program); half=lambda k: cost[k]/2/cost['engine_ms']         # the arms are half the limbs
    out['cost']=dict(cost,arms_pressed_share=half('pressed_ms'),arms_trapped_share=half('trapped_ms'),and_legs_on_springs_share=half('pressed_ms')+half('whole_ms')); short=lambda v: {k:short(x) for k,x in v.items()} if isinstance(v,dict) else [short(x) for x in v] if isinstance(v,(list,tuple)) else float(f'{v:.4g}') if isinstance(v,(float,np.floating)) else v
    figure(library); out['rows']=rows; (HERE/'results'/'limb_contact.json').write_text(json.dumps(short(out)))
    for form in ('soft','placed','today'):
        for k,v in out[form].items(): print(form,k,json.dumps(v))
    for k in ('rates','stability','softness','cost'): print(k,json.dumps(out[k]))
