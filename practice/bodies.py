"""Do the circles run like the detailed body? Gives both the same orders, taken from a run, and measures how far apart they get.

python3 practice/bodies.py [seconds] [seed]      # one player a core; the detailed body takes about 1.3 s of computing a second"""
import ctypes as C, math, sys
from dataclasses import replace
from pathlib import Path
from statistics import mean
ROOT=Path(__file__).resolve().parent.parent; sys.path[:0]=[str(ROOT)]
from practice import lab

def one(seed,who,seconds):
    """[(time, m apart, circle km/h, body km/h)] ten times a second. Every order at full pace, watching the ball."""
    args,sys.argv=sys.argv,sys.argv[:1]; sys.path.insert(0,str(ROOT/'tools/viz')); import scenes; sys.argv=args
    import physics as pc; from ball import BallState,BALL_RADIUS; from movement import PlayerIntent
    home=lab.side(level=75); F,T,E,c=lab.play(home,lab.side(level=75),seconds+5,seed); turned=who>=11; own=lambda x,y:(105-x,68-y) if turned else (x,y)
    orders=[(t.t-5,own(t.chose.x,t.chose.y)) for t in T if t.who==who and t.chose.kind in (0,1) and t.t>=5]; now=F[50]; x,y=now.x[who],now.y[who]; aim=orders[0][1] if orders else (x,y)
    limits=scenes.D['capacity']; p=scenes.body(scenes.D,x,y,0,0,aim,0.); ps={'a':pc.with_gait('a',p,0.)}; far=BallState((1.,1.,BALL_RADIUS))
    s=(C.c_double*4)(x,y,0,0); g=C.c_double(0.); l=lab.Limits(*[limits[n] for n,_ in lab.Limits._fields_]); rows=[]; k=0
    for n in range(int(seconds*240)):
        t=n/240; f=F[min(len(F)-1,50+int(t*10))]; watch=(f.bx,f.by)
        while k<len(orders) and orders[k][0]<=t: aim=orders[k][1]; k+=1
        if n%2==0: lab.lib().legs(s,C.byref(g),C.byref(l),*aim,(C.c_double*2)(*watch),1/120,1)
        a=ps['a']; ps['a']=replace(a,active=PlayerIntent(aim,a.facing,far.elapsed,0.,watch=watch)); far,ps,_=pc.advance_tick(far,ps,limits=scenes.L,body_contacts=True)
        if n%24==23: q=ps['a'].state; rows.append((t,math.dist(q[:2],s[:2]),3.6*math.hypot(s[2],s[3]),3.6*math.hypot(*q[2:])))
    return rows

if __name__=='__main__':
    secs=float(sys.argv[1]) if len(sys.argv)>1 else 10; seed=int(sys.argv[2]) if len(sys.argv)>2 else 1; who=(2,6,9,17); runs=lab.many([(one,seed,w,secs) for w in who])
    for w,r in zip(who,runs): print(f'player {w:2}: {mean(q[1] for q in r):.2f} m apart on average, {max(q[1] for q in r):.2f} at most; mean pace {mean(q[2] for q in r):.1f} km/h circle, {mean(q[3] for q in r):.1f} km/h body')
