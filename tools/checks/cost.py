"""What a tick of the shared clock costs with the connected body on.  Run from the repository root.

    python3 tools/checks/cost.py spread PLAYERS [ticks] [moving] [warm] [connected]   # apart, running about the pitch
    python3 tools/checks/cost.py pairs PAIRS [ticks]                                  # leaning on each other in twos
    python3 tools/checks/cost.py crowd PLAYERS [ticks]                                # all going for one spot

CPU time of ``advance_tick`` alone, scaled by a fixed piece of work done in between, as the machine's speed
drifts. Single runs still differ by 10-15%: take turns between the two trees and compare medians. ``end`` is a
hash of the final state: the same end from two trees means the same movement, bit for bit."""
import hashlib,json,math,os,random,statistics as st,sys,time
ARGV=sys.argv[:]; sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),'tools','viz')]
import scenes as sc, physics as pc
from dataclasses import dataclass,replace
from ball import BallState,BALL_RADIUS
from utils import clamp
CHUNK,REFERENCE=30,2.05   # ticks; ms that reference() takes on the audit's machine undisturbed

@dataclass(frozen=True)
class Thing:
    a:tuple; b:float; c:tuple
def reference():
    """CPU ms of a fixed piece of work like the engine's own: tuples, maths, copies of frozen dataclasses."""
    began=time.process_time(); r=Thing((1.,2.,3.),.5,(0.,0.)); x=0.
    for i in range(1500):
        v=tuple(p+q*.01 for p,q in zip(r.a,(.1,.2,.3))); x+=math.hypot(*v)+math.sin(i*.01)*math.cos(x); r=replace(r,a=v,b=x%1.)
    return (time.process_time()-began)*1e3

def run(players,ticks,warm,change=None):
    ball=BallState((52.,66.,BALL_RADIUS),(0.,0.,0.)); costs=[]; spent=0.; before=reference()
    for k in range(warm+ticks):
        if change: players=change(ball.elapsed,players)
        began=time.process_time(); ball,players,_=pc.advance_tick(ball,players,limits=sc.L,body_contacts=True); spent+=time.process_time()-began
        if k==warm-1: spent=0.; before=reference()
        if k>=warm and (k-warm+1)%CHUNK==0: now=reference(); costs.append(spent/CHUNK*1e3*REFERENCE*2/(before+now)); before=now; spent=0.
    ms=st.mean(costs); end=hashlib.sha256(repr((ball,sorted(players.items()))).encode()).hexdigest()[:12]
    return dict(ms_per_tick=round(ms,2),ms_per_player=round(ms/len(players),3),lowest=round(min(costs),2),highest=round(max(costs),2),end=end)

def spread(n,ticks=120,moving=True,warm=420,connected=True):
    """Two loose 4-4-2s, each player off to somewhere 8-25 m away, and elsewhere every 1.5-3 s."""
    pc.settings.CONNECTED_LEG_GEOMETRY=connected; r=random.Random(1); due={}; players={}
    slots=[(x,y) for x in (16,30,44) for y in (10,26,42,58)][:11]; slots+=[(108-x,70-y) for x,y in slots]
    for i in sum(([i,i+11] for i in range(11)),[])[:n]:
        x,y=slots[i]; players[f'p{i}']=sc.body(sc.ath(kg=70+r.random()*18,h=1.72+r.random()*.2),x,y,0,0,(x,y),0.)
    def off(key,p,t):
        if t<due.get(key,0): return p
        due[key]=t+r.uniform(1.5,3.); a=r.uniform(-math.pi,math.pi); d=r.uniform(8,25); x,y=p.position
        to=clamp(x+d*math.cos(a),3,102),clamp(y+d*math.sin(a),3,65); return p.target(to,math.atan2(to[1]-y,to[0]-x),t)
    return run(players,ticks,warm,(lambda t,ps:{key:off(key,p,t) for key,p in ps.items()}) if moving else None)

def pairs(m,ticks=60,warm=24):
    """Shoulder to shoulder, 6 m and more between the pairs."""
    players={}
    for i in range(m):
        x,y=8*(i%6)-10,10*(i//6)-24
        for side,p in zip('ab',sc.pair(20.78,34.05,lean=.4)):
            players[f'{side}{i}']=replace(p,state=(p.state[0]+x,p.state[1]+y,*p.state[2:]),active=replace(p.active,target=(p.active.target[0]+x,p.active.target[1]+y)))
    return run(players,ticks,warm)

def crowd(n,ticks=60,warm=24):
    r=random.Random(3); players={}
    for i in range(n):
        a=math.tau*i/n; d=1.2+.35*n**.5*(.5+(i*7)%5/8); x,y=50+d*math.cos(a),34+d*math.sin(a)
        players[f'p{i}']=sc.body(sc.ath(kg=70+r.random()*18),x,y,0,0,(50,34),math.atan2(34-y,50-x))
    return run(players,ticks,warm)

if __name__=='__main__':
    print(json.dumps(dict(scene=' '.join(ARGV[1:]),**dict(spread=spread,pairs=pairs,crowd=crowd)[ARGV[1]](*map(json.loads,ARGV[2:])))))
