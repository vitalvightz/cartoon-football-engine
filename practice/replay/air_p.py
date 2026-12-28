import sys; sys.path.insert(0,'/tmp/claude-0/s/052460852869/scratchpad/p_air')
import numpy as np
from practice import lab
def one(seed):
    A=dict(level=75,formation='4-3-3'); F,T,E,c=lab.play(lab.side(**A),lab.side(**A),120,seed); E=[e for e in E if e.what!=13]; R=[]; f=np.frombuffer(F,dtype=lab.Frame); th=np.frombuffer(T,dtype=lab.Thought)
    for n,e in enumerate(E):
        if e.what==1 and e.kind in (2,3) and e.t>5:
            end=next((x for x in E[n+1:n+20] if x.what in (2,7,4,8,10,11)),None); ok=bool(end and end.what in (2,7) and end.who//11==e.who//11); k=th[(th['who']==e.who)&(th['t']<=e.t+1e-3)]
            said=k[-1]['chose']['pace'] if len(k) and k[-1]['chose']['kind']==e.kind else np.nan
            x=e.x if e.who<11 else 105-e.x; R.append((e.kind==3,ok,said,np.hypot(e.tx-e.x,e.ty-e.y),x,(end.t-e.t) if end else np.nan, end.what if end else 0, np.hypot(end.x-e.x,end.y-e.y) if end else np.nan))
    return R
if __name__=='__main__':
    lab.lib(); R=np.array([r for q in lab.many([(one,200001+s) for s in range(40)]) for r in q],float)
    for n,k in (('ground',R[:,0]==0),('air',R[:,0]==1)): print('OURS',n,k.sum(),f'share {k.mean():.2f} came off {R[k,1].mean():.2f} he said {np.nanmean(R[k,2]):.2f} length {R[k,3].mean():.1f}')
    b=(R[:,4]>20)&(R[:,4]<45); print('from 20-45 m: air share %.2f, length %.1f, over 25 m %.2f, came off %.2f'%(R[b,0].mean(),R[b,3].mean(),(R[b,3]>25).mean(),R[b,1].mean()))
