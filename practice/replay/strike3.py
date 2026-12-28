import sys; sys.path[:0]=['/tmp/claude-0/s/052460852869/scratchpad/w','/tmp/claude-0/s/052460852869/scratchpad/d']
import numpy as np, collections; from practice import lab; import belief3 as belief, strike3m as S
def one(z,_):
    g,M,k,b,m,ok,air,d,(e,t)=z; w=belief.ways(M,k,b); q=4*m
    if not w[q,0] or abs(np.array(b)-M[k,:2]).max()>2: return None
    out=[ok,t]
    for x,y,sw in ((w[q,1],w[q,2],{}),(e[0],e[1],{}),(e[0],e[1],{'sees_all':True})):
        R=[S.run(M,k,b,m,0,float(x),float(y),s,**sw) for s in (1,2)]
        out+=[np.mean([r[0] for r in R]),np.mean([r[1] in (2,7,4) and r[3]>=11 for r in R]),np.mean([r[1]==10 for r in R]),np.mean([r[1]==0 for r in R]),np.mean([r[0] and r[3]!=m for r in R]),np.mean([r[2] for r in R])]
    return out
if __name__=='__main__':
    lab.lib(); G=[z for z in belief.passes() if not z[6]][::12]; R=np.array([r for r in lab.many([(one,z,0) for z in G]) if r],float); print(len(R),'real',R[:,:2].mean(0).round(2)); y=R[:,0]>0
    for i,n in enumerate(('our aim','real aim','real aim, sees all')): print(f'{n:20}','comes off %.2f  opponent gets it %.2f  out %.2f  nobody %.2f  another mate %.2f  s %.2f'%tuple(R[:,2+6*i:8+6*i].mean(0)))
