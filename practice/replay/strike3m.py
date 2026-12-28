"""Real passes struck again on our pitch, everyone where he really was: do they come off as often, and what did he expect?"""
import sys; sys.path[:0]=['/tmp/claude-0/s/052460852869/scratchpad/w','/tmp/claude-0/s/052460852869/scratchpad/d']
import ctypes as C, numpy as np
from practice import lab; import belief3 as belief
def run(M,k,b,m,air,x,y,seed,more={},**sw):
    P=[(float(q[0]),float(q[1])) for q in M[:11]]+[(float(q[0]),float(q[1])) for q in M[11:]]; V=np.ascontiguousarray(M[:,2:4],np.float64).reshape(-1)
    A=dict(level=75,formation='4-3-3',**more); S=lab.start(P,(float(b[0]),float(b[1])),k); L=lab.lib(); L.pitch_strike.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_double,C.c_double,C.c_int,C.c_void_p]
    r=lab.Run(lab.side(**A),lab.side(**A),seed,S,**sw); r._lib(); L.pitch_strike(r.w,k,m,x,y,int(air),V.ctypes.data); r.go(4); F,T,E,c=r.told()
    e=next((q for q in E if q.what in (2,7,4,8,10,11) and q.t>.05),None)
    return bool(e and e.what in (2,7) and e.who//11==0), (e.what if e else 0), (e.t if e else 9), (e.who if e else -1), k, m
def one(z,n):
    g,M,k,b,m,ok,air,d,_=z; M=np.array(M); w=belief.ways(M,k,b); q=4*m+(2 if air else 0)
    if not w[q,0] or abs(np.array(b)-M[k,:2]).max()>2: return None
    R=[run(M,k,b,m,air,float(w[q,1]),float(w[q,2]),s) for s in range(1,n+1)]; O=[run(M,k,b,m,air,float(w[q,1]),float(w[q,2]),s) for s in ()]
    return air,ok,np.mean([r[0] for r in R]),w[q,3],np.mean([r[1]==11 for r in R]),np.mean([r[1]==10 for r in R]),d
if __name__=='__main__':
    lab.lib(); Z=belief.passes(); A=[z for z in Z if z[6]]; G=[z for z in Z if not z[6]][::5]
    R=np.array([r for r in lab.many([(one,z,3) for z in A+G]) if r],float)
    for n,q in (('ground',R[:,0]==0),('air',R[:,0]==1)): print(n,q.sum(),'really came off %.2f; on our pitch %.2f; he expects %.2f; offside %.2f; out %.2f; length %.0f'%tuple(R[q,1:].mean(0)))
    q=R[:,0]==0; print('real failures among ground: ours',R[q&(R[:,1]==0),2].mean().round(2),'real successes: ours',R[q&(R[:,1]==1),2].mean().round(2))
    q=R[:,0]==1; print('air: real failures ours',R[q&(R[:,1]==0),2].mean().round(2),'real successes ours',R[q&(R[:,1]==1),2].mean().round(2)); np.save('/tmp/claude-0/s/052460852869/scratchpad/strike.npy',R)
