from pathlib import Path
import json,numpy as np
from scipy.special import expit
from scipy.stats import rankdata
p=Path(__file__).resolve().parent
caps=list(map(json.loads,(p/'shared-results.jsonl').open()))+list(map(json.loads,(p/'real-results.jsonl').open()))
def isvalid(x,strict):return x is not None and (not strict or max(x[2:])<.5)
def auc(y,x):
 y=np.array(y,bool);n=y.sum();m=len(y)-n
 return (rankdata(x)[y].sum()-n*(n+1)/2)/(n*m) if n*m else float('nan')
groups=[('held movement strict',lambda c,r:c['group']=='panel' and c['meta'][0]==74102 and r['purpose']==3,True),('held possession strict',lambda c,r:c['group']=='panel' and c['meta'][0]==74102 and r['purpose']==4,True),('held incoming semantic',lambda c,r:c['group']=='panel' and c['meta'][0]==74102 and r['purpose']==5,False),('real incoming semantic',lambda c,r:c['group']=='real',False),('last two real learning matches',lambda c,r:c['group']=='real' and c['meta']['game']>=5,False)]
for name,filter_,strict in groups:
 vals=[]
 for c in caps:
  for r in c['rows']:
   if not filter_(c,r) or not isvalid(r['actual'],strict):continue
   s=np.array([a[:2] for a in r['samples'] if isvalid(a,strict)])
   if len(s)<16:continue
   d=s[:,0]-s[:,1];base=r['base'][0]-r['base'][1];y=r['actual'][0]>r['actual'][1]
   # All sampled players use level/decision 75; rating mapping /99, existing
   # purpose-specific heat. This is conditional two-action felt preference,
   # not actual choice or introspective confidence.
   heat=.12 if r['purpose']==3 else .22
   scale=heat*(1.5-75/99)*r['spread']
   old=float(expit(base/scale)) if scale>0 else float(base>0)+.5*float(base==0)
   q=np.mean(d>0)+.5*np.mean(d==0);vals.append((y,old,q))
 a=np.array(vals);y=a[:,0].astype(bool)
 for label,k in [('existing Gumbel pair preference',1),('shared geometry sign fraction',2)]:
  print(name,len(a),label,'Brier',round(np.mean((a[:,k]-y)**2),5),'AUC',round(auc(y,a[:,k]),5))
