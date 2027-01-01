"""Use completed match captures only: inspect the significant goal-side CB change."""
import sys,json
from pathlib import Path
from collections import Counter
import numpy as np
from practice import real
from analyze import ratio
ROOT=Path(__file__).resolve().parent
def audit(folder):
 out=[]
 for p in sorted(folder.glob('game-*.npz')):
  d=Counter()
  with np.load(p) as z:
   f=z['frames'];E=z['events'];t=f[::2];P=np.stack([np.stack([t['x'][:,:11],t['x'][:,11:]],1),np.stack([t['y'][:,:11],t['y'][:,11:]],1)],-1)
   B=np.c_[t['bx'],t['by'],t['bz']];has=t['side'];live=(has>=0)&(t['t']>15)&(np.linalg.norm(np.diff(B[:,:2],axis=0,append=np.nan),axis=1)*5>=.05)
   for s in (0,1):
    Q,b=real.mine(P,B,s);carrier=real.carrier(P,B,has,1-s);us=Q[:,0];them=Q[:,1]
    ok=live&(carrier>0)&(b[:,0]<=30)&(b[:,2]<1);ids=np.flatnonzero(ok)[::5]
    if not len(ids):continue
    cb=(us[ids,2:4,0]<b[ids,None,0]).sum(1);outfield=(us[ids,1:,0]<b[ids,None,0]).sum(1);back=(us[ids,1:5,0]<b[ids,None,0]).sum(1)
    central=np.abs(b[ids,1]-34)<=12; depth=b[ids,0]
    # subsequent shot within 3 s (descriptive exposure, not an exact possession chain).
    shots=E[(E['what']==1)&(E['kind']==5)&(E['who']//11==1-s)]['t'];soon=np.any((shots[None,:]>t['t'][ids,None])&(shots[None,:]<=t['t'][ids,None]+3),axis=1)
    for name,mask in [('all',np.ones(len(ids),bool)),('central',central),('wide',~central),('0-10',depth<10),('10-20',(depth>=10)&(depth<20)),('20-30',depth>=20),('central0-20',central&(depth<20))]:
     d[name+'_n']+=int(mask.sum());d[name+'_cb']+=int(cb[mask].sum());d[name+'_outfield']+=int(outfield[mask].sum());d[name+'_back']+=int(back[mask].sum())
     d[name+'_zero_cb']+=int((mask&(cb==0)).sum());d[name+'_zero_back']+=int((mask&(back==0)).sum());d[name+'_zero_outfield']+=int((mask&(outfield==0)).sum())
     d[name+'_shot']+=int((mask&soon).sum());d[name+'_zero_cb_shot']+=int((mask&soon&(cb==0)).sum())
  out.append(dict(seed=int(p.stem.split('-')[1]),**d))
 return out
if __name__=='__main__':
 A=audit(ROOT/'base');B=audit(ROOT/'candidate');assert len(A)==len(B)==320
 metrics={}
 for k in ('all','central','wide','0-10','10-20','20-30','central0-20'):
  for n in ('cb','outfield','back','zero_cb','zero_back','zero_outfield','shot','zero_cb_shot'):
   v=ratio(A,B,k+'_'+n,k+'_n');metrics[k+'_'+n]=v
  print(k,[(n,metrics[k+'_'+n]) for n in ('cb','outfield','back','zero_cb','zero_back','zero_outfield','shot','zero_cb_shot')],flush=True)
 (ROOT/'CONTEXT.json').write_text(json.dumps(dict(metrics=metrics,base=A,candidate=B),separators=(',',':')))
