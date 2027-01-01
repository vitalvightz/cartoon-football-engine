"""Explain a selected adverse ordinary game using the exact practice.compare detector."""
from practice import lab,real
import numpy as np
import sys
seed=int(sys.argv[1])
side=lab.side(level=75,formation='4-3-3')
F,T,E,_=lab.play(side,side,120,seed)
f=np.frombuffer(F,dtype=lab.Frame)[::2]
P=np.stack([np.stack([f[k][:,:11],f[k][:,11:]],1) for k in 'xy'],-1).astype(np.float32)
side=f['side'].astype(int)
B=np.stack([f['bx'],f['by'],f['bz']],-1)
still=np.linalg.norm(np.diff(B[:,:2],axis=0,append=np.nan),axis=-1)*5<.05
live=(side>=0)&~still&(f['t']>15)
for t in (0,1):
    Q,b=real.mine(P,B,t)
    c=real.carrier(P,B,side,1-t)
    last=np.nanmin(Q[:,0,1:,0],1)
    at=np.where((c[1:]>0)&(c[1:]!=c[:-1])&live[1:]&(b[1:,0]<60))[0]+1
    for i in at:
        if i<=5 or (c[i-5:i]==c[i]).any() or b[i,0]>=last[i]:continue
        when=f['t'][i]
        print('defence',t,'time',round(float(when),2),'carrier',c[i],'ball',b[i,:2].round(1),'carrier xy',Q[i,1,c[i]].round(1),'line',round(float(last[i]),2))
        print('events',[(round(e.t,2),lab.EVENTS[e.what],e.who,e.to,e.kind) for e in E if e.what!=13 and when-3<e.t<when+4])
        for j in range(i-10,i+1,5):
            print('at',round(float(f['t'][j]),1),'ball',b[j,:2].round(1),'runner',Q[j,1,c[i]].round(1),'line',round(float(last[j]),1))
            for k in (2,3):
                n=next(n for n in reversed(T) if n.who==11*t+k and n.t<=f['t'][j])
                print('CB',k,Q[j,0,k].round(1),'thought',round(n.t,2),'holder',n.holder,'role',np.round([n.place_x,n.place_y],1),lab.KINDS[n.chose.kind],np.round([n.chose.x,n.chose.y,n.chose.pace],2))
