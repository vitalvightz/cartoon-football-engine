from pathlib import Path
import json,numpy as np
from scipy.stats import norm
p=Path(__file__).resolve().parent
rows=[{**r,'seed':c['meta'][0]} for c in map(json.loads,(p/'shared-results.jsonl').open()) if c['group']=='panel' for r in c['rows']]
def strict(x):return x is not None and max(x[2:])<.5
for k in (3,4,5):
 z=[r for r in rows if r['purpose']==k and r['seed']==74102 and strict(r['actual']) and all(strict(a) for a in r['samples'])]
 print('held',k,'complete strict pairs',len(z))
 if not z:continue
 a=np.array([[x[0]-x[1] for x in r['samples']] for r in z]);truth=np.array([r['actual'][0]>r['actual'][1] for r in z]);sd32=np.std(a,axis=1,ddof=1)
 for n in (2,4,8,16,32):
  v=a[:,:n];sd=v.std(axis=1,ddof=1);good=sd32>0
  prob=np.mean(v>0,axis=1)+.5*np.mean(v==0,axis=1)
  # Gaussian fit is descriptive only, no runtime constants.
  approx=norm.cdf(np.divide(v.mean(axis=1),sd,out=np.where(v.mean(axis=1)>0,np.inf,np.where(v.mean(axis=1)<0,-np.inf,0.)),where=sd>0))
  ratio=sd[good]/sd32[good]
  print(n,'sd ratio p10/med/p90',np.quantile(ratio,[.1,.5,.9]).round(3).tolist(),'within factor2',round(np.mean((ratio>=.5)&(ratio<=2)),3),'empirical sign Brier',round(np.mean((prob-truth)**2),5),'normal sign Brier',round(np.mean((approx-truth)**2),5))
