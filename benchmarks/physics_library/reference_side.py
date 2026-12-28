"""The same body, blows and starts as engine_side.py, in outside libraries and in the small models that could stand in for them.

    python benchmarks/physics_library/reference_side.py [experiment ...]      -> results/reference.json

Needs its own environment (requirements.txt), never the engine's. A library here is only as good as the joint numbers
it is given: reference_body.py says which are measured and which assumed."""
import json,math,os,sys,tempfile,time
from pathlib import Path
import mujoco,numpy as np
from reference_body import AXES,B,DAMPED,H,HERE,M,STIFFNESS,at,beyond,biomod,carried,less,mjcf,segments
HZ=240; STATES=('relaxed','braced'); FINE='integrator="implicitfast" timestep="0.0005"'; EVERY=round(1/HZ/.0005)


def model(state='relaxed',**k): m=mujoco.MjModel.from_xml_string(mjcf(state,**k)); return m,mujoco.MjData(m)
def body(m,name): return mujoco.mj_name2id(m,mujoco.mjtObj.mjOBJ_BODY,name+'0')
def dof(m,name): return m.joint(name+'0').dofadr[0]


def agreement(trials=50):
    """Forward dynamics of 26 joints from the same random states: MuJoCo, RBDL and Simbody."""
    import biorbd,opensim as osim
    m,d=model(free=False,springs=False,floor=False,geoms=False); path=Path(tempfile.mkdtemp())/'body.bioMod'; path.write_text(biomod()); r=biorbd.Model(str(path)); segs=segments(); vec=lambda v: osim.Vec3(*map(float,v)); zero=osim.Vec3(0)
    s=osim.Model(); s.setGravity(osim.Vec3(0,0,-9.81)); made={}; order=[]
    from reference_body import tensor
    for name,parent,a,_,axes,mass,c,_,_ in segs:
        I=tensor(next(x for x in segs if x[0]==name)); one=osim.Body(name,mass,vec(less(c,a)),osim.Inertia(I[0][0],I[1][1],I[2][2],I[0][1],I[0][2],I[1][2])); s.addBody(one); made[name]=one
        up=next((x[2] for x in segs if x[0]==parent),(0.,0.,0.)); frm=made[parent] if parent else s.getGround(); here=vec(less(a,up)); kind=dict(xyz=osim.GimbalJoint,xy=osim.UniversalJoint).get(axes)
        if not axes: j=osim.WeldJoint(name+'_j',frm,here,zero,one,zero,zero)
        elif kind: j=kind(name+'_j',frm,here,zero,one,zero,zero)
        else: tilt=osim.Vec3(-math.pi/2,0,0); j=osim.PinJoint(name+'_j',frm,here,tilt,one,zero,tilt)
        s.addJoint(j); order+=[(name+'_j',i) for i in range(len(axes))]
    st=s.initSystem(); coords=[s.getJointSet().get(n) for n,_ in order]; coords=[(j.getCoordinate() if j.numCoordinates()==1 else osim.Joint.get_coordinates(j,i)) for j,(_,i) in zip(coords,order)]
    here=[dof(m,f'{n}_{ax}') for n,_,_,_,axes,*_ in segs for ax in axes]      # MuJoCo counts joints limb by limb, the others in the order they were made
    rng=np.random.default_rng(1); worst=dict(rbdl=0.,simbody=0.); biggest=0.
    for _ in range(trials):
        q,v,tau=rng.uniform(-.6,.6,m.nq),rng.uniform(-6,6,m.nv),rng.uniform(-30,30,m.nv); d.qpos[here],d.qvel[here],d.qfrc_applied[here]=q,v,tau; mujoco.mj_forward(m,d); mine=d.qacc[here].copy(); biggest=max(biggest,abs(mine).max())
        worst['rbdl']=max(worst['rbdl'],abs(r.ForwardDynamics(q,v,tau).to_array()-mine).max()/abs(mine).max())
        for c,x,w in zip(coords,q,v): c.setValue(st,float(x),False); c.setSpeedValue(st,float(w))
        d.qfrc_applied[:]=0; mujoco.mj_forward(m,d); s.realizeAcceleration(st)      # (Simbody without joint torques: they need actuators there)
        got=np.array([c.getAccelerationValue(st) for c in coords]); worst['simbody']=max(worst['simbody'],abs(got-d.qacc[here]).max()/abs(d.qacc).max())
    return dict(joints=int(m.nv),trials=trials,largest_relative_difference=worst,largest_acceleration=float(biggest))


def arm(state,blow=None,offset=None,damped=DAMPED,seconds=1.):
    """The left arm on a chest that does not move: a hand let go from out of place, or struck at the wrist (N s)."""
    m,d=model(state,free=False,floor=False,damped=damped,geoms=False); keep=[m.joint(f'left_{n}0').dofadr[0] for n in ('upper_x','upper_y','upper_z','fore_y')]
    m.dof_armature[[i for i in range(m.nv) if i not in keep]]=1e6; mujoco.mj_forward(m,d); hold=d.qfrc_bias.copy(); d.qfrc_applied[:]=hold      # tone holds the pose
    hand=body(m,'left_fore'); tip=np.array(at('wrist')); rel=tip-np.array(at('elbow')); where=lambda: d.xpos[hand]+d.xmat[hand].reshape(3,3)@rel; J=np.zeros((3,m.nv)); mujoco.mj_jac(m,d,J,None,where(),hand)
    full=np.zeros((m.nv,m.nv)); mujoco.mj_fullM(m,full,d.qM) if not hasattr(d,'M') else mujoco.mj_fullM(m,d,full); rest=where().copy(); mass=full[np.ix_(keep,keep)]; Jk=J[:,keep]
    K,D=np.diag([STIFFNESS['shoulder'][state]]*3+[STIFFNESS['elbow'][state]]),np.diag([float(np.atleast_1d(m.dof_damping[i])[0]) for i in keep])
    G=np.zeros((4,4))       # gravity's own pull back to hanging
    for j in range(4):
        d.qpos[:]=0; d.qpos[keep[j]]=1e-5; mujoco.mj_forward(m,d); G[:,j]=(d.qfrc_bias-hold)[keep]/1e-5
    d.qpos[:]=0; q0,v0=np.zeros(4),np.zeros(4)
    if offset: q0[0]=offset/(tip[2]-at('shoulder')[2])*-1
    if blow is not None: v0=np.linalg.solve(mass,Jk.T@np.array(blow,float))
    d.qpos[keep],d.qvel[keep]=q0,v0; track=[]
    for n in range(round(seconds*HZ)*EVERY):
        if n%EVERY==0: mujoco.mj_forward(m,d); track.append((where()-rest).tolist())
        mujoco.mj_step(m,d)
    K=K+(G+G.T)/2; dt=1/HZ
    def small(kind):
        q,v,out=q0.copy(),v0.copy(),[]; own=np.array([mass[i,i] for i in range(4)])
        if kind=='each_joint' and blow is not None: v=(Jk.T@np.array(blow,float))/own
        for _ in track:
            out.append((Jk@q).tolist())
            if kind=='coupled': v=np.linalg.solve(mass+dt*D+dt*dt*K,mass@v-dt*K@q); q=q+dt*v        # an implicit spring, as Jolt's SpringPart is for one axis
            else:       # each joint alone, exactly (what native/maths.hpp's settle does, but for any damping)
                for i in range(4):
                    w=math.sqrt(max(K[i,i],1e-9)/own[i]); z=min(.999,D[i,i]/(2*own[i]*w)); a=z*w; b=w*math.sqrt(1-z*z); e=math.exp(-a*dt); c,s=math.cos(b*dt),math.sin(b*dt)
                    q[i],v[i]=e*(q[i]*(c+a/b*s)+v[i]/b*s),e*(v[i]*(c-a/b*s)-q[i]*w*w/b*s)
        return out
    inv=np.linalg.inv; seen=lambda A: inv(Jk@inv(A)@Jk.T)      # what the hand alone feels of the arm behind it
    def of_hand(alone):
        """The hand's offset and its rate only, which is all the engine keeps of an arm (Player.aside): implicit, its three ways together or each alone."""
        A,C,S=(seen(x) for x in (mass,D,K)); A,C,S=((np.diag(np.diag(x)) for x in (A,C,S)) if alone else (A,C,S)); x=Jk@q0; u=inv(A)@np.array(blow,float) if blow is not None else np.zeros(3); out=[]
        for _ in track: out.append(x.tolist()); u=np.linalg.solve(A+dt*C+dt*dt*S,A@u-dt*S@x); x=x+dt*u
        return out
    peak=max(math.hypot(*p) for p in track)
    engine=[[c*math.exp(-n*dt/.15) for c in track[0]] for n in range(len(track))] if offset else None
    models=dict(each_joint=small('each_joint'),coupled=small('coupled'),hand_alone=of_hand(False),hand_each_way=of_hand(True),**({'engine_rule':engine} if engine else {})); far=[math.hypot(*p) for p in track]; still=next((n/HZ for n in range(len(far)) if max(far[n:])<.1*peak),None)
    return dict(state=state,hand=far,peak=peak,within_tenth_s=still,rms_error_of_peak={k:float(np.sqrt(np.mean(np.sum((np.array(v)-np.array(track))**2,axis=1))))/peak for k,v in models.items()},models={k:[math.hypot(*p) for p in v] for k,v in models.items()})


def arms(): return dict(let_go={s:arm(s,offset=.10) for s in STATES},struck={f'{way}':{s:arm(s,blow=b) for s in STATES} for way,b in dict(forward=(3.,0.,0.),outward=(0.,3.,0.)).items()},
    damping={z:{s:arm(s,offset=.10,damped=z)['within_tenth_s'] for s in STATES} for z in (.1,.3,.5,1.)})


def neck():
    """A short pull on the head of a held chest: what bracing the neck changes, beside what it did in people. With the head's weight, and
    without it: a stiffness fitted to a standing head may have its weight in it already."""
    out={}
    for how,gravity in (('weighed',-9.81),('weightless',0.)):
        for length in (.02,.05,.1):
            got={}
            for s in STATES:
                m,d=model(s,free=False,floor=False,geoms=False,gravity=gravity); i=dof(m,'head_x'); h=body(m,'head'); m.dof_armature[[k for k in range(m.nv) if k!=i]]=1e6; mujoco.mj_forward(m,d); d.qfrc_applied[:]=d.qfrc_bias; most=[0.,0.]
                for n in range(1000):
                    t=n*m.opt.timestep; d.xfrc_applied[h,1]=2.*math.pi/(2*length)*math.sin(math.pi*t/length) if t<length else 0.; mujoco.mj_step(m,d); most=[max(most[0],abs(d.qpos[i])),max(most[1],abs(d.qvel[i]))]
                got[s]=dict(turned_deg=math.degrees(most[0]),rate_dps=math.degrees(most[1]))
            out[f'{how} {length*1e3:g}ms']=dict(got,braced_changes={k:got['braced'][k]/got['relaxed'][k]-1 for k in ('turned_deg','rate_dps')})
    return out


def law(depth,speed): return 15e3*max(0.,depth+700/15e3*speed*min(1.,depth/.03))      # native/physics/contacts.cpp: push_apart


def barge(speed,state,striker=M,seconds=.35):
    """A 76 kg lump runs into the left shoulder of a standing body, with the engine's own law of contact between them."""
    rigid=state=='rigid'; m,d=model('braced' if rigid else state,scale={k:200. for k in STIFFNESS} if rigid else None); mujoco.mj_forward(m,d); chest,head,hips=(body(m,n) for n in ('chest','head','pelvis')); spot=np.array((0.,at('shoulder')[1]+.03,at('shoulder')[2]-.05))
    rel=spot-d.xpos[chest]; y,v=0.,-speed; track,force=[],[]; start={k:d.xipos[i].copy() for k,i in dict(chest=chest,head=head,hips=hips).items()}; J=np.zeros((3,m.nv)); dt=m.opt.timestep
    for n in range(round(seconds/dt)):
        point=d.xpos[chest]+d.xmat[chest].reshape(3,3)@rel; mujoco.mj_jac(m,d,J,None,point,chest); goes=float(J[1]@d.qvel); depth=(point[1]-spot[1])-y; f=law(depth,goes-v) if depth>0 else 0.
        d.qfrc_applied[:]=J.T@np.array((0.,-f,0.)); v+=f/striker*dt; y+=v*dt; force.append(f)
        if n%EVERY==0: track.append({k:float(start[k][1]-d.xipos[i][1]) for k,i in dict(chest=chest,head=head,hips=hips).items()})
        mujoco.mj_step(m,d)
    ends=next((n for n in range(20,len(force)) if force[n]==0. and not any(force[n:n+40])),len(force)); J100=sum(force[:round(.1/dt)])*dt; total=sum(force[:ends])*dt; quarter=round(.025/dt)
    return dict(speed=speed,state=state,peak_n=max(force),impulse_100ms=J100,impulse=total,contact_ms=ends*dt*1e3,felt_mass_kg=(lambda dv,j: j/dv if dv>1e-6 else None)(track and (track[6]['chest']-track[5]['chest'])*HZ,sum(force[:quarter])*dt),track={k:[t[k] for t in track[::6]] for k in ('chest','head','hips')},head_behind_most=max(t['chest']-t['head'] for t in track))


def barges(): return [barge(v,s) for v in (2.,4.,6.) for s in (*STATES,'rigid')]


def fall():
    """Pushed over as engine_side.py's fall is, with nothing but its joints' tone to hold it."""
    out={}
    for push in (90.,130.,170.):
        for s in STATES:
            m,d=model(s); hips,chest=body(m,'pelvis'),body(m,'chest'); down=None; quick=0.; path=[]
            for n in range(round(2./m.opt.timestep)):
                d.xfrc_applied[:]=0
                if n<20: d.xfrc_applied[chest,1]=push/(20*m.opt.timestep); d.xfrc_applied[chest,3]=-(1.35-d.xipos[chest][2])*push/(20*m.opt.timestep)
                mujoco.mj_step(m,d); path.append(float(d.xpos[hips][2])); quick=max(quick,(path[-2]-path[-1])/m.opt.timestep if n and down is None else 0.)
                if down is None and d.xpos[hips][2]<.25: down=n*m.opt.timestep
            out[f'{push:g}_{s}']=dict(down_s=down,hip_speed=float(quick),hips=path[::33])
    return out


def drift(seconds=10.):
    """Energy kept by an undamped swinging arm at the engine's 240 Hz (total energy's largest change, of its swing's)."""
    import biorbd; out={}
    head='<mujoco><option timestep="{}" integrator="{}"/><worldbody><body pos="0 0 2"><joint name="a" type="hinge" axis="0 1 0"/><inertial pos="0 0 -.17" mass="2.06" diaginertia=".02 .02 .002"/><body pos="0 0 -.34"><joint name="b" type="hinge" axis="0 1 0"/><inertial pos="0 0 -.15" mass="1.69" diaginertia=".015 .015 .001"/></body></body></worldbody></mujoco>'
    def energy(m,d): mujoco.mj_energyPos(m,d); mujoco.mj_energyVel(m,d); return float(d.energy[0]+d.energy[1])
    for name,rate in (('Euler',240),('Euler',480),('Euler',960),('Euler',3840),('implicitfast',240),('RK4',240)):
        m=mujoco.MjModel.from_xml_string(head.format(1/rate,name)); d=mujoco.MjData(m); d.qpos[:]=(1.2,.8); mujoco.mj_forward(m,d); e0=energy(m,d); rest=mujoco.MjData(m); mujoco.mj_forward(m,rest); scale=e0-energy(m,rest); worst=0.
        for _ in range(round(seconds*rate)): mujoco.mj_step(m,d); mujoco.mj_forward(m,d); worst=max(worst,abs(energy(m,d)-e0)/scale)
        out[f'mujoco_{name}_{rate}']=dict(worst=worst,end=(energy(m,d)-e0)/scale)
    text='version 4\nsegment u\n rtinmatrix 0\n rt 0 0 0 xyz 0 0 2\n rotations y\n mass 2.06\n com 0 0 -.17\n inertia\n .02 0 0\n 0 .02 0\n 0 0 .002\nendsegment\nsegment f\n parent u\n rtinmatrix 0\n rt 0 0 0 xyz 0 0 -.34\n rotations y\n mass 1.69\n com 0 0 -.15\n inertia\n .015 0 0\n 0 .015 0\n 0 0 .001\nendsegment\n'
    path=Path(tempfile.mkdtemp())/'arm.bioMod'; path.write_text(text); r=biorbd.Model(str(path)); q,v=np.array((1.2,.8)),np.zeros(2); worst=0.; m=mujoco.MjModel.from_xml_string(head.format(1/HZ,'Euler')); d=mujoco.MjData(m)
    def seen(): d.qpos[:],d.qvel[:]=q,v; mujoco.mj_forward(m,d); return energy(m,d)
    e0=seen()
    for _ in range(round(seconds*HZ)): v=v+r.ForwardDynamics(q,v,np.zeros(2)).to_array()/HZ; q=q+v/HZ; worst=max(worst,abs(seen()-e0)/scale)
    out['rbdl_semi_implicit']=dict(worst=worst,end=(seen()-e0)/scale); return out


def contact_laws(one=76.,other=50.,speed=3.7):
    """One blow (Seminati's 50 kg bag at 3.7 m/s), three laws of contact, at many rates: what each gives, and which still hold when the clock is coarse or the limb light."""
    def go(kind,rate,m1,m2,v,k=15e3,c=700.):
        dt=1/rate; x=0.; w=v; mass=m1*m2/(m1+m2); peak=j=0.; n=0
        while n<rate:
            n+=1; x+=w*dt
            if x<=0: break
            if kind=='engine': f=k*max(0.,x+c/k*w*min(1.,x/.03))
            elif kind=='implicit': cc=c*min(1.,x/.03); f=max(0.,(k*x+(cc+dt*k)*w)/(1+dt*(cc+dt*k)/mass))      # the same spring and damper, solved for the end of the tick (Catto 2011; Jolt's SpringPart)
            else: hk=k*1.6/.05**.5; f=max(0.,hk*x**1.5*(1+1.5*.45*w))       # Hunt & Crossley 1975
            w-=f/mass*dt; j+=f*dt; peak=max(peak,f)
        return dict(peak_n=peak,impulse_ns=j,contact_ms=n*dt*1e3,restitution=-w/v)
    rates=(60,120,240,480,960,7680); return dict(trunk={k:{r:go(k,r,one,other,speed) for r in rates} for k in ('engine','implicit','hunt_crossley')},
        limb={k:{r:go(k,r,2.3,76.,6.,c=700.) for r in rates} for k in ('engine','implicit')})


def myo():
    """MyoSuite's muscle-driven elbow: the stiffness its muscles alone give, slack to clenched, beside people's."""
    import myo_sim; path=Path(myo_sim.__file__).parent/'models'/'legacy'/'elbow'/'myoelbow_1dof6muscles.xml'; m=mujoco.MjModel.from_xml_path(str(path)); d=mujoco.MjData(m); j=next(i for i in range(m.njnt) if 'elbow' in m.joint(i).name); adr,q=m.jnt_dofadr[j],m.jnt_qposadr[j]; out={}
    def pull(angle,act): mujoco.mj_resetData(m,d); d.qpos[q]=angle; d.act[:]=act; mujoco.mj_forward(m,d); return float(d.qfrc_actuator[adr]+d.qfrc_passive[adr])
    for deg in (60,90):
        a=math.radians(deg); out[deg]={act:dict(stiffness=-(pull(a+.02,act)-pull(a-.02,act))/.04,net_torque=pull(a,act)) for act in (0.,.25,.5,1.)}
    return dict(muscles=[m.actuator(i).name for i in range(m.nu)],elbow=out)


def swing():
    """How well the engine's own arms could cancel its own legs' turning, were their swing only larger, smaller, earlier or later."""
    out={}
    for r in json.loads((HERE/'results'/'engine.json').read_text())['running']:
        arms,legs,trunk=(np.array(r['yaw'][k]) for k in ('arms','legs','trunk')); left=lambda s,k: float(np.abs(s*np.roll(arms,k)[60:-60]+(legs+trunk)[60:-60]).mean()); now=left(1.,0)
        size=min(np.arange(0,2.01,.05),key=lambda s: left(s,0)); both=min(((s,k) for s in np.arange(0,2.01,.05) for k in range(-48,49)),key=lambda x: left(*x))
        out[r['asked']]=dict(whole_now=now,legs_alone=left(0.,0),best_size=float(size),whole_at_best_size=left(size,0),best_size_and_shift=[float(both[0]),both[1]/HZ*1e3],whole_at_both=left(*both))
    return out


EXPERIMENTS=dict(swing=swing,agreement=agreement,arms=arms,neck=neck,barge=barges,fall=fall,drift=drift,contact_laws=contact_laws,myo=myo)
def one(name): began=time.perf_counter(); out=EXPERIMENTS[name](); return name,out,round(time.perf_counter()-began,1)

if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor,as_completed
    names=sys.argv[1:] or list(EXPERIMENTS); path=HERE/'results'/'reference.json'; found=json.loads(path.read_text()) if path.exists() else {}
    with ProcessPoolExecutor(3) as pool:
        for job in as_completed([pool.submit(one,n) for n in names]):
            try: name,out,took=job.result(); found[name]=out; print(name,took,'s',flush=True)
            except Exception as e: print('FAILED',type(e).__name__,str(e)[:300],flush=True)
    path.write_text(json.dumps(found))
