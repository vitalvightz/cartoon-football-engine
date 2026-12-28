"""A push made into a limb's movement: limb_spring.cpp's contact held against MuJoCo's jointed limb under the same contact law       -> results/limb_contact.json

    python benchmarks/physics_library/limb_contact.py            (requirements.txt; about 80 s, nothing else running for the timing) and limb_contact.png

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
class Flesh(ctypes.Structure): _fields_=[('stiffness',ctypes.c_double),('damping',ctypes.c_double),('settled',ctypes.c_double),('allows',ctypes.c_double)]
def flesh(stiffness=2e4): return stiffness,stiffness*700/15000,.03,0.      # the trunk's damping to its stiffness (physics/constants.py)
HARD=(1e9,0.,.03,.02)       # as the engine moves limbs: out of all but the flesh's give
NONE=((0,0,0),(0,0,0),0,0)


def ours(library,l,by,trunk=NONE,law=None,today=False,hz=HZ,ticks=None):
    given=l if isinstance(l,list) else [l]; bone=lambda b: L.Bone(b[0],V(*b[1]),b[2],b[3],V(*b[4])); ticks=ticks or TICKS*hz//HZ; out=np.zeros((ticks,12)); ball=lambda b: Presser(V(*b[0]),V(*b[1]),b[2],b[3])
    limbs=(L.Limb*len(given))(*(L.Limb(V(*x['root']),V(*x['middle']),V(*x['end']),V(*x['hinge']),bone(x['bones'][0]),bone(x['bones'][1]),*x['holds'],x['damped']) for x in given)); f=library.limb_contact_run
    f.argtypes=[ctypes.POINTER(L.Limb),ctypes.c_int,ctypes.c_double*2,Presser,Presser,ctypes.POINTER(Flesh),ctypes.c_int,ctypes.c_double,ctypes.c_int,ctypes.c_void_p]; f.restype=ctypes.c_int
    done=f(limbs,len(given),(ctypes.c_double*2)(*RADII),ball(by),ball(trunk),ctypes.byref(Flesh(*(law or flesh()))),int(today),1/hz,ticks,out.ctypes.data); lost=by[2]*(np.array(by[1])-out[:,3:6]); return dict(done=done==ticks,off=out[:,:3],lost=lost,push=out[:,6:9],deep=out[:,9],energy=out[:,10],force=out[:,11])


SWING=(35,15,1.4)       # a running arm: shoulder and elbow swing so far each way (degrees), so often a second. ASSUMED, as limb_spring.py has it
def swung(phase,state,lead=0,ticks=TICKS):
    """The arm of a runner, posed at each tick from ``lead`` ticks before."""
    a,b,hertz=SWING; return [L.limb('arm',(5+a*math.sin(2*math.pi*(phase+hertz*n/HZ)),0.,90+b*math.sin(2*math.pi*(phase+hertz*n/HZ))),(1.8,76.),state) for n in range(-lead,ticks)]


def theirs(l,by,trunk=NONE,law=None,ticks=TICKS,phase=None):
    """MuJoCo's limb, the ball and the contact between them stepped 32 times a tick. With a phase the arm swings by its own torques, its springs about the moving pose."""
    k,c,settled,_=law or flesh(); m,d,full,_=L.jointed(l,False,*([((0,1,0),(1,0,0),(0,0,1))] if phase is not None else [])); dt=1/HZ/FINE; m.opt.timestep=dt; still=d.qfrc_bias.copy(); lower,upper=m.body('lower').id,m.body('upper').id; long=np.linalg.norm(l['middle']-l['root']),l['end']-l['middle']; J=np.zeros((3,m.nv)); at,goes,mass,r=np.array(by[0],float),np.array(by[1],float),by[2],by[3]
    balls=[(None,r)]+([(np.array(trunk[0],float),trunk[3])] if trunk[3] else []); start=goes.copy(); had=np.zeros(3); rows=[]; deepest=most=0.
    if phase is not None:
        hold,damp=m.jnt_stiffness.copy(),m.dof_damping.copy(); m.jnt_stiffness[:]=0; m.dof_damping[:]=0; plan=mujoco.MjData(m); wide=np.radians(SWING[:2])*(-1,1); turn=2*math.pi*SWING[2]; began=math.sin(2*math.pi*phase)
        def means(step):
            t=2*math.pi*phase+turn*step*dt; plan.qpos[:]=0; plan.qvel[:]=0; plan.qacc[:]=0; plan.qpos[[0,3]]=wide*(math.sin(t)-began); plan.qvel[[0,3]]=wide*turn*math.cos(t); plan.qacc[[0,3]]=-wide*turn*turn*math.sin(t); mujoco.mj_inverse(m,plan); return plan
        means(0); d.qpos[:]=plan.qpos; d.qvel[:]=plan.qvel
    for step in range(ticks*FINE):
        if phase is not None: means(step); still=plan.qfrc_inverse-hold*(d.qpos-plan.qpos)-damp*(d.qvel-plan.qvel)
        mujoco.mj_forward(m,d); root,middle=d.xpos[upper].copy(),d.xpos[lower].copy(); end=middle+d.xmat[lower].reshape(3,3)@long[1]; d.qfrc_applied[:]=still; ends=root,middle,end; pushed=np.zeros(3); sum_=0.
        for where,radius in balls:
            centre=at if where is None else where
            for n,body in enumerate((upper,lower)):
                along=ends[n+1]-ends[n]; t=min(1.,max(0.,(centre-ends[n])@along/(along@along))); line=ends[n]+t*along-centre; far=math.sqrt(line@line); depth=RADII[n]+radius-far
                if depth<=0: continue
                normal=line/far; point=ends[n]+t*along; mujoco.mj_jac(m,d,J,None,point,body); closing=((goes if where is None else 0*goes)-J@d.qvel)@normal; force=max(0.,k*depth+c*min(1.,depth/settled)*closing)
                mujoco.mj_applyFT(m,d,force*normal,np.zeros(3),point,body,d.qfrc_applied)
                if where is None: pushed+=force*normal; sum_+=force; deepest=max(deepest,depth)
        mujoco.mj_step(m,d); goes=goes-dt/mass*pushed; at=at+dt*goes; had+=dt*pushed; most=max(most,sum_)
        if step%FINE==FINE-1:
            mujoco.mj_forward(m,d); mujoco.mj_subtreeVel(m,d); rows.append(np.concatenate((d.xpos[lower]+d.xmat[lower].reshape(3,3)@long[1]-l['end'],mass*(start-goes),had-m.body_subtreemass[upper]*d.subtree_linvel[upper])))
    rows=np.array(rows); return dict(off=rows[:,:3],lost=rows[:,3:6],push=rows[:,6:],deep=deepest,force=most)


def meeting(l,where,way,how,much):
    """The ball, and the trunk if there is one. where: upper arm, forearm or hand; way: what it is pushed towards."""
    ends=l['root'],l['middle'],l['end']; n,t=dict(upper=(0,.6),fore=(1,.5),hand=(1,.95))[where]; along=(ends[n+1]-ends[n])/np.linalg.norm(ends[n+1]-ends[n]); point=ends[n]+t*(ends[n+1]-ends[n]); to=np.array(way,float); to-=(to@along)*along; to/=np.linalg.norm(to)
    if how=='brush': speed,clips=much; r=.12; reach=r+RADII[n]; past=np.cross(along,to); lead=math.sqrt(reach**2-(reach-clips)**2)+.01; return (point-(reach-clips)*to-lead*past,speed*past,60.,r),NONE
    if how=='bump': r=.05; return (point-(r+RADII[n]+.01)*to,much*to,3.,r),NONE
    r=.12; broad,off=(.15,0.) if how=='pinned' else (1.,.03); return (point-(r+RADII[n]+.01)*to+off*np.cross(along,to),much*to,60.,r),(point+(broad+RADII[n]+.01)*to,(0,0,0),0.,broad)


HOW=dict(brush=[(v,e) for v in (1.,3.,6.) for e in (.05,.1)],bump=[2.,4.],pinned=[.5,1.],leaned=[.5,1.]); WAYS=dict(back=(-1,0,0),aside=(0,1,0)); POSES=('hanging','running','reaching')
CASES=[(pose,state,where,way,how,much) for pose,state,where,way in itertools.product(POSES,('relaxed','braced'),('upper','fore','hand'),WAYS) for how in HOW for much in HOW[how] if not (pose=='reaching' and way=='back')]       # (a reaching arm is not struck along itself)
CASES+=[(phase,state,where,way,how,much) for phase,state,where,way in itertools.product((0.,.25,.5,.75),('relaxed','braced'),('upper','fore','hand'),WAYS) for how,much in (('brush',(3.,.05)),('brush',(3.,.1)),('bump',2.))]      # in the middle of its swing


def held(a,b):
    """How far one of ours (a) is from the reference (b)."""
    peak=size(b['off']).max(); whole=max(size(b['lost']).max(),1e-9); met=int(np.argmax(size(b['lost'])>.01*whole)); at={ms:min(TICKS-1,met+round(ms*.24)) for ms in (50,100)}
    return dict(offset=float(np.sqrt(np.mean(size(a['off']-b['off'])**2))/peak),peak=float(size(a['off']).max()),deep=float(a['deep'].max()),force=float(a['force'].max()),energy=float(a['energy'].max()/a['energy'][0]),done=a['done'],**{w:{ms:float(size(a[w]-b[w])[n]/whole) for ms,n in at.items()} for w in ('lost','push')})


def case(c):
    library,_=L.build(); pose,state,where,way,how,much=c; swings=not isinstance(pose,str); l=swung(pose,state,ticks=1)[0] if swings else L.limb('arm',pose,(1.8,76.),state); by,trunk=meeting(l,where,WAYS[way],how,much); b=theirs(l,by,trunk,phase=pose if swings else None)
    if swings: idle=alone(state,pose); b['off']=b['off']-idle['off']; b['push']=b['push']-idle['push']; l=swung(pose,state,2,TICKS)
    return dict(zip(('pose','state','where','way','how','much'),c),swings=swings,peak_m=float(size(b['off']).max()),lost=float(size(b['lost']).max()),deep=float(b['deep']),force=float(b['force']),
        soft=held(ours(library,l,by,trunk),b),placed=held(ours(library,l,by,trunk,HARD),b),today=held(ours(library,l,by,trunk,HARD,True),b))
@functools.cache
def alone(state,phase): return theirs(swung(phase,state,ticks=1)[0],((9,9,9),(0,0,0),1.,.01),phase=phase)      # nothing near it


def rates(library=None):
    """Every still case again at other tick rates: the hardest push against the reference's, and energy."""
    library=library or L.build()[0]
    return {hz:[(a['force'].max(),float(a['energy'].max()/a['energy'][0])) for a in (ours(library,L.limb('arm',c[0],(1.8,76.),c[1]),*meeting(L.limb('arm',c[0],(1.8,76.),c[1]),c[2],WAYS[c[3]],c[4],c[5]),hz=hz) for c in CASES if isinstance(c[0],str))] for hz in (120,240,480,960)}


def overlap(l,ball):
    """How deep a ball is in the limb as posed."""
    ends=l['root'],l['middle'],l['end']; found=[-1.]
    for n in (0,1):
        along=ends[n+1]-ends[n]; t=min(1.,max(0.,(np.array(ball[0])-ends[n])@along/(along@along))); found.append(RADII[n]+ball[3]-float(np.linalg.norm(ends[n]+t*along-ball[0])))
    return max(found)


def stability(library=None,cases=3000):
    """Limbs, flesh, balls, speeds and clocks of every kind, half of them with the trunk behind, none touching anything at the start (what is pressed in already has energy to give)."""
    library=library or L.build()[0]; rng=np.random.default_rng(1); out={f'{a}_{b}':dict(cases=0,failed=0,over_1_percent=0,largest_energy_rise=0.) for a in ('at_120_240','at_other_rates') for b in ('one_ball','two')}; done=0
    while done<cases:
        l=L.limb('arm',str(rng.choice(POSES)),(1.8,76.),'relaxed',damped=rng.uniform(0,1)); light=10**rng.uniform(-1.5,.3); l['holds']=(10**rng.uniform(1.6,4),10**rng.uniform(1.2,4))
        for b in l['bones']: b[0]*=light; b[2]*=light; b[3]*=light
        way=rng.normal(size=3); two=rng.random()<.5; by,trunk=meeting(l,str(rng.choice(('upper','fore','hand'))),way,'leaned' if two else 'bump',rng.uniform(.2,10)); by=(by[0],by[1],10**rng.uniform(0,2),by[3]); law,hz=flesh(10**rng.uniform(3,6)),int(rng.choice((30,60,120,240,480,960)))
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


def told(rows,form):
    near=[r for r in rows if r['peak_m']<=.2]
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


if __name__=='__main__':
    library,program=L.build(); (HERE/'results').mkdir(exist_ok=True)
    with multiprocessing.Pool(4) as pool: other=[pool.apply_async(f) for f in (rates,stability,softness)]; rows=[r for r in pool.map(case,CASES,chunksize=6) if r['lost']>.2]; by_rate,steady,soft=(o.get() for o in other)       # a swinging arm may be gone before the ball is there
    still=[r for r in rows if not r['swings']]; fair=[r for r in rows if r['how']!='pinned']; groups={'all but pinned':fair,'everything':rows,**{how:[r for r in still if r['how']==how] for how in HOW},'in a running swing':[r for r in rows if r['swings']],**{s:[r for r in fair if r['state']==s] for s in ('relaxed','braced')},'hand moves under 10 cm':[r for r in fair if r['peak_m']<=.1],'hand moves 10-20 cm':[r for r in fair if .1<r['peak_m']<=.2]}
    out={form:{k:told(v,form) for k,v in groups.items()} for form in ('soft','placed')}; out['today']={k:v and v['offset'] for k,v in ((k,told(v,'today')) for k,v in groups.items())}        # (its pushes come from elsewhere, push_apart: not judged here)
    first=np.array([r['force'] for r in still]); out['rates']={hz:dict(peak_force_typical=round(float(np.median([a[0]/b for a,b in zip(v,first)])),3),peak_force_from_to=[round(float(np.quantile([a[0]/b for a,b in zip(v,first)],q)),3) for q in (.05,.95)],energy_most=round(max(a[1] for a in v),5)) for hz,v in by_rate.items()} if len(first)==sum(isinstance(c[0],str) for c in CASES) else None
    out['stability']=steady; out['softness']=soft; cost=L.timed(program); half=lambda k: cost[k]/2/cost['engine_ms']         # the arms are half the limbs
    out['cost']=dict(cost,arms_pressed_share=half('pressed_ms'),arms_trapped_share=half('trapped_ms'),and_legs_on_springs_share=half('pressed_ms')+half('whole_ms')); short=lambda v: {k:short(x) for k,x in v.items()} if isinstance(v,dict) else [short(x) for x in v] if isinstance(v,(list,tuple)) else float(f'{v:.4g}') if isinstance(v,(float,np.floating)) else v
    figure(library); out['rows']=rows; (HERE/'results'/'limb_contact.json').write_text(json.dumps(short(out)))
    for form in ('soft','placed','today'):
        for k,v in out[form].items(): print(form,k,json.dumps(v))
    for k in ('rates','stability','softness','cost'): print(k,json.dumps(out[k]))
