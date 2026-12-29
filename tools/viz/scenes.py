"""Scenes for draw.py: each runs the real physics clock and returns [(time, players, ball)].

Needs the connected body module (physics with body contacts, slides and
falls). Nothing here is used by the engine."""
import math,sys
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import physics as pc
from tests import test_contacts
from ball import BallState,BALL_RADIUS,FootControl,LimbSweep
from body import steady_gait,movement_style
from movement import PhysicalPlayer as P,PlayerIntent as I,BodyPose,Reach
pc.settings.CONNECTED_LEG_GEOMETRY=True
pi=math.pi; N=None; cl=lambda x,a,b:max(a,min(b,x)); TEST=test_contacts.PlayerContactTests(); PLAYER=TEST.player; FEET=((0.,.55),(0.,-.25))
L=dict(top=8.5,accel=5.5,brake=7.,lateral_accel=6.,turn_rate=math.radians(400),side_speed=4.5,back_speed=5.5)
def deep(x,y):
    """How far two collision parts are into each other (m); negative apart."""
    return max(pc.thick(x,m[0])+pc.thick(y,m[1])-m[3] for m in pc.meeting(x,y,math.inf))
def ath(kg=76,s=75,b=75,h=1.80,agi=75,pace=75,acc=75,stam=75,ant=75,dec=75,fit=100,aggr=75,**more):
    """the engine's own attribute mapping (engine.capacity/abilities)"""
    P_,A_,G_,B_,ST=(x/99 for x in (pace,acc,agi,b,stam))
    def fat(e): return 1-(.42-.32*ST)*(1-(1-.8*cl((100-fit)/65,0,1))**e)
    top=4.5+6.4*P_**1.4; a0=2.2+5*(3*A_**2-2*A_**3); sp,pu,stp=fat(1.4),fat(1.6),fat(1.9)
    ratio=(.55+.06*G_+.04*B_)/1.3; lo,hi=1e-6,1-1e-9
    for _ in range(60):
        k=(lo+hi)/2
        if k/-math.log(1-k)>ratio: lo=k
        else: hi=k
    cap=dict(top=top*sp,side_speed=top*(.55+.1*G_)*sp,back_speed=top*(.55+.12*G_)*sp,accel=a0*pu,lateral_accel=a0*(.85+.25*G_+.1*B_)*pu,
             brake=1.3*a0*stp,brake_taper=k,falloff=2.,turn_rate=math.radians(180+320*G_),turn_slow=1.9-.5*B_)
    w=(.6*ant+.4*dec)/99*(.72+.28*fit/100)
    return dict(mass=float(kg),strength=s,balance=b,height=h,capacity=cap,reaction=.18+.2*(1-min(1,w)),freshness=fat(3.5),**more)
D=ath()
def body(q,x,y,vx,vy,tg,f):
    q=dict(q); q.pop('_stance',None); return P((x,y,vx,vy),f,I(tg,f,0.,0.),**q)
def ph(p,phase,key='a'):   # start the stride at a chosen phase
    g=steady_gait(p.position,p.state[2:],p.facing,p.height,phase,0.,movement_style(key,p.gait_style,p.balance))
    z,v,*r=g.rise     # the steady pose steps down at toe-off; a body does not fall that fast
    return replace(p,gait=replace(g,rise=(z,max(-.7,min(.7,v)),*r)))
def still(q,x,y,f,**k): return replace(body(q,x,y,0,0,(x,y),f),**k)
def pressb(w,x=20.62,v=0.,far=3.): return body(w,x,34,-v,0,(x-far,34),pi)       # comes from +x, heading -x
def pose(p,lean=(0.,0.),low=0.,l=None,r=None): return replace(p,pose=BodyPose(p.facing,lean,(.2,.25),(l,r),low))
R2=lambda k,p,g=0.:(Reach(k,p,g),Reach(k,p,g))
def arms(p,l=None,r=None): return replace(p,arms=(l,r))
AS={
 'shove':lambda q=D,w=D:dict(a=arms(body(q,20,34,0,0,(20,34),0),*R2('b',1.)),b=body(w,20.6,34,0,0,(20.6,34),0)),          # from behind
 'shirt':lambda q=D,w=D:dict(a=arms(ph(body(q,20,34,5,0,(80,34),0),.2,'a'),Reach('b',-.8,1.)),b=ph(body(w,20.5,34.25,5.3,0,(80,34.25),0),.5,'b')),
 'hold':lambda q=D,w=D:dict(a=arms(body(q,20,34,0,0,(20,34),0),Reach('b',0.,1.),Reach('b',0.,1.)),b=body(w,20.55,34,0,0,(20.55,34),0)),   # marker holds one who runs off
}
LS=dict(
 low_rear=lambda q=D,w=D:dict(a=pose(still(q,20,34,pi),(.35,0.),.12,(.0,.32),(.0,-.32)),b=pressb(w,20.7)),
 low_side_on=lambda q=D,w=D:dict(a=pose(still(q,20,34,pi/2),(.1,.1),.12,(0.,.35),(0.,-.35)),b=pressb(w,20.75)),
 hazard=lambda q=D,w=D:dict(a=pose(body(q,20,34,0,0,(20,34.1),pi/2),(0.,0.),.15,(.55,.05),None),b=ph(body(w,20.2+2*.75,34.55,-2,0,(5,34.55),pi),.2,'b')),
)
def tick(ball,pl,struck,used):
    """One tick, whoever the ball touches playing it. (Left unanswered, a touch comes again at once and time stands still.)"""
    struck=pc.still_struck(ball,pl,struck,ball.elapsed,L); ball,pl,ev=pc.advance_tick(ball,pl,limits=L,body_contacts=True,exclude_zones=struck,time_origin=0.)
    for e in ev:
        if e['kind']=='player_contact': e=pc.consume_deliberate(e,pl,used); ball=pc.resolve_contact(ball,e,'max_mass',pc.DEFAULT_SURFACE); struck[e['player'],e['zone']]=ball.elapsed
    return ball,pl,struck
def runl(name,secs=1.6,q=D,w=D,pl=None,ball=None,change=None):
    ball=ball or BallState((80.,10.,BALL_RADIUS)); pl=pl or LS[name](q,w); rows=[]; struck={}; used={}
    while ball.elapsed<secs-1e-6:
        if change: pl=change(len(rows),pl)
        ball,pl,struck=tick(ball,pl,struck,used); rows.append((ball.elapsed,pl,ball))
    return rows
TK={
 'late_shin':('standing',20,34.1,2.5,20.95,34.,0,21.25,34.1,pi/2),
 'stand_ball':('standing',20,34,1.,21.05,34.35,0,20.85,34.,pi),
 'reach_round':('standing',20,34,0,20.55,34.,0,21.05,34.25,0),        # from behind, ball in front of b
}
def tackle(tech,ax,ay,avx,bx,by,bvx,ballx,bally,face_b,secs=1.2,ballv=0.,trail='fold',drive=0.,aim=None,**more):
    a=body(D,ax,ay,avx,0,aim or (ballx,bally),0); b=body(D,bx,by,bvx,0,(bx+10*bvx,by) if bvx else (bx,by),face_b)
    pl={k:pc.with_gait(k,p,0.) for k,p in dict(a=a,b=b).items()}; ball=BallState((ballx,bally,BALL_RADIUS),(ballv,0.,0.))
    pl['a']=pc.plan_ground_touch(ball,pl['a'],'a',(1.,0.),action='tackle_contact',quality=.75,delay=.02,limits=dict(L,**(pl['a'].capacity or {})),time_origin=0.,surface=pc.DEFAULT_SURFACE,technique=tech,trail=trail,drive=drive,**more)
    struck={}; used={}; rows=[]
    for n in range(int(secs*260)): ball,pl,struck=tick(ball,pl,struck,used); rows.append((ball.elapsed,pl,ball))
    return rows
def pair(x,y,lean=.25,accel=5.5,feet=FEET,qa={},qb={},low=.12):
    a=replace(PLAYER(20.,34.,0.,0.,(20.,34.),pi/2,**qa),pose=BodyPose(pi/2,(.1,lean),(.2,.25),feet,low) if feet else None)
    b=PLAYER(x,y,0.,0.,(x-3,34.),pi,**{'mass':76.01,**qb}); b=replace(b,capacity=dict(TEST.limits,accel=accel))
    return a,b
def hip(kind='late',c=2.5,u=2.5,face=0.,lean=.35,low=.12,secs=1.8,qa=None,qb=None,back=.35,pa=.35,pb=.6,late=.22,feet=((.05,.28),(.05,-.28))):
    """Shielder comes across from -y into the lane at x=20 with its back to a
    defender running +x, meets it with the hips as it arrives, then goes."""
    T=.5; q=qa or ath(); w=qb or ath()
    a=ph(body(q,20.,34-u*T,0.,u,(20.,34.),face),pa,'a')
    b=ph(body(w,20-.5-c*T,34,c,0,(21.2,34),0.),pb,'b')
    b=replace(b,capacity={**b.capacity,'top':c,'side_speed':min(c,4.5),'back_speed':min(c,5.5)})
    P={'a':a,'b':b}; ball=BallState((21.6,34.,BALL_RADIUS)); rows=[]; stage=0; hit=None
    if True:
        for k in range(round(secs*240)):
            t=k/240; a,b=P['a'],P['b']; gap=a.position[0]-b.position[0]
            if kind!='none' and stage==0 and gap<.4+max(0.,b.state[2]-a.state[2])*late:
                # The last moment: low, feet wide, backside back into them.
                a=replace(a,pose=BodyPose(face,(lean,0.),(.2,.25),feet,low),active=replace(a.active,target=(a.position[0]-back,34.),facing=face)); stage=1
            if stage==1 and hit is not None and t>hit+.22:
                a=replace(a,pose=None,active=replace(a.active,target=(24.,34.4),facing=0.)); stage=2
            P={'a':a,'b':b}
            ball,P,_=pc.advance_tick(ball,P,limits=L,body_contacts=True)
            Z={i:pc.body_zones(i,P[i],ball.elapsed) for i in 'ab'}
            tc=sorted((deep(m,n),m.zone,n.zone) for m in Z['a'] for n in Z['b'] if deep(m,n)>0)
            if tc and hit is None: hit=ball.elapsed
            rows.append((ball.elapsed,P,tc[::-1][:3],stage,ball))
    return [(t,P,ball) for t,P,_,_,ball in rows]
def fallen(v,t0,spin,side,secs=4.5,**more):
    a=PLAYER(20.,34.,v,0.,(20.+20*v,34.),0.); b=PLAYER(60.,10.,0.,0.,(60.,10.)); a=replace(a,capacity=(lambda c:dict(c,top=v,side_speed=min(v,c['side_speed']),back_speed=min(v,c['back_speed'])))(a.capacity or TEST.limits))
    a=replace(a,**more); n0=round(t0*240)
    def trip(tick,players):
        q=players['a']
        if tick!=n0: return players
        q=replace(q,spin=q.spin+spin,upset_at=tick/240); return {**players,'a':q._fall((1.,side),tick/240)}
    return TEST.run_pair(a,b,secs,trip)
def slide(v,av,ang,off,secs=3.6,ball=1.6,trail='fold',**more):
    """b sprints along +x at v; a slides in at av from ang (0 = from behind) at where b will be; off: how late (m)."""
    T_=.55; bx,by=30.,34.; c,s=math.cos(ang),math.sin(ang); mx,my=bx+v*T_-off,by
    b=body(ath(),bx,by,v,0,(bx+30,by),0.); b=replace(b,capacity={**b.capacity,'top':max(v,b.capacity['top'])})
    b=replace(b,**more)
    a=body(ath(),mx-c*(av*T_+.75),my-s*(av*T_+.75),av*c,av*s,(mx+c,my+s),ang); a=replace(a,mass=76.01,capacity={**a.capacity,'top':max(av,a.capacity['top'])})
    pl={k:pc.with_gait(k,p,q) for (k,p),q in zip(dict(a=a,b=b).items(),(0.,0.))}
    bl=BallState((mx+.25*c,my+.25*s,BALL_RADIUS)); lim=dict(L,**(pl['a'].capacity or {}))
    p=pc.plan_ground_touch(bl,pl['a'],'a',(c,s),action='tackle_contact',quality=.75,delay=.02,limits=lim,time_origin=0.,surface=pc.DEFAULT_SURFACE,technique='sliding',trail=trail)
    pl['a']=p; far=BallState((80.,10.,BALL_RADIUS)); rows=[]; t=0.
    bl=far
    for n in range(int(secs*240)):
        t0=bl.elapsed; bl,pl,ev=pc.advance_tick(bl,pl,limits=L,body_contacts=True,exclude=set(),time_origin=0.); rows.append((bl.elapsed,pl,bl))
    return rows
def FA(kind):
    k=dict(lean=.4) if kind=='hold' else dict(low=0.,lean=0.,feet=((0.,.12),(0.,-.12)))
    a,b=pair(20.78,34.05,**k)
    return runl('x',1.7,pl=dict(a=a,b=b),ball=BallState((18.6,34.1,.11)))
far=lambda x,y:BallState((x,y,BALL_RADIUS))
def burst(u=3.,into=1.,c=2.5,T=.45):
    p=body(ath(),20+into*T,33.9-u*T,-into,u,(20-into*.5,33.9+u*.35),pi/2); p=pose(p,(.12,-.2),.1)
    b=body(ath(),20-.45-c*T,34,c,0,(20.9,34),0.); b=replace(b,capacity={**b.capacity,'top':c,'side_speed':c,'back_speed':c})
    return dict(a=ph(p,.35,'a'),b=ph(b,.6,'b'))
def far3(rows): return [(t,p,BallState((80.,10.,BALL_RADIUS))) for t,p,_ in rows]
@contextmanager
def heedless(**who):
    """Those players get ready for no hit (1), out of nobody's way (2) or flinch from no ball (4) (physics.contacts.heedless)."""
    from physics.contacts import heedless as those
    those.update(who)
    try: yield
    finally: those.clear()
def BP(v,un=0):
    a=PLAYER(20.,34.,0.,0.,(20.,34.),pi/2); b=PLAYER(20.62+v*.6,34.05,-v,0.,(19.9,34.05),pi,mass=76.01); b=replace(b,capacity=dict(TEST.limits,top=v,side_speed=min(v,4.5),back_speed=min(v,5.5)))
    if un: a=replace(a,reaction=9.)
    # (it knows nothing of the runner, but its feet react as anyone's do)
    if un:
        a=replace(a,reaction=.28)
        with heedless(a=1): return far3(TEST.run_pair(a,b,2.))
    return far3(TEST.run_pair(a,b,2.))
def BR():
    a=PLAYER(20.,34.,5.,0.,(60.,34.)); b=PLAYER(20.1,35.7,5.,-2.5,(29.,29.),mass=76.01)
    return far3(TEST.run_pair(a,b,2.))
def HI(v,secs=1.7):
    p,q=pair(21.,34.,lean=.35); q=replace(q,state=(20.62+v*.7,34.,-v,0.),active=replace(q.active,target=(12.,34.))); q=replace(q,capacity=dict(q.capacity,accel=5.5,top=v,side_speed=min(v,q.capacity['side_speed']),back_speed=min(v,q.capacity['back_speed'])))
    return far3(TEST.run_pair(p,q,secs))
# title, names, runner, camera yaw (deg), seconds before/after contact
SCN={
 'shield_rear':('Shielding with the back to the defender: low, wide stance','Shielder','Defender',lambda:runl('low_rear',2.6,ball=far(19.,33.75)),-62,(-.15,.95)),
 'shield_side':('Side-on shielding: low, wide stance, ball on the far side','Shielder','Defender',lambda:runl('low_side_on',2.6,ball=far(18.95,34.1)),-60,(-.15,.95)),
 'shield_hold':('Side-on, low, far foot propped, leaning in: holds its ground','Shielder','Defender',lambda:FA('hold'),-60,(-.1,.9)),
 'shield_give':('Side-on but upright: driven back, stays on its feet','Shielder','Defender',lambda:FA('give'),-60,(-.1,1.1)),
 'hazard_hip':('Hazard step: backs the hips in at the last moment, then goes','Shielder','Defender',lambda:hip(secs=1.5),-65,(-.25,.6)),
 'hazard':('Hazard step: bursting across the defender','Shielder','Defender',lambda:runl('x',2.,pl=burst(),ball=far(20.95,34.25)),-65,(-.25,.6)),
 'tackle_ball':('Standing tackle that goes for the ball','Tackler','Ball carrier',lambda:tackle(*TK['stand_ball']),-70,(-.15,.5)),
 'tackle_shin':('Late standing tackle: misses the ball, catches the foot','Tackler','Ball carrier',lambda:tackle(*TK['late_shin']),-70,(-.15,.6)),
 'slide_two':('Two-footed lunge at 21.6 km/h: both legs straight','Tackler','Ball carrier',lambda:tackle('sliding',17.6,34,6.,20.6,34.,0,20.3,33.95,pi/2,secs=2.2,trail='along',drive=1.),-70,(-.45,.75)),
 'slide_scissors':('Scissors slide at 21.6 km/h: a leg either side, closing','Tackler','Ball carrier',lambda:tackle('sliding',17.6,33.95,6.,20.75,34.,0,20.35,33.7,pi/2,secs=2.2,trail='apart',drive=1.),-70,(-.45,.75)),
 'slide_hook':('Hook slide: both running the same way, foot goes in front and keeps the ball','Tackler','Ball carrier',lambda:tackle('sliding',20.,34,5.,20.9,32.85,4.5,21.2,33.5,0.,secs=2.2,ballv=4.5,keep=True,aim=(60.,34.)),-70,(-.45,.75)),
 'slide_high':('Off the floor with studs showing, 21.6 km/h','Tackler','Ball carrier',lambda:tackle('sliding',17.5,34,6.,20.75,34.05,0,20.35,33.75,pi/2,secs=2.2,leap=1.8,studs=1.,drive=1.),-70,(-.45,.75)),
 'slide':('Sliding tackle, ball 2.4 m away','Tackler','Ball carrier',lambda:tackle('sliding',17.95,34,4.5,20.6,34.35,0,20.35,33.8,pi/2,secs=2.2),-70,(-.45,.75)),
 'slide_near':('Sliding tackle, ball close: more upright','Tackler','Ball carrier',lambda:tackle('sliding',19.1,34,4.5,20.6,34.35,0,20.35,33.8,pi/2,secs=2.2),-70,(-.45,.75)),
 'slide_far':('Sliding tackle at full stretch, ball 3.2 m away','Tackler','Ball carrier',lambda:tackle('sliding',17.15,34,6.,20.6,34.35,0,20.35,33.8,pi/2,secs=2.2),-70,(-.45,.75)),
 'reach_round':('Reaching round from behind for the ball','Tackler','Shielder',lambda:tackle(*TK['reach_round']),-60,(-.1,.6)),
 'arm_shield':('Side-on shielding with the near arm held out','Shielder','Defender',lambda:runl('x',1.5,pl=dict(a=arms(pose(still(D,20,34,pi/2),(.1,.1),.12,(0.,.35),(0.,-.35)),N,Reach('b',.5)),b=pressb(D,20.95)),ball=far(18.95,34.1)),-60,(-.15,.6)),
 'arm_rear':('Back to a defender: turns side-on and bars them with the forearm','Shielder','Defender',lambda:runl('rear',1.5,pl=dict(a=arms(pose(still(D,20,34,pi),(.1,.1),.12,(0.,.35),(0.,-.35)),Reach('b',.5),N),b=body(D,20.95,34,-.8,0,(18.,34.),pi)),ball=far(18.95,34.1)),-60,(-.1,1.)),
 'arm_shove':('Two-handed shove in the back','Pusher','Opponent',lambda:runl('x',1.4,pl=AS['shove'](),ball=far(80.,10.)),-60,(-.1,.6)),
 'arm_shirt':('Pulling a runner back by the shirt','Holder','Runner',lambda:runl('x',1.6,pl=AS['shirt'](),ball=far(80.,10.)),-60,(-.1,.9)),
 'arm_hold':('Holding a player who tries to run off','Marker','Runner',lambda:runl('x',1.6,pl=AS['hold'](),ball=far(80.,10.),change=lambda n,pl:{**pl,'b':pl['b'].target((30.,34.),0.,n/240,0.)} if n==72 else pl),-60,(-.1,1.1)),
 'bump_side':('Unaware, bumped from the side at 6.5 km/h: on the edge of falling','Bumped player','Runner',lambda:BP(1.8,un=1),-65,(-.1,.75)),
 'bump_fall':('Unaware, hit from the side at 14.4 km/h: goes down','Bumped player','Runner',lambda:BP(4.,un=1),-65,(-.1,.6)),
 'bump_run':('Running, shoulder-barged from the side','Bumped player','Runner',lambda:BR(),-25,(-.1,.85)),
 'shield_run_in':('Set low and leaning in, hit at 12.6 km/h','Shielder','Defender',lambda:HI(3.5),-60,(-.1,.85)),
 'pile':('Runs onto the player he knocked down and goes over him','Shielder','Defender',lambda:HI(3.5,4.),-60,(-.1,.85)),
 'trip_over':('Runs into a standing player, then over him','Runner','Standing',lambda:far3(TEST.run_pair(PLAYER(17.,34.,5.,0.,(60.,34.)),PLAYER(20.,34.,0.,0.,(20.,34.),mass=76.01),3.4)),-60,(-.1,.85)),
 'leg_to_leg':('Late step across: leg meets leg','Shielder','Runner',lambda:runl('hazard',1.6),-110,(-.2,.45)),
}

def LONE(dv,dirn,v=0.,face=0.,h=1.05,**k):
    """one player given a sudden velocity change dv (m/s) towards dirn (deg from facing, left +)"""
    a=PLAYER(20.,34.,v*math.cos(face),v*math.sin(face),(20.+20*v*math.cos(face),34.+20*v*math.sin(face)) if v else (20.,34.),face,**k); b=PLAYER(60.,10.,0.,0.,(60.,10.))
    d=math.radians(dirn)+face
    def knock(tick,players):
        a=players['a']
        return {**players,'a':a.pushed((((a.mass*dv*math.cos(d)/24,a.mass*dv*math.sin(d)/24),h,0.),),tick/240,1/240)} if 48<=tick<72 else players
    return far3(TEST.run_pair(a,b,4.2,knock))
SCN.update(lone_side=('Knocked over sideways','P','x',lambda:LONE(2.6,90),-25,0),lone_back=('Knocked over backwards','P','x',lambda:LONE(2.4,180),-70,0),
 lone_front=('Pushed over forwards','P','x',lambda:LONE(4.,0),-70,0),lone_run=('Knocked down at a run','P','x',lambda:LONE(2.8,60,5.),-70,0),lone_sprint=('Knocked down at a sprint','P','x',lambda:LONE(2.8,75,8.),-70,0))
def JOG(style,name='a',v=5.,low=0.):
    """one player running, or standing low, with a running style's hand habits"""
    from body import movement_style
    from dataclasses import replace
    a=PLAYER(20.,34.,v,0.,(80.,34.) if v else (20.,34.)); b=PLAYER(60.,10.,0.,0.,(60.,10.))
    if low: from movement import BodyPose; a=replace(a,pose=BodyPose(0.,(.1,.35),(.2,.25),((.05,.25),(.05,-.25)),low))
    s=movement_style(name,style)
    return far3(TEST.run_pair(a,b,1.6,lambda n,p: {**p,'a':replace(p['a'],gait=replace(p['a'].gait,style=s))} if p['a'].gait else p))
SCN.update({f'lone_hands_{k}':(f"Runs at 18 km/h, style '{k}'",'P','x',(lambda k=k:JOG(k)),-70,0) for k in ('textbook','loose_elbows','powerful','pumping_arms','wide_carriage')})
SCN.update({f'lone_braced_{n}':(f'Braced low, player {n}','P','x',(lambda n=n:JOG('textbook',f'p{n}',0.,.12)),-70,0) for n in range(6)})
def FALLEN(*a,**k):
    return far3(fallen(*a,**k))
def HOP(*a): return SPR(*a,reaction=.2)
def SPR(*a,**k): return slide(*a,**k)
def FREE(speed):    # its legs taken with neither foot on the turf
    gone=[]
    def trip(tick,players):
        p=players['a']; g=p.gait
        if gone or tick<120 or g.left.lift is None or g.right.lift is None or g.rise[1]<=0: return players
        gone.append(tick); return {**players,'a':p._fall((1.,0.),tick/240)}
    rows=TEST.run_pair(PLAYER(20.,34.,speed,0.,(80.,34.)),PLAYER(60.,10.,0.,0.,(60.,10.)),2.2,trip)
    return far3(rows)
SCN['lone_trip_free']=('Falls at 21.6 km/h with neither foot down','P','x',lambda:FREE(6.),-70,0)
SCN.update(lone_trip4=('Legs taken at 14.4 km/h','P','x',lambda:FALLEN(4.,.6,1.5,0.),-70,0),lone_trip7=('Legs taken at 25.2 km/h','P','x',lambda:FALLEN(7.,.65,-1.5,.1),-70,0),lone_trip7b=('Legs taken at 25.2 km/h, other leg','P','x',lambda:FALLEN(7.,.7,3.,-.2),-70,0),
 lone_trip9=('Legs taken at 32.4 km/h','P','x',lambda:FALLEN(9.,.6,1.5,0.),-70,0),
 lone_roll9=('Legs taken at 32.4 km/h: momentum alone','P','x',lambda:FALLEN(9.,.59,-2.,-.2),-70,0),lone_act7=('Legs taken at 27 km/h, and he makes the most of it','P','x',lambda:FALLEN(7.5,.45,0.,0.,6.,theatre=.9),-70,0),
 sprint_side=('Mistimed slide from the side, runner at 28.8 km/h','Tackler','Runner',lambda:SPR(8.,6.5,pi/2,-.6),-70,(-.1,.85)),
 hop_side=('Sees the slide coming and hops it, runner at 25.2 km/h','Tackler','Runner',lambda:HOP(7.,6.,math.pi/2,0.),-70,(-.1,.85)),
 hop_late=('Sees it a moment too late: clipped in the air','Tackler','Runner',lambda:HOP(6.5,6.,math.radians(130),-.6),-70,(-.1,.85)),
 sprint_front=('Mistimed slide from the front side, runner at 27 km/h','Tackler','Runner',lambda:SPR(7.5,6.,math.radians(130),-.6),-70,(-.1,.85)),
 sprint_behind=('Mistimed slide from behind, runner at 25.2 km/h','Tackler','Runner',lambda:SPR(7.,8.,math.radians(20),-.6),-70,(-.1,.85)))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'checks'))
def AV(T,v,g,off,react=.25,steady=True,only=False,secs=1.5):
    import os; os.environ['STEADY']='1' if steady else ''; os.environ['TT']=str(T)
    import sprintslide as ss, movement as mv
    ss.TT=T; B=ss.body
    if only: mv.SWERVES=()
    ss.body=lambda q,x,y,vx,vy,tg,f: replace(B(q,x,y,vx,vy,tg if vx or vy else (x,y),f),reaction=react)
    return ss.slide(v,6.,math.radians(g),off,secs)[1]
SCN.update(av_stand=('Standing, sees the slide: steps aside','Tackler','Standing',lambda:AV(.7,0.,130,0.),-70,(-.1,.85)),
 av_back=('Walking, sees the slide: holds back','Tackler','Walker',lambda:AV(.65,1.5,130,-.3),-70,(-.1,.85)),
 av_round=('Running at 25.2 km/h: goes round','Tackler','Runner',lambda:AV(.8,7.,130,0.),-70,(-.1,.85)),
 av_hopwalk=('Walking off: springs over the slide','Tackler','Walker',lambda:AV(.55,1.5,130,-.3,.2,False),-70,(-.1,.85)),
 av_hop35=('Jogging at 12.6 km/h: hops it','Tackler','Runner',lambda:AV(.65,3.5,130,0.),-70,(-.1,.85)),
 av_hopstand=('Standing, only a hop allowed','Tackler','Standing',lambda:AV(.9,0.,90,-.15,.2,True,True),-70,(-.1,.85)))

import sys as _s
def _mind(make,**kw):
    from dataclasses import replace
    import sprintslide as ss
    def go():
        old=ss.body; ss.body=lambda *a,**k: replace(old(*a,**k),**kw)
        try: return make()
        finally: ss.body=old
    return go
SCN.update(av_timid=('Bravery low: gets out of the way','Tackler','Timid',_mind(lambda:AV(.7,0.,130,.05),bravery=.1),-70,(-.1,.85)),
 av_brave=('Bravery high: stands and takes it','Tackler','Brave',_mind(lambda:AV(.7,0.,130,.05),bravery=.99),-70,(-.1,.85)))
def clipped(v=8.,g=130,off=.1,T=.6):
    import sprintslide as ss
    ss.TT=T
    with heedless(a=2,b=2): return far3(ss.slide(v,6.,math.radians(g),off,2.1)[1])
SCN['sprint_clip']=('Sprinter at 32.4 km/h clipped by a slide, stays up','Slider','Sprinter',clipped,-90,(-.1,.9))
SCN['sprint_clipfront']=(*SCN['sprint_clip'][:4],12,(-.1,.9))
def SLIP(kind,v,ang,k,grip=.7,secs=2.,**kw):
    import slip
    return [r[:3] for r in slip.run(kind,v,ang,(25.+7.3*k,20.+3.7*k),secs,grip=grip,**kw)]
SCN.update(slip_fall=('Wet pitch: cuts left at 14.4 km/h, foot goes from under him','P','x',lambda:SLIP('cut',4.,90,0),12,(-.1,.9)),
 slip_save=('Wet pitch: turns back at 18 km/h, slips and saves it','P','x',lambda:SLIP('cut',5.,180,3),-70,(-.1,.9)),
 slip_stop=('Dry pitch: hard stop from 14.4 km/h on a bad patch','P','x',lambda:SLIP('stop',4.,0,7,.97),-70,(-.1,.9)))
SCN.update(slip_cut=('Wet pitch: cuts left at 21.6 km/h, slips and saves it','P','x',lambda:SLIP('cut',6.,90,0),12,(-.1,.9)),
 slip_brake=('Wet pitch: brakes hard from 21.6 km/h, foot shoots forward','P','x',lambda:SLIP('stop',6.,0,4),-70,(-.1,.9)))
SCN['slip_cutside']=(*SCN['slip_cut'][:4],100,(-.1,.9))

SCN['headon6']=('Runs into a standing player at 23.4 km/h','Runner','Standing',lambda:far3(TEST.run_pair(PLAYER(17.,34.04,6.5,0.,(60.,34.04)),PLAYER(20.,34.,0.,0.,(20.,34.)),1.6)),-90,(-.1,.9))
def crash(v,up=None,gap=2.6,seconds=1.3):
    """Two run straight at each other at v m/s each; ``up``: when both jump."""
    from movement import Jump
    pair=[PLAYER(30-w*gap/2,30.,w*v,0.,(30+w*40,30.),0. if w>0 else pi) for w in (1,-1)]
    if up is not None: pair=[replace(p,jump=Jump(up,2.8,.25,(0.,0.))) for p in pair]
    return far3(TEST.run_pair(*pair,seconds))
SCN.update(air_headon6=('Both jump into each other at 21.6 km/h','A','B',lambda:crash(6.,.5,7.8),-90,(-.1,.9)),
           headon_both6=('Both run into each other at 21.6 km/h','A','B',lambda:crash(6.),-90,(-.1,.9)))
def SOLO(secs,v=0.,turn=None,jump=None,face=0.,to=(30.,30.)):
    """One player on their own: turned to ``turn`` degrees (going ``to``) at .2 s, or jumping (up m/s, push) at 1 s, meant from .5 s."""
    from movement import Jump
    p=body(ath(),30,30,v*math.cos(face),v*math.sin(face),(60,30) if v else (30,30),face); pl={'a':p}; ball=BallState((80.,60.,BALL_RADIUS)); rows=[]
    for n in range(int(secs*240)):
        t=n/240; a=pl['a']
        if turn is not None and n==48: pl={'a':a.target(to,math.radians(turn),t,0.)}
        if jump and n==120: pl={'a':replace(a,jump=Jump(t+.5,jump[0],.25,jump[1]))}
        ball,pl,_=pc.advance_tick(ball,pl,limits=L,body_contacts=True); rows.append((ball.elapsed,pl,ball))
    return rows
SCN.update(lone_turn90=('Turning 90 degrees on the spot','P','x',lambda:SOLO(1.4,turn=90),-70,0),lone_turn180=('Turning 180 degrees on the spot','P','x',lambda:SOLO(1.6,turn=180),-70,0),
 lone_jump=('Jumping from standing','P','x',lambda:SOLO(1.8,jump=(2.8,(0.,0.))),-70,0),lone_jumprun=('Jumping off a run at 18 km/h','P','x',lambda:SOLO(1.8,5.,jump=(2.6,(0.,0.))),-90,0),
 lone_run5=('Running at 18 km/h','P','x',lambda:SOLO(1.2,5.),-90,0),lone_cut90=('Cutting 90 degrees at 21.6 km/h','P','x',lambda:SOLO(1.6,6.,turn=90,to=(32.,60.)),-60,0),
 lone_about=('Turning right round at 29 km/h','P','x',lambda:SOLO(3.6,8.,turn=180,to=(0.,30.)),-90,(1.6,1.7)))

def BACK(away,face=0.,secs=1.6,top=None,change=None):
    """One player backing off from standing towards ``away`` degrees while facing ``face``, no faster than ``top``; at .8 s ``change`` = (away,face)."""
    p=body(ath(),30.,30.,0.,0.,(30.,30.),math.radians(face)); pl={'a':p}; ball=BallState((80.,60.,BALL_RADIUS)); rows=[]
    limits=L if top is None else {**p.capacity,'top':top,'side_speed':min(top,p.capacity['side_speed']),'back_speed':min(top,p.capacity['back_speed'])}
    if top is not None: pl={'a':replace(p,capacity=limits)}
    for n in range(int(secs*240)):
        if n==0 or change and n==192:
            if n: away,face=change
            a=pl['a']; pl={'a':a.target(tuple(p+30*w for p,w in zip(a.position,(math.cos(math.radians(away)),math.sin(math.radians(away))))),math.radians(face),n/240,0.)}
        ball,pl,_=pc.advance_tick(ball,pl,limits=L,body_contacts=True); rows.append((ball.elapsed,pl,ball))
    return rows
SCN.update(lone_backoff=('Backing off flat out','P','x',lambda:BACK(180.),-90,0),
 lone_jockey=('Jockeying side-on at 7 km/h','P','x',lambda:BACK(180.,45.,top=2.),-90,0),
 lone_jockey_front=('Jockeying side-on at 7 km/h, as the attacker sees it','P','x',lambda:BACK(180.,45.,top=2.),0,0),
 lone_jockey_switch=('Jockeying, then showing the other side','P','x',lambda:BACK(165.,35.,2.,2.5,(195.,-35.)),0,0))

def DUEL(secs=2.,gap=.62,v=0.,late=0.,arms_a=(N,N),styles=(None,None),up=2.8,**k):
    """Two players side by side who both jump for a high ball, ``b`` ``late`` s after ``a``."""
    from movement import Jump
    pl={key:replace(body(ath(),30,30+y,v,0,(60,30+y) if v else (30,30+y),0),gait_style=style) for key,y,style in (('a',0,styles[0]),('b',gap,styles[1]))}
    pl['a']=replace(pl['a'],arms=arms_a); ball=BallState((80.,60.,BALL_RADIUS)); rows=[]
    for n in range(int(secs*240)):
        t=n/240
        for key,at in (('a',.4),('b',.4+late)):
            if n==round(at*240): pl={**pl,key:replace(pl[key],jump=Jump(t+.5,up,.25,(0.,0.)))}
        ball,pl,_=pc.advance_tick(ball,pl,limits=L,body_contacts=True); rows.append((ball.elapsed,pl,ball))
    return rows
SCN.update(header=('Two players go up for the same header','Blue','Red',lambda:DUEL(),-20,(.8,1.6)),
 header_run=('Two players run and jump for the same header','Blue','Red',lambda:DUEL(v=3.,late=.05),-20,(.8,1.6)))
def HEADER(key='a',at=1.,balance=75,style=None,up=2.8,push=(0.,0.)):
    """One player's standing header that leaves about ``at`` s: his arms are his own, and a little different each time."""
    from movement import Jump
    pl={'a':replace(body(ath(),30,30,0,0,(30,30),0),balance=balance,gait_style=style)}; ball=BallState((80.,60.,BALL_RADIUS)); rows=[]
    pl={'a':pc.with_gait(key,pl['a'],0.)}
    for n in range(int((at+.5)*240)):
        if n==round((at-.5)*240): pl={'a':replace(pl['a'],jump=Jump(at,up,.25,push))}
        ball,pl,_=pc.advance_tick(ball,pl,limits=L,body_contacts=True)
        if ball.elapsed>at-1.: rows.append((ball.elapsed-at+1.,pl,ball))       # all on the clock of the jump
    return rows
SCN.update({f'lone_header_{n}':(f'Player {n+1}','P','x',(lambda n: lambda:HEADER(f'p{n}',balance=(35,50,65,75,85,95)[n]))(n),-50,(.8,1.5)) for n in range(6)})
SCN.update({f'lone_header_again_{n}':(f'Same player, jump {n+1}','P','x',(lambda n: lambda:HEADER('p1',1.+.13*n,balance=50))(n),-50,(.8,1.5)) for n in range(6)})
# A jump pushed each way at 5.4 km/h (he faces the x axis).
SCN.update({f'lone_header_{n}':(f'Jumping {n}','P','x',(lambda v: lambda:HEADER('p1',push=v))(v),-50,(.8,1.5))
            for n,v in dict(ahead=(1.5,0.),back=(-1.5,0.),left=(0.,1.5),right=(0.,-1.5)).items()})
def STRUCK(kmh=80.,far=10.,off=0.,secs=.9,heed=0,guard=False,way=0.):
    """One player standing as a ball is struck at his head from ``far`` m away, ``way`` degrees round to his left, to pass ``off`` m to its left;
    ``heed`` 4: it does not scare him. ``guard``: his hands may go up, as they do not yet in matches."""
    from unittest.mock import patch
    from tests.body_helpers import ball_arriving
    pl={'a':body(ath(),30,30,0,0,(30,30),0)}; c,s=math.cos(math.radians(way)),math.sin(math.radians(way))
    ball=ball_arriving((30.+far*c,30.+far*s,.3),(30.-off*s,30.+off*c,1.69),far/(kmh/3.6)); rows=[]
    with heedless(a=heed),patch("physics.settings.GUARD_FACE",guard):
        for n in range(int(secs*240)): ball,pl,_=pc.advance_tick(ball,pl,limits=L,body_contacts=True); rows.append((ball.elapsed,pl,ball))
    return rows
SCN.update(lone_flinch=('A shot at his head at 80 km/h from 10 m','P','x',STRUCK,-90,0),lone_flinch_front=('A shot at his head at 80 km/h from 10 m, from the front','P','x',STRUCK,-20,0),
 lone_flinch_side=('A shot that just misses his head, at 80 km/h from 10 m','P','x',lambda:STRUCK(off=.3),-20,0))
def GUARD(**more): return lambda:STRUCK(60.,guard=True,**more)
SCN.update(lone_guard=('Hands up to a ball at 60 km/h from 10 m','P','x',GUARD(),-90,0),lone_guard_front=('Hands up to a ball at 60 km/h from 10 m, from the front','P','x',GUARD(),-20,0),
 lone_guard_left=('Hands up to a ball at 60 km/h from his left','P','x',GUARD(way=60.),-20,0),lone_guard_miss=('Hands up to a ball that just misses, and down again','P','x',GUARD(off=-.35,secs=1.5),-20,0))
def LIMB(way=50.,takes=.25,far=.6,speed=0.,jump=False,mind=True,reach=(.5,-.25,.85),secs=1.2):
    """``a`` stands, or jumps, as a rival ``way`` degrees round to his left swings an arm up at his head at .3 s, or runs at him (km/h).
    ``mind`` off: as in matches, no rival's limb scares him."""
    from unittest.mock import patch
    from movement import Jump
    w=math.radians(way); x,y=30.+far*math.cos(w),30.+far*math.sin(w); v=speed/3.6; c,s=-math.cos(w),-math.sin(w)
    pl={'a':body(ath(),30.,30.,0,0,(30.,30.),0),'b':body(ath(),x,y,v*c,v*s,(x+30*c,y+30*s) if v else (x,y),w+math.pi)}; ball=BallState((80.,60.,BALL_RADIUS)); rows=[]
    if jump: pl['a']=replace(pl['a'],jump=Jump(.4,2.8,.25,(0.,0.)))
    still=(0,0,0); path=tuple(tuple(q*math.sin(math.pi*k/20)**2 for q in reach) for k in range(1,20))
    with patch('physics.settings.MIND_LIMBS',mind),patch('physics.settings.GUARD_FACE',mind):
        for n in range(int(secs*240)):
            if n==72 and not v: pl={**pl,'b':replace(pl['b'],control=FootControl(LimbSweep('right_hand',still,still,2*takes,60.,path),.3,1.,'hand_save'))}
            ball,pl,_=pc.advance_tick(ball,pl,limits=L,body_contacts=True); rows.append((ball.elapsed,pl,ball))
    return rows
def DOWN(mind=True):
    from unittest.mock import patch
    with patch('physics.settings.MIND_LIMBS',mind),patch('physics.settings.GUARD_FACE',mind): return AV(.7,0.,130,0.)
SCN.update(limb_elbow=('An arm swung up at his head','Him','Rival',lambda:LIMB(),-20,(0.,.5)),limb_slow=('A slower arm: his hands have time','Him','Rival',lambda:LIMB(takes=.5),-20,(0.,.6)),
 limb_behind=('The same arm from behind: unseen','Him','Rival',lambda:LIMB(way=180.),-20,(0.,.5)),limb_jump=('An arm at his head as he jumps for a header','Him','Rival',lambda:LIMB(jump=True),-20,(0.,.5)),
 limb_run=('A man runs at him at 14 km/h','Him','Runner',lambda:LIMB(far=3.2,speed=14.),-20,(-.6,.2)),limb_down=('Down after a slide, boots at his head','On the ground','Standing',DOWN,-70,(0.,.6)))
def CURVE(radius,v,secs=1.8):
    """One player running a curve to the left, facing where they go."""
    pl={'a':body(ath(),30.,30.,v,0.,(60.,30.),0.)}; ball=BallState((80.,60.,BALL_RADIUS)); rows=[]
    for n in range(int(secs*240)):
        a=pl['a']; h=math.atan2(a.state[3],a.state[2]); g=h+2/radius+.04
        if n%12==0: pl={'a':a.target(tuple(p+4*w for p,w in zip(a.position,(math.cos(g),math.sin(g)))),h,n/240,0.)}
        ball,pl,_=pc.advance_tick(ball,pl,limits=L,body_contacts=True); rows.append((ball.elapsed,pl,ball))
    return rows
SCN['lone_cut_front']=('Cutting 90 degrees at 18 km/h, seen from behind','P','x',lambda:SOLO(1.5,5.,turn=90,to=(31.5,36.)),180,0)
SCN['lone_curve']=('Running a tight curve at 21.6 km/h','P','x',lambda:CURVE(9.,6.),45,(-.1,.9))
def TOUCH(rating,speed=12.5,luck=(1.,1.,-1.,1.),secs=1.6):
    """A rolling pass to a waiting player's foot, which is as far off its plan
    as this rating's usually is, each time in the same way."""
    from ball import touch_spread
    surface=replace(pc.DEFAULT_SURFACE,sliding=True); a=pc.with_gait('a',body(D,20,34,0,0,(20,34),0.),0.); struck,used,rows={},{},[]
    ball=BallState((20.2+.9*speed,34.17,BALL_RADIUS),(-speed,0.,0.),(0.,-speed/BALL_RADIUS,0.))
    pl={'a':pc.plan_receiving_control(ball,a,'a',limits=L,time_origin=0.,reaction_delay=.25,surface=surface,
                                      miss=tuple(n*s for n,s in zip(luck,touch_spread(rating,70))))}
    while ball.elapsed<secs:
        struck=pc.still_struck(ball,pl,struck,ball.elapsed,L); ball,pl,ev=pc.advance_tick(ball,pl,limits=L,body_contacts=True,exclude_zones=struck,time_origin=0.,surface=surface)
        for e in ev:
            if e['kind']=='player_contact': e=pc.consume_deliberate(e,pl,used); ball=pc.resolve_contact(ball,e,'mid_mass',surface,pl,ball.elapsed); struck[e['player'],e['zone']]=ball.elapsed
        rows.append((ball.elapsed,pl,ball))
    return rows
SCN.update({f'lone_touch_{r}':(f'First touch rated {r}: a hard pass, the same bad luck','Receiver','x',(lambda r=r:TOUCH(r)),-75,(-.3,.4)) for r in (40,70,95)})
SCN.update(lone_stop=('Stopping from 25 km/h','P','x',lambda:SOLO(2.4,7.05,turn=0,to=(31.42,30.)),-90,0),lone_start=('Setting off from standing','P','x',lambda:SOLO(1.4,turn=0,to=(60.,30.)),-90,0),
 lone_cut60=('Cutting 60 degrees at 19 km/h','P','x',lambda:SOLO(1.8,5.2,turn=60,to=(46.,56.)),-60,0))
def ROUND(v,standing=False):
    """two running at each other, both meaning to go round; or one running into another who stands there unaware"""
    half=1.1*v+1; a=PLAYER(20.,34.,v,0.,(24+half,34.),0.)
    if standing: b=PLAYER(23.,34.,0.,0.,(23.,34.),0.); return far3(TEST.run_pair(a,b,3.6))
    b=PLAYER(20+2*half,34.,-v,0.,(16.,34.),math.pi)
    return far3(TEST.run_pair(*(replace(p,active=replace(p.active,yields=True)) for p in (a,b)),(2*half+2)/v/1.4))
SCN.update(round_run=('Running at each other at 25 km/h: both go round','A','B',lambda:ROUND(7.),-60,(-.1,.9)),
 knock_getup=('Runs into someone at 18 km/h; both go down and get up','Runner','Standing',lambda:ROUND(5.,True),-60,(-1.9,3.)))
