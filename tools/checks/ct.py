import sys as _sys; _sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))),__import__('os').path.dirname(__import__('os').path.abspath(__file__)),__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../viz']
# player contact scenarios: force, duration, momentum, displacement, sway
import sys,os,math; sys.path.insert(0,os.getcwd())
import physics as pc
from movement import PhysicalPlayer as P, PlayerIntent as I
from ball import BallState,BALL_RADIUS
from dataclasses import replace
deep=lambda x,y: max(pc.thick(x,m[0])+pc.thick(y,m[1])-m[3] for m in pc.meeting(x,y,math.inf))     # how far two parts are into each other
pc.settings.CONNECTED_LEG_GEOMETRY=True
L=dict(top=8.5,accel=5.5,brake=7.,lateral_accel=6.,turn_rate=math.radians(400),side_speed=4.5,back_speed=5.5)
def mk(x,y,vx,vy,tg,f,m=76.,s=75,b=75,watch=None): return P((x,y,vx,vy),f,I(tg,f,0.,0.),mass=m,strength=s,balance=b)
pi=math.pi
SC={
 'side 1':   (mk(20,33.6,5,.5,(80,40),0),mk(20,34.4,5,-.5,(80,28),0)),
 'side 2':   (mk(20,33.3,5,1,(80,42),0),mk(20,34.7,5,-1,(80,26),0)),
 'side 3':   (mk(20,33.,5,1.5,(80,46),0),mk(20,35.,5,-1.5,(80,22),0)),
 'headon 4': (mk(19,34,2,0,(60,34),0),mk(21,34,-2,0,(0,34),pi)),
 'headon 8': (mk(18.5,34,4,0,(60,34),0),mk(21.5,34,-4,0,(0,34),pi)),
 'heavy/light':(mk(20,33.3,5,1,(80,42),0,90),mk(20,34.7,5,-1,(80,26),0,65)),
 'strong/weak push':(mk(20,34,0,0,(60,34),0,76,95),mk(20.62,34,0,0,(0,34),pi,76,40)),
 'shield':   (mk(20,34,0,0,(20,34),0,76,75),mk(19,34,2.5,0,(60,34),0,76,75)),
 'clip heels':(mk(20,34,5,0,(80,34),0),mk(19.2,34.12,6.5,0,(80,34.1),0)),
 'over a leg':(mk(22,33.75,0,0,(22,33.75),pi/2),mk(18.,34.25,4,0,(60,34.25),0)),
 'slide':(mk(20,34,4,0,(60,34),0),mk(22.6,32.2,0,3.5,(22.6,60),pi/2)),
 'run into back':(mk(20,34,0,0,(20,34),0),mk(17,34,5,0,(60,34),0)),
}
from movement import Dive
_a,_b=SC['slide']; SC['slide']=(_a,replace(_b,dive=Dive(.1,0.,(0.,-1.),pi/.36,.28,1.2,4.905)))
def run(n,secs=1.5,ab=None):
    a,b=ab or SC[n]; pl={'a':a,'b':b}; ball=BallState((80.,10.,BALL_RADIUS)); rows=[]
    for k in range(int(secs*240)):
        old=pl
        ball,pl,_=pc.advance_tick(ball,pl,limits=L,body_contacts=True)
        rows.append(((k+1)/240,pl))
    return rows
if __name__=='__main__':
    log=[]
    orig=P.pushed
    def spy(self,pushes,time,dt,caught=None):
        if caught: print('caught',caught,round(time,3))
        if pushes: log.append((self.strength,self.mass,math.hypot(sum(i[0] for i,_ in pushes),sum(i[1] for i,_ in pushes))/dt,dt,sum(h for _,h in pushes)/len(pushes)))
        return orig(self,pushes,time,dt,caught)
    P.pushed=spy
    for n in sys.argv[1:] or SC:
        log.clear(); rows=run(n)
        F=[l[2] for l in log[::2]]
        print(f"{n:17s} peak {max(F,default=0)/1e3:.2f}kN contact {len(F)/240:.3f}s >200N {sum(f>200 for f in F)/240:.3f}s impulse {sum(F)/240:.0f}Ns h {log[0][4] if log else 0:.2f}",end=' ')
        for k in 'ab':
            sw=[(p[k].imbalance,t) for t,p in rows]
            e=rows[-1][1][k]; s=max(sw)
            print(f"| {k} sway {s[0]:.2f}@{s[1]:.2f} end ({e.state[0]:.2f},{e.state[1]:.2f}) v({e.state[2]:.1f},{e.state[3]:.1f}) lean {max(math.degrees(math.hypot(*p[k].gait.lean)) for _,p in rows):.0f}",end=' ')
        print()
