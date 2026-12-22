import sys as _sys; _sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))),__import__('os').path.dirname(__import__('os').path.abspath(__file__)),__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../viz']
# lower-body scenarios; low.py [names]
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from armsc import *
def still(q,x,y,f,**k): return replace(body(q,x,y,0,0,(x,y),f),**k)
def watch(p,at): return replace(p,active=replace(p.active,watch=at)) if hasattr(p.active,'watch') else p
def pressb(w,x=20.62,v=0.,far=3.): return body(w,x,34,-v,0,(x-far,34),pi)       # comes from +x, heading -x
LS={
 # a shields: ball side is -x, opponent b comes from behind (+x)
 'stand_rear':lambda q=D,w=D:dict(a=still(q,20,34,pi),b=pressb(w)),
 'back_in':lambda q=D,w=D:dict(a=body(q,20,34,0,0,(22,34),pi),b=pressb(w)),
 'back_in_on_still':lambda q=D,w=D:dict(a=body(q,20,34,0,0,(22,34),pi),b=still(w,20.62,34,pi)),
 'side_on':lambda q=D,w=D:dict(a=still(q,20,34,pi/2),b=pressb(w)),
 'turn_in':lambda q=D,w=D:dict(a=replace(body(q,20,34,0,0,(20,34),pi/2),active=I((20,34),pi,0.,0.)),b=pressb(w)),
 'arms_in':lambda q=D,w=D:dict(a=arms(still(q,20,34,0),*R2('b',.6)),b=pressb(w,20.75,1.5)),
 'trip':lambda q=D,w=D:dict(a=still(q,20,34,pi/2),b=ph(body(w,22.2,34.42,-5,0,(5,34.42),pi),.2,'b')),   # runs across a's legs
}
from movement import BodyPose
def pose(p,lean=(0.,0.),low=0.,l=None,r=None): return replace(p,pose=BodyPose(p.facing,lean,(.2,.25),(l,r),low))
SH=dict(lean=(.35,0.),low=.12,l=(.0,.32),r=(.0,-.32))       # low, wide, hips out
LS.update(
 low_rear=lambda q=D,w=D:dict(a=pose(still(q,20,34,pi),**SH),b=pressb(w,20.7)),
 low_back_in=lambda q=D,w=D:dict(a=pose(body(q,20,34,0,0,(22,34),pi),**SH),b=pressb(w,20.7)),
 low_back_in_on_still=lambda q=D,w=D:dict(a=pose(body(q,20,34,0,0,(22,34),pi),**SH),b=still(w,20.7,34,pi)),
 low_side_on=lambda q=D,w=D:dict(a=pose(still(q,20,34,pi/2),(.1,.1),.12,(0.,.35),(0.,-.35)),b=pressb(w,20.75)),
 low_arms_in=lambda q=D,w=D:dict(a=pose(arms(still(q,20,34,0),*R2('b',.6)),(.15,0.),.12,(-.35,.2),(.2,-.2)),b=pressb(w,20.75,1.5)),
 **{f'hazard{v}_{int(100*y)}':(lambda q=D,w=D,v=v,y=y:dict(a=pose(body(q,20,34,0,0,(20,34.1),pi/2),(0.,0.),.15,(.55,.05),None),b=ph(body(w,20.2+v*.75,34+y,-v,0,(5,34+y),pi),.2,'b'))) for v in (2,4,6) for y in (.55,.7)},
)
def cls(z):
    s=z.zone.split('_')[-1]
    return dict(torso='hip' if z.radius and z.centre[2]<1.08 else 'trunk',chest='trunk',thigh='thigh',shin='shin',foot='foot',head='head',arm='arm',hand='arm')[s]
def runl(name,secs=1.6,q=D,w=D,pl=None,ball=None,change=None):
    ball=ball or BallState((80.,10.,BALL_RADIUS)); pl=pl or LS[name](q,w); rows=[]
    for n in range(int(secs*240)):
        if change: pl=change(n,pl)
        ball,pl,_=pc.advance_tick(ball,pl,limits=L,body_contacts=True); rows.append((ball.elapsed,pl,ball))
    return rows
def repl(name,rows):
    ov={}; time={}
    for t,pl,_ in rows:
        Z={k:pc.body_zones(k,p,t) for k,p in pl.items()}; seen=set()
        for x in Z['a']:
            for y in Z['b']:
                d=x.radius+y.radius-math.dist(x.centre,y.centre)
                if d>0: c=f"{cls(x)}-{cls(y)}"; ov[c]=max(ov.get(c,0),d); seen.add(c)
        for c in seen: time[c]=time.get(c,0)+1/240
    out=[name]
    for k in 'ab':
        X=[r[1][k] for r in rows]
        out.append(f"  {k}: moved {X[-1].position[0]-X[0].position[0]:+.2f},{X[-1].position[1]-X[0].position[1]:+.2f} v {X[-1].state[2]:+.1f} imb {max(p.imbalance for p in X):.2f} turn {math.degrees(math.remainder(X[-1].facing-X[0].facing,math.tau)):+.0f} {'FELL %.2f'%next(r[0] for r in rows if r[1][k].dive and r[1][k].dive.fall) if any(p.dive and p.dive.fall for p in X) else ''}")
    out.append('  overlap cm: '+', '.join(f"{c} {100*d:.0f} ({time[c]:.2f}s)" for c,d in sorted(ov.items(),key=lambda x:-x[1])[:9]))
    return '\n'.join(out)
def job(n): return repl(n,runl(n))
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e:
        for x in e.map(job,sys.argv[1:] or LS): print(x)
