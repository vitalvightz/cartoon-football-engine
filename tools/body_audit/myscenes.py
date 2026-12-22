"""Audit scenes: solo movements added to the drawing tool's scenes. Simulation only."""
import sys,math,pickle,os
CACHE=os.environ.get('BODY_AUDIT_CACHE') or os.path.join(os.path.expanduser('~'),'.cache','body_audit')  # delete after an engine change
for d in('rows','skel'): os.makedirs(os.path.join(CACHE,d),exist_ok=True)
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT,os.path.join(ROOT,'tools','viz')]
from scenes import *
from dataclasses import replace
from movement import Jump
FAR=lambda:BallState((80.,60.,BALL_RADIUS))
def save(x,f):
    t=f'{f}.{os.getpid()}'  # several workers may build the same file
    with open(t,'wb') as o: pickle.dump(x,o)
    os.replace(t,f)
def solo(p,secs,change=None,skip=0.):
    pl={'a':p}; ball=FAR(); rows=[]
    for n in range(int(secs*240)):
        if change: pl={'a':change(n/240,pl['a'])}
        ball,pl,_=pc.advance_tick(ball,pl,limits=L,body_contacts=True)
        if ball.elapsed>=skip: rows.append((ball.elapsed,pl,ball))
    return rows
def run(v,secs=2.,skip=1.,q=None,face=0.,dirn=0.):
    q=q or ath(); cap=dict(q['capacity']); 
    for k in ('top','side_speed','back_speed'): cap[k]=v
    p=body(q,20,34,v*math.cos(dirn),v*math.sin(dirn),(20+60*math.cos(dirn),34+(20 if dirn else 0)*math.sin(dirn)),face)
    return solo(replace(p,capacity=cap),secs,skip=skip)
def curve(v=6.,rate=1.0,secs=2.2):
    p=body(ath(),30,20,v,0,(60,20),0.)
    def ch(t,p):
        h=p.facing+.35; x,y=p.position
        return p.target((x+6*math.cos(h),y+6*math.sin(h)),h,t,0.)
    return solo(p,secs,ch,.2)
def cut(ang,v=6.):
    p=body(ath(),30,30,v,0,(60,30),0.); s={}
    def ch(t,p):
        if t>=.5 and 'd' not in s:
            s['d']=1; h=math.radians(ang); return p.target((p.position[0]+15*math.cos(h),p.position[1]+15*math.sin(h)),h,t,0.)
        return p
    return solo(p,2.,ch,.4)
def turn_spot(ang):
    p=body(ath(),30,30,0,0,(30,30),0.)
    def ch(t,p):
        return p.target((30.,30.),math.radians(ang),t,0.) if abs(t-.2)<1e-6 or .2<t<.21 else p
    return solo(p,1.6,ch)
def stop(v=7.):
    p=body(ath(),30,30,v,0,(35.2,30),0.); return solo(p,1.8)
def start(): return solo(body(ath(),30,30,0,0,(60,30),0.),1.5)
def jump(vup=2.8,push=(0.,0.),v=0.):
    p=body(ath(),30,30,v,0,(60,30) if v else (30,30),0.); s={}
    def ch(t,p):
        if t>=.4 and 'd' not in s: s['d']=1; return replace(p,jump=Jump(t,vup,.25,push))
        return p
    return solo(p,1.7,ch,.2)
def kick(bx=.45,by=-.1,v=0.,vball=0.,t0=.0,action='kick',secs=.8,tech=None):
    p=body(ath(),20,34,v,0,(20+v*3+.0,34),0.); p=pc.with_gait('a',p,0.); ball=BallState((20+bx+v*.17,34+by,BALL_RADIUS),(vball,0.,0.)); pl={'a':p}
    pl['a']=pc.plan_ground_touch(ball,p,'a',(1.,0.),action=action,quality=.9,delay=.07,limits=dict(L,**p.capacity),time_origin=0.,surface=pc.DEFAULT_SURFACE,technique=tech)
    assert pl['a'].control is not None,'no kick planned'
    ex=set();res={};used={};rows=[]
    for n in range(int(secs*260)):
        t0=ball.elapsed; ex=pc.overlapping(ball,pl,ex,t0,L,release=res,hold={k for k,w in res.items() if w==t0}); ball,pl,ev=pc.advance_tick(ball,pl,limits=L,body_contacts=True,exclude=ex,time_origin=0.)
        for e in ev:
            if e['kind']=='player_contact': e=pc.consume_deliberate(e,pl,used); ball=pc.resolve_contact(ball,e,'max_mass',pc.DEFAULT_SURFACE); ex=set(ex)|{e['player']}; res[e['player']]=ball.elapsed
        rows.append((ball.elapsed,pl,ball))
    return rows
MY=dict(stand=lambda:solo(body(ath(),30,30,0,0,(30,30),0.),.3),walk=lambda:run(1.4,3.,1.),jog=lambda:run(3.),run5=lambda:run(5.),sprint=lambda:run(8.5),
 back=lambda:run(3.,dirn=math.pi,secs=2.),side=lambda:run(2.5,dirn=math.pi/2),curve=curve,cut45=lambda:cut(45),cut90=lambda:cut(90),cut135=lambda:cut(135),turn90=lambda:turn_spot(90),turn180=lambda:turn_spot(180),
 stop=stop,start=start,jump_up=jump,jump_run=lambda:jump(2.6,v=5.),kick_stand=lambda:kick(),kick_run=lambda:kick(.55,-.1,3.))
KEEP=['tackle_ball','tackle_shin','slide','slide_two','slide_far','shield_rear','shield_hold','hazard_hip','bump_side','bump_fall','bump_run','hop_side','hop_late','lone_side','lone_back','lone_front','lone_run','lone_trip7','lone_roll9','arm_shove','sprint_side','pile']
ALL={**MY,**{k:SCN[k][3] for k in KEEP}}
SRC=dict(rows=CACHE+'/rows')
def cached(name):
    f=f"{SRC['rows']}/{name}.pkl"
    if not os.path.exists(f):
        rows=ALL[name](); save(rows,f)
    return pickle.load(open(f,'rb'))
if __name__=='__main__':
    from multiprocessing import Pool
    import time,traceback
    def one(n):
        t=time.time()
        try: r=cached(n); return n,len(r),round(time.time()-t,1)
        except Exception as e: return n,'ERR',traceback.format_exc()[-400:]
    names=sys.argv[1:] or list(ALL)
    with Pool(4) as p:
        for r in p.imap_unordered(one,names): print(*r)
