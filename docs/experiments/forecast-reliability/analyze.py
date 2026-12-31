import json,collections,numpy as np,math
from pathlib import Path
R=[json.loads(l) for l in Path('forecast-evidence/raw.jsonl').read_text().splitlines()];S=[r for r in R if r['type']=='steady'];P=[r for r in R if r['type']=='pass'];M=[r for r in R if r['type']=='pass_missing'];V=[r for r in P if 'obs' in r];Q=lambda a:list(np.quantile(a,[.1,.5,.9]).round(6))

def errors(z,label):
 if not z:return
 print(label,'n',len(z),'goal-unit mean abs / rms / signed / median abs / p90 abs')
 for name in ['raw','cond','others','blend','prev']:
  x=np.array([r[name]-r['obs'] for r in z]);print(' ',name,*(round(float(v),6) for v in [np.mean(abs(x)),np.sqrt(np.mean(x*x)),np.mean(x),np.median(abs(x)),np.quantile(abs(x),.9)]))
 print('  actual worth median/range',Q([r['obs'] for r in z]),'reference uncertainty reconstruct maximum',max(abs(r['raw']-r['reconstructed']) for r in z),'ball err mean/med/p90',np.mean([r['ball_error'] for r in z]),Q([r['ball_error'] for r in z]))
 d=np.concatenate([r['position'] for r in z]);v=np.concatenate([r['variance'] for r in z]);q=np.concatenate([r['ratio'] for r in z]);print('  position n',len(d),'mean/rmse',round(float(np.mean(d)),3),round(float(np.sqrt(np.mean(d*d))),3),'predicted radial RMS',round(float(np.sqrt(np.mean(2*v))),3),'normalized ratio mean/median',round(float(np.mean(q)),3),round(float(np.median(q)),3),'coverage 68/95% model-radius',round(float(np.mean(q<=-math.log(.32))),3),round(float(np.mean(q<=-math.log(.05))),3))
print('counts steady / offered / missing / observed same receiver and horizon',len(S),len(P),len(M),len(V))
for h in (.9,1.6):
 z=[r for r in S if abs(r['h']-h)<.01];errors(z,'STEADY '+str(h));
 for side in (0,1):errors([r for r in z if r['side']==side],' '+('attacking observer' if side==0 else 'defending observer')+' '+str(h))
 for m in sorted(set(r["game"] for r in z)):
  q=[r for r in z if r['game']==m]; d=np.concatenate([r['position'] for r in q]);v=np.concatenate([r['variance'] for r in q]);print('   match',m,'n',len(q),'pos rms predicted/actual',round(np.sqrt(np.mean(2*v)),3),round(np.sqrt(np.mean(d*d)),3),'cond MAE',round(np.mean([abs(r['cond']-r['obs']) for r in q]),6))
print('steady forecast-error correlation with existing positional variance, by horizon')
for h in (.9,1.6):
 z=[r for r in S if abs(r['h']-h)<.01];d=np.concatenate([r['position'] for r in z]);v=np.concatenate([r['variance'] for r in z]); print(h,np.corrcoef(d*d,v)[0,1], 'upper/lower half pressure distance',[(str(tag),len(a),round(np.mean([abs(r['cond']-r['obs']) for r in a]),6)) for tag,a in [('close',[r for r in z if r['pressure']<3]),('other',[r for r in z if r['pressure']>=3])] if a])
for label,z in [('pass matched all',V),('matched <=1.0s',[r for r in V if r['h']<=1]),('matched >1.0s',[r for r in V if r['h']>1])]:errors(z,label)
for name,z in [('all offered',P),('ground',[r for r in P if not r['air']]),('air',[r for r in P if r['air']])]:
 p=np.array([r['chance'] for r in z]); y=np.array([r['ok'] for r in z],float);t=np.array([r['wr'] for r in z],float); base=(y-y.mean())**2
 print(name,'n',len(z),'forecast mean',p.mean(),'observed same team',y.mean(),'same inferred receiver',t.mean(),'Brier team',np.mean((p-y)**2),'prevalence baseline',np.mean(base),'Brier target',np.mean((p-t)**2),'target prevalence baseline',np.mean((t-t.mean())**2));
 ix=np.argsort(p)
 for split in np.array_split(ix,4):print('  bin',len(split),'pred',round(float(p[split].mean()),3),'team',round(float(y[split].mean()),3),'target',round(float(t[split].mean()),3))
C=[r for r in P if r['wr'] and not r['air']];print('completed ground matched receiver',len(C),'time error mean medabs p90abs',np.mean([r['timing_err'] for r in C]),np.median([abs(r['timing_err']) for r in C]),np.quantile([abs(r['timing_err']) for r in C],.9),'endpoint median/p90',Q([r['endpoint_at_reception'] for r in C]),'same horizon',len(V))
print('missing team success',np.mean([r['ok'] for r in M]),'air share',np.mean([r['air'] for r in M]))
