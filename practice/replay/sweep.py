import sys; sys.path.insert(0,'/tmp/claude-0/s/052460852869/scratchpad/d')
from replay import *
def job(a):
    A,seed,w,sw=a; x,t=one(A,seed,w,sw); us,them,b,h=A[:4]; m=len(x); o=[]
    for j in range(0,m,HZ): 
        z=20<b[j,0]<45; o.append((j//HZ,z,b[j,0],(us[j,1:,0]<b[j,0]).sum(),(x[j,1:,0]<b[j,0]).sum(),us[j,1:,0].mean(),x[j,1:,0].mean(),np.linalg.norm(us[j,1:]-x[j,1:],axis=-1).mean(),np.ptp(us[j,1:,1]),np.ptp(x[j,1:,1]),np.ptp(us[j,1:,0]),np.ptp(x[j,1:,0]),np.linalg.norm(us[j,1:]-b[j,None,:2],axis=-1).min(),np.linalg.norm(x[j,1:]-b[j,None,:2],axis=-1).min()))
    d=np.linalg.norm(np.diff(x[:,1:],axis=0),axis=-1).sum()/9.99/(m/HZ)*3.6*1; return o,d
def head(): print(f'{"":26} ball 20-45 m out, 3 s+ after the loss     |  8 s+: middle of side minus real, m | apart from the real man | wide  long  nearest | km/h')
def line(name,K,w={},sw={},pool=None):
    r=list(pool.map(job,[(a,7+i,w,sw) for i,a in enumerate(K)],chunksize=8)); q=np.array([y for o,_ in r for y in o],float); z=(q[:,1]>0)&(q[:,0]>=3); l=q[:,0]>=8; e=q[:,0]>=3
    print(f'{name:26} real {q[z,3].mean():.2f} ours {q[z,4].mean():.2f}  higher by {np.mean(q[z,6]-q[z,5]):4.1f} m  n={z.sum()} | {np.mean(q[l,6]-q[l,5]):5.1f} | {q[e,7].mean():5.1f} | {q[e,9].mean():.0f} ({q[e,8].mean():.0f}) {q[e,11].mean():.0f} ({q[e,10].mean():.0f}) {q[z,13].mean():.1f} ({q[z,12].mean():.1f}) | {np.mean([d for _,d in r]):.1f}',flush=True)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    lab.lib(); K=pickle.load(open(CACHE,'rb')); K=[a for a in K if ((a[2][3*HZ:,0]>20)&(a[2][3*HZ:,0]<45)).any()]; print(len(K),'attacks that got there'); K=K[::int(sys.argv[1]) if sys.argv[1:] else 2]; head()
    with ProcessPoolExecutor(4) as p:
        for n,w,sw in (('new',{},{}),('sees everything',{},dict(sees_all=True)),('running is free',dict(running=0),{}),('changes mind easily',dict(sure=.15),{}),('place matters double',dict(leaving=4),{}),('place matters half',dict(leaving=1),{})): line(n,K,w,sw,p)
