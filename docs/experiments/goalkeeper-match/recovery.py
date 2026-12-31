"""Matched transition recovery from the same recorded games; control, not last touch alone."""
import numpy as np
from measure import reference,practice,save
from practice import real
def collect(source,items):
    rows=[]
    for match,P,B,has,live,F,E in items:
        for s in (0,1):
            Q,b=real.mine(P,B,s);g=Q[:,0,0,0];c=real.carrier(P,B,has,s);o=real.carrier(P,B,has,1-s)
            n=len(b);last=-1;last_at=-99
            for i in range(2,n-15):
                if not live[i]:last=-1;last_at=-99;continue
                if c[i]>=0:last,last_at=0,i
                elif o[i]>=0:
                    if last==0 and i-last_at<=6 and g[i]>=12 and 0<=b[i,0]<70 and live[i:i+16].all() and (has[i:i+16]==1-s).all() and (c[i:i+16]<0).all() and np.isfinite(g[i:i+16]).all():
                        if np.isfinite(Q[i,0,1:,0]).sum()!=10 or np.isfinite(Q[i,1,:,0]).sum()!=11:last,last_at=1,i;continue
                        cover=(Q[i,0,1:,0]<b[i,0]).sum()
                        rows.append(dict(source=source,match=match,side=s,i=i,ballx=b[i,0],bally=b[i,1],cover=int(cover),start=g[i],retreat1=g[i]-g[i+5],retreat2=g[i]-g[i+10],retreat3=g[i]-g[i+15]))
                    last,last_at=1,i
    return rows
if __name__=='__main__':
    a=collect('real',reference());b=collect('practice',practice());save('RECOVERY.csv',a+b);print('recovery',len(a),len(b))
