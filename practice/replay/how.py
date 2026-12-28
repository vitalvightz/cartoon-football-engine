import sys,pickle; sys.path[:0]=['/home/user/cartoon-football-engine']
import numpy as np
from practice import real
HZ=5
def go(S):
    L=[]; Z=[]
    for P,B,has,live in S:
        live=live.astype(bool); n=len(has); cut=[0,*(np.where(has[1:]!=has[:-1])[0]+1),n]; sp=[(a,b,int(has[a])) for a,b in zip(cut,cut[1:])]
        M={s:real.mine(P,B,s) for s in (0,1)}; C={s:real.carrier(P,B,has,s) for s in (0,1)}
        for q in range(1,len(sp)):
            a,b,s=sp[q]; a0,b0,s0=sp[q-1]
            if s not in(0,1) or s0!=1-s: continue
            Q,ball=M[s0]; gs=lambda i: np.nansum(Q[i,0,1:,0]<ball[i,0]); mb=lambda i: np.nanmean(Q[i,0,1:,0])-ball[i,0]
            own=[i for i in range(max(a0,a-40),a) if C[s0][i]>0]; l=own[-1] if own else -1
            if l>=0 and live[l:a+1].all(): L.append((ball[l,0],ball[a,0],np.linalg.norm(ball[a,:2]-ball[l,:2]),(a-l)/HZ,gs(l),gs(a),(a-a0)/HZ,(b-a)/HZ,mb(l),mb(a)))
            st=a
            for i in range(a,b):
                if not live[i]: st=-1; break
                if 20<ball[i,0]<45: Z.append((ball[a,0],(i-a)/HZ,gs(i),mb(i),(i-a)/HZ, gs(a), (a-a0)/HZ))
    return np.array(L,float),np.array(Z,float)
for name,S in (('REAL',real.real('/tmp/claude-0/s/052460852869/scratchpad/real')),('OURS',pickle.load(open('/tmp/claude-0/s/052460852869/scratchpad/ours.pkl','rb')))):
    L,Z=go(S); print('==',name,len(L))
    for lo,hi in ((0,20),(20,45),(45,70),(70,105)):
        k=(L[:,0]>=lo)&(L[:,0]<hi)&(L[:,6]>=2); print(f'  last touched {lo}-{hi}: share {k.mean():.2f}; ball then moved {L[k,2].mean():.1f} m, forward {np.mean(L[k,1]-L[k,0]):.1f}; lost within 3 m of him {np.mean(L[k,2]<3):.2f}, 3-10 {np.mean((L[k,2]>=3)&(L[k,2]<10)):.2f}, 10-20 {np.mean((L[k,2]>=10)&(L[k,2]<20)):.2f}, 20+ {np.mean(L[k,2]>=20):.2f}; behind ball then {L[k,4].mean():.2f}, when lost {L[k,5].mean():.2f}')
    print('  moments with their ball 20-45 m out, by where that attack began (m from our goal)')
    for lo,hi in ((0,20),(20,45),(45,60),(60,80),(80,105)):
        k=(Z[:,0]>=lo)&(Z[:,0]<hi); print(f'   {lo}-{hi}: share {k.mean():.2f} goal side {Z[k,2].mean():.2f} (at the loss {Z[k,5].mean():.2f}), s since {Z[k,1].mean():.1f}')
