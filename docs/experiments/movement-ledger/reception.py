"""High receipts only. Keep the receiver fixed and find nearest outfielder at each time."""
import numpy as np
from practice import real
def receipts(P,B,side,live):
    result=[]
    for t in (0,1):
        q,b=real.mine(P,B,t)
        c=real.carrier(P,B,side,1-t)
        for i in np.flatnonzero((c>0)&live&(b[:,0]>=70)):
            # Exact 5 Hz frames. Exclude restarts and repeat touches by this receiver.
            if i<5 or not live[i-5:i].all() or (c[i-5:i]==c[i]).any():continue
            positions=q[i-5:i+1]
            receiver=positions[:,1,c[i]]
            delta=positions[:,0,1:]-receiver[:,None]
            gap=np.linalg.norm(delta,axis=2)
            nearest=gap.argmin(axis=1)
            j=nearest[0]
            unit=delta[0,j]/max(gap[0,j],1e-6)
            toward=np.dot(unit,positions[0,0,j+1]-positions[-1,0,j+1])
            result.append([t,i,int(c[i]),int(side[i-5]==1-t),j+1,nearest[-1]+1,
                           gap[0,j],gap[-1].min(),gap[-1,j],toward,receiver[-1,0]])
    return result
