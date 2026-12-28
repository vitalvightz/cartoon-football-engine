"""Where does a man without the ball go: towards where his mates say his place is, or where the ball and the pitch do? The same sum on real men and on ours."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/052460852869/scratchpad/d')
from replay import *
def cases(X,b,off,tau,ok):
    """X (T,10,2) a side without the ball, off (10,2) each man's place from the middle. rows: x: step, pitch pull, mates pull ; also y"""
    n=len(X); R=[]; s=int(tau*HZ); v=np.gradient(X,1/HZ,axis=0); bv=np.gradient(b[:,:2],1/HZ,axis=0); T=3.; go=T*(1-np.exp(-tau/T)); D=np.linalg.norm(off[:,None]-off[None],axis=-1); w=np.exp(-D/20)*(1-np.eye(10)); w/=w.sum(1,keepdims=True)
    i=np.where(ok[:n-s] if s else ok)[0]; 
    if not len(i): return np.zeros((0,8))
    Y=X[i]+v[i]*1.5*.8; mates=np.einsum('kj,tjc->tkc',w,Y-off[None])+off[None]
    ball=b[i,:2]; pitch=np.stack([.6*ball[:,0]+8,34+.32*(ball[:,1]-34)],-1)[:,None]+off[None]
    coast=X[i]+v[i]*go; step=X[i+s]-coast
    return np.concatenate([step.reshape(-1,2),(pitch-coast).reshape(-1,2),(mates-coast).reshape(-1,2),np.repeat(np.linalg.norm(X[i]-ball[:,None],axis=-1).reshape(-1,1),1,1),np.repeat(ball[:,:1],10,0)],1)
def fit(R,c,k=None):
    k=np.isfinite(R).all(1)&(R[:,6]>12)&(np.ones(len(R),bool) if k is None else k); A=np.c_[R[k,2+c],R[k,4+c],np.ones(k.sum())]; q,*_=np.linalg.lstsq(A,R[k,c],rcond=None); return q[0],q[1],q[0]/(q[0]+q[1]),k.sum()
if __name__=='__main__':
    lab.lib(); reals={}
    for tau in (2.,4.):
        per=[]
        for h,(P,B,has,live) in enumerate(real.real(REAL)):
            live=live.astype(bool); rows=[]
            for s in (0,1):
                Q,b=real.mine(P,B,s); U=Q[:,0]; held=np.zeros(len(has))
                for i in range(1,len(has)): held[i]=held[i-1]+1/HZ if has[i]==has[i-1] and live[i] and has[i]==1-s else 0
                here=np.isfinite(U[...,0]); 
                # stretches with the same eleven on
                ch=np.where((here[1:]!=here[:-1]).any(1))[0]+1
                for a,e in zip([0,*ch],[*ch,len(U)]):
                    if e-a<600: continue
                    who=[k for k in np.where(here[a])[0] if k]; 
                    if len(who)!=10: continue
                    X=U[a:e][:,who]; hh=held[a:e]; sett=hh>6
                    if sett.sum()<200: continue
                    off=(X[sett]-X[sett].mean(1,keepdims=True)).mean(0); S=int(tau*HZ); ok=(hh>=1)&(np.arange(e-a)%5==0); fut=np.r_[hh[S:],np.zeros(S)]; ok&=fut>=1+tau
                    rows.append(cases(X,b[a:e],off,tau,ok))
            per.append((h//2,np.concatenate(rows)))
        for nm,ms in (('real, four matches',(0,1,2,3)),('real, other three',(4,5,6)),*((f'  match {m}',(m,)) for m in range(7))):
            R=np.concatenate([r for m,r in per if m in ms]); print(f'{tau} s {nm:22} up and back: pitch {fit(R,0)[0]:.3f} mates {fit(R,0)[1]:.3f} share {fit(R,0)[2]:.2f}   across: {fit(R,1)[0]:.3f} {fit(R,1)[1]:.3f} share {fit(R,1)[2]:.2f}  n={fit(R,0)[3]}')
        K=pickle.load(open(CACHE,'rb')); ours=pickle.load(open(REAL+'/../replayed.pkl','rb')); H=sides()[0]; off=np.stack([np.array(H.plan.without.dx)[1:],np.array(H.plan.without.dy)[1:]],-1); rr=[]
        for a,x in zip(K,ours): 
            b=a[2][:len(x)]; ok=(np.arange(len(x))>=5)&(np.arange(len(x))%5==0); S=int(tau*HZ); 
            if len(x)>S+6: rr.append(cases(x[:,1:],b,off,tau,ok&(np.arange(len(x))+S<len(x))))
        R=np.concatenate(rr); print(f'{tau} s {"OURS, same attacks":22} up and back: pitch {fit(R,0)[0]:.3f} mates {fit(R,0)[1]:.3f} share {fit(R,0)[2]:.2f}   across: {fit(R,1)[0]:.3f} {fit(R,1)[1]:.3f} share {fit(R,1)[2]:.2f}  n={fit(R,0)[3]}')
