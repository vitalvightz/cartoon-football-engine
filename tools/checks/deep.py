import sys as _sys; _sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))),__import__('os').path.dirname(__import__('os').path.abspath(__file__)),__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../viz']
# deep.py [FOLDER]: how deep bodies go into each other in piles and slides: seconds over 8 cm, deepest, which parts
import sys,math; d=sys.argv[1] if len(sys.argv)>1 else __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); sys.path.insert(0,d); import movement,body,physics_clock as pc; assert movement.__file__.startswith(d); sys.argv=['x']
S=__import__('os').path.dirname(__import__('os').path.abspath(__file__)); sys.path.insert(0,S)
import fast,scenes; from concurrent.futures import ProcessPoolExecutor
T=scenes.TEST; P=scenes.PLAYER
J=[('pile',v,o) for v in (3.5,4.5,5.5,6.5) for o in (-.12,.04,.12)]+[('slide',g,o) for g in (20,90,130) for o in (-.6,-.2)]
def rows(j):
    if j[0]=='pile': return T.run_pair(P(17.,34.+j[2],j[1],0.,(60.,34.+j[2])),P(20.,34.,0.,0.,(20.,34.)),3.6)
    v,av={20:(7.,8.),90:(8.,6.5),130:(7.5,6.)}[j[1]]; return scenes.slide(v,av,math.radians(j[1]),j[2],2.2,reaction=.28)
def one(j):
    kinds={}; over=0; n=0; top=(0,)
    for t,p,*_ in rows(j)[::4]:
        a,b=(pc.body_zones(k,p[k],t) for k in 'ab'); n+=1; w=0
        state='+'.join(sorted('up' if p[k].dive is None else 'down' if p[k].dive.fall and t>=p[k].dive.landing_at else 'falling' if p[k].dive.fall else 'slide' for k in 'ab'))
        for x in a:
            for y in b:
                D=x.radius+y.radius-math.dist(x.centre,y.centre)
                if D>.02:
                    k=(state,*sorted(z.zone.split('_')[-1] for z in(x,y))); kinds[k]=max(kinds.get(k,0),D); w=max(w,D)
                    if D>top[0]: top=(D,round(t,2),state,x.zone,y.zone)
        over+=w>.08
    return j,over/60,top,kinds
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e: R=list(e.map(one,J))
    K={}
    for j,o,top,k in R:
        print(j,'over 8 cm for %.2f s'%o,'deepest %.0f cm'%(100*top[0]),top[1:])
        for q,v in k.items(): K.setdefault(q,[]).append(v)
    print('TOTAL over 8 cm %.2f s, deepest %.0f cm'%(sum(r[1] for r in R),100*max(r[2][0] for r in R)))
    for q,v in sorted(K.items(),key=lambda x:-max(x[1]))[:16]: print('  ',q,'%.0f cm'%(100*max(v)),'in',sum(x>.08 for x in v))
