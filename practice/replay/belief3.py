"""The brain's own sums, asked about real passes."""
import sys,ctypes as C; sys.path.insert(0,'/tmp/claude-0/s/052460852869/scratchpad/w')
import numpy as np
from practice import lab,real
HZ=5; L=lab.lib(); L.moment_ways.argtypes=[C.c_void_p,C.c_int,C.c_float,C.c_float,C.c_float,C.c_void_p]
def passes():
    out=[]
    for h,(P,B,has,live) in enumerate(real.real('/tmp/claude-0/s/052460852869/scratchpad/real')):
        live=live.astype(bool)
        for s in (0,1):
            Q,b=real.mine(P,B,s); own=real.carrier(P,B,has,s); opp=real.carrier(P,B,has,1-s); who=np.where(own>=0,own,np.where(opp>=0,100+opp,-1)); at=np.where(who>=0)[0]
            VU,VT=real.speed(Q[:,0]),real.speed(Q[:,1])
            for i,j in zip(at,at[1:]):
                if who[i]>=100 or who[j]==who[i] or not 2<=j-i<=25 or not live[i:j+1].all(): continue
                if np.linalg.norm(b[j,:2]-b[i,:2])<6: continue
                f=min(i+3,j); d=b[f,:2]-b[i,:2]
                if np.linalg.norm(d)<2.5: continue
                a=np.where(np.isfinite(Q[i,0,:,0]))[0]; o=np.where(np.isfinite(Q[i,1,:,0]))[0]
                if len(a)!=11 or len(o)!=11 or a[0]!=0 or o[0]!=0: continue
                M=np.concatenate([np.c_[Q[i,0,a],np.nan_to_num(VU[i,a])],np.c_[Q[i,1,o],np.nan_to_num(VT[i,o])]]).astype(np.float32); k=list(a).index(own[i])
                rel=Q[i,0,a]+np.nan_to_num(VU[i,a])*.8-b[i,:2]; D_=np.linalg.norm(rel,axis=1)+1e-6; ang=np.abs(np.angle(np.exp(1j*(np.arctan2(rel[:,1],rel[:,0])-np.arctan2(d[1],d[0]))))); ang[k]=9; ang[D_<4]=9
                miss=ang*D_**.5; m=int(np.argmin(miss))
                if ang[m]>.3: continue
                air=b[i:j,2].max()>1.5
                out.append((h//2,M,k,b[i,:2],m,who[j]<100,air,D_[m],(b[j,:2].copy(),(j-i)/HZ)))
    return out
def ways(M,k,b,passing=.75):
    o=np.zeros((44,6),np.float32); m=np.ascontiguousarray(M,np.float32); L.moment_ways(m.ctypes.data,k,b[0],b[1],passing,o.ctypes.data); return o
def auc(p,y): r=np.argsort(np.argsort(p)); n=y.sum(); return (r[y].sum()-n*(n-1)/2)/(n*(~y).sum())
if __name__=='__main__':
    Z=passes(); R=[]; rank=[]
    for g,M,k,b,m,ok,air,d,_ in Z:
        w=ways(M,k,b); v=w[:,3]*w[:,4]-(1-w[:,3])*w[:,5]; mine=[4*m+q for q in ((2,3) if air else (0,1)) if w[4*m+q,0]]
        if not mine: continue
        q=max(mine,key=lambda i:v[i]); R.append((g,w[q,3],ok,air,d,b[0]))
        # how does the pass a real player chose rank among the mates he could have picked?
        best=np.full(11,-9.); ch=np.full(11,-9.); near=np.full(11,-999.)
        for j in range(11):
            on=[4*j+i for i in range(4) if w[4*j+i,0]]
            if on: best[j]=max(v[i] for i in on); ch[j]=max(w[i,3] for i in on); near[j]=-np.hypot(*(M[j,:2]-b))
        c=[j for j in range(11) if best[j]>-9]
        if len(c)>4 and m in c: rank.append([np.mean([x[j]<x[m] for j in c if j!=m]) for x in (best,ch,near)]+[float(np.argmax(best)==m),float(np.argmax(ch)==m),float(np.argmax(near)==m),1/len(c)])
    R=np.array(R,float); y=R[:,2]>0; print(len(R),'real passes; came off',y.mean().round(3),' he expects',R[:,1].mean().round(3))
    for n,k in (('ground',R[:,3]==0),('air',R[:,3]==1)):
        print(n,k.sum(),'came off',y[k].mean().round(3),'expects',R[k,1].mean().round(3),'tells good from bad (AUC)',round(auc(R[k,1],y[k]),3))
        for lo,hi in ((0,.3),(.3,.5),(.5,.7),(.7,.85),(.85,.95),(.95,1.01)):
            q=k&(R[:,1]>=lo)&(R[:,1]<hi); 
            if q.sum()>15: print(f'   he says {R[q,1].mean():.2f}: {y[q].mean():.2f} do ({q.sum()})')
    r=np.array(rank); print('real choice beats what share of the other mates, by: his value %.2f, by chance alone %.2f, by nearness %.2f (.5 = no better than a guess)'%tuple(r[:,:3].mean(0))); print('picks the very same man: value %.2f chance %.2f nearest %.2f; at random %.2f'%tuple(r[:,3:].mean(0)),len(r))
