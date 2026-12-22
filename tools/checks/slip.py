import sys as _sys; _sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))),__import__('os').path.dirname(__import__('os').path.abspath(__file__)),__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../viz']
# One player alone at full effort: how much of the turf's grip each move asks for, and whether it slips.
# args: grip uneven
import sys,math; G,U=[float(a) for a in (sys.argv+['.97','.1'][len(sys.argv)-1:])[1:3]] if __name__=='__main__' else (.97,.1); sys.argv=['x','0']
S=__import__('os').path.dirname(__import__('os').path.abspath(__file__)); sys.path.insert(0,S)
from tk import *; A=__import__('matrix').ath
from concurrent.futures import ProcessPoolExecutor
from movement import PlayerIntent
def run(kind,v=6.,ang=90.,at=(40.,34.),secs=1.6,grip=.97,turf=(.1,0),att={},**kw):
    p=body(A(**att),at[0]-v*.5,at[1],v,0.,(at[0]+60,at[1]),0.); p=replace(p,capacity={**p.capacity,'top':max(v,p.capacity['top'])},grip=grip,**({'turf':turf} if turf else {}),**kw)
    p=pc.with_gait('a',p,0.); far=BallState((90.,5.,BALL_RADIUS)); rows=[]; pl={'a':p}; bl=far
    p=replace(p,active=replace(p.active,target=(at[0]+60,at[1]),arrival=(v,0.),expected_at=60./max(v,.1)+.5)) if v else p; pl={'a':p}
    for n in range(int((secs+.5)*240)):
        t=bl.elapsed; p=pl['a']
        if n==120:
            q=p.position; a=math.radians(ang); tg=(q[0]+.01,q[1]) if kind=='stop' else (q[0]+20*math.cos(a),q[1]+20*math.sin(a))
            p=replace(p,active=PlayerIntent(tg,p.facing if kind=='stop' else a,t,0.),pending=None); pl={'a':p}
        bl,pl,_=pc.advance_tick(bl,pl,limits=L,body_contacts=True,exclude=set(),time_origin=0.); q=pl['a']
        F=p.gait.rise[2] if p.gait.rise else 1.; a=math.hypot(q.state[2]-p.state[2],q.state[3]-p.state[3])*240/9.81
        rows.append((bl.elapsed,pl,bl,a/F if F>.1 else 0.))
    return rows
def one(a):
    kind,v,ang,k,kw=a; r=run(kind,v,ang,(25.+7.3*k,20.+3.7*k),**kw); sl=[(t,s,getattr(p['a'].gait,s).slip) for t,p,*_ in r for s in('left','right') if getattr(p['a'].gait,s).slip]
    far=max([x[2][3] for x in sl],default=0.); quick=max([math.hypot(*x[2][1:3]) for x in sl],default=0.)
    fell=any(p['a'].dive and p['a'].dive.fall for _,p,*_ in r); return max(x[3] for x in r[120:]),far,quick,fell,max(p['a'].imbalance for _,p,*_ in r)
if __name__=='__main__':
    kw=dict(grip=G,turf=(U,0)); J=[(k,v,a) for k,v,a in (('stop',6.,0),('cut',4.,90),('cut',6.,90),('cut',5.,180))]; N=6
    with ProcessPoolExecutor(2) as e: R=list(e.map(one,[(*j,k,kw) for j in J for k in range(N)],chunksize=2))
    for i,j in enumerate(J):
        r=R[i*N:i*N+N]; print(j,'asks %.2f'%max(x[0] for x in r),'slid cm',[round(x[1]*100) for x in r],'m/s %.1f'%max(x[2] for x in r),'fell',sum(x[3] for x in r),'worst balance %.2f'%max(x[4] for x in r))
