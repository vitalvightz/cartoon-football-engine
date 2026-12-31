"""Aggregate existing 96 fixed-pair probes; no reruns or fitting."""
from pathlib import Path
import json,numpy as np
from scipy.stats import spearmanr,rankdata
from scipy.special import expit
root=Path(__file__).resolve().parent
def load(name):return {r['case']:r for r in map(json.loads,(root/name).open())}
components=load('components.jsonl');small=load('small-components.jsonl');prior={r['case']:r for r in map(json.loads,(root.parent/'relative-uncertainty-audit/sensitivity-results.jsonl').open())}
def quant(x):return np.quantile(x,[.1,.5,.9]).round(4).tolist()
def auc(y,s):
 y=np.array(y,bool);n=y.sum();m=len(y)-n
 return (rankdata(s)[y].sum()-n*(n+1)/2)/(n*m) if n*m else np.nan
v=np.array([r['variance'] for r in components.values()]);sd=np.sqrt(np.maximum(v,0));print('component n',len(sd),'price dominates',sum(sd[:,2]>sd[:,1]),'gain dominates',sum(sd[:,1]>sd[:,2]),'effort max SD',max(sd[:,3]),'price/full SD',quant(sd[:,2]/sd[:,0]),'gain/full',quant(sd[:,1]/sd[:,0]),'price rank',spearmanr(sd[:,2],sd[:,0]).statistic)
for name in ['direct-results.jsonl','anchor-results.jsonl','race-anchor-results.jsonl']:
 r=load(name);a=[]
 for k,x in r.items():
  b=components[k];s=small[k];assert x['player']==b['player']==s['player'] and x['time']==b['time']==s['time']
  q=np.array(x['slope']);v=np.array(b['slopes'][0]);pr=np.array(b['slopes'][2]);sp=np.array(s['slopes'][2]);fd=np.array(x['conditional_fd'])
  a.append([np.linalg.norm(q),np.linalg.norm(v),np.linalg.norm(pr),np.linalg.norm(sp),np.linalg.norm(q-sp),np.linalg.norm(sp-pr),np.linalg.norm(fd),np.linalg.norm(q-fd),x.get('holder',-2),max(x.get('held',[0])),x['max_value_error']])
 a=np.array(a);ratio=a[:,0]/a[:,1]
 print(name,'n',len(a),'full ratio',quant(ratio),'within2',np.mean((ratio>=.5)&(ratio<=2)),'rank',spearmanr(a[:,0],a[:,1]).statistic,'raw maxerror',a[:,10].max())
 if name.startswith('direct'):
  good=a[:,6]>0;print(' conditional derivative error median',np.median(a[good,7]/a[good,6]))
 if name.startswith('race'):
  for tag,z in [('all',a),('held-ball',a[a[:,8]>=0]),('loose',a[a[:,8]<0]),('known holder+held weight zero',a[(a[:,8]>=0)&(a[:,9]<1e-8)])]:
   z=z[z[:,3]>1e-9];print(' ',tag,len(z),'direct/small price SD',quant(z[:,0]/z[:,3]),'median gradient rel error',np.median(z[:,4]/z[:,3]),'small vs 1sigma price gradient error',np.median(z[:,5]/z[:,2]))
ref=load('reference-results.jsonl');print('reference missing',sum(sum(t is None for t in r['total']) for r in ref.values()),'truth missing',sum(r['truth'] is None for r in ref.values()),'exact reproduction max',max(np.max(abs(np.array(r['total'])-prior[k]['samples'])) for k,r in ref.items()))
for name in ['nonlinear-results.jsonl','nonlinear-held-results.jsonl']:
 r=load(name);a=[]
 for k,x in r.items():
  y=ref[k];assert x['player']==y['player'] and x['time']==y['time']
  p=np.array(x['samples']);v=np.array(y['total']);price=np.array(y['price']);gain=np.array(y['gain']);sd=np.std(v,ddof=1);q8=np.std(p[:8],ddof=1);prior_d=y['accum']-y['base']/(y['spread']+1e-6)
  a.append(dict(k=k,ratio=[np.std(p[:n],ddof=1)/sd for n in [8,16,32]],corr=np.corrcoef(p,v)[0,1] if np.std(p)>0 else 0,prob8=np.mean(p[:8]>0),prob32=np.mean(p>0),fullprob=np.mean(v>0),true=y['truth']>0,oldprob=expit(y['base']/(y['heat']*(1.5-y['skill'])*y['spread'])) if y['spread']>0 else 1,old=y['old_switch'],new=prior_d+y['base']/(q8+1e-6)>=y['sure'],full=prior_d+y['base']/(sd+1e-6)>=y['sure'],nom=x['nominal_error'],held_error=x.get('held_error',0),holder=x['holder'],price_sd=np.std(price,ddof=1)/sd,gain_sd=np.std(gain,ddof=1)/sd,est_price_corr=np.corrcoef(p,price)[0,1] if np.std(p)>0 else 0))
 print(name,'nominal maxerror',max(x['nom'] for x in a),'held maxerror',max(x['held_error'] for x in a),'median sample corr',np.median([x['corr'] for x in a]),'sign probability MAE 32',np.mean([abs(x['prob32']-x['fullprob']) for x in a]))
 for group,z in [('all',a),('held-ball',[x for x in a if x['holder']>=0]),('loose',[x for x in a if x['holder']<0])]:
  for j,n in enumerate([8,16,32]):
   q=np.array([x['ratio'][j] for x in z]);print(' ',group,n,'n',len(q),'ratio',quant(q),'within2',np.mean((q>=.5)&(q<=2)))
 y=np.array([x['true'] for x in a])
 for key in ['oldprob','prob8','prob32','fullprob']:
  q=np.array([x[key] for x in a]);print(' confidence',key,'Brier',np.mean((q-y)**2),'AUC',auc(y,q))
 print('frozen one-thought switch counts', {k:sum(x[k] for x in a) for k in ['old','new','full']},'geometry-negative switches',{k:sum(x[k] and not x['true'] for x in a) for k in ['old','new','full']},'new vs full',sum(x['new']!=x['full'] for x in a))
 print('exact price/full SD',quant([x['price_sd'] for x in a]),'gain/full',quant([x['gain_sd'] for x in a]),'worst ratio8 cases',[(x['k'],round(x['ratio'][0],3),round(x['price_sd'],3),round(x['gain_sd'],3)) for x in sorted(a,key=lambda r:r['ratio'][0])[:6]])
r=load('reweighted-results.jsonl');aa=[]
for k,x in r.items():
 y=ref[k];p=np.array(x['samples']);v=np.array(y['total']);g=np.array([np.nan if t is None else t for t in x['reweighted']]);mask=np.isfinite(g);sd=np.std(v[mask],ddof=1)
 aa.append([mask.sum(),np.std(g[mask],ddof=1)/sd,np.std(p[mask],ddof=1)/sd,x['holder'],x['gain_error']])
a=np.array(aa);print('reweighted valid',a[:,0].sum(),'of',96*32,'nominal error',a[:,4].max())
for label,z in [('held',a[a[:,3]>=0]),('loose',a[a[:,3]<0])]:print(' ',label,'reweight/full',quant(z[:,1]),'price only same mask/full',quant(z[:,2]))
t=load('timing-results.jsonl');a=np.array([[x['full_us'],x['eight_us'],x['sixteen_us'],x['holder']] for x in t.values()])
for label,z in [('all',a),('held',a[a[:,3]>=0]),('loose',a[a[:,3]<0])]:
 print('inclusive timing',label,len(z),'mean us',np.mean(z[:,:3],axis=0).round(3).tolist(),'relative 8/16',np.round(z[:,1:3].sum(0)/z[:,0].sum(),4).tolist())
print('movement overhead extrapolation 8/16',a[:,1:3].sum(0)/a[:,0].sum()*.3611468695)
# 16 draws and 32 draws on the same 96 cases; not a selection/tuning target.
for n in (8,16,32):
 r=load('nonlinear-held-results.jsonl');q=np.array([np.mean(np.array(x['samples'][:n])>0) for x in r.values()]);y=np.array([ref[k]['truth']>0 for k in r]);pick=[]
 for k,x in r.items():
  z=ref[k];sig=np.std(x['samples'][:n],ddof=1);prev=z['accum']-z['base']/(z['spread']+1e-6);pick.append((prev+z['base']/(sig+1e-6)>=z['sure'],z['truth']<0))
 print('held-price',n,'sign Brier',np.mean((q-y)**2),'AUC',auc(y,q),'frozen switches',sum(v[0] for v in pick),'geometry-negative',sum(v[0] and v[1] for v in pick))
r=load('race-anchor-results.jsonl');z=[]
for k,x in r.items():
 local=np.sum(np.array(x['slope']).reshape(-1,4)**2,axis=1);total=np.sum(np.array(components[k]['slopes'][0]).reshape(-1,4)**2,axis=1)
 order=np.argsort(local)[::-1];oracle=np.argsort(total)[::-1];z.append([total[order[0]]/sum(total),total[order[:2]].sum()/sum(total),int(order[0]==oracle[0]),int(oracle[0] in order[:2])])
z=np.array(z);print('local partial price top1/top2 full variance share',quant(z[:,0]),quant(z[:,1]),'hits',z[:,2:].mean(0))
