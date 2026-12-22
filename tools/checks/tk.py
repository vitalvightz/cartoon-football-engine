import sys as _sys; _sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))),__import__('os').path.dirname(__import__('os').path.abspath(__file__)),__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../viz']
# tackles: standing on the ball, on the shin, slide, reach round
from low import *
def settled(p):
    for n in range(240): p=p.advance(n/240,(n+1)/240,**L)
    return p
def tackle(tech,ax,ay,avx,bx,by,bvx,ballx,bally,face_b,name,secs=1.2,ballv=0.,delay=.02,q=D,w=D,rnd=False,low=0.,trail='fold',drive=0.,aim=None,**more):
    a=body(q,ax,ay,avx,0,aim or (ballx,bally),0); b=body(w,bx,by,bvx,0,(bx+10*bvx,by) if bvx else (bx,by),face_b)
    pl={k:pc.with_gait(k,p,0.) for k,p in dict(a=a,b=b).items()}
    if low: pl['a']=settled(pose(pl['a'],(.2,0.),low,(-.1,.3),(-.1,-.3)))
    to=1. if low else 0.
    if low: pl['b']=settled(pl['b'])
    ball=BallState((ballx,bally,BALL_RADIUS),(ballv,0.,0.))
    lim=dict(L,**(pl['a'].capacity or {})); p=pc.plan_ground_touch(ball,pl['a'],'a',(1.,0.),action='tackle_contact',quality=.75,delay=delay,limits=lim,time_origin=to,surface=pc.DEFAULT_SURFACE,technique=tech,others={'b':pl['b']} if rnd else None,trail=trail,drive=drive,**more)
    ex=set(); res={}; used={}; planned=p is not pl['a']; pl['a']=p; rows=[]; inc=None; push={}; orig=P.pushed
    def spy(self,pushes,time,dt,c=None):
        k=(round(self.position[0],6),round(self.position[1],6)); push[k]=(sum(i[0] for i,*_ in pushes),sum(i[1] for i,*_ in pushes),c is not None); return orig(self,pushes,time,dt,c)
    P.pushed=spy; J={'a':[0,0,0],'b':[0,0,0]}; hits=[]
    try:
        for n in range(int(secs*260)):
            push.clear(); t0=ball.elapsed; before=pl
            ex=pc.overlapping(ball,pl,ex,to+t0,L,release=res,hold={k for k,v in res.items() if v==t0}); ball,pl,ev=pc.advance_tick(ball,pl,limits=L,body_contacts=True,exclude=ex,time_origin=to)
            for e in ev:
                if e['kind']=='player_contact': e=pc.consume_deliberate(e,pl,used); ball=pc.resolve_contact(ball,e,'max_mass',pc.DEFAULT_SURFACE); ex=set(ex)|{e['player']}; res[e['player']]=ball.elapsed
            hits+=[(round(e['time'] if 'time' in e else ball.elapsed,2),e.get('player'),e.get('zone'),e.get('action')) for e in ev if e['kind']=='player_contact']
            if inc is None: inc=pc.challenge_contact('a','b',before,pl,to+t0,to+ball.elapsed,tech)
            for k,p in pl.items():
                h=[v for q_,v in push.items() if math.dist(q_,p.position)<.06]
                if h: J[k][0]+=h[0][0]; J[k][1]+=h[0][1]; J[k][2]+=h[0][2]
            rows.append((to+ball.elapsed,pl,ball))
    finally: P.pushed=orig
    return f"== {name}: planned {planned} via {len(pl['a'].control.sweep.waypoints) if pl['a'].control else 0} ball {ball.position[0]-ballx:+.2f},{ball.position[1]-bally:+.2f} hits {hits[:3]} | impulse a {J['a'][0]:.0f},{J['a'][1]:.0f} caught {J['a'][2]} b {J['b'][0]:.0f},{J['b'][1]:.0f} caught {J['b'][2]}\n   evidence "+(f"{inc['zone']} t={inc['time']:.2f} closing {inc['closing_speed']:.1f} rel {inc['relative_speed']:.1f}" if inc else 'none')+'\n'+repl(name,rows), rows
T={
 'late_shin':('standing',20,34.1,2.5,20.95,34.,0,21.25,34.1,pi/2),
 'stand_ball':('standing',20,34,1.,21.05,34.35,0,20.85,34.,pi),
 'stand_shin':('standing',20,34.1,1.,20.75,34.,0,21.0,34.1,pi/2),     # ball beyond b's planted leg
 'reach_round':('standing',20,34,0,20.55,34.,0,21.05,34.25,0),        # from behind, ball in front of b
 'slide_legs':('sliding',18.2,34,4.5,20.6,34.,0,20.35,34.,pi/2),
 'slide_run':('sliding',20,34,5.,22.4,34.1,2.5,22.0,34.,0),
}
def jt(n): return tackle(*T[n],n)[0]
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e:
        for x in e.map(jt,sys.argv[1:] or T): print(x)
