import sys,pickle; sys.path[:0]=['/home/user/cartoon-football-engine','/tmp/claude-0/s/052460852869/scratchpad/d']
import numpy as np
from practice import real
HZ=5
def go(S):
    R=[]; H=[]
    for P,B,has,live in S:
        live=live.astype(bool); n=len(has); cut=[0,*(np.where(has[1:]!=has[:-1])[0]+1),n]; sp=[(a,b,int(has[a])) for a,b in zip(cut,cut[1:])]
        M={s:real.mine(P,B,s) for s in (0,1)}
        for q in range(1,len(sp)):
            a,b,s=sp[q]; a0,b0,s0=sp[q-1]
            if s not in(0,1) or s0!=1-s or b0!=a or not live[max(0,a-1):a+1].all(): continue
            Q,ball=M[s0]; x=Q[a,0,1:,0]; bx=ball[a,0]
            # how long the side that lost it had it, and where the ball had been 10 s before
            tail=lambda T: np.nansum(Q[min(n-1,a+int(T*HZ)),0,1:,0]<ball[min(n-1,a+int(T*HZ)),0])
            R.append(((b0-a0)/HZ,(b-a)/HZ,bx,np.nansum(x<bx),np.nanmean(x)-bx,tail(2) if b-a>10 else np.nan,tail(4) if b-a>20 else np.nan,ball[max(0,a-25),0]))
        for s in (0,1):    # with the ball in his own half: where is everybody?
            Q,ball=M[s]; held=np.zeros(n)
            for i in range(1,n): held[i]=held[i-1]+1/HZ if has[i]==has[i-1] and live[i] else 0
            for i in np.where(live&(has==s)&(ball[:,0]>20)&(ball[:,0]<45))[0]: x=Q[i,0,1:,0]; H.append((held[i],ball[i,0],np.nansum(x<ball[i,0]),np.nanmean(x)-ball[i,0]))
    return np.array(R,float),np.array(H,float)
out=[go(real.real('/tmp/claude-0/s/052460852869/scratchpad/real')),go(pickle.load(open('/tmp/claude-0/s/052460852869/scratchpad/ours.pkl','rb')))]
mins=[]
for name,(R,H) in zip(('REAL','OURS'),out):
    print('==',name); z=(R[:,2]>20)&(R[:,2]<45)
    print(f' ball lost 20-45 m from own goal: {z.sum()} of {len(R)} losses ({z.mean():.2f})')
    for lo,hi in ((0,1),(1,2),(2,4),(4,8),(8,99)):
        for w,m2 in (('kept <2 s by them',R[:,1]<2),('kept 2 s+',R[:,1]>=2)):
            k=z&m2&(R[:,0]>=lo)&(R[:,0]<hi)
            if k.sum()>7: print(f'  had had it {lo}-{hi} s, {w:18} n={k.sum():4} share {k.sum()/z.sum():.2f} goalside at loss {R[k,3].mean():.2f} mean-ball {R[k,4].mean():5.1f}  2 s on {np.nanmean(R[k,5]):.2f}  4 s on {np.nanmean(R[k,6]):.2f}  ball 5 s before {R[k,7].mean():.0f}')
    for lo,hi in ((0,1),(1,2),(2,4),(4,8),(8,99)):
        k=(H[:,0]>=lo)&(H[:,0]<hi); print(f'  WITH the ball {lo}-{hi} s, 20-45 m from own goal: share {k.mean():.2f} behind ball {H[k,2].mean():.2f} mean-ball {H[k,3].mean():.1f}')
