"""Counterfactuals: re-pose the SAME simulated states with one cause removed at a time. No engine file is edited."""
import inspect,math
from skel import *
from tests.swap import swap
SRC_LEG=inspect.getsource(B.connected_leg)
A_OLD="        pitch,roll=pitch+share*(given-pitch),roll*(1-share)\n"
assert A_OLD in SRC_LEG
def make(old,new,src=SRC_LEG):
    ns=dict(B.connected_leg.__globals__); exec(compile(src.replace(old,new),'variant','exec'),ns); return ns['connected_leg']
# A: the boot still wants its gait pitch, but the ankle joint limit is enforced (20 deg off the ground, 35 deg bearing weight)
LEG_A=make(A_OLD,"""        lean=-math.atan2(sum(a*b for a,b in zip(shin_axis,(foot_forward or forward)[:2])),shin_axis[2])
        most=math.radians(35 if end[2]-ground<ankle_height(height)+.06*height and WEIGHT else 20)
        given=max(lean-ANKLE_PLANTARFLEXION,min(lean+most,given))
"""+A_OLD)
LEG_A.__globals__['WEIGHT']=True
BASE_LEG,BASE_SP,BASE_BZ=pc.connected_leg,B.stance_pitch,None
def stance_heel(limit):
    """B: a planted heel also rises when the ankle runs out of dorsiflexion, not only when the leg runs out of length."""
    def f(hip,anchor,yaw,height,side,lift=0.,leg=None):
        p0=BASE_SP(hip,anchor,yaw,height,side,lift,leg)
        u,l=B.THIGH*height,B.SHIN*height; fw=(math.cos(yaw),math.sin(yaw),0.)
        def df(p):
            a=B.roll_ankle(anchor,yaw,p,height,side); a=(a[0],a[1],a[2]+lift); k,e=B.solve_limb(hip,a,fw,u,l,max_bend=B.KNEE_FLEXION)
            s=tuple(x-y for x,y in zip(k,e)); return p+math.atan2(s[0]*fw[0]+s[1]*fw[1],s[2])
        if df(p0)<=limit: return p0
        best=p0
        for i in range(1,61):
            p=p0-i*math.radians(1)
            if p<-B.HEEL_RISE: break
            best=p
            if df(p)<=limit: break
        return best
    return f
def leg_C(zones,neutral,side,forward,**k):
    """C: the knee opens over the boot, as far as the hip turns (45 deg), instead of over the pelvis."""
    if k.get('bend') is None and k.get('foot_forward') is not None and k.get('fallen') is None:
        f=k['foot_forward']; off=math.remainder(math.atan2(f[1],f[0])-math.atan2(forward[1],forward[0]),math.tau); off=max(-math.pi/4,min(math.pi/4,off)); a=math.atan2(forward[1],forward[0])+off
        k['bend']=(math.cos(a),math.sin(a),0.)
    return INNER[0](zones,neutral,side,forward,**k)
INNER=[BASE_LEG]
class using:
    def __init__(s,which): s.w=which
    def __enter__(s):
        INNER[0]=LEG_A if 'A' in s.w else BASE_LEG
        s.on=[swap(pc,connected_leg=leg_C if 'C' in s.w else INNER[0])]
        if 'B' in s.w: s.on.append(swap(B,stance_pitch=stance_heel(math.radians(30))))
        for x in s.on: x.__enter__()
    def __exit__(s,*a):
        for x in reversed(s.on): x.__exit__(*a)
def pose_series(name,who='a',which='',step=4,rows=None):
    rows=rows or cached(name)  # the engine's own movement, simulated before a variant is switched on
    out=[]
    with using(which):
        for i,(t,pl,b) in enumerate(rows):
            if i%step: continue
            p=pl[who]
            if p.dive or p.jump: continue
            zs=pc.body_zones(who,p,t,turned=False); J=skeleton(zs,p.height); g=p.gait
            low=min(z.centre[2]-z.radius for z in zs if z.zone.endswith('foot'))
            out.append(dict(t=t,ang=angles(J,p.facing),J=J,phase=g.phase,down=tuple(getattr(g,s).lift is None for s in('left','right')),low=low,facing=p.facing,pos=p.position))
    return out
