"""Do the players here move like real ones? The same tests real players are given, for the circles and for the game's detailed body.

python3 -m practice.bodies            # the circles: seconds
python3 -m practice.bodies detailed   # the detailed body too: about a minute on four cores

Real footballers are what counts. Where the detailed body differs from them, that is for the body's own work, and nothing here copies it."""
import ctypes as C, math, sys
from dataclasses import replace
from practice import lab

X,Y=30.,34.
# What real players do: docs/TESTING_STANDARD.md, "Physical scales", B1 to B3 and "Agility", unless it says otherwise. (value, spread between players)
REAL={('5 m, s',65):(1.03,.05),('10 m, s',65):(1.75,.06),('20 m, s',65):(3.03,.1),('5 m, s',50):(1.09,.08),('10 m, s',50):(1.87,.11),
    ('505 turn, s',65):(2.31,.15),('505 turn, s',50):(2.54,.19),('505 less 10 m, s',50):(.67,.19),('stopping, m/s2',50):(4.87,.70),
    ('back 5 m, share of forward time',65):(1.36,.1),     # handball players, 1.41-1.65 s against 1.07-1.17: PHYSICS_AUTHORITY_AUDIT.md
    ('fastest, km/h',50):(3.6*8.2,1.),('fastest, km/h',65):(3.6*9.15,1.4),('fastest, km/h',90):(36.,1.)}

class Circle:
    def __init__(s,level,facing=0.):         # level: one rating for everything, or (that, {the ones that differ})
        level,but=level if isinstance(level,tuple) else (level,{}); s.l=lab.Limits(); lab.lib().capacity(C.byref(lab.Attributes(*[but.get(a,level)/99 for a in lab.ATTRS])),C.byref(s.l)); s.s=(C.c_double*4)(X,Y,0,0); s.f=C.c_double(facing); s.t=0.; s.aim=(X,Y); s.watch=None
    def order(s,aim,watch=None): s.aim,s.watch=aim,watch
    def step(s): lab.lib().legs(s.s,C.byref(s.f),C.byref(s.l),*s.aim,(C.c_double*2)(*s.watch) if s.watch else None,1/240,1); s.t+=1/240; return s.s[:4]
class Detailed:
    def __init__(s,level,facing=0.):
        args,sys.argv=sys.argv,sys.argv[:1]; sys.path.insert(0,str(lab.HERE.parent/'tools/viz')); import scenes; sys.argv=args
        import physics; from ball import BallState,BALL_RADIUS; from movement import PlayerIntent; s.pc,s.told,s.L=physics,PlayerIntent,scenes.L
        a=level/99; top=5+5.6*a**.85; q=scenes.ath(s=level,b=level,agi=level,pace=level,acc=level,stam=level,ant=level,dec=level); c=q['capacity']; c.update(top=top,side_speed=top*(.55+.1*a),back_speed=top*(.55+.12*a))      # match/players.py
        s.p={'a':physics.with_gait('a',scenes.body(q,X,Y,0,0,(X,Y),facing),0.)}; s.ball=BallState((1.,1.,BALL_RADIUS)); s.t=0.
    def order(s,aim,watch=None):
        p=s.p['a']; s.p={'a':replace(p,active=s.told(aim,math.atan2(aim[1]-p.position[1],aim[0]-p.position[0]),s.ball.elapsed,0.,watch=watch))}
    def step(s): s.ball,s.p,_=s.pc.advance_tick(s.ball,s.p,limits=s.L,body_contacts=True); s.t+=1/240; return s.p['a'].state

def until(b,done,most=9.):
    while b.t<most:
        q=b.step()
        if done(q): return b.t
    return math.nan
def sprint(kind,level):
    """Gates .3 m (5 m) and .5 m (10 and 20 m) in front of a standing start."""
    b=kind(level); b.order((X+70,Y)); t={}; 
    for gate in (.3,.5,5.3,10.5,20.5): t[gate]=until(b,lambda q:q[0]>=X+gate)
    return {'5 m, s':t[5.3]-t[.3],'10 m, s':t[10.5]-t[.5],'20 m, s':t[20.5]-t[.5]}
def turn(kind,level):
    """The 505: 10 m of run-up, then 5 m to a line, a foot on it, and 5 m back. His middle turns .6 m short: the foot is ahead of it (estimate)."""
    b=kind(level); b.order((X+14.5,Y)); into=until(b,lambda q:q[0]>=X+10); until(b,lambda q:q[0]>=X+14.4 or q[2]<.3); b.order((X-9,Y)); return {'505 turn, s':until(b,lambda q:q[0]<=X+10)-into}
def stop(kind,level,at=None):
    """As hard as he can from the end of a 15 m sprint (or from `at` m/s), down to .7 m/s."""
    b=kind(level); b.order((X+70,Y)); until(b,(lambda q:q[2]>=at) if at else lambda q:q[0]>=X+15); x,_,v,_=b.step(); from_=b.t; b.order((x if at else X+15,Y)); return {'stopping, m/s2':(v-.7)/(until(b,lambda q:q[2]<.7)-from_)}
def back(kind,level):
    """5 m, forwards and then backwards, watching what is in front."""
    f=kind(level); f.order((X+20,Y)); a=until(f,lambda q:q[0]>=X+5); b=kind(level); b.order((X-5.5,Y),(X+30,Y)); return {'back 5 m, share of forward time':until(b,lambda q:q[0]<=X-5)/a}
def side(kind,level):
    b=kind(level); b.order((X,Y+5.),(X+30,Y)); return {'sideways 4 m, s':until(b,lambda q:q[1]>=Y+4)}
def fastest(kind,level):
    b=kind(level); b.order((X+75,Y)); best=0.
    while b.t<6.5: best=max(best,b.step()[2])
    return {'fastest, km/h':3.6*best}
def cut(kind,level):
    """Running at 20 km/h or so, he goes off at an angle: m made that way in the next second."""
    out={}
    for deg in (45,90,135):
        b=kind(level); b.order((X+70,Y)); until(b,lambda q:q[2]>5.5); x,y,*_=b.step(); c,n=math.cos(math.radians(deg)),math.sin(math.radians(deg)); b.order((x+15*c,y+15*n)); go=b.t; until(b,lambda q:b.t>=go+1); q=b.step(); out[f'cut {deg}, m in 1 s']=(q[0]-x)*c+(q[1]-y)*n
    return out
TESTS=(sprint,turn,stop,back,side,fastest,cut)
def run(kind,test,level): return test(kind,level)

if __name__=='__main__':
    kinds=(Circle,Detailed) if 'detailed' in sys.argv else (Circle,); levels=(50,65,90); jobs=[(run,k,t,l) for k in kinds for t in TESTS for l in levels]; got={}
    for (_,k,t,l),r in zip(jobs,lab.many(jobs)): got.setdefault((k,l),{}).update(r)
    for v in got.values(): v['505 less 10 m, s']=v['505 turn, s']-v['10 m, s']
    print(f'{"":32}rating  real          '+'  '.join(f'{k.__name__.lower():>8}' for k in kinds))
    for name in got[Circle,65]:
        for l in levels: real=REAL.get((name,l)); print(f'{name:32}{l:5}   {f"{real[0]:.2f} ±{real[1]:.2f}" if real else "":14}'+'  '.join(f'{got[k,l][name]:8.2f}' for k in kinds))
