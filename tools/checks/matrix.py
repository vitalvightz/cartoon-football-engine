import sys as _sys; _sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))),__import__('os').path.dirname(__import__('os').path.abspath(__file__)),__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../viz']
# attribute contrast matrix. matrix.py [filter..] [--save F]
import sys,time as _t,statistics as st; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from aud import *
from movement import body_mass
import engine
cl=lambda x,a,b:max(a,min(b,x))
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
def body(q,x,y,vx,vy,tg,f): 
    q=dict(q); q.pop('_stance',None); return P((x,y,vx,vy),f,I(tg,f,0.,0.),**q)
def sim(pl,secs=1.6,push=None,caught=None):
    ball=BallState((80.,10.,BALL_RADIUS)); orig=P.pushed; tick={}; keys=list(pl); start={k:p for k,p in pl.items()}
    def spy(self,pushes,time,dt,c=None):
        if pushes: tick[self.position]=tuple(sum(i[k] for i,*_ in pushes)/dt for k in (0,1))
        return orig(self,pushes,time,dt,c)
    P.pushed=spy; o={k:dict(F=0.,J=0.,imb=0.,turn=0.,fall=0,rec=None,disp=None,dv=None,V=[0.,0.]) for k in pl}; first=None; f0={k:p.facing for k,p in pl.items()}; rows=[]
    try:
        for n in range(int(secs*240)):
            tick.clear(); before=pl; ball,pl,_=pc.advance_tick(ball,pl,limits=L,body_contacts=True); t=(n+1)/240
            if push and push[0]<=t<push[0]+.1:
                k,J,h=push[1:]; m=math.pi/2*math.sin(math.pi*(t-push[0])/.1)/24
                pl={**pl,k:pl[k].pushed(((tuple(j*m for j in J),h*pl[k].height,0.),),t,1/240)}
            if caught and abs(t-caught[0])<1/480: pl={**pl,caught[1]:orig(pl[caught[1]],(),t,1/240,caught[2:])}; first=t; hit={k:p for k,p in before.items()}
            rows.append((t,pl))
            if (tick or push and t>=push[0]) and first is None: first=t; hit=before
            if first is None: continue
            for k,p in pl.items():
                r=o[k]; h=hit[k]; e=t-first
                fv=next((v for q,v in tick.items() if math.dist(q,p.position)<.12),(0.,0.)); f=math.hypot(*fv); r['V']=[a+b/240 for a,b in zip(r['V'],fv)]; r['F']=max(r['F'],f); r['J']+=f/240
                r['imb']=max(r['imb'],min(1.,p.imbalance)); r['turn']=max(r['turn'],abs(math.degrees(math.remainder(p.facing-f0[k],math.tau))))
                if p.dive is not None: r['fall']=1
                if p.sway is not None and p.imbalance>.05 or p.dive is not None: r['rec']=e
                if e<=.8: j=math.hypot(*r['V']) or 1.; r['disp']=((p.position[0]-h.position[0]-h.state[2]*e)*r['V'][0]+(p.position[1]-h.position[1]-h.state[3]*e)*r['V'][1])/j
                if e<=.15: r['dv']=math.dist(p.state[2:],h.state[2:])
    finally: P.pushed=orig
    return o,first is not None,rows
def stride(p,phase,key): return ph(p,phase,key) if math.hypot(*p.state[2:])>.3 else p
def duels(qa,qb):
    """[(name, players)] roles, speeds, angles and phases"""
    out=[]
    for role in (0,1):
        q=(qa,qb) if not role else (qb,qa); ks='ab' if not role else 'ba'
        for c in (1.,2.,3.):
            for f in (0.,.33,.66):
                g=.54+.1*c; v=5.
                out.append((f'shoulder {c}',{ks[0]:ph(body(q[0],20,34-g/2,v,c/2,(80,34-g/2),0),f,ks[0]),ks[1]:ph(body(q[1],20,34+g/2,v,-c/2,(80,34+g/2),0),(f+.4)%1,ks[1])}))
        for v in (1.5,3.):   # role 0 runs into role 1 who stands: front and side
            for face in (pi,pi/2):
                out.append((f'charge {v}',{ks[0]:body(q[0],20-.6-.12*v,34,v,0,(24,34),0),ks[1]:body(q[1],20,34,0,0,(20,34),face)}))
        for v in (1.,2.):
            out.append((f'head-on {v}',{ks[0]:body(q[0],20,34,v,0,(24,34),0),ks[1]:body(q[1],20.6+.2*v,34,-v,0,(16,34),pi)}))
        out.append(('shove',{ks[0]:body(q[0],20,34,0,0,(23,34),0),ks[1]:body(q[1],20.6,34,0,0,(17.6,34),pi)}))
    return out
def struck(q,n,tv=0.,off=(0.,),air=0,one=0,stance=None,vs=(1.,1.8,2.6,3.4)):
    """player n in a condition, hit by the same standard player from front, side, back"""
    out=[]; H=ath()
    for v in vs:
        for face in (pi,pi/2,0.):
            for y in off:
                t=body(q,20,34,tv,0,(20+30*tv,34),face)
                t=pc.with_gait(n,t,0.)
                if air: t=replace(t,jump=Jump(.25,2.4,.3))
                if one: t=replace(t,gait=replace(t.gait,right=replace(t.gait.right,lift=t.gait.phase,land=t.gait.phase+.5)))
                if stance:
                    w,twist=stance; fx,fy=math.cos(face),math.sin(face)
                    ft={s:replace(getattr(t.gait,s),anchor=(20+(w if s=='left' else -w),34.+(.02 if s=='left' else -.02)),yaw=face+twist) for s in('left','right')}
                    t=replace(t,gait=replace(t.gait,**ft))
                out.append((f'hit {v}',{'h':body(dict(H,grip=.1,capacity=dict(H['capacity'],accel=.5,top=v+max(0.,tv),side_speed=(v+max(0.,tv))*.6,back_speed=(v+max(0.,tv))*.6)),20-.55-.45*(v+max(0,tv)-tv),34+y,v+max(0.,tv),0,(20.1+3*max(0.,tv),34+y),0),n:t}))
    return out
D=ath()
M={ # attribute duels
 'Strength v weight':(ath(60,88),ath(80,60)),'Extreme strength':(ath(70,99),ath(70,30)),'Extreme weight':(ath(60,80),ath(110,80)),
 'Strength v balance':(ath(s=95,b=40),ath(s=65,b=95)),'Height v stability':(ath(76,b=80,h=2.03),ath(76,b=80,h=1.68)),
 'Height v strength':(ath(h=1.98,s=60),ath(h=1.73,s=90)),'Aggression v strength':(ath(aggr=99,s=60),ath(aggr=40,s=90)),
 'Anticipation v strength':(ath(ant=95,s=65),ath(ant=40,s=90)),'Agility v strength':(ath(agi=95,s=60),ath(agi=40,s=95)),
 'Fatigue v strength':(ath(s=95,fit=35),ath(s=70)),'Reactions v strength':(ath(ant=95,dec=95,s=65),ath(ant=40,dec=40,s=95)),
 'Traction .97 v .35':(D,ath(grip=.35)),'Balance v agility':(ath(b=95,agi=40),ath(b=40,agi=95)),
 'equal (control)':(D,D)}
C={ # same standard hitter, two conditions
 'Feet: both v one':(struck(D,'a'),struck(D,'b',one=1)),'Grounded v airborne':(struck(D,'a'),struck(D,'b',air=1)),
 'Braced v unexpected':(struck(D,'a'),struck(dict(D,reaction=9.),'b')),
 'Stance: stable v twisted':(struck(D,'a',stance=(.28,0.)),struck(D,'b',stance=(.04,.7))),
 'Direct v glancing':(struck(D,'a'),struck(D,'b',off=(.36,))),
 'Into v away (5.4 km/h)':(struck(D,'a',tv=-1.5),struck(D,'b',tv=1.5)),
 'Strong still v 21.6 km/h':([(f'hit',{'a':body(ath(s=95),20,34,0,0,(20,34),f),'x':body(ath(s=65),20-1.4,34+y,6.,0,(60,34+y),0)}) for f in(pi,pi/2,0.) for y in(0.,.2)],
                         [(f'hit',{'x':body(ath(s=95),20,34,0,0,(20,34),f),'b':body(ath(s=65),20-1.4,34+y,6.,0,(60,34+y),0)}) for f in(pi,pi/2,0.) for y in(0.,.2)]),
 '100kg@3 v 65kg@7':([('h',{'a':ph(body(ath(100),18.8,34+y,3.,0,(60,34+y),0),f,'a'),'x':ph(body(ath(65),21.4,34,-7.,0,(0,34),pi),f+.3,'x')}) for f in(0.,.33,.66) for y in(0.,.3)],
                     [('h',{'x':ph(body(ath(100),18.8,34+y,3.,0,(60,34+y),0),f,'x'),'b':ph(body(ath(65),21.4,34,-7.,0,(0,34),pi),f+.3,'b')}) for f in(0.,.33,.66) for y in(0.,.3)]),
}
X={ # one body, direct impulses / leg stops / two opponents
 'Height of push .38h v .75h':[('p',dict(pl={k:body(D,20,34,0,0,(20,34),f)},push=(.1,k,(J,0.),h))) for k,h in(('a',.38),('b',.75)) for J in(30,60,90) for f in(0.,pi/2,pi)],
 'Obstructed: planted v swing':[('c',dict(pl={k:ph(body(D,20,34,v,0,(80,34),0),(.1 if k=='a' else .6)+f,k)},caught=(1/240,k,'left',(-1.,0.)))) for k in 'ab' for v in(1.4,3.,5.,7.) for f in(0.,.1,.2)],
 'Opponents: one v two':[('m',dict(pl={k:body(D,20,34,0,0,(20,34),f),'x':body(D,19.2,34,v,0,(24,34),0),**({'y':body(D,20.8,34+o,-v,0,(16,34+o),pi)} if k=='b' else {})})) for k in 'ab' for v in(1.,2.,3.) for f in(0.,pi/2) for o in(0.,.3)],
 'Sustained v brief shoulder':[('s',dict(pl={k:ph(body(D,20,33.74,6,0,(60,33.74 if k=='b' else 34.5),0),f,k),'x':ph(body(D,20,34.26+.1*(k=='b'),6,-.5*(k=='b')*3,(60,31. if k=='a' else 37.),0),f+.4,'x')})) for k in 'ab' for f in(0.,.25,.5,.75)],
}
def job(a):
    row,kind,kw=a; o,hit,_=sim(**kw); return row,kind,o,hit
def jobs(names):
    J=[]
    for n in names:
        if n in M: J+=[(n,k,dict(pl=p)) for k,p in duels(*M[n])]
        elif n in C: J+=[(n,k,dict(pl=p)) for g in C[n] for k,p in g]
        else: J+=[(n,k,kw) for k,kw in X[n]]
    return J
if __name__=='__main__':
    args=[x for x in sys.argv[1:] if x[0]!='-']; names=[n for n in [*M,*C,*X] if not args or any(f in n for f in args)]
    t0=_t.time(); out={}
    with ProcessPoolExecutor(4) as e:
        for row,kind,o,hit in e.map(job,jobs(names),chunksize=4): out.setdefault(row,[]).append((kind,o,hit))
    print(f"{'':27s} n  | A: fall% disp(m) dV(km/h) imb turn rec(s) kN | B: ... | A lost less ground")
    for n in names:
        R=[(k,o) for k,o,h in out[n] if h]; s=''
        for who in 'ab':
            v=[o[who] for _,o in R if who in o]; m=lambda f:st.mean([x[f] or 0. for x in v]) if v else 0
            s+=f"| {100*m('fall'):3.0f}% {m('disp'):.2f} {3.6*m('dv'):.2f} {m('imb'):.2f} {m('turn'):3.0f} {m('rec'):.2f} {m('F')/1e3:.1f} "
        both=[(o['a'],o['b']) for _,o in R if 'a' in o and 'b' in o]
        less=f"{100*sum(a['disp']<b['disp'] for a,b in both)/len(both):.0f}%" if both else ''
        print(f"{n:27s}{len(R):3d} {s}| {less}")
    print(round(_t.time()-t0),'s')
