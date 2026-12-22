import sys as _sys; _sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))),__import__('os').path.dirname(__import__('os').path.abspath(__file__)),__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../viz']
# Stage 3 audit: scenarios, forces, energy, penetration, continuity.  aud.py [filters] [-o OUT.json]
import sys,os,math,json; sys.path.insert(0,os.getcwd()); sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from ct import *
from concurrent.futures import ProcessPoolExecutor
from movement import Jump
import inspect, movement
from body import steady_gait, movement_style
def ph(p,phase,key='a'):   # start the stride at a chosen phase
    g=steady_gait(p.position,p.state[2:],p.facing,p.height,phase,0.,movement_style(key,p.gait_style,p.balance))
    z,v,*r=g.rise     # the steady pose steps down at toe-off; a body does not fall that fast
    return replace(p,gait=replace(g,rise=(z,max(-.7,min(.7,v)),*r)))
def still(x,y,f=0.,**k): return mk(x,y,0,0,(x,y),f,**k)
def go(x,y,vx,vy,f=0.,far=(80,None),**k): return mk(x,y,vx,vy,(far[0],y if far[1] is None else far[1]),f,**k)
A={}
def side(c,v=6,**kw):    # two running level, closing sideways at c m/s, both told to run straight on
    g=.5+.12*c+.02
    return lambda ka={},kb={}: (go(20,34-g/2-.0,v,c/2,**ka),go(20,34+g/2,v,-c/2,**kb))
S2=side(2)
A['heavy v light']=lambda:S2(dict(m=90),dict(m=65))
A['strong v weak impact']=lambda:S2(dict(s=95),dict(s=40))
A['strong v weak push']=lambda:(mk(20,34,0,0,(20.9,34),0,76,95),mk(20.7,34,0,0,(19.8,34),pi,76,40))
A['equal push']=lambda:(mk(20,34,0,0,(20.9,34),0),mk(20.7,34,0,0,(19.8,34),pi))
A['balance 95 v 40']=lambda:S2(dict(b=95),dict(b=40))
A['shoulder 1']=lambda:side(1)(); A['shoulder 2']=lambda:S2(); A['shoulder 3']=lambda:side(3)()
def lean_run(p): return p
A['sustained shoulder']=lambda:(mk(20,33.76,6,0,(60,36.2),0),mk(20,34.24,6,0,(60,31.8),0))
J=lambda at=.0,v=2.4: Jump(at,v,.3)
A['air v ground']=lambda:(replace(still(20,33.5,pi/2),jump=J()),mk(20,34.6,0,-2.,(20,33),-pi/2))
A['air v air']=lambda:(replace(mk(20,33.4,0,1.,(20,34),pi/2),jump=J()),replace(mk(20,34.6,0,-1.,(20,34),-pi/2),jump=J()))
A['headon 4']=lambda:(go(19,34,2,0),mk(21,34,-2,0,(0,34),pi)); A['headon 8']=lambda:(go(18.5,34,4,0),mk(21.5,34,-4,0,(0,34),pi))
A['stand v sprint back']=lambda:(still(20,34),go(17,34,7,0)); A['stand v sprint side']=lambda:(still(20,34,pi/2),go(17,34,7,0))
A['stand v sprint front']=lambda:(still(20,34,pi),go(17,34,7,0))
A['stand v jog back']=lambda:(still(20,34),go(18.8,34,3,0))
A['glancing front']=lambda:(go(19,33.8,3,0),mk(21,34.2,-3,0,(0,34.2),pi))
A['glancing stand']=lambda:(still(20,33.62,pi),go(18,34.,5,0))
for i in range(4): A[f'phase {i/4:.2f}']=(lambda i:lambda:tuple(ph(p,i/4+(.0 if n==0 else .13)) for n,p in enumerate(S2())))(i)
A['stand double']=lambda:(still(20,34,pi/2),mk(18.9,34,2.,0,(20.,34),0))
A['clip heels']=lambda:SC['clip heels']; A['slide']=lambda:SC['slide']; A['over a leg']=lambda:SC['over a leg']
A['shield']=lambda:SC['shield']
A['three']=lambda:(still(20,34),go(18.8,34,3,0),mk(21.2,34,-3,0,(0,34),pi))
def zone_radius(z): return z.radius
PART=lambda z:z.zone.split('_')[-1]
def measure(name,secs=None,make=None):
    ps=(make or A[name])(); keys='abc'[:len(ps)]; pl=dict(zip(keys,ps)); secs=secs or 1.6
    ball=BallState((80.,10.,BALL_RADIUS)); orig=P.pushed; log={}; cur=[0]
    tick={}
    def spy(self,pushes,time,dt,*a,**k):
        after=orig(self,pushes,time,dt,*a,**k)
        if pushes: tick[id(self)]=(self,pushes,after,dt)
        return after
    P.pushed=spy; r=dict(name=name,peak=0.,impulse=0.,contact=0.,work=0.,peakpen={},self=0.,turf=9.,vmax=0.,dvmax=(0,),trunkdv=(0,),fall={},imb={},lean={},turn={},mom=0.)
    prev={}; pv={}; f0={k:p.facing for k,p in pl.items()}; rows=[]
    try:
        for n in range(int(secs*240)):
            tick.clear(); ball,pl,_=pc.advance_tick(ball,pl,limits=L,body_contacts=True); t=(n+1)/240
            rows.append((t,pl,[(q.position,[(tuple(x/dt for x in i),h) for i,h,_ in pu]) for q,pu,_,dt in tick.values()]))
            tot=[0,0]
            for q,pu,af,dt in tick.values():
                j=[sum(i[k] for i,*_ in pu) for k in (0,1)]; tot[0]+=j[0]; tot[1]+=j[1]
                F=math.hypot(*j)/dt; r['peak']=max(r['peak'],F)
                if q.mass==ps[0].mass and math.dist(q.position,pl['a'].position)<.2 or len(ps)==2 and False: r['impulse']+=math.hypot(*j); r['contact']+=dt*(F>100)
                r['work']+=sum(j[k]*(q.state[2+k]+j[k]/q.mass/2) for k in (0,1))
            r['mom']=max(r['mom'],math.hypot(*tot))
            Z={k:pc.body_zones(k,p,t) for k,p in pl.items()}
            for k,p in pl.items():
                r['imb'][k]=max(r['imb'].get(k,0),p.imbalance)
                if p.dive is not None and k not in r['fall']: r['fall'][k]=round(t,2)
                if p.dive is None: r['lean'][k]=max(r['lean'].get(k,0),math.degrees(math.hypot(*p.gait.lean))) if p.gait else 0
                r['turn'][k]=max(r['turn'].get(k,0),abs(math.degrees(math.remainder(p.facing-f0[k],math.tau))))
                r['turf']=min(r['turf'],min(z.centre[2]-z.radius for z in Z[k]))
                lz=[z for z in Z[k] if z.zone in('left_foot','left_shin')]; rz=[z for z in Z[k] if z.zone in('right_foot','right_shin')]
                r['self']=max(r['self'],max(a.radius+b.radius-math.dist(a.centre,b.centre) for a in lz for b in rz))
                if k in prev:
                    V=[tuple((u-v)*240 for u,v in zip(x.centre,y.centre)) for x,y in zip(Z[k],prev[k])]
                    for z,v in zip(Z[k],V): 
                        s=math.hypot(*v); r['vmax']=max(r['vmax'],s)
                    if k in pv:
                        for z,v,w in zip(Z[k],V,pv[k]):
                            d=math.dist(v,w); 
                            if d>r['dvmax'][0]: r['dvmax']=(round(d,1),k,z.zone,round(t,3))
                            if z.zone in('torso','chest') and d>r['trunkdv'][0]: r['trunkdv']=(round(d,2),k,z.zone,round(t,3))
                    pv[k]=V
                prev[k]=Z[k]
            for i,k in enumerate(keys):
                for m in keys[i+1:]:
                    if math.dist(pl[k].position,pl[m].position)>2.2: continue
                    fk,lk=pc.body_parts(pl[k],Z[k]); fm,lm=pc.body_parts(pl[m],Z[m])
                    for tag,X,Y in(('trunk',fk,fm),('limb-trunk',lk,fm),('limb-trunk',fk,lm),('limbs',lk,lm)):
                        for a in X:
                            for b in Y:
                                d=a.radius+b.radius-math.dist(a.centre,b.centre)
                                if d>r['peakpen'].get(tag,(0,))[0]: r['peakpen'][tag]=(round(d,3),a.zone,b.zone,round(t,2))
    finally: P.pushed=orig
    r['end']={k:[round(x,2) for x in p.state] for k,p in pl.items()}
    r['rows']=rows
    return r
def show(r):
    f=lambda d,n=2:' '.join(f'{k}{v:.{n}f}' for k,v in d.items())
    pen=' '.join(f"{t}:{100*v[0]:.0f}cm({v[1]}/{v[2]}@{v[3]})" for t,v in r['peakpen'].items())
    return f"{r['name']:21s} {r['peak']/1e3:.1f}kN {r['contact']:.2f}s {r['impulse']:.0f}Ns W{r['work']:.0f}J mom{r['mom']:.0e} imb {f(r['imb'])} fall {r['fall']} lean {f(r['lean'],0)} turn {f(r['turn'],0)} self{100*r['self']:.0f} turf{100*r['turf']:.1f} v{r['vmax']:.0f} dv{r['dvmax']} trunk{r['trunkdv']}\n      {pen}"
def one(n):
    r=measure(n); r.pop('rows'); return r
if __name__=='__main__':
    names=[n for n in A if not [x for x in sys.argv[1:] if x[0]!='-'] or any(f in n for f in sys.argv[1:])]
    f=lambda d:' '.join(f'{k}{v:.2f}' for k,v in d.items())
    with ProcessPoolExecutor(4) as e:
        for r in e.map(one,names): print(show(r) if '--full' in sys.argv else f"{r['name']:21s} {r['peak']/1e3:.1f}kN {r['impulse']:.0f}Ns {r['contact']:.2f}s imb {f(r['imb'])} fall {r['fall']} lean {f(r['lean'])} v{r['vmax']:.0f} end {[x[:2] for x in r['end'].values()]}")
