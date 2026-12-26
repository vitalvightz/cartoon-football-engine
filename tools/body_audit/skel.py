"""Read the skeleton from the engine's collision parts, and joint angles from it. Read-only."""
import sys,math,os,pickle
import numpy as np
from myscenes import *
import body as B
D=math.degrees; V=np.array
def unit(v): n=np.linalg.norm(v); return v/n if n>1e-12 else v
def kabsch(P,Q):
    a,b=P.mean(0),Q.mean(0); H=(P-a).T@(Q-b); U,_,Vt=np.linalg.svd(H); d=np.sign(np.linalg.det(Vt.T@U.T)); R=Vt.T@np.diag([1,1,d])@U.T
    return R,b-R@a
def boot_ends(h,s):
    """[(centre, radius, is_toe)] of both ends of each part of a boot, in the foot frame."""
    return [(V(e),r,toe or stud) for *two,r,toe,stud in B.boot_parts(h,s) for e in two]
def toe_axis(h,s):
    """(a point, the way) of the line the toes turn about: through the roots of the big and little ones, to the foot's own left."""
    big,little=(V(row[1]) for row in B.boot_parts(h,s)[2:4]); return little,unit(big-little)*math.copysign(1,big[1]-little[1])
def skeleton(zs,h):
    by={}
    for z in zs: by.setdefault(z.zone,[]).append(V(z.centre))
    J={}; ends=lambda name: [V(pc.on_bone(next(z for z in zs if z.zone==name),e)) for e in (1.,-1.)]
    for s in ('left','right'):
        J[s,'knee'],J[s,'ankle']=ends(s+'_shin'); J[s,'hip'],_=ends(s+'_thigh')
        J[s,'shoulder'],J[s,'elbow'],J[s,'wrist']=(V(q) for q in B.arm_joints(zs,s))
        F=[V(pc.on_bone(z,e)) for z in zs if z.zone==s+'_foot' for e in (1.,-1.)]; J[s,'feet']=F; boot=boot_ends(h,s)
        if len(F)==len(boot):
            rows=V([e for e,_,_ in boot]); idx=[i for i,e in enumerate(boot) if not e[2]]; tip=4; R,t=kabsch(rows[idx],V([F[i] for i in idx])); J[s,'R']=R; J[s,'ankleF']=t
            local=R.T@(F[tip]-t); p,ax=toe_axis(h,s); u=rows[tip]-p; v=local-p; u-=ax*(u@ax); v-=ax*(v@ax); J[s,'toe']=math.atan2(np.cross(u,v)@ax,u@v)*-1
    T=by['torso']; C=by['chest']; J['torso']=T; J['chest']=C; J['head']=by['head'][0]
    J['pelvis']=(J['left','hip']+J['right','hip'])/2; J['neck']=(J['left','shoulder']+J['right','shoulder'])/2
    return J
def angles(J,f):
    """Joint angles, degrees. f: facing. J in the body's upright frame (body_zones(turned=False))."""
    F=V((math.cos(f),math.sin(f),0.)); Lf=V((-math.sin(f),math.cos(f),0.)); U=V((0.,0.,1.)); out={}
    up=unit(J['chest'][1]-J['torso'][0]); out['trunk_fwd']=D(math.atan2(up@F,up@U)); out['trunk_left']=D(math.atan2(up@Lf,up@U))
    sh=J['left','shoulder']-J['right','shoulder']; out['trunk_yaw']=D(math.atan2(-(sh@F),sh@Lf))
    for s,sg in (('left',1),('right',-1)):
        th=J[s,'knee']-J[s,'hip']; sk=J[s,'ankle']-J[s,'knee']; t,k=unit(th),unit(sk)
        out[s,'hip_flex']=D(math.atan2(th@F,-th@U)); out[s,'hip_abd']=D(math.asin(max(-1,min(1,sg*(t@Lf))))); out[s,'knee']=D(math.acos(max(-1,min(1,t@k))))
        n=np.cross(t,k); # knee hinge axis, body-left when the knee bends the human way
        if np.linalg.norm(n)<math.sin(math.radians(4)): n=np.cross(F,-t) if 0 else Lf-t*(Lf@t)
        ax=unit(n); 
        pass
        S=-k; ML=unit(ax-S*(ax@S)); AN=np.cross(ML,S)     # shank frame: anterior, left, up
        # implied hip axial rotation: hinge axis against pelvis left, about the thigh
        l0=unit(Lf-t*(Lf@t)); a0=np.cross(l0,-t); out[s,'hip_rot']=D(math.atan2(ax@a0,ax@l0))*-sg   # + external
        if (s,'R') in J:
            R=J[s,'R']; x,y=R[:,0],R[:,1]
            out[s,'df']=D(math.asin(max(-1,min(1,x@S)))); out[s,'foot_ext']=sg*D(math.atan2(x@ML,x@AN)); out[s,'inv']=-sg*D(math.asin(max(-1,min(1,y@S)))); out[s,'toe']=D(J[s,'toe']); out[s,'pitch']=D(math.asin(max(-1,min(1,x[2])))); out[s,'gap']=np.linalg.norm(J[s,'ankle']-J[s,'ankleF'])*1000
            out[s,'foot_yaw_body']=sg*D(math.remainder(math.atan2(x[1],x[0])-f,math.tau))
        ua=J[s,'elbow']-J[s,'shoulder']; fa=J[s,'wrist']-J[s,'elbow']
        # shoulder in the trunk's frame
        tf=unit(F-up*(F@up)); tl=np.cross(up,tf)
        out[s,'sh_flex']=D(math.atan2(ua@tf,-ua@up)); out[s,'sh_abd']=D(math.asin(max(-1,min(1,sg*(unit(ua)@tl))))); out[s,'elbow']=D(math.acos(max(-1,min(1,unit(ua)@unit(fa)))))
        out[s,'thigh_len']=np.linalg.norm(th); out[s,'shin_len']=np.linalg.norm(sk); out[s,'ua_len']=np.linalg.norm(ua); out[s,'fa_len']=np.linalg.norm(fa)
    return out
# de Leva (1996) male: mass fraction, COM from proximal end, sagittal radius of gyration (of segment length)
SEG=dict(head=(.0694,),trunk=(.4346,),upper=(.0271,.5772,.285),fore=(.0162,.4574,.276),hand=(.0061,),thigh=(.1416,.4095,.329),shank=(.0433,.4459,.255),foot=(.0137,))
def masses(J):
    """[(mass share, centre)] on the implied skeleton; trunk centre by de Leva at 44.9% from hips... (his 0.4486 from cervicale/ mid-hip)."""
    m=[(.0694,J['head']),(.4346,J['pelvis']+(J['neck']-J['pelvis'])*.53)]
    for s in ('left','right'):
        mix=lambda a,b,w:J[s,a]+(J[s,b]-J[s,a])*w
        m+=[(.0271,mix('shoulder','elbow',.5772)),(.0162+.0061,mix('elbow','wrist',.60)),(.1416,mix('hip','knee',.4095)),(.0433,mix('knee','ankle',.4459)),(.0137,np.mean(J[s,'feet'],0))]
    return m
def com(J):
    m=masses(J); M=sum(a for a,_ in m); return sum(a*c for a,c in m)/M
def series(name,who='a',step=2):
    f=f'{CACHE}/skel/{name}_{who}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    out=[]
    for i,(t,pl,b) in enumerate(cached(name)):
        if i%step: continue
        p=pl[who]; Ju=skeleton(pc.body_zones(who,p,t,turned=False),p.height); Jw=skeleton(pc.body_zones(who,p,t),p.height) if p.dive else Ju
        g=p.gait
        out.append(dict(t=t,ang=angles(Ju,p.facing),J=Jw,com=com(Jw),pos=p.position,vel=p.state[2:],facing=p.facing,lift=tuple(getattr(g,s).lift is None for s in ('left','right')),rise=g.rise,dive=p.dive is not None,jump=p.jump is not None and p.jump.launched_at<=t<p.jump.landing_at,h=p.height,ctl=p.control is not None and p.control.ready_at<=t<p.control.end_at))
    save(out,f); return out
def _go(a):
    try: return a,len(series(*a))
    except Exception as e:
        import traceback; return a,traceback.format_exc()[-300:]
if __name__=='__main__':
    from multiprocessing import Pool
    two=[k for k in ALL if k in SCN and not k.startswith('lone')]
    jobs=[(k,'a') for k in ALL]+[(k,'b') for k in two]
    with Pool(4) as p:
        for r in p.imap_unordered(_go,jobs):
            if not isinstance(r[1],int): print(*r)
