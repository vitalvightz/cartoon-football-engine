"""Follow-up to adverse match signal: distinguish exact holder from inferred control.
No new games, no retroactive acceptance criterion."""
import json
from pathlib import Path
from collections import Counter
import numpy as np
from practice import real
from analyze import ratio
ROOT=Path(__file__).resolve().parent
def audit(folder):
 rows=[]
 for p in sorted(folder.glob('game-*.npz')):
  d=Counter()
  with np.load(p) as z:
   f=z['frames'];E=z['events'];t=f[::2];P=np.stack([np.stack([t['x'][:,:11],t['x'][:,11:]],1),np.stack([t['y'][:,:11],t['y'][:,11:]],1)],-1)
   B=np.c_[t['bx'],t['by'],t['bz']];has=t['side'];live=(has>=0)&(t['t']>15)&(np.linalg.norm(np.diff(B[:,:2],axis=0,append=np.nan),axis=1)*5>=.05)
   for s in (0,1):
    Q,b=real.mine(P,B,s);carrier=real.carrier(P,B,has,1-s);us=Q[:,0];them=Q[:,1];depth=b[:,0];central=np.abs(b[:,1]-34)<=12
    exact=(t['holder']>=0)&(t['holder']//11==1-s)&(t['holder']%11>0);loose=t['holder']<0
    for label,zone in [('near',depth<=30),('central20',(depth<=20)&central),('mid',(depth>=40)&(depth<=65))]:
     sample=np.flatnonzero(live&(carrier>0)&zone&(b[:,2]<1))[::5]
     samples=[('proxyheld',sample[exact[sample]]),('proxyloose',sample[loose[sample]]),('exact',np.flatnonzero(live&exact&zone&(b[:,2]<1))[::5])]
     for kind,ids in samples:
      if not len(ids):continue
      key=label+'_'+kind; u=us[ids,:,0];x=np.sort(u[:,1:],axis=1);deepest=np.argmin(u[:,1:],axis=1)+1;gap=x[:,1]-x[:,0]
      d[key+'_n']+=len(ids);d[key+'_zero']+=int((x[:,0]>=depth[ids]).sum());d[key+'_gap']+=float(gap.sum());d[key+'_isolated']+=int(((gap>3)&np.isin(deepest,[2,3])).sum())
      sec=np.sort(u,axis=1)[:,1];w=u.copy();w[np.arange(len(ids)),deepest]=999;other=np.sort(w,axis=1)[:,1]
      legal=np.minimum(np.minimum(sec,depth[ids]),52.5);no_cb=np.minimum(np.minimum(other,depth[ids]),52.5)
      r=them[ids,:,0].copy();car=t['holder'][ids]%11 if kind=='exact' else carrier[ids]
      r[np.arange(len(ids)),car]=999;r[:,0]=999
      d[key+'_enabled']+=int((((r>=legal[:,None])&(r<no_cb[:,None])).sum(1)*np.isin(deepest,[2,3])).sum())
  rows.append(dict(seed=int(p.stem.split('-')[1]),**d))
 return rows
if __name__=='__main__':
 A=audit(ROOT/'base');B=audit(ROOT/'candidate');assert len(A)==len(B)==320
 m={}
 for z in ('near','central20','mid'):
  for k in ('proxyheld','proxyloose','exact'):
   key=z+'_'+k
   for n in ('zero','gap','isolated','enabled'):
    m[key+'_'+n]=ratio(A,B,key+'_'+n,key+'_n')
   print(key,[(n,m[key+'_'+n]) for n in ('zero','gap','isolated','enabled')],flush=True)
 (ROOT/'HOLDER.json').write_text(json.dumps(dict(metrics=m,base=A,candidate=B),separators=(',',':')))
