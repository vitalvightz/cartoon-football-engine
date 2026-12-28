"""What 22 of the engine's bodies cost in outside libraries at 240 Hz, run and timed on this machine, and whether they end the same twice.

    python benchmarks/physics_library/runtime_cost.py [jolt=PATH] [springs=PATH] [part of a case's name ...]      -> results/runtime.json

Wall time of the step alone, one thread unless named. Each case runs in its own process, one after another: nothing else should be running."""
import hashlib,json,math,statistics,subprocess,sys,time
from pathlib import Path
from reference_body import B,HERE,M,STIFFNESS,mjcf,segments
HZ=240; TICKS=720


def radius(name): return B['radii'].get(name.split('_')[-1],B['head_radius'] if name=='head' else B['radii']['chest'] if name in ('pelvis','chest') else .04)
def capsule(seg):
    """Where its capsule runs, kept clear of the ground."""
    name,_,a,b,*_=seg; c=seg[6]
    if name in ('pelvis','chest'): return (0.,-.07,c[2]),(0.,.07,c[2])
    return (a,b) if b else (c,c)


def body_text():
    """The body as jolt_ragdolls.cpp reads it."""
    segs=segments(); names=[s[0] for s in segs]; out=[str(len(segs))]
    for s in segs: name,parent,a,_,axes,m,c,_,of=s; p,q=capsule(s); out.append(' '.join(map(str,(name,names.index(parent) if parent else -1,len(axes),*a,*p,*q,radius(name),m,*c,STIFFNESS[of]['relaxed'] if of else 0))))
    return '\n'.join(out)+'\n'


def place(k,paired): return (6.*(k//2%4),6.*(k//2//4)+.55*(k%2)) if paired else (6.*(k%5),6.*(k//5))      # as jolt_ragdolls.cpp has them


def timed(step,shove,end,ticks=TICKS):
    took=[]
    for n in range(ticks):
        if n%60==30: shove()
        began=time.perf_counter(); step(); took.append((time.perf_counter()-began)*1e3)
    values=end(); return dict(ticks=ticks,mean_ms=statistics.mean(took),median_ms=statistics.median(took),p99_ms=sorted(took)[ticks*99//100],finite=all(map(math.isfinite,values)),end=hashlib.sha256(repr(values).encode()).hexdigest()[:16])


def in_mujoco(paired):
    import mujoco
    m=mujoco.MjModel.from_xml_string(mjcf('relaxed',copies=22,places=[place(k,paired) for k in range(22)],option=f'integrator="implicitfast" timestep="{1/HZ}"')); d=mujoco.MjData(m); chest=[mujoco.mj_name2id(m,mujoco.mjtObj.mjOBJ_BODY,f'chest{k}') for k in range(22)]
    if paired: d.qvel[[m.body_dofadr[m.body_parentid[i]]+1 for i in chest]]=[-1. if k%2 else 1. for k in range(22)]
    def shove():
        for k,i in enumerate(chest): v=d.qvel[m.body_dofadr[m.body_parentid[i]]:]; v[1]+=(-.4 if k%2 else .4)
    return dict(timed(lambda: mujoco.mj_step(m,d),shove,lambda: d.qpos.tolist()),freedoms=int(m.nv))


def in_rapier(paired,reduced):
    import rapier3d as r
    w=r.PhysicsWorld(); w.integration_parameters.dt=1/HZ; w.gravity=r.Vec3(0,0,-9.81); w.auto_update_query=False
    ground=w.add_body(r.RigidBody.fixed()); w.add_collider(r.Collider.cuboid(60,60,1).translation(r.Vec3(0,0,-1)).friction(.97),ground); chests,all_=[],[]
    for k in range(22):
        dx,dy=place(k,paired); made={}; start={}
        for s in segments():
            name,parent,a,_,axes,m,c,_,of=s; p,q=capsule(s); mid=tuple((x+y)/2 for x,y in zip(p,q)); start[name]=mid; one=r.RigidBody.dynamic().translation(r.Vec3(mid[0]+dx,mid[1]+dy,mid[2])).can_sleep(False)
            if paired: one=one.linvel(r.Vec3(0,-1. if k%2 else 1.,0))
            here=w.add_body(one); made[name]=here; all_.append(here); less=lambda u,v: r.Vec3(*(x-y for x,y in zip(u,v)))
            shape=r.Collider.capsule_from_endpoints(less(p,mid),less(q,mid),radius(name)) if math.dist(p,q)>1e-3 else r.Collider.ball(radius(name))
            group=r.InteractionGroups(r.Group(1<<(k+1)),r.Group((0xffffffff^(1<<(k+1))))); w.add_collider(shape.mass(m).friction(.97).collision_groups(group),here)       # a body does not meet itself
            if name=='chest': chests.append(here)
            if not parent: continue
            K=STIFFNESS[of]['relaxed']; anchor=lambda j: j.local_anchor1(less(a,start[parent])).local_anchor2(less(a,mid)).contacts_enabled(False)
            if len(axes)==1: j=anchor(r.RevoluteJointBuilder(r.Vec3(0,1,0))).motor_position(0.,K,.06*K)
            else:
                j=anchor(r.SphericalJointBuilder())
                for ax in (r.JointAxis.ANG_X,r.JointAxis.ANG_Y,r.JointAxis.ANG_Z): j=j.motor_position(ax,0.,K,.06*K)
            (w.multibody_joints if reduced else w.impulse_joints).insert(made[parent],here,j.build(),True)
    def shove():
        for k,h in enumerate(chests): w.rigid_bodies[h].apply_impulse(r.Vec3(20. if k%3 else -20.,-30. if k%2 else 30.,0),True)
    return timed(w.step,shove,lambda: [float(x) for h in all_ for v in (w.rigid_bodies[h].translation,) for x in (v.x,v.y,v.z)])


def in_rbdl():
    """Joint accelerations alone (no contact, no floor), 22 times over, through biorbd's Python: an upper bound on RBDL's own."""
    import biorbd,numpy as np,tempfile
    from reference_body import biomod
    path=Path(tempfile.mkdtemp())/'b.bioMod'; path.write_text(biomod()); r=biorbd.Model(str(path)); n=r.nbQ(); q=np.zeros((22,n)); v=np.zeros((22,n)); zero=np.zeros(n)
    def step():
        for k in range(22): v[k]+=r.ForwardDynamics(q[k],v[k],zero-30*q[k]-3*v[k]).to_array()/HZ; q[k]+=v[k]/HZ
    def shove(): v[:]+=.2
    return dict(timed(step,shove,lambda: q.ravel().tolist(),240),freedoms=n*22)


CASES={'mujoco apart':lambda: in_mujoco(False),'mujoco pressed':lambda: in_mujoco(True),**{f'rapier {how} {where}':(lambda p,f: lambda: in_rapier(p,f))(where=='pressed',how=='reduced') for how in ('impulse','reduced') for where in ('apart','pressed')},'rbdl dynamics alone':in_rbdl}

if __name__=='__main__':
    if sys.argv[1:2]==['--case']: print(json.dumps(CASES[sys.argv[2]]())); sys.exit()
    path=HERE/'results'/'runtime.json'; found=json.loads(path.read_text()) if path.exists() else {}; given=dict(a.split('=',1) for a in sys.argv[1:] if '=' in a); only=[a for a in sys.argv[1:] if '=' not in a]
    jobs={name:([sys.executable,__file__,'--case',name],None) for name in CASES}
    if 'jolt' in given: jobs.update({f"jolt {where} {threads} thread{'s'*(threads>1)}":([given['jolt'],'22',str(int(where=='pressed')),'1200',str(threads)],body_text()) for where in ('apart','pressed') for threads in (1,4)})
    if 'springs' in given: jobs['springs']=([given['springs'],'22','50000'],None)
    for name,(command,text) in jobs.items():
        if only and not any(o in name for o in only): continue
        runs=[]
        for _ in range(2):
            got=subprocess.run(command,input=text,capture_output=True,text=True)
            if got.returncode: found[name]=dict(failed=(got.stderr.strip().splitlines() or [str(got.returncode)])[-1][:300]); break
            runs.append(json.loads(got.stdout))
        else: found[name]=dict(min(runs,key=lambda x: x['median_ms']),same_end=runs[0]['end']==runs[1]['end']) if name!='springs' else runs[-1]
        print(name,{k:v if not isinstance(v,float) else round(v,3) for k,v in found[name].items()},flush=True); path.write_text(json.dumps(found))
