"""Real attacks, real ball; our defenders from the same start. W = folder holding the scratch practice/."""
import sys,os,ctypes as C; W=os.environ.get('W','/tmp/claude-0/s/052460852869/scratchpad/w'); sys.path.insert(0,W)
import numpy as np, functools, pickle
from practice import lab,real
from scipy.optimize import linear_sum_assignment as match
HZ=5; REAL='/tmp/claude-0/s/052460852869/scratchpad/real'; CACHE=REAL+'/../attacks.pkl'
def attacks(before=0,most=14):
    """[(us (T,11,2), them, ball, holder)] from the moment a side lost it, seen by that side. us[1:] in our 4-3-3's places."""
    out=[]; H=lab.side(level=75,formation='4-3-3'); shp=np.stack([np.array(H.plan.without.dx)[1:],np.array(H.plan.without.dy)[1:]],-1)
    for P,B,has,live in real.real(REAL):
        live=live.astype(bool); n=len(has); cut=[0,*(np.where(has[1:]!=has[:-1])[0]+1),n]
        for s in (0,1):
            Q,b=real.mine(P,B,s); own=real.carrier(P,B,has,1-s); own_vb=np.linalg.norm(np.gradient(b[:,:2],1/HZ,axis=0),axis=1); vb=np.gradient(b[:,:2],1/HZ,axis=0)
            for a0,a,e in zip(cut,cut[1:],cut[2:]):
                if has[a]!=1-s or e-a<4*HZ or not live[a]: continue
                t=a-before*HZ; end=a
                if t<0 or not live[t:a+1].all(): continue
                while end<min(e,a+most*HZ) and live[end]: end+=1
                if end-a<4*HZ: continue
                got=[]
                for q in (0,1):
                    ok=np.where(np.isfinite(Q[t:end,q]).all((0,2)))[0]; got.append(ok)
                if len(got[0])!=11 or got[0][0]!=0 or len(got[1])!=11 or got[1][0]!=0: continue
                mid=np.nanmean(Q[max(0,t-3000):t+3000,0][:,got[0][1:]],0); mid=mid-mid.mean(0); r,c=match(((mid[:,None]-shp[None])**2).sum(-1)); order=np.empty(10,int); order[c]=r
                us=Q[t:end,0][:,np.r_[0,got[0][1:][order]]]; them=Q[t:end,1][:,got[1]]; v=(Q[min(t+1,n-1),0]-Q[max(0,t-1),0])*HZ/2; v=v[np.r_[0,got[0][1:][order]]]
                inv={k:i for i,k in enumerate(got[1])}; h=np.array([inv.get(k,-1) if k>=0 else -1 for k in own[t:end]]); jump=np.r_[0,np.linalg.norm(np.diff(vb[t:end],axis=0),axis=1)]>3; jump|=np.r_[False,np.diff(h)!=0]
                out.append((us.astype(np.float32),them.astype(np.float32),b[t:end].astype(np.float32),h,jump,v,a-t))
    return out
@functools.cache
def sides(): return lab.side(level=75,formation='4-3-3'),lab.side(level=75,formation='4-3-3')
def one(A,seed=1,weights={},sw={}):
    us,them,b,h,jump,v,at=A; n=len(b); T=np.concatenate([them.reshape(n,22),b,h[:,None],jump[:,None]],1).astype(np.float32).copy(order='C')
    st=lab.start([tuple(p) for p in np.r_[us[0],them[0]].clip([0,0],[105,68])],tuple(b[0,:2])); r=lab.Run(*sides(),seed,st,weights,(),False,**sw); L=lab.lib(); L.pitch_track.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
    v=np.nan_to_num(v).astype(np.float64).copy(); L.pitch_track(r.w,T.ctypes.data,n,v.ctypes.data); F,Th,E,c=r.go((n-1)/HZ+.05).told(); f=np.frombuffer(F,dtype=lab.Frame)[::2]; m=min(n,len(f)); return np.stack([f['x'][:m,:11],f['y'][:m,:11]],-1),np.frombuffer(Th,dtype=lab.Thought)
def _one(a): return one(*a)[0]
def table(K,name,ours):
    print(f'{name}: {len(K)} attacks'); 
    for T in (0,1,2,3,4,6,8,10,12):
        k=[i for i,a in enumerate(K) if len(a[2])>T*HZ and len(ours[i])>T*HZ]; j=T*HZ
        r=np.array([(K[i][0][j,1:,0]<K[i][2][j,0]).sum() for i in k]); o=np.array([(ours[i][j,1:,0]<K[i][2][j,0]).sum() for i in k]); z=np.array([20<K[i][2][j,0]<45 for i in k]); rm=np.mean([K[i][0][j,1:,0].mean() for i in k]); om=np.mean([ours[i][j,1:,0].mean() for i in k]); bx=np.mean([K[i][2][j,0] for i in k])
        print(f'  {T:2} s  n={len(k):4} ball {bx:5.1f} middle of side real {rm:5.1f} ours {om:5.1f} | goal side real {r.mean():.2f} ours {o.mean():.2f} | ball 20-45 out n={z.sum():3}: real {r[z].mean():.2f} ours {o[z].mean():.2f}')
if __name__=='__main__':
    lab.lib(); K=pickle.load(open(CACHE,'rb')) if os.path.exists(CACHE) else attacks(); pickle.dump(K,open(CACHE,'wb')); K=K[::2] if len(K)>1200 else K
    ours=lab.many([(_one,(a,7+i)) for i,a in enumerate(K)]); table(K,'from the moment it was lost',ours)
    pickle.dump(ours,open(REAL+'/../replayed.pkl','wb'))
