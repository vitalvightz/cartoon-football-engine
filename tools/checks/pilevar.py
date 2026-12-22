import sys as _sys; _sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))),__import__('os').path.dirname(__import__('os').path.abspath(__file__)),__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../viz']
# pilevar.py: the pile from 24 starts: fastest body part and when
import sys,math; sys.argv=['x']; S=__import__('os').path.dirname(__import__('os').path.abspath(__file__)); sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))),S,S+'/../viz']
from concurrent.futures import ProcessPoolExecutor
import scenes,physics_clock as pc
from dataclasses import replace
def rows(v,off):
    p,q=scenes.pair(21.,34.,lean=.35)
    q=replace(q,state=(20.62+v*.7,34.+off,-v,0.),active=replace(q.active,target=(12.,34.+off)),capacity=dict(q.capacity,accel=5.5,top=v,side_speed=min(v,q.capacity['side_speed']),back_speed=min(v,q.capacity['back_speed'])))
    return scenes.far3(scenes.TEST.run_pair(p,q,2.6))
def one(a):
    out=[]; R=rows(*a)
    for k in R[0][1]:
        was=None
        for t,p,*_ in R:
            z=pc.body_zones(k,p[k],t)
            if was:
                s,zn=max((math.dist(x.centre,y.centre)*240,x.zone) for x,y in zip(was,z))
                if s>20: out.append((round(s,1),round(t,3),k,zn,'dive' if p[k].dive else 'up'))
            was=z
    return a,sorted(out,reverse=True)
if __name__=='__main__':
    n=0
    with ProcessPoolExecutor(4) as e:
        for a,o in e.map(one,[(v,o) for v in (3.5,4.,4.5,5.,6.) for o in (-.12,-.04,.04,.12)]):
            n+=len(o); 
            if o: print(a,len(o),o[:3])
    print('frames over 20:',n)
