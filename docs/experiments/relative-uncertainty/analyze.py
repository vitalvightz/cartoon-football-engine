from pathlib import Path
import json,collections,math
import numpy as np
from scipy.stats import rankdata, norm, spearmanr
p=Path(__file__).resolve().parent
caps=list(map(json.loads,(p/'shared-results.jsonl').open()))
assert len(caps)==168,len(caps)
rows=[]
for cap in caps:
 for r in cap['rows']:
  r={**r,'group':cap['group'],'case':cap['case'],'meta':cap['meta']};rows.append(r)
def valid(a,strict):return a is not None and (not strict or max(a[2:])<.5)
def auc(y,x):
 y=np.array(y,bool);x=np.array(x);n=y.sum();m=len(y)-n
 return float((rankdata(x)[y].sum()-n*(n+1)/2)/(n*m)) if n and m else float('nan')
def q(x):return np.quantile(x,[.1,.5,.9]).round(4).tolist() if len(x) else []
def summarize(z,strict,label):
 counts=collections.Counter();list_=[]
 for r in z:
  counts['total']+=1
  s=[a for a in r['samples'] if valid(a,strict)]
  counts['sample_valid']+=len(s)
  counts['sample_possible']+=32
  counts['truth_valid']+=valid(r['actual'],strict)
  if not valid(r['actual'],strict) or len(s)<16:continue
  counts['analyzed']+=1
  a=np.asarray(s)[:,:2];d=a[:,0]-a[:,1];truth=r['actual'][0]-r['actual'][1];base=r['base'][0]-r['base'][1]
  sd=np.std(d,ddof=1);ind=np.sqrt(np.var(a[:,0],ddof=1)+np.var(a[:,1],ddof=1))
  corr=np.corrcoef(a[:,0],a[:,1])[0,1] if np.min(np.std(a,axis=0))>0 else np.nan
  first=np.asarray([a for a in r['samples'][:16] if valid(a,strict)])
  half_sd=np.std(first[:,0]-first[:,1],ddof=1) if len(first)>=8 else np.nan
  ppos=(np.sum(d>0)+.5*np.sum(d==0))/len(d);tpos=truth>0
  independent=norm.cdf(np.mean(d)/ind) if ind>0 else float(np.mean(d)>0)
  # Median is not an established standard deviation; use normalized margin
  # as ranking comparator, and Gaussian CDF only as descriptive scale check.
  median=norm.cdf(base/(r['spread']+1e-6))
  lo,hi=np.quantile(d,[.025,.975]);l,m=np.quantile(d,[.16,.84])
  list_.append(dict(case=r['case'],purpose=r['purpose'],time=r['time'],player=r['player'],base=base,truth=truth,err=truth-base,sd=sd,ind=ind,corr=corr,prob=ppos,real=tpos,indprob=independent,medprob=median,med=r['spread'],unc=r['uncertainty'],covered95=lo<=truth<=hi,covered68=l<=truth<=m,half=half_sd,available=len(s)))
 print(label,'strict' if strict else 'semantic',dict(counts))
 if not list_:return
 a=lambda key:np.array([r[key] for r in list_]);y=a('real');err=abs(a('err'));sd=a('sd');ind=a('ind')
 print('  actual sign reversal',round(1-y.mean(),4),'pair SD goals',np.median(sd),'independent SD goals',np.median(ind),'ratio quantiles',q(sd[ind>0]/ind[ind>0]),'corr median',np.nanmedian(a('corr')),'fraction negative corr',np.mean(a('corr')<0))
 for n,pr in [('paired','prob'),('independent','indprob'),('median-normal diagnostic','medprob')]:
  print('  ',n,'Brier',round(float(np.mean((a(pr)-y)**2)),5),'AUC',round(auc(y,a(pr)),5))
 print('  coverage central68/95',round(a('covered68').mean(),4),round(a('covered95').mean(),4),'RMS nominal truth residual',np.sqrt(np.mean(a('err')**2)),'RMS pair SD',np.sqrt(np.mean(sd*sd)))
 print('  Spearman abs residual vs pair SD / independent SD / median / geom',*[round(float(spearmanr(err,a(key)).statistic),4) for key in ['sd','ind','med','unc']])
 good=(sd>0)&np.isfinite(a('half'));print('  first16/full32 SD ratios',q(a('half')[good]/sd[good]),'median valid samples',np.median(a('available')))
 return list_
print('cases',len(caps),'pairs',len(rows),'sample people',sum(r['people'] for r in rows),'clipped',sum(r['clamped'] for r in rows),'nonPSD',sum(r['psd'] for r in rows))
# cost is from same disposable evaluator; no CPU gate.
base=np.array([r['base_ms'] for r in rows]);pert=np.array([r['per_sample_ms'] for r in rows]);print('diagnostic timing mean ms',base.mean(),pert.mean(),'aggregate ratio',pert.sum()/base.sum(),'one more full evaluation of every thought cost ~100%, not a gate')
for kind in (3,4,5):
 for seed in (74101,74102):
  z=[r for r in rows if r['group']=='panel' and r['purpose']==kind and r['meta'][0]==seed]
  summarize(z,False,f'panel {kind} seed {seed}');summarize(z,True,f'panel {kind} seed {seed}')
for group in sorted(set(r['meta'] for r in rows if r['group']=='control')):
 z=[r for r in rows if r['group']=='control' and r['meta']==group]
 summarize(z,False,group);summarize(z,True,group)
# exact prior median-driven case, regardless of whether sampled truth endpoints match
for r in rows:
 if r['group']=='panel' and r['meta']==[74102,[5,0],True,True,False,False,False] and r['player']==6 and abs(r['time']-.45)<.001:
  s=np.array([a[:2] for a in r['samples'] if valid(a,True)])
  d=s[:,0]-s[:,1] if len(s) else []
  print('prior median case',r['case'],'pair',r['a'],r['b'],'base',r['base'],'truth',r['actual'],'spread',r['spread'],'strict samples',len(s),'margin SD',np.std(d,ddof=1) if len(s)>1 else None)
