import sys as _sys; _sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))),__import__('os').path.dirname(__import__('os').path.abspath(__file__)),__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../viz']
# mistimed slides into a sprinting player: how he goes down and rolls. args: none
import sys; sys.argv=['x','0']; S=__import__('os').path.dirname(__import__('os').path.abspath(__file__)); sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))),S]
from tk import *; import tk, os; TT=float(os.environ.get("TT",".55"))
from concurrent.futures import ProcessPoolExecutor
A=__import__('matrix').ath
def slide(v,av,ang,off,secs=3.6,ball=1.6,trail='fold',seed=0.):
    """b sprints along +x at v; a slides in at av from ang (0 = from behind) at where b will be; off: how late (m)."""
    T_=TT; bx,by=30.,34.; c,s=math.cos(ang),math.sin(ang); mx,my=bx+v*T_-off,by
    b=body(A(),bx,by,v,0,(bx+30,by),0.); b=replace(b,capacity={**b.capacity,'top':max(v,b.capacity['top'])})
    if os.environ.get('STEADY') and v: b=replace(b,active=replace(b.active,target=(bx+v*10,by),arrival=(v,0.),expected_at=10.))
    a=body(A(),mx-c*(av*T_+.75),my-s*(av*T_+.75),av*c,av*s,(mx+c,my+s),ang); a=replace(a,mass=76.01,capacity={**a.capacity,'top':max(av,a.capacity['top'])})
    pl={k:pc.with_gait(k,p,q) for (k,p),q in zip(dict(a=a,b=b).items(),(0.,seed))}
    bl=BallState((mx+.25*c,my+.25*s,BALL_RADIUS)); lim=dict(L,**(pl['a'].capacity or {}))
    p=pc.plan_ground_touch(bl,pl['a'],'a',(c,s),action='tackle_contact',quality=.75,delay=.02,limits=lim,time_origin=0.,surface=pc.DEFAULT_SURFACE,technique='sliding',trail=trail)
    planned=p is not pl['a']; pl['a']=p; far=BallState((80.,10.,BALL_RADIUS)); rows=[]; t=0.
    bl=far
    for n in range(int(secs*240)):
        t0=bl.elapsed; bl,pl,ev=pc.advance_tick(bl,pl,limits=L,body_contacts=True,exclude=set(),time_origin=0.); rows.append((bl.elapsed,pl,bl))
    return planned,rows
def tell(rows,k='b'):
    land=face=None; roll=peak=0.; end=None
    for t,p,_ in rows:
        q=p[k]; d=q.dive
        if d and d.fall and t>=d.landing_at:
            rel=q.facing-math.atan2(d.direction[1],d.direction[0])
            if land is None: land=(t,q.position,math.hypot(*q.state[2:]),math.degrees(math.remainder(rel,math.tau)),q.spin,t-d.launched_at)
            elif t<d.rising_at: roll+=math.remainder(rel-face,math.tau); peak=max(peak,abs(q.spin)); end=(t,q.position)
            face=rel
    if land is None: return 'stays up'
    end=end or land
    return 'down in %.2f s at %.1f m/s, facing %+.0f, spin %+.1f | rolls %+.2f turns (peak %.1f rad/s), travels %.1f m in %.1f s'%(land[5],land[2],land[3],land[4],roll/math.tau,peak,math.dist(end[1],land[1]),end[0]-land[0])
def go(a):
    try: pl,rows=slide(*a[1]); return a,pl,tell(rows)
    except Exception as e: return a,'!',repr(e)[:150]
if __name__=='__main__':
    R=math.radians
    jobs=[(n,(v,av,R(g),off)) for n,v,av,g in(('side',8.,6.5,90),('behind',7.,8.,20),('front side',7.5,6.,130),('jog side',4.,5.,90)) for off in(-.3,0.,.3,.6)]
    with ProcessPoolExecutor(4) as e:
        for a,pl,x in e.map(go,jobs): print(a[0],a[1][3],pl,x,flush=True)
