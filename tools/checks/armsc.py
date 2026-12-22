import sys as _sys; _sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))),__import__('os').path.dirname(__import__('os').path.abspath(__file__)),__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../viz']
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from matrix import *
from movement import Reach
from body import arm_joints
R2=lambda k,p,g=0.:(Reach(k,p,g),Reach(k,p,g))
def arms(p,l=None,r=None): return replace(p,arms=(l,r))
N=None
AS={
 'shove':lambda q=D,w=D:dict(a=arms(body(q,20,34,0,0,(20,34),0),*R2('b',1.)),b=body(w,20.6,34,0,0,(20.6,34),0)),          # from behind
 'shove_front':lambda q=D,w=D:dict(a=arms(body(q,20,34,0,0,(20,34),0),*R2('b',1.)),b=body(w,20.6,34,0,0,(20.6,34),pi)),
 'shove_run':lambda q=D,w=D:dict(a=arms(ph(body(q,18.2,34,2.5,0,(20.6,34),0),.2,'a'),*R2('b',1.)),b=body(w,20.6,34,0,0,(20.6,34),0)),
 'fend':lambda q=D,w=D:dict(a=arms(body(q,20,34,0,0,(20,34),pi/2),Reach('b',.5) if 0 else N,Reach('b',.5)),b=body(dict(w,capacity=dict(w['capacity'],top=1.,side_speed=.6,back_speed=.6)),21.2,34,-1.,0,(18,34),pi)),   # shield side-on, arm out
 'nofend':lambda q=D,w=D:dict(a=body(q,20,34,0,0,(20,34),pi/2),b=body(dict(w,capacity=dict(w['capacity'],top=1.,side_speed=.6,back_speed=.6)),21.2,34,-1.,0,(18,34),pi)),
 'chest':lambda q=D,w=D:dict(a=arms(body(q,20,34,0,0,(23,34),0),*R2('b',.6)),b=arms(body(w,20.7,34.02,0,0,(17.7,34.02),pi),*R2('a',.6))),
 'nochest':lambda q=D,w=D:dict(a=body(q,20,34,0,0,(23,34),0),b=body(w,20.7,34.02,0,0,(17.7,34.02),pi)),
 'shirt':lambda q=D,w=D:dict(a=arms(ph(body(q,20,34,5,0,(80,34),0),.2,'a'),Reach('b',-.8,1.)),b=ph(body(w,20.5,34.25,5.3,0,(80,34.25),0),.5,'b')),
 'noshirt':lambda q=D,w=D:dict(a=ph(body(q,20,34,5,0,(80,34),0),.2,'a'),b=ph(body(w,20.5,34.25,5.3,0,(80,34.25),0),.5,'b')),
 'hold':lambda q=D,w=D:dict(a=arms(body(q,20,34,0,0,(20,34),0),Reach('b',0.,1.),Reach('b',0.,1.)),b=body(w,20.55,34,0,0,(20.55,34),0)),   # marker holds one who runs off
 'shoulder':lambda q=D,w=D:dict(a=ph(body(q,20,34-.35,5,.8,(80,34.),0),.2,'a'),b=ph(body(w,20,34.35,5,-.8,(80,34.),0),.6,'b')),
}
def run(name,secs=1.6,q=D,w=D,off=None):
    ball=BallState((80.,10.,BALL_RADIUS)); pl=AS[name](q,w); rows=[]
    for n in range(int(secs*240)):
        if off and n==int(off*240): pl={k:replace(p,arms=(N,N)) for k,p in pl.items()}
        if name=='hold' and n==144: pl['b']=pl['b'].target((30.,34.),0.,n/240,0.)
        ball,pl,_=pc.advance_tick(ball,pl,limits=L,body_contacts=True); rows.append(((n+1)/240,pl))
    return rows
def rep(a):
    name,kw=a; rows=run(name,**kw); out=[name,str({k:v for k,v in kw.items() if k=='off'})]
    prev={}; mv={}; head=9.; trunk=9.
    for t,pl in rows:
        Z={k:pc.body_zones(k,p,t) for k,p in pl.items()}
        h={k:next(z for z in Z[k] if z.zone=='head') for k in Z}; head=min(head,math.dist(h['a'].centre,h['b'].centre)-2*h['a'].radius)
        T={k:[z for z in Z[k] if z.zone in('torso','chest')] for k in Z}; trunk=min(trunk,min(math.dist(x.centre,y.centre)-x.radius-y.radius for x in T['a'] for y in T['b']))
        for k in pl:
            for s in('left','right'):
                for nm,pt in zip(('sh','elb','wr'),arm_joints(Z[k],s)):
                    if (k,s,nm) in prev and not pl[k].dive: v=math.dist(pt,prev[k,s,nm])*240; mv[nm]=max(mv.get(nm,0),v)
                    prev[k,s,nm]=pt
    A,B=[p for p in ([r[1][k] for r in rows] for k in 'ab')]
    for k,X in (('a',A),('b',B)):
        out.append(f"{k}: v {X[0].state[2]:.1f}>{X[-1].state[2]:.1f},{X[-1].state[3]:.1f} moved {X[-1].position[0]-X[0].position[0]:.2f} imb {max(p.imbalance for p in X):.2f} {'FELL' if any(p.dive for p in X) else ''}")
        for i in (0,1):
            H=[p.hands[i] for p in X if p.hands[i]]
            if H: out.append(f"   hand{i} touched {sum(h.held is not None for h in H)/240:.2f}s F {min(h.force for h in H):.0f}..{max(h.force for h in H):.0f}N J {max(h.pushed for h in H):.0f}/{max(h.pulled for h in H):.0f}Ns share {max(h.share for h in H):.2f}")
    out.append(f"   gap end {math.dist(A[-1].position,B[-1].position):.2f} heads {head:+.3f} trunks {trunk:+.3f} speeds "+' '.join(f'{k}{v:.1f}' for k,v in mv.items()))
    return '\n'.join(out)
if __name__=='__main__':
    J=[(n,{}) for n in AS]+[('shirt',dict(off=.7)),('hold',dict(off=.8)),('shove',dict(q=ath(s=40),w=D))]
    with ProcessPoolExecutor(4) as e:
        for x in e.map(rep,J): print(x)
