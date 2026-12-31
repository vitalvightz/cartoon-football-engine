import json,numpy as np,math,collections
from pathlib import Path
R=list(map(json.loads,open('forecast-evidence/raw.jsonl')));S=[r for r in R if r['type']=='steady'];P=[r for r in R if r['type']=='pass' and 'obs'in r];D=collections.defaultdict(dict)
for r in S:D[(r['stretch'],r['i'],r['holder'],r['observer'])][round(r['h'],1)]=r
pairs=[v for v in D.values() if .9 in v and 1.6 in v];print('paired steady horizons',len(pairs))
for key in ('raw','cond','others'):
 e=np.array([[v[h][key]-v[h]['obs'] for h in (.9,1.6)] for v in pairs]);d=e[:,1]-e[:,0];print(key,'error corr',round(np.corrcoef(e.T)[0,1],3),'change-error MAE/RMSE',np.mean(abs(d)),np.sqrt(np.mean(d*d)),'p90abs',np.quantile(abs(d),.9),'single MAE',np.mean(abs(e),axis=0))
G=collections.defaultdict(dict)
for r in S:G[(r['stretch']//2,r['i'], ((r['stretch']%2)+(r['holder']//11))%2, round(r['h'],1))][r['stretch']%2]=r
mir=[x for x in G.values() if 0 in x and 1 in x];print('mirrored snapshots',len(mir))
for h in (.9,1.6):
 e=np.array([[x[k]['cond']-x[k]['obs'] for k in (0,1)] for x in mir if abs(x[0]['h']-h)<.01]);print(h,len(e),'corr',np.corrcoef(e.T)[0,1],'diff error median/mean abs',np.median(abs(e[:,1]-e[:,0])),np.mean(abs(e[:,1]-e[:,0])))
print('pass raw vs blended paired',len(P),'blend improves',sum(abs(r['blend']-r['obs'])<abs(r['raw']-r['obs']) for r in P),'worsens',sum(abs(r['blend']-r['obs'])>abs(r['raw']-r['obs']) for r in P),'prev MAE',np.mean([abs(r['prev']-r['obs']) for r in P]));print('pass by match',collections.Counter(r['game'] for r in P))
N=list(map(json.loads,open('forecast-evidence/warm-covariance-normal.jsonl')));P=list(map(json.loads,open('forecast-evidence/warm-covariance-perfect.jsonl')));key=lambda r:(r['stretch'],r['i'],r['holder'],r['observer'],round(r['h'],1));n={key(r):r for r in N};p={key(r):r for r in P};K=set(n)&set(p);print('intersection',len(K),'starts',len({k[:-1] for k in K}))
for h in (.9,1.6):
 for name,rows in [('perfect',[p[k] for k in K if k[-1]==h]),('normal',[n[k] for k in K if k[-1]==h])]:
  for group,z in [('all',rows),('last two learning matches',[r for r in rows if r['game']>=5])]:
   d=np.concatenate([r['position'] for r in z]);v=np.concatenate([r['variance'] for r in z]);ex=np.concatenate([r['covariance_extra'] for r in z]);nv=v+ex; cov=lambda a,b:float(np.mean(d*d/(2*a)<=-math.log(1-b)));print(name,h,group,'states',len(z),'players',len(d),'actual/old/new',np.round([np.sqrt(np.mean(d*d)),np.sqrt(np.mean(2*v)),np.sqrt(np.mean(2*nv))],3),'68%',np.round([cov(v,.68),cov(nv,.68)],3),'95%',np.round([cov(v,.95),cov(nv,.95)],3))
  cur=np.concatenate([r['current_error'] for r in rows]);cv=np.concatenate([r['current_var'] for r in rows]);vel=np.concatenate([r['velocity_error'] for r in rows]);vv=np.concatenate([r['velocity_var'] for r in rows]);ve=np.array([r['cond']-r['obs'] for r in rows]);print('  current position RMS observed/model',np.sqrt(np.mean(cur**2)),np.sqrt(np.mean(2*cv)),'velocity RMS observed/model',np.sqrt(np.mean(vel**2)),np.sqrt(np.mean(2*vv)),'goal-value cond MAE',np.mean(abs(ve)))
