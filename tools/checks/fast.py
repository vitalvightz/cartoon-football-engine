import sys as _sys; _sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))),__import__('os').path.dirname(__import__('os').path.abspath(__file__)),__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../viz']
# where limbs move too fast while someone is down or clipped: fast.py  (all scenes, 4 at once)
import sys,math; S=__import__('os').path.dirname(__import__('os').path.abspath(__file__)); sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))),S+'/../viz']
from concurrent.futures import ProcessPoolExecutor
import scenes,physics as pc
T=scenes.TEST; P=scenes.PLAYER; R=math.radians
SC={'trip test':lambda:T.run_pair(P(17.,34.,5.,0.,(60.,34.)),P(20.,34.,0.,0.,(20.,34.)),4.5)}
for v,av,g in((8.,6.5,90),(7.,8.,20),(7.5,6.,130)):
    for o in(-.6,-.3,0.):
        for r in(.2,.35): SC[f'slide {g} {o} r{r}']=lambda v=v,av=av,g=g,o=o,r=r:scenes.slide(v,av,R(g),o,2.2,reaction=r)
for n in('lone_run','lone_sprint','lone_trip7','lone_act7','bump_run','pile'): SC[n]=scenes.SCN[n][3]
def one(n):
    rows=SC[n](); out=[]
    for k in rows[0][1]:
        was=None; pk=[]
        for t,p,*_ in rows:
            z=pc.body_zones(k,p[k],t)
            if was:
                s,zn=max((math.dist(a.centre,b.centre)*240,a.zone) for a,b in zip(was,z))
                if s>20: d=p[k].dive; pk.append((round(s,1),round(t,3),zn,('down' if t>=d.landing_at else 'falling') if d and d.fall else 'dive' if d else 'up'))
            was=z
        if pk: out.append((k,len(pk),sorted(pk,reverse=True)[:3]))
    return n,out
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e:
        bad=0
        for n,o in e.map(one,SC):
            for k,c,p in o: bad+=c; print(n,k,'frames',c,p)
        print('frames over 72 km/h (20 m/s):',bad,'in',len(SC),'scenes')
