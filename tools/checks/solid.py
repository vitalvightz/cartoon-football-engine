"""How solid bodies are.  solid.py [-only TEXT] [-hz N] [-parts] [-save OUT.json]

To measure an older version, copy this file into its tools/checks and run it there.
For each collision: how deep bodies go into each other (trunk in trunk; any part
in any), how long anything is over 8 cm deep, bones that pass right through one
another, momentum made from nothing, the energy the pushes add at the worst
moment, the fastest any part goes, and how deep a player's own limbs go in it."""
import sys,os,math,time,json
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE))
sys.path[:0]=[ROOT,HERE,ROOT+'/tools/viz']
ARGS=sys.argv[1:]; sys.argv=['x']
def option(name,default=None): return ARGS[ARGS.index(name)+1] if name in ARGS else default
import numpy as np
import scenes,physics as pc
from dataclasses import replace
from concurrent.futures import ProcessPoolExecutor
from ball import BallState,BALL_RADIUS
from body import STUD_TIP
from movement import Jump,PhysicalPlayer
from physics.duel import resolve_contact,still_struck
from scenes import SCN,L,D,ath,body,slide,pose,still,arms,Reach
pi=math.pi; HZ=int(option('-hz',240))
if HZ!=240:
    for m in list(sys.modules.values()):
        if getattr(m,'PHYSICS_DT',None)==1/240: m.PHYSICS_DT=1/HZ
GO=lambda q,x,y,v,way,**k: replace(body(q,x,y,v*math.cos(way),v*math.sin(way),(x+40*math.cos(way),y+40*math.sin(way)),way),**{'capacity':{**q['capacity'],'top':max(v,q['capacity']['top'])},**k})
UP=lambda p,at,speed=2.8: replace(p,jump=Jump(at,speed,.25,(0.,0.)))
BIG,SMALL,TALL,SHORT=ath(95,90,80,1.88),ath(62,45,80,1.72),ath(88,75,75,1.95),ath(66,75,75,1.66)
def run(players,secs=1.6,change=None,ball=BallState((80.,10.,BALL_RADIUS))):
    pl=dict(zip('abcdefgh',players)); rows=[]; struck={}
    while ball.ticks<secs*HZ-1:
        t=ball.elapsed
        if change: pl=change(t,pl)
        struck=still_struck(ball,pl,struck,t,L)
        ball,pl,events=pc.advance_tick(ball,pl,limits=L,body_contacts=True,exclude_zones=struck)
        for event in events:
            # (as a duel settles them: trace_ground_duel)
            if event['kind']=='player_contact': ball=resolve_contact(ball,event,'max_mass',pc.DEFAULT_SURFACE,pl,ball.elapsed); struck[event['player'],event['zone']]=ball.elapsed
            elif event['kind'] not in ('ground','goal_frame'): ball=BallState((80.,10.,BALL_RADIUS),ticks=ball.ticks,tick_fraction=ball.tick_fraction)
        if ball.elapsed>t: rows.append((ball.elapsed,pl,ball))
    return rows
def headon(v,off=0.,q=D,w=D,gap=2.6,up=(None,None),angle=0.,**k):
    """Two players run at each other at v m/s each, ``off`` m off centre, meeting at x=30; ``up``: when each jumps."""
    a=GO(q,30-gap/2,30+off/2,v,0.); b=GO(w,30+gap/2*math.cos(angle),30-off/2+gap/2*math.sin(angle),v,pi+angle)
    return run([p if at is None else UP(p,at) for p,at in zip((a,b),up)],**k)
def fall_at(p,when,way):    # its legs go at ``when``
    return lambda t,pl: {**pl,p:pl[p]._fall(way,t)} if abs(t-when)<.4/HZ else pl
def lands_on():
    """Lies on the turf as another comes down on it from a jump."""
    a=still(D,30,30,0.); b=UP(GO(D,27.2,30.1,2.5,0.),.62)
    return run([a,b],2.4,fall_at('a',.1,(0.,1.)))
def heap(n):
    """n players run into one spot from all round."""
    return run([GO((D,BIG,SMALL,TALL,SHORT)[k%5],30+2.*math.cos(w),30+2.*math.sin(w),4.,w+pi) for k in range(n) for w in (math.tau*k/n+.1,)],1.8)
def two_slides():
    """Two slide for the same ball from opposite sides."""
    from physics import plan_ground_touch
    pl=[]
    for key,x,way in (('a',27.4,0.),('b',32.6,pi)):
        p=pc.with_gait(key,replace(body(D,x,30,6*math.cos(way),0,(30,30),way)),0.)
        pl.append(plan_ground_touch(BallState((30.-.1*math.cos(way),30.,BALL_RADIUS)),p,key,(math.cos(way),0.),action='tackle_contact',quality=.75,delay=.02,limits=dict(L,**p.capacity),time_origin=0.,surface=pc.DEFAULT_SURFACE,technique='sliding',trail='fold',drive=1.))
    return run(pl,2.)
def sandwich():
    return run([still(D,30,30,0.),GO(BIG,27.6,30.05,4.,0.),GO(D,32.4,29.95,4.,pi)],1.8)
def shove_arm():
    """An arm barred across the chest of one who runs in at 5 m/s."""
    return run([arms(pose(still(D,30,30,pi/2),(.1,.1),.12,(0.,.35),(0.,-.35)),None,Reach('b',.5)),GO(D,32.4,30.,5.,pi)],1.4)
def at_post(v,off=0.,slides=False):
    """Runs at a goalpost, ``off`` m off its middle."""
    a=GO(D,102.6,34+3.66+BALL_RADIUS/2+off,v,0.)
    return run([a],1.6,fall_at('a',.25,(1.,0.)) if slides else None)
def shot_at(v):
    """A ball hit at the chest of one who stands, another behind."""
    return run([still(D,30,30,0.),still(D,29.3,30.1,0.)],.8,ball=BallState((34.,30.02,1.2),(-v,0.,1.)))
def pinched():
    """Two run into each other with the ball between their shins."""
    return run([GO(D,29.,30.,3.,0.),GO(D,31.1,30.05,3.,pi)],1.,ball=BallState((30.05,30.03,BALL_RADIUS)))
def scene(name): return lambda: [r[:2] for r in SCN[name][3]()]
JOBS={}
for v in (2.,4.,6.,8.): JOBS[f'head-on {v:.0f} m/s']=lambda v=v:headon(v)
for v in (3.,6.,8.): JOBS[f'air head-on {v:.0f} m/s']=lambda v=v:headon(v,gap=2*(.5+.12)*v+.4,up=(.5,.5))
JOBS.update({
 'head-on 6, .25 off':lambda:headon(6.,.25), 'head-on 6, .45 off':lambda:headon(6.,.45), 'air 6, .25 off':lambda:headon(6.,.25,gap=7.8,up=(.5,.5)),
 'at 60 deg, 6':lambda:headon(6.,angle=pi/3), 'at 120 deg, 6':lambda:headon(6.,angle=2*pi/3),
 '95 kg v 62 kg, 6':lambda:headon(6.,q=BIG,w=SMALL), '1.95 v 1.66 m, 6':lambda:headon(6.,q=TALL,w=SHORT), 'air 95 v 62 kg, 6':lambda:headon(6.,q=BIG,w=SMALL,gap=7.8,up=(.5,.5)),
 'air v ground, 6':lambda:headon(6.,gap=7.8,up=(.5,None)), 'heap of 3':lambda:heap(3), 'heap of 5':lambda:heap(5),
 'two slides':two_slides, 'lands on one down':lands_on, 'sandwich':sandwich, 'arm in the way':shove_arm,
 'slide side':lambda:[r[:2] for r in slide(8.,6.5,pi/2,-.2,2.2,reaction=.28)], 'slide behind':lambda:[r[:2] for r in slide(7.,8.,math.radians(20),-.6,2.2,reaction=.28)],
 'slide front':lambda:[r[:2] for r in slide(7.5,6.,math.radians(130),-.2,2.2,reaction=.28)],
 **{n:scene(n) for n in ('header','header_run','bump_run','shield_run_in','shield_hold','trip_over','arm_rear','hazard_hip','leg_to_leg','lone_run5','lone_cut90')}})
JOBS.update({'post, 6':lambda:at_post(6.),'post, 6, .2 off':lambda:at_post(6.,.2),'falls into a post':lambda:at_post(6.,.1,True),
 'shot at a chest, 30':lambda:shot_at(30.),'ball pinched':pinched})
def shape(zones):
    """(names, centres, half axes, radii, tapers) of the parts but the studs."""
    z=[z for z in zones if z.radius!=STUD_TIP]
    return ([x.zone for x in z],np.array([x.centre for x in z]),np.array([x.axis or (0.,0.,0.) for x in z]),np.array([x.radius for x in z]),np.array([x.taper for x in z]))
def closest(A,B):
    """(depth, line from b to a, where on a, on b) of every part of A against every of B."""
    _,p,u,r,k=A; _,q,v,s,l=B; d=p[:,None]-q[None]; u=u[:,None]; v=v[None]
    a=(u*u).sum(-1); e=(v*v).sum(-1); b=(u*v).sum(-1); c=(u*d).sum(-1); f=(v*d).sum(-1); aa=np.where(a>0,a,1.); ee=np.where(e>0,e,1.)
    den=a*e-b*b; x=np.where(den>1e-12,np.clip((b*f-c*e)/np.where(den>1e-12,den,1.),-1,1),0.)
    for _ in range(4): y=np.clip((b*x+f)/ee,-1,1)*(e>0); x=np.clip((b*y-c)/aa,-1,1)*(a>0)
    line=d+x[...,None]*u-y[...,None]*v; far=np.sqrt((line*line).sum(-1))
    return r[:,None]+x*k[:,None]+s[None]+y*l[None]-far,line,x,y
TRUNK=('torso','chest')
from ball import POST_RADIUS
# (centre, half length) of each goal's posts and bar, as shape gives them.
POSTS=[(('post',)*3,np.array([(x,34-3.66-POST_RADIUS,1.25),(x,34+3.66+POST_RADIUS,1.25),(x,34.,2.44+POST_RADIUS)]),np.array([(0.,0.,1.25),(0.,0.,1.25),(0.,3.66+2*POST_RADIUS,0.)]),np.full(3,POST_RADIUS),np.zeros(3)) for x in (-POST_RADIUS,105+POST_RADIUS)]
def trunk(names): return np.array([n in TRUNK for n in names])
def limb_joined(m,n):   # parts of one body that belong together
    if m in (*TRUNK,'neck','head') and n in (*TRUNK,'neck','head'): return True
    s,_,p=m.partition('_'); t,_,q=n.partition('_')
    if s==t and p and q: return True
    near=lambda one,part: part in ('thigh','arm') and one in (*TRUNK,'neck') or part=='arm' and one=='head'
    return near(m,q) or near(n,p) or p==q=='thigh'
def energy(p):
    turns=p.spin if p.dive is None else p.dive.turning
    return p.mass/2*(math.hypot(*p.state[2:])**2+p.turn_inertia*turns**2)
def measure(name):
    pushed=PhysicalPlayer.pushed; log=[]
    def spy(self,pushes,time,dt,caught=(),**k):
        after=pushed(self,pushes,time,dt,caught,**k); log.append((self,pushes,after)); return after
    PhysicalPlayer.pushed=spy; began=time.perf_counter()
    counts=[]; tick=pc.advance_tick
    def counted(*a,**k):
        log.clear(); out=tick(*a,**k)
        net=[sum(i[n] for _,pu,_ in log for i,*_ in pu) for n in (0,1)]
        twist=sum(sum(t+(q.middle[0]*i[1]-q.middle[1]*i[0]) for i,_,t in pu) for q,pu,_ in log)
        work=sum(energy(p)-energy(q) for q,_,p in log)
        counts.append((out[0].elapsed,math.hypot(*net),work,max((math.hypot(*(sum(i[n] for i,*_ in pu) for n in (0,1)))*HZ for _,pu,_ in log),default=0.),abs(twist))); return out
    pc.advance_tick=counted
    # (the scenes of test_contacts import it from the package when they run)
    try: rows=JOBS[name]()
    finally: PhysicalPlayer.pushed=pushed; pc.advance_tick=tick
    took=time.perf_counter()-began
    out=dict(name=name,ms=1e3*took/len(rows),trunk=0.,any=0.,over=0.,through=set(),fast=0.,own=0.,turf=0.,momentum=max(c[1] for c in counts),twist=max(c[4] for c in counts),ball=0.,post=0.,work=max(c[2] for c in counts),did=sum(c[2] for c in counts),peak=max(c[3] for c in counts))
    was={}; lines={}; first=rows[0][0]; dt=1/HZ
    for t,pl,*ball in rows:
        now={k:shape(pc.body_zones(k,p,t)) for k,p in pl.items()}; deepest=0.
        for k,A in now.items():
            low=A[1][:,2]-np.abs(A[2][:,2])-A[3]; out['turf']=max(out['turf'],-low.min())
            if k in was:
                v=np.sqrt(((A[1]-was[k][1])**2).sum(-1))/dt; n=int(v.argmax())
                if v[n]>out['fast']: out['fast']=float(v[n]); out['fastest']=(k,A[0][n],round(t,2))
            deep,*_=closest(A,A); own=[(deep[i,j],A[0][i],A[0][j]) for i,j in zip(*np.where(deep>.02)) if i<j and not limb_joined(A[0][i],A[0][j])]
            if own and max(own)[0]>out['own']: out['own'],*out['owned']=(*max(own),k,round(t,2))
        if ball:
            at=(('ball',),np.array([ball[0].position]),np.zeros((1,3)),np.array([BALL_RADIUS]),np.zeros(1))
            out['ball']=max([out['ball']]+[float(closest(A,at)[0].max()) for A in now.values()])
            out['turf ball']=max(out.get('turf ball',0.),BALL_RADIUS-ball[0].position[2])
        for frame in POSTS:
            out['post']=max([out['post']]+[float(closest(A,frame)[0].max()) for k,A in now.items() if math.dist(pl[k].position,frame[1][0][:2])<9.])
        keys=list(now)
        for i,k in enumerate(keys):
            for m in keys[i+1:]:
                A,B=now[k],now[m]
                if math.dist(pl[k].position,pl[m].position)>4.: lines.pop((k,m),None); continue
                deep,line,x,y=closest(A,B); both=trunk(A[0])[:,None]&trunk(B[0])[None]
                if deep.max()>out['any']: i_,j_=np.unravel_index(deep.argmax(),deep.shape); out['any']=float(deep.max()); out['deepest']=(k,A[0][i_],m,B[0][j_],round(t,2))
                out['trunk']=max(out['trunk'],float(deep[both].max())); deepest=max(deepest,deep.max())
                last=lines.get((k,m)); lines[k,m]=(line,deep,x,y)
                if last is not None and last[0].shape==line.shape:
                    # Two bones swap sides when the line between them turns right round with both met away from their ends.
                    inside=(np.abs(x)<.98)&(np.abs(y)<.98)&(np.abs(last[2])<.98)&(np.abs(last[3])<.98)
                    flips=((line*last[0]).sum(-1)<0)&inside
                    for i_,j_ in zip(*np.where(flips)): out['through'].add((k,A[0][i_],m,B[0][j_],round(t,2)))
        out['over']+=dt*(deepest>.08); was=now
    a,b=(pl for pl in (rows[0][1],rows[-1][1])); gaps=[math.dist(p['a'].position,p['b'].position) for _,p,*_ in rows if 'b' in p]
    out['nearest']=min(gaps,default=9.)
    # Whether the hips of two players who met went past each other through where the other stood.
    passed=0
    for i,k in enumerate(rows[0][1]):
        for m in list(rows[0][1])[i+1:]:
            for (_,p,*_),(_,q,*_) in zip(rows,rows[1:]):
                u=[y-x for x,y in zip(p[k].position,p[m].position)]; v=[y-x for x,y in zip(q[k].position,q[m].position)]
                if u[0]*v[0]+u[1]*v[1]<0 and p[k].dive is None and p[m].dive is None: passed+=1
    out['centres']=passed; out['through']=sorted(out['through'],key=lambda x:x[-1]); out['falls']={k:next((round(t,2) for t,p,*_ in rows if p[k].dive is not None),None) for k in rows[0][1]}
    return out
def show(r):
    return (f"{r['name']:20s} trunk {100*r['trunk']:4.1f}  any {100*r['any']:4.1f} cm {'/'.join(map(str,r.get('deepest',()))):32s} >8cm {r['over']:.2f}s  through {len(r['through']):2d}  nearest {r['nearest']:.2f} m  "
            f"peak {r['peak']/1e3:4.1f} kN  net {r['momentum']:.0e} N s, {r['twist']:.0e} N m s  post {100*r['post']:.1f}  ball {100*r['ball']:.1f}  work {r['did']:6.0f} J (tick max {r['work']:4.0f})  fastest {r['fast']:4.1f} {r.get('fastest',('','',''))[1]}  own {100*r['own']:4.1f} {'/'.join(map(str,r.get('owned',()))):32s}  turf {100*r['turf']:.1f}  {r['ms']:.0f} ms  falls {r['falls']}"
            +(f"\n     through: {r['through'][:6]}" if '-parts' in ARGS and r['through'] else ''))
if __name__=='__main__':
    names=[n for n in JOBS if (option('-only') or '') in n]
    with ProcessPoolExecutor(4) as pool:
        R=[]
        for r in pool.map(measure,names): R.append(r); print(show(r),flush=True)
    print(f"TOTAL trunk {100*max(r['trunk'] for r in R):.1f} cm, any {100*max(r['any'] for r in R):.1f} cm, over 8 cm {sum(r['over'] for r in R):.2f} s, through {sum(len(r['through']) for r in R)}, own {100*max(r['own'] for r in R):.1f} cm, "
          f"fastest {max(r['fast'] for r in R):.1f} m/s, worst single-tick work {max(r['work'] for r in R):.0f} J, {sum(r['ms'] for r in R)/len(R):.1f} ms a tick")
    if option('-save'): json.dump(R,open(option('-save'),'w'),default=list,indent=1)
