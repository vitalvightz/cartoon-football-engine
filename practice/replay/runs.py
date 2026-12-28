"""7.2: how far out is his guess of where men will be, against simple alternatives fitted on four matches and tried on the other three?"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/052460852869/scratchpad/w')
import numpy as np
from practice import real
HZ=5
def build(S,tau,ours=False):
    A=[]
    for h,(P,B,has,live) in enumerate(S):
        live=live.astype(bool); n=len(has); s=int(round(tau*HZ))
        for side in (0,1):
            Q,b=real.mine(P,B,side); X=Q[:,0]; V=real.speed(X); bv=np.gradient(b[:,:2],1/HZ,axis=0); m=np.nanmean(X[:,1:],1); i=np.arange(5,n-s-2,7); i=i[[live[a:a+s+1].all() and has[a] in (0,1) for a in i]]
            wh=(has[i]==side)
            for k in range(1,X.shape[1]):
                x,v=X[i,k],V[i,k]; ok=np.isfinite(x).all(1)&np.isfinite(v).all(1)&np.isfinite(X[i+s,k]).all(1); 
                if ok.sum()<20: continue
                mean=np.nanmean(X[:,k]-m,0); a=i[ok]; x,v=x[ok],v[ok]; rel=b[a,:2]-x; d=np.linalg.norm(rel,axis=1); place=np.where(wh[ok,None],np.c_[.46*b[a,0]+33.5,34+.23*(b[a,1]-34)],np.c_[.6*b[a,0]+8,34+.32*(b[a,1]-34)])+mean-x
                A.append(np.c_[np.full(len(a),h//2),X[a+s,k]-x,v,place,rel*np.exp(-d/10)[:,None],bv[a],wh[ok],d])
    return np.concatenate(A)
for tau in (1.,2.4,4.):
    D=build(real.real('/tmp/claude-0/s/052460852869/scratchpad/real'),tau); D=D[np.isfinite(D).all(1)]; tr=D[:,0]<4; te=~tr; on=4*(1-np.exp(-tau/4)); err=lambda p: np.median(np.linalg.norm(D[te,1:3]-p,axis=1))
    out=dict(still=err(0*D[te,3:5]),straight=err(D[te,3:5]*tau),HIS=err(D[te,3:5]*on)); pr=np.zeros((te.sum(),2)); pv=pr.copy()
    for w in (0,1):
        for lo,hi in ((0,10),(10,25),(25,200)):
            f=lambda M: (M[:,11]==w)&(M[:,12]>=lo)&(M[:,12]<hi); a=D[tr&f(D)]; q=f(D[te])
            for c in (0,1):
                for cols,to in (([3+c],pv),([3+c,5+c,7+c,9+c],pr)): z,*_=np.linalg.lstsq(np.c_[a[:,cols],np.ones(len(a))],a[:,1+c],rcond=None); to[q,c]=np.c_[D[te][q][:,cols],np.ones(q.sum())]@z
    out['speed refitted']=err(pv); out['speed + place + ball']=err(pr); print(f'{tau} s on, median error m:',{k:round(float(v),2) for k,v in out.items()},'n',te.sum())
    e1=np.linalg.norm(D[te,1:3]-D[te,3:5]*on,axis=1); e2=np.linalg.norm(D[te,1:3]-pr,axis=1); print('    worst tenth: his',np.quantile(e1,.9).round(2),' with place and ball',np.quantile(e2,.9).round(2))
