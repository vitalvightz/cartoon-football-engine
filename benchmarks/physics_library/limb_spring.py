"""limb_spring.cpp held against MuJoCo's jointed limb, then timed for 22 players       -> results/limb_spring.json

    python benchmarks/physics_library/limb_spring.py            (requirements.txt; about 4 min, nothing else running for the timing)

Limits fixed before the first run (engineering limits, provisional, not human benchmarks; the reference is a simulator, whose joint numbers are partly assumed):
    offset      RMS error over .5 s within 15% of the reference's peak, for arms and legs struck so that they move no more than .2 m
    push        what the body has had of the blow at 50 and 100 ms: within 15% of the blow
    turn        the same about the limb's root: within 15% of the blow's own
    in motion   the same limits, struck in the middle of a running arm swing (added later, its limits also before its first run)
    stability   energy never rises by more than rounding (1e-9 of what the blow gave), at 30-960 ticks a second, light limbs and stiff ones
    cost        all four limbs of 22 players every tick, the limb's mass worked out anew each time: under 2% of the engine's tick on the same core"""
import ctypes,itertools,json,math,os,shutil,subprocess,sys,tempfile
from pathlib import Path
import mujoco,numpy as np
from reference_body import B,HERE,STIFFNESS,frame
HZ=240; FINE=8      # the reference's steps in a tick
V=ctypes.c_double*3
class Bone(ctypes.Structure): _fields_=[('mass',ctypes.c_double),('centre',V),('across',ctypes.c_double),('along',ctypes.c_double),('axis',V)]
class Limb(ctypes.Structure): _fields_=[('root',V),('middle',V),('end',V),('hinge',V),('upper',Bone),('lower',Bone),('root_holds',ctypes.c_double),('middle_holds',ctypes.c_double),('damped',ctypes.c_double),('edge',V*4),('least',ctypes.c_double*4),('either',ctypes.c_int),('bends',ctypes.c_double*2),('stops',ctypes.c_double)]

class Whole(ctypes.Structure): _fields_=[('mass',ctypes.c_double),('centre',V),('turns_by',V*3)]


def build():
    """(the library, the program), made once for this very source."""
    source=HERE/'limb_spring.cpp'; import zlib
    out=Path(tempfile.gettempdir())/f'limb_spring-{zlib.crc32(source.read_bytes()):08x}'; out.mkdir(exist_ok=True); ext='.dll' if sys.platform=='win32' else '.so'; made=out/f'limb_spring{ext}',out/'limb_spring.exe'
    compiler=[shutil.which('c++')] if shutil.which('c++') else [sys.executable,'-m','ziglang','c++']; flags=['-std=c++17','-O3','-fno-math-errno','-fno-trapping-math','-Wall','-Wextra','-Werror']
    for path,extra in zip(made,(['-shared']+([] if ext=='.dll' else ['-fPIC']),[])):
        if not path.exists(): subprocess.run([*compiler,*flags,*extra,str(source),'-o',str(path)],check=True)
    library=ctypes.CDLL(str(made[0])); library.limb_spring_run.argtypes=[ctypes.POINTER(Limb),ctypes.c_int,ctypes.POINTER(Whole),V,ctypes.c_double*4,ctypes.c_double,ctypes.c_int,ctypes.c_void_p]; library.limb_spring_run.restype=ctypes.c_int; return library,made[1]


POSES=dict(hanging=(0.,0.,12.),running=(25.,5.,85.),reaching=(80.,10.,25.),aside=(10.,80.,30.),straight=(20.,5.,2.))     # raised forwards, raised aside, middle joint bent: degrees
BODIES=((1.70,62.),(1.80,76.),(1.92,95.))
# Hip and knee, slack and tense: ASSUMED, only to try the mathematics on a limb four times as heavy.
HOLDS=dict(arm={s:(STIFFNESS['shoulder'][s],STIFFNESS['elbow'][s]) for s in ('relaxed','braced')},leg=dict(relaxed=(100.,30.),braced=(400.,120.)))


def limb(kind,pose,size,state,damped=.3):
    """The limb's numbers: joints, then (mass, centre, across, along, way) of its two parts, the hand or foot being part of the lower."""
    height,mass=size; at=lambda n: np.array(B[n]); k=height/B['height']; names,joints,tip=(('upper','fore'),('shoulder','elbow','wrist'),'hand') if kind=='arm' else (('thigh','shin'),('hip','knee','ankle'),'foot')
    long=[k*math.dist(at(a),at(b)) for a,b in zip(joints,joints[1:])]; raised,aside,bent=map(math.radians,POSES.get(pose,pose)); sign=1 if kind=='arm' else -1      # elbows bend forwards, knees back
    c,s=math.cos(aside),math.sin(aside); out=np.array(((1,0,0),(0,c,-s),(0,s,c))); way=lambda a: out@np.array((math.sin(a),0,-math.cos(a)))
    root=np.array((0.,at(joints[0])[1]-34.,at(joints[0])[2]))*k; ways=way(raised),way(raised+sign*bent); middle=root+long[0]*ways[0]; end=middle+long[1]*ways[1]; bones=[]
    for name,a,w,l in zip(names,(root,middle),ways,long): share,down,across,along=B['limbs'][name]; bones.append([share*mass,a+down*l*w,share*mass*(across*l)**2,share*mass*(along*l)**2,w])
    m,c0,across,along,w=bones[1]; tip_mass=B[tip]*mass; far=.18*long[1]; both=(m*c0+tip_mass*(end+far*w))/(m+tip_mass); across+=m*tip_mass/(m+tip_mass)*float(np.sum((end+far*w-c0)**2)); bones[1]=[m+tip_mass,both,across,along+1e-4,w]
    return dict(root=root,middle=middle,end=end,hinge=out@np.array((0.,-1.,0.)),bones=bones,holds=HOLDS[kind][state],damped=damped,body=(height,mass))


def given(l):
    """A limb, or its poses in turn, as limb_spring.cpp takes them."""
    bone=lambda b: Bone(b[0],V(*b[1]),b[2],b[3],V(*b[4])); poses=l if isinstance(l,list) else [l]; edges=lambda x: x.get('edges') or dict(ways=[(0,0,0)]*4,least=[-1.]*4,either=0,bends=(0,0),stops=0.)
    return (Limb*len(poses))(*(Limb(V(*x['root']),V(*x['middle']),V(*x['end']),V(*x['hinge']),bone(x['bones'][0]),bone(x['bones'][1]),*x['holds'],x['damped'],(V*4)(*(V(*w) for w in e['ways'])),(ctypes.c_double*4)(*e['least']),e['either'],(ctypes.c_double*2)(*e['bends']),e['stops']) for x in poses for e in (edges(x),)))


def ours(library,l,blow,ticks=120,hz=HZ,start=(0.,)*4,whole=None):
    """What the prototype makes of it. l may be a list: the limb as posed at each tick, from two before the blow."""
    limbs=given(l); out=np.zeros((ticks,13))
    done=library.limb_spring_run(limbs,len(limbs),whole and ctypes.byref(whole),V(*blow),(ctypes.c_double*4)(*start),1/hz,ticks,out.ctypes.data); return dict(done=done,off=out[:,:3],rate=out[:,3:6],energy=out[:,6],push=out[:,7:10],turn=out[:,10:])


def jointed(l,free,axes=((1,0,0),(0,1,0),(0,0,1))):
    """The same limb in MuJoCo, on a body that is held or (without weight) free to go. Its root is three hinges, whose axes turn with those before them, or without axes a ball, which has no springs yet."""
    text=lambda v: ' '.join(f'{x:.12g}' for x in v); height,mass=l['body']; joints=l['root'],l['middle']; rest=mass-sum(b[0] for b in l['bones']); turned=(rest*(.25*height)**2,rest*(.25*height)**2,rest*(.085*height)**2)
    def part(n):
        m,c,across,along,w=l['bones'][n]; R=np.array(frame((0,0,0),w)); I=R@np.diag((across,across,along))@R.T; return f'<inertial pos="{text(c-joints[n])}" mass="{m:.12g}" fullinertia="{text((I[0,0],I[1,1],I[2,2],I[0,1],I[0,2],I[1,2]))}"/>'
    hips=np.array((0,0,.56*height)); hinge=lambda n,a,k: f'<joint name="{n}" type="hinge" axis="{text(a)}" stiffness="{k}"/>'
    xml=f'''<mujoco><compiler angle="radian"/><option timestep="{1/HZ/FINE}" integrator="implicitfast" gravity="0 0 {0 if free else -9.81}"/><worldbody><body name="body" pos="{text(hips)}">{'<freejoint/>' if free else ''}<inertial pos="0 0 0" mass="{rest}" diaginertia="{text(turned)}"/>
    <body name="upper" pos="{text(joints[0]-hips)}">{''.join(hinge(f'r{i}',a,l['holds'][0]) for i,a in enumerate(axes)) if axes else '<joint name="r" type="ball"/>'}{part(0)}<body name="lower" pos="{text(joints[1]-joints[0])}">{hinge('m',l['hinge'],l['holds'][1])}{part(1)}</body></body></body></worldbody></mujoco>'''
    m=mujoco.MjModel.from_xml_string(xml); d=mujoco.MjData(m); mujoco.mj_forward(m,d); n=m.nv-4; full=np.zeros((m.nv,m.nv)); mujoco.mj_fullM(m,d,full)
    for i in range(4): m.dof_damping[n+i]=2*l['damped']*math.sqrt(l['holds'][i==3]*full[n+i,n+i])
    return m,d,full,dict(rest=rest,turned=np.array(turned),hips=hips)


def theirs(l,blow,ticks=120,free=False):
    m,d,full,body_=jointed(l,free); hips=body_['hips']
    d.qfrc_applied[:]=d.qfrc_bias; lower,upper=m.body('lower').id,m.body('upper').id; J=np.zeros((3,m.nv)); rel=l['end']-l['middle']; mujoco.mj_jac(m,d,J,None,l['end'],lower); d.qvel[:]=np.linalg.solve(full,J.T@np.array(blow,float)); off,push,turn,body=[],[],[],[]; whole=np.cross(l['end']-l['root'],blow)
    for k in range(ticks*FINE):
        if k%FINE==0:
            mujoco.mj_forward(m,d); mujoco.mj_subtreeVel(m,d); p=m.body_subtreemass[upper]*d.subtree_linvel[upper]; root=d.xpos[upper]; off.append(d.xmat[1].reshape(3,3).T@(d.xpos[lower]+d.xmat[lower].reshape(3,3)@rel-d.xpos[1])+hips-l['end']); push.append(np.array(blow)-p); turn.append(whole-d.subtree_angmom[upper]-np.cross(d.subtree_com[upper]-root,p))
            if free: body.append(np.concatenate((d.qvel[:3],d.xmat[1].reshape(3,3)@d.qvel[3:6])))
        mujoco.mj_step(m,d)
    return dict(off=np.array(off),push=np.array(push),turn=np.array(turn),body=np.array(body),**body_)


WAYS=dict(forward=(1.,0.,0.),aside=(0.,1.,0.),up=(0.,0.,1.),slanting=(-.6,.6,-.53)); size=lambda v: np.linalg.norm(v,axis=-1)
def response(library):
    """Every limb, pose, build, state, way and force: how far ours is from the reference."""
    rows=[]
    for kind,pose,build_,state,(way,to) in itertools.product(('arm','leg'),POSES,BODIES,('relaxed','braced'),WAYS.items()):
        l=limb(kind,pose,build_,state)
        for force in ((1.,3.) if kind=='arm' else (3.,9.)):
            blow=force*np.array(to); a,b=ours(library,l,blow),theirs(l,blow); peak=size(b['off']).max(); turn=max(size(np.cross(l['end']-l['root'],blow)),.1*force*size(l['end']-l['root']))
            rows.append(dict(limb=kind,pose=pose,mass=build_[1],state=state,way=way,force=force,peak_m=peak,our_peak_m=size(a['off']).max(),error=float(np.sqrt(np.mean(size(a['off']-b['off'])**2))/peak),
                push={ms:float(size(a['push']-b['push'])[round(ms*.24)]/force) for ms in (0,50,100)},turn={ms:float(size(a['turn']-b['turn'])[round(ms*.24)]/turn) for ms in (0,50,100)}))
    return rows


def afloat(library,share=1.):
    """The whole struck body with no ground under it: does its trunk go and turn as the reference's does?"""
    rows=[]
    for kind,pose,state in itertools.product(('arm','leg'),POSES,('relaxed','braced')):
        l=limb(kind,pose,BODIES[1],state); force=3. if kind=='arm' else 9.; blow=share*force*np.array((.8,.6,0.)); b=theirs(l,blow,free=True); mass=l['body'][1]
        centre=(b['rest']*b['hips']+sum(x[0]*x[1] for x in l['bones']))/mass; about=lambda m,at: m*(np.dot(at-centre,at-centre)*np.eye(3)-np.outer(at-centre,at-centre)); inertia=np.diag(b['turned'])+about(b['rest'],b['hips'])
        for m,c,across,along,w in l['bones']: inertia=inertia+about(m,c)+across*np.eye(3)+(along-across)*np.outer(w,w)
        inv=np.linalg.inv(inertia); a=ours(library,l,blow,whole=Whole(mass,V(*centre),(V*3)(*(V(*r) for r in inv)))); held=ours(library,l,blow); row=dict(limb=kind,pose=pose,state=state)
        for name,x in (('body_free',a),('body_held',held)):
            spin=(inv@(x['turn']+np.cross(l['root']-centre,x['push'])).T).T; goes=x['push']/mass+np.cross(spin,b['hips']-centre); far=lambda ours_,ref: float(np.sqrt(np.mean(size(ours_-ref)**2))/size(ref).max()); row[name]=dict(speed=far(goes,b['body'][:,:3]),turning=far(spin,b['body'][:,3:6]),offset=far(x['off'],b['off']))
        rows.append(row)
    return rows


def swinging(library,hertz=1.4,struck=1.):
    """Struck in the middle of a running arm swing (shoulder 5 +- 35 degrees, elbow 90 +- 15, 1.4 a second: assumed). The reference arm has the swing's own torques, and its springs about the moving pose; what counts is the struck arm against the same arm not struck."""
    rows=[]; turn=2*math.pi*hertz; pose=lambda t: (5+35*math.sin(turn*t),0.,90+15*math.sin(turn*t)); ticks=120; wide=np.radians((35,15))*(-1,1)
    for build_,state,phase in itertools.product(BODIES,('relaxed','braced'),(0.,.25,.5,.75)):
        t0=phase/hertz; base=limb('arm',pose(t0),build_,state); posed=[limb('arm',pose(t0+n/HZ),build_,state) for n in range(-2,ticks)]; m,d,full,_=jointed(base,False,((0,1,0),(1,0,0),(0,0,1))); hold,damp=m.jnt_stiffness.copy(),m.dof_damping.copy(); m.jnt_stiffness[:]=0; m.dof_damping[:]=0
        lower,upper=m.body('lower').id,m.body('upper').id; rel=base['end']-base['middle']; J=np.zeros((3,4)); mujoco.mj_jac(m,d,J,None,base['end'],lower); swing=[]; plan=mujoco.MjData(m)
        for k in range(ticks*FINE):     # joints, speeds and torques of the swing itself, which the shoulder's first axis carries so that its others stay square
            t=t0+k/HZ/FINE; q,v,g=np.zeros((3,4)); s,c=math.sin(turn*t),math.cos(turn*t); q[[0,3]]=wide*(s-math.sin(turn*t0)); v[[0,3]]=wide*turn*c; g[[0,3]]=-wide*turn*turn*s; plan.qpos[:],plan.qvel[:],plan.qacc[:]=q,v,g; mujoco.mj_inverse(m,plan); swing.append((q,v,plan.qfrc_inverse.copy()))
        def run(blow):
            d.qpos[:],d.qvel[:]=swing[0][:2]; d.qvel[:]+=np.linalg.solve(full,J.T@blow); hand,carried,spun=[],[],[]
            for k,(q,v,torque) in enumerate(swing):
                if k%FINE==0: mujoco.mj_forward(m,d); mujoco.mj_subtreeVel(m,d); hand.append(d.xpos[lower]+d.xmat[lower].reshape(3,3)@rel); carried.append(m.body_subtreemass[upper]*d.subtree_linvel[upper]); spun.append(d.subtree_angmom[upper]+np.cross(d.subtree_com[upper]-d.xpos[upper],carried[-1]))
                d.qfrc_applied[:]=torque-hold*(d.qpos-q)-damp*(d.qvel-v); mujoco.mj_step(m,d)
            return np.array(hand),np.array(carried),np.array(spun)
        still=run(np.zeros(3))
        for (way,to),force in itertools.product(WAYS.items(),(1.,3.)):
            blow=struck*force*np.array(to); hand,carried,spun=run(blow); off,push=hand-still[0],blow-carried+still[1]; whole=np.cross(base['end']-base['root'],blow); spins=whole-spun+still[2]; arm=max(size(whole),.1*size(blow)*size(base['end']-base['root'])); a=ours(library,posed,blow,ticks); peak=size(off).max()
            rows.append(dict(mass=build_[1],state=state,phase=phase,way=way,force=force,peak_m=peak,error=float(np.sqrt(np.mean(size(a['off']-off)**2))/peak),push={ms:float(size(a['push']-push)[round(ms*.24)]/force/struck) for ms in (0,50,100)},turn={ms:float(size(a['turn']-spins)[round(ms*.24)]/arm) for ms in (0,50,100)},turn_of_full={ms:float(size(a['turn']-spins)[round(ms*.24)]/size(blow)/size(base['end']-base['root'])) for ms in (0,50,100)},done=a['done']==ticks,energy_most=float(a['energy'].max()/a['energy'][0]),energy_left=float(a['energy'][-1]/a['energy'][0])))
    return rows


def stability(library,cases=3000):
    """Energy after a blow and from out of place, for limbs and clocks of every kind; and beside it the same spring taken at the tick's start."""
    rng=np.random.default_rng(1); worst=-1.; wild=unfinished=too_weak=0
    for _ in range(cases):
        l=limb(rng.choice(('arm','leg')),rng.choice(list(POSES)),(1.8,76.),'relaxed',damped=rng.uniform(0,1)); light=10**rng.uniform(-2,.3)
        for b in l['bones']: b[0]*=light; b[2]*=light; b[3]*=light
        l['holds']=(10**rng.uniform(1,5),10**rng.uniform(1,5)); hz=int(rng.choice((30,60,120,240,480,960))); r=ours(library,l,rng.normal(size=3)*5,200,hz,rng.normal(size=4)*.2); e=r['energy']
        if not r['done']: too_weak+=1; continue      # its joints cannot hold its weight: refused, not guessed at
        if r['done']<200 or not np.isfinite(e).all(): unfinished+=1; continue
        worst=max(worst,float(np.max(np.diff(e))/e.max()))
        if (max(l['holds'])/max(l['bones'][1][0]*.02,1e-9))**.5/hz>2: wild+=1       # past this a spring taken at the tick's start grows without end
    return dict(cases=cases,refused_too_weak_for_its_weight=too_weak,largest_energy_rise=worst,not_finite=unfinished,would_blow_up_if_explicit_about=wild)


def clock(library):
    """How much the tick's length itself changes the answer."""
    l=limb('arm','running',BODIES[1],'relaxed'); fine=ours(library,l,(2.,2.,0.),3840*1//2,3840)['off']; return {hz:float(np.sqrt(np.mean(size(ours(library,l,(2.,2.,0.),hz//2,hz)['off']-fine[::3840//hz])**2))/size(fine).max()) for hz in (60,120,240,480,960)}


def timed(program,core=2):
    """The four limbs of 22 players, in turn with the engine's own tick (22 players apart), each on the same core: what else the machine does, and which kind of core it gives, changes both."""
    if sys.platform=='win32': k=ctypes.windll.kernel32; k.GetCurrentProcess.restype=ctypes.c_void_p; k.SetProcessAffinityMask(ctypes.c_void_p(k.GetCurrentProcess()),ctypes.c_size_t(1<<core))       # what this starts is held to it too
    else: os.sched_setaffinity(0,{core})
    engine="import sys; sys.path.insert(0,'benchmarks/physics_library'); import engine_cost as e; print(e.cost.spread(22,300)['end'],sorted(e.took)[150])"; runs=[]
    for _ in range(7): one=json.loads(subprocess.run([str(program),'22','10000'],capture_output=True,text=True,check=True).stdout); runs.append(dict(one,engine_ms=float(subprocess.run([sys.executable,'-c',engine],cwd=HERE.parents[1],capture_output=True,text=True,check=True).stdout.split()[1])))
    middle=lambda v: sorted(v)[3]; shares=[r['whole_ms']/r['engine_ms'] for r in runs]; return dict({k:middle(r[k] for r in runs) for k in ('pose_ms','limb_mass_ms','spring_ms','whole_ms','pressed_ms','trapped_ms','halved_ms','engine_ms')},share_of_tick=middle(shares),shares=sorted(shares),same_end=len({r['end'] for r in runs})==1)


if __name__=='__main__':
    library,program=build(); rows=response(library); free=afloat(library); slight=afloat(library,.01); path=HERE/'results'/'limb_spring.json'
    def told(some): e=sorted(r['error'] for r in some); return dict(cases=len(e),median=e[len(e)//2],nine_in_ten=e[len(e)*9//10],worst=e[-1],within_15=sum(x<=.15 for x in e)/len(e)) if e else None
    fair=[r for r in rows if r['peak_m']<=.2]; groups={'all':fair,**{f'{k}={v}':[r for r in fair if r[k]==v] for k in ('limb','state','pose','mass','way') for v in dict.fromkeys(r[k] for r in rows)},'moved further than .2 m':[r for r in rows if r['peak_m']>.2]}
    moving={hertz:swinging(library,hertz) for hertz in (1.4,2.2)}       # running, sprinting
    def swung(some): near=[r for r in some if r['peak_m']<=.2]; return dict(told(near),relaxed=told([r for r in near if r['state']=='relaxed']),braced=told([r for r in near if r['state']=='braced']),**{w:{ms:dict(worst=max(r[w][ms] for r in near),within_15=sum(r[w][ms]<=.15 for r in near)/len(near)) for ms in (0,50,100)} for w in ('push','turn','turn_of_full')},not_finished=sum(not r['done'] for r in some),energy_most=max(r['energy_most'] for r in near),energy_left_after_half_a_second=max(r['energy_left'] for r in near),rows=some)
    cost=timed(program)
    out=dict(offset={k:told(v) for k,v in groups.items()},**{w:{ms:dict(median=float(np.median([r[w][ms] for r in fair])),nine_in_ten=float(np.quantile([r[w][ms] for r in fair],.9)),worst=max(r[w][ms] for r in fair),within_15=sum(r[w][ms]<=.15 for r in fair)/len(fair)) for ms in (0,50,100)} for w in ('push','turn')},afloat=dict(rows=free,**{how:{k:dict(median=float(np.median([r[how][k] for r in free])),worst=max(r[how][k] for r in free)) for k in ('speed','turning','offset')} for how in ('body_free','body_held')},worst_at_a_hundredth_of_the_blow={k:max(r['body_free'][k] for r in slight) for k in ('speed','turning','offset')}),stability=stability(library),tick_length=clock(library),swinging={hertz:swung(some) for hertz,some in moving.items()},cost=cost,
        same_twice=bool(all((ours(library,limb('arm',p,BODIES[1],'relaxed'),(1.,2.,3.))['off']==ours(library,limb('arm',p,BODIES[1],'relaxed'),(1.,2.,3.))['off']).all() for p in POSES)),rows=rows)
    short=lambda v: {k:short(x) for k,x in v.items()} if isinstance(v,dict) else [short(x) for x in v] if isinstance(v,(list,tuple)) else float(f'{v:.4g}') if isinstance(v,(float,np.floating)) else v; path.write_text(json.dumps(short(out)))
    for k,v in out['offset'].items(): print(f'{k:24}',v and {a:round(b,3) for a,b in v.items()})
    for k in ('push','turn','stability','tick_length','cost','same_twice'): print(k,json.dumps(out[k]))
    print('afloat',json.dumps({k:v for k,v in out['afloat'].items() if k!='rows'}))
    for hertz,x in out['swinging'].items(): print('swinging',hertz,json.dumps({k:v for k,v in x.items() if k!='rows'}))
