import sys as _sys; _sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))),__import__('os').path.dirname(__import__('os').path.abspath(__file__)),__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../viz']
# crouch.py [OUT]: 24 sprints clipped at 7-9 m/s: how long hips stay >15 cm low with him still on his feet
import sys,math; A=sys.argv[:]; S=__import__('os').path.dirname(__import__('os').path.abspath(__file__)); sys.path[:0]=[S]
import sprintslide as ss; from concurrent.futures import ProcessPoolExecutor
def one(a):
    v,g,off,T=a; ss.TT=T; import movement as mv; mv.PhysicalPlayer.avoids=lambda *k: None
    _,rows=ss.slide(v,6.,math.radians(g),off,1.9); run=[];low=0;worst=0;end=''
    clipped=False;tr=[]
    for t,p,_ in rows:
        b=p['b'];
        if b.dive: end='FELL';break
        clipped|=any(f.caught is not None for f in (b.gait.left,b.gait.right))
        z=b.gait.rise[0]; tr.append((round(t,3),round(z,2),round(b.gait.rise[2],1),round(math.hypot(*b.state[2:]),1),''.join('LR'[i] if f.lift is None else '-' for i,f in enumerate((b.gait.left,b.gait.right)))))
        low=low+1 if z<-.15 else 0; worst=max(worst,low)
    return a,clipped,end,round(worst/240,2),min((x[1] for x in tr),default=0),tr
if __name__=='__main__':
    J=[(v,g,o,T) for v in (7.,8.,9.) for g in (90,130) for o in (-.2,.1) for T in (.6,.8)]
    with ProcessPoolExecutor(4) as e: R=list(e.map(one,J))
    for r in R: print(*r[:5])
    c=[r for r in R if r[1]]; print('clipped',len(c),'fell',sum(r[2]=='FELL' for r in c),'long crouch >.3 s',sum(r[3]>.3 for r in c),'worst',max(r[3] for r in c))
    w=max(c,key=lambda r:r[3]); print(w[0]); [print(*x) for x in w[5][::6]]
