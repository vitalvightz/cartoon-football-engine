import sys; sys.path[:0]=['/tmp/claude-0/s/052460852869/scratchpad/w','/tmp/claude-0/s/052460852869/scratchpad/d']
import numpy as np; from practice import lab; import belief, strike
V={'as it is':{},'passing 99':{'passing':99},'first touch 99':{'first_touch':99},'both 99':{'passing':99,'first_touch':99},'acceleration 50':{'acceleration':50}}
def one(z,n):
    g,M,k,b,m,ok,air,d,_=z; w=belief.ways(M,k,b); q=4*m
    if not w[q,0] or abs(np.array(b)-M[k,:2]).max()>2: return None
    return [ok]+[np.mean([strike.run(M,k,b,m,0,float(w[q,1]),float(w[q,2]),s,v)[0] for s in (1,2,3)]) for v in V.values()]
if __name__=='__main__':
    lab.lib(); G=[z for z in belief.passes() if not z[6]][::9]; R=np.array([r for r in lab.many([(one,z,3) for z in G]) if r],float); print(len(R),'real',R[:,0].mean().round(3))
    for i,n in enumerate(V): d=R[:,i+1]-R[:,1]; print(f'{n:18}{R[:,i+1].mean():.3f}  change {d.mean():+.3f} ± {2*d.std()/len(d)**.5:.3f}')
