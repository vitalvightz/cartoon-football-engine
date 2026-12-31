import csv,math,numpy as np,collections,json
from scipy.optimize import minimize
from scipy.special import expit,logsumexp
from pathlib import Path
R=[];case=None;seen=set();first=set()
for row in csv.reader(open('calibration-evidence/sample.csv')):
 if row[0]=='CASE': case=row[1:];continue
 if row[0]!='D':continue
 typ,group,scene,me_label,to=case;seed,epoch,purpose,me=map(int,row[1:5]);
 if typ=='real' and epoch!=1:continue
 if typ=='pressure' and (purpose!=4 or me!=1 or epoch!=1):continue
 if typ=='incoming' and (purpose!=5 or me!=2):continue
 key=(typ,group,scene,seed,epoch,purpose,me)
 if key in seen:continue
 seen.add(key)
 if typ=='incoming':
  k=(typ,group,scene)
  if k in first:continue
  first.add(k)
 vals=[x.split(':') for x in row[19:]]; opts=np.array([[float(y) for y in x] for x in vals],dtype=np.float64)
 if len(opts)==0:continue
 z=np.sort(opts[:,3]);spread=.5*(z[-1]-z[len(z)//2]);gap=z[-1]-z[-2] if len(z)>1 else float('nan')
 now,low,high,hurry,skill,heat=map(float,row[5:11]);cur=int(row[11]);doubt,doubted,chosen,sure=map(float,row[12:16]);liked,best=map(int,row[16:18]);post=float(row[18]);
 train=(typ=='sim' and int(group)<91019) or (typ=='real' and int(group)<5) or (typ=='pressure' and group!='box_safe_outlet')
 # Replicate a repeated deterministic pressure geometry once for weighting; equal scene, not equal looks.
 g=(typ,group,scene if typ=='real' else group)
 R.append(dict(typ=typ,group=group,scene=scene,seed=seed,epoch=epoch,purpose=purpose,me=me,me_label=int(me_label),to=int(to),train=train,g=g,now=now,low=low,high=high,hurry=hurry,skill=skill,heat=heat,cur=cur,doubt=doubt,doubted=doubted,chosen=chosen,sure=sure,liked=liked,best=best,post=post,opts=opts,spread=spread,gap=gap))
print('all usable chooser records',len(R),collections.Counter((r['typ'],r['purpose'],r['train']) for r in R),flush=True)
M=[r for r in R if len(r['opts'])>=2]
print('multi-choice',len(M),'zero old spread',sum(r['spread']==0 for r in M),'nonpositive context anchor',sum(r['low']+r['high']<=0 for r in M),flush=True)
P={3:'movement',4:'possession',5:'reception'};factors={};fixed={};stats={}
q=lambda a:[round(float(x),6) for x in np.quantile(a,[.1,.5,.9])] if len(a) else []
for purpose,name in P.items():
 A=[r for r in M if r['purpose']==purpose and r['train'] and r['spread']>0 and r['low']+r['high']>0];B=[r for r in M if r['purpose']==purpose and not r['train'] and r['spread']>0 and r['low']+r['high']>0]
 xy=np.array([(r['low'],r['high']) for r in A]);y=np.array([r['spread'] for r in A]);w=np.array([1/collections.Counter([a['g'] for a in A])[r['g']] for r in A]); # equal independent start/group per purpose
 w/=w.sum();ratio=y/xy.sum(axis=1);init=np.log(np.median(ratio));
 def objective(logcoef):
  with np.errstate(divide='ignore',over='ignore',invalid='ignore'):
   pred=xy@np.exp(logcoef);err=abs(np.log(pred/y));return float(np.sum(w*err)) if np.isfinite(err).all() else 1e100
 fit=minimize(objective,[init,init],method='Powell',options={'xtol':1e-10,'ftol':1e-10,'maxiter':1000});coeff=np.exp(fit.x);factors[purpose]=coeff.tolist();fixed[purpose]=float(np.median(y));stats[name]={'coeff':coeff.tolist(),'fit_rows':len(A),'fit_groups':len(set(r['g'] for r in A)),'held_rows':len(B),'converged':bool(fit.success),'objective':fit.fun,'fixed':fixed[purpose]}
 print(name,'calibration',stats[name],flush=True)
# freeze coefficients to file before validation
Path('calibration-evidence/frozen-reference.json').write_text(json.dumps({'coef':factors,'fixed_comparator':fixed,'stats':stats},indent=2));
