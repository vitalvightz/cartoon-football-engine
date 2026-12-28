"""The engine's 1.80 m, 76 kg body as an articulated one, for MuJoCo, RBDL (through biorbd) and Simbody (through OpenSim).

Lengths, masses and radii come from results/engine.json (the engine's own capsules and de Leva's shares), so a difference
between the two is one of mechanics, not of build. Nothing here copies a library's model file."""
import json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
ENGINE=json.loads((HERE/'results'/'engine.json').read_text())
B=ENGINE['body']; H,M=B['height'],B['mass']; ORIGIN=(20.,34.)
at=lambda name: (B[name][0]-ORIGIN[0],B[name][1]-ORIGIN[1],B[name][2])
less=lambda a,b: tuple(x-y for x,y in zip(a,b))
dist=lambda a,b: math.dist(a,b)

# N m/rad and what each comes from. Relaxed and braced are of the same joint in the same population where one study has both.
STIFFNESS=dict(
    shoulder=dict(relaxed=45.,braced=175.),     # horizontal ab/adduction, 0 and 16 N m of contraction: 45 -> 140 and 210 (15 adults, doi 10.1109/TBME.2021.3138398)
    elbow=dict(relaxed=10.,braced=40.),         # 7.7-13.4 at rest (Gomi & Osu 1998); 10-40 over postures (Mussa-Ivaldi 1985). The braced end is an ASSUMPTION: no direct co-contraction figure was found
    neck=dict(relaxed=10.,braced=14.7),         # means of flexion, extension and lateral bending, 8.3/10.3/11.5 and 12.9/13.5/17.7 (43 school footballers, doi 10.1016/j.jbiomech.2026.113703)
    trunk=dict(relaxed=253.,braced=785.),       # 253 +- 55 in light extension efforts (doi 10.1016/j.jbiomech.2004.09.014), 785 +- 580 by quick release (doi 10.1016/S0021-9290(00)00118-4): two methods, so the step between them is an ASSUMPTION
    hip=dict(relaxed=300.,braced=900.),knee=dict(relaxed=300.,braced=900.),ankle=dict(relaxed=300.,braced=900.))    # ASSUMED: a standing leg, only so that it stands
DAMPED=.3       # damping ratio of a joint: an ASSUMPTION within .1-.5; elbows are "always underdamped" (Bennett et al. 1992)


def segments():
    """[(name, parent, joint at, end at or None, axes, mass, centre, (across, along) inertia, stiffness of)]"""
    L=B['limbs']; shoulder,elbow,wrist,hip,knee,ankle,neck,head=map(at,('shoulder','elbow','wrist','hip','knee','ankle','neck','head_centre')); out=[]
    low,mid,top=B['trunk']; waist=(0.,0.,hip[2]+.10)      # the lower trunk turns with the hips, the rest at the waist
    slab=lambda t: (t[0]*M*(t[2]*H)**2,t[0]*M*(t[1]*H)**2)
    out.append(('pelvis',None,(0.,0.,hip[2]),waist,'',low[0]*M,(0.,0.,hip[2]+.04),slab(low),None))
    chest=(0.,0.,(mid[0]*1.14+top[0]*1.38)/(mid[0]+top[0])); both=(mid[0]+top[0])*M; a=slab(mid)[0]+slab(top)[0]+mid[0]*top[0]/(mid[0]+top[0])*M*.24**2
    out.append(('chest','pelvis',waist,neck,'xyz',both,chest,(a,slab(mid)[1]+slab(top)[1]),'trunk'))
    out.append(('head','chest',neck,None,'xyz',B['head']*M,head,(B['head']*M*(.303*.2429*H/1.741)**2,)*2,'neck'))
    for side,s in (('left',1),('right',-1)):
        flip=lambda p: (p[0],s*p[1],p[2])
        def limb(name,parent,a,b,share,down,across,along,axes,of): m,l=share*M,dist(a,b); out.append((f'{side}_{name}',parent,flip(a),flip(b),axes,m,flip(tuple(x+down*(y-x) for x,y in zip(a,b))),(m*(across*l)**2,m*(along*l)**2),of))
        limb('upper','chest',shoulder,elbow,*L['upper'],'xyz','shoulder')
        # The hand rides on the forearm: one lump at the wrist's far side.
        share,down,across,along=L['fore']; tip=tuple(w+.4*(w-e) for w,e in zip(wrist,elbow)); hand=tuple(w+.18*(w-e) for w,e in zip(wrist,elbow)); m,h=share*M,B['hand']*M; c=tuple(x+down*(y-x) for x,y in zip(elbow,wrist))
        both=tuple((m*p+h*q)/(m+h) for p,q in zip(c,hand)); l=dist(elbow,wrist)
        out.append((f'{side}_fore',f'{side}_upper',flip(elbow),flip(tip),'y',m+h,flip(both),(m*(across*l)**2+m*h/(m+h)*dist(c,hand)**2,m*(along*l)**2+1e-4),'elbow'))
        limb('thigh','pelvis',hip,knee,*L['thigh'],'xyz','hip'); limb('shin',f'{side}_thigh',knee,ankle,*L['shin'],'y','knee')
        out.append((f'{side}_foot',f'{side}_shin',flip(ankle),None,'xy',B['foot']*M,flip((ankle[0]+.06,ankle[1],.03)),(B['foot']*M*(.257*.258*H/1.741)**2,)*2,'ankle'))
    return out


AXES=dict(x=(1,0,0),y=(0,1,0),z=(0,0,1))
def frame(a,b):
    """Rotation whose z runs from a to b, as rows of columns."""
    z=[(y-x)/math.dist(a,b) for x,y in zip(a,b)]; x=(1.,0.,0.) if abs(z[0])<.9 else (0.,1.,0.); d=sum(p*q for p,q in zip(x,z)); x=[p-d*q for p,q in zip(x,z)]; n=math.hypot(*x); x=[p/n for p in x]
    y=[z[1]*x[2]-z[2]*x[1],z[2]*x[0]-z[0]*x[2],z[0]*x[1]-z[1]*x[0]]; return [[x[i],y[i],z[i]] for i in range(3)]

def tensor(seg):
    """Its inertia about its centre in world axes, standing."""
    _,_,a,b,_,_,_,(across,along),_=seg
    if b is None: return [[across if i==j else 0. for j in range(3)] for i in range(3)]
    R=frame(a,b); d=(across,across,along); return [[sum(R[i][k]*d[k]*R[j][k] for k in range(3)) for j in range(3)] for i in range(3)]


def beyond(name,segs):
    """Inertia about a joint of all it carries, for its damping and for one-joint models."""
    kids=[s for s in segs if s[1]==name]; me=next(s for s in segs if s[0]==name); return [me]+[k for c in kids for k in beyond(c[0],segs)]
def carried(name,segs,axis,where=None):
    pivot=where or next(s for s in segs if s[0]==name)[2]; n=AXES[axis]; total=0.
    for s in beyond(name,segs):
        r=less(s[6],pivot); I=tensor(s); total+=sum(n[i]*I[i][j]*n[j] for i in range(3) for j in range(3))+s[5]*(sum(c*c for c in r)-sum(a*b for a,b in zip(n,r))**2)
    return total


def mjcf(state='relaxed',free=True,damped=DAMPED,springs=True,floor=True,geoms=True,option='integrator="implicitfast" timestep="0.0005"',copies=1,places=((0.,0.),),scale=None,gravity=-9.81):
    segs=segments(); n3=lambda v: ' '.join(f'{x:.9g}' for x in v); scale=scale or {}
    def one(k):
        shift=(*places[k],0.)
        def node(seg):
            name,parent,a,b,axes,m,c,_,of=seg; up=next((s[2] for s in segs if s[0]==parent),(0.,0.,0.)); I=tensor(seg); pos=less(a,up) if parent else tuple(x+y for x,y in zip(a,shift))
            out=f'<body name="{name}{k}" pos="{n3(pos)}"><inertial pos="{n3(less(c,a))}" mass="{m:.9g}" fullinertia="{I[0][0]:.9g} {I[1][1]:.9g} {I[2][2]:.9g} {I[0][1]:.9g} {I[0][2]:.9g} {I[1][2]:.9g}"/>'
            if not parent and free: out+='<freejoint/>'
            for ax in axes:
                K=STIFFNESS[of][state]*scale.get(of,1.) if springs else 0.; D=2*damped*math.sqrt(K*carried(name,segs,ax))
                out+=f'<joint name="{name}_{ax}{k}" type="hinge" axis="{n3(AXES[ax])}" stiffness="{K:.9g}" damping="{D:.9g}"/>'
            r=B['radii']; radius=dict(upper=r['upper'],fore=r['fore'],thigh=r['thigh'],shin=r['shin']).get(name.split('_')[-1])
            if geoms:
                if radius: out+=f'<geom type="capsule" size="{radius:.4g}" fromto="0 0 0 {n3(less(b,a))}" mass="0"/>'
                elif name=='head': out+=f'<geom type="sphere" size="{B["head_radius"]:.4g}" pos="{n3(less(c,a))}" mass="0"/>'
                elif name.endswith('foot'): out+=f'<geom type="box" size=".12 .04 .025" pos=".06 0 {.025-a[2]:.5g}" mass="0" friction=".97 .005 .0001"/>'
                else: out+=f'<geom type="capsule" size="{r["chest"]:.4g}" fromto="0 -.07 {c[2]-a[2]:.5g} 0 .07 {c[2]-a[2]:.5g}" mass="0"/>'
            return out+''.join(node(s) for s in segs if s[1]==name)+'</body>'
        return node(segs[0])
    ground='<geom type="plane" size="60 60 1" friction=".97 .005 .0001"/>' if floor else ''
    joined=''.join(f'<exclude body1="{s[1]}{k}" body2="{s[0]}{k}"/>' for k in range(copies) for s in segs if s[1])+''.join(f'<exclude body1="pelvis{k}" body2="{s}_{p}{k}"/><exclude body1="chest{k}" body2="{s}_fore{k}"/><exclude body1="left_thigh{k}" body2="right_thigh{k}"/>' for k in range(copies) for s in ('left','right') for p in ('upper','fore') if geoms)
    return f'<mujoco><compiler angle="radian"/><option {option} gravity="0 0 {gravity}"/><size memory="200M"/><worldbody>{ground}{"".join(one(k) for k in range(copies))}</worldbody><contact>{joined}</contact></mujoco>'


def biomod():
    """The same with its pelvis nailed down, for RBDL (biorbd's text format)."""
    segs=segments(); out='version 4\n\n'
    for s in segs:
        name,parent,a,_,axes,m,c,_,_=s; up=next((p[2] for p in segs if p[0]==parent),(0.,0.,0.)); t=less(a,up)
        out+=f'segment {name}\n'+(f' parent {parent}\n' if parent else '')+f' rtinmatrix 0\n rt 0 0 0 xyz {t[0]:.12g} {t[1]:.12g} {t[2]:.12g}\n'
        if axes: out+=f' rotations {axes}\n'
        I=tensor(s); com=less(c,a); out+=f' mass {m:.12g}\n com {com[0]:.12g} {com[1]:.12g} {com[2]:.12g}\n inertia\n'+''.join('  '+' '.join(f'{x:.12g}' for x in row)+'\n' for row in I)+'endsegment\n\n'
    return out
