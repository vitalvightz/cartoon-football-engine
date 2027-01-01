import csv,gzip,json,glob,pathlib,numpy as np
sets=[('counter-first','traces','candidate-run/traces'),('settled-first','settled-base/traces','settled-cand/traces'),('counter-cost','traces','cost-counter/traces'),('settled-cost','settled-base/traces','cost-settled/traces'),('counter-temporal','traces','temporal-counter/traces'),('settled-temporal','settled-base/traces','temporal-settled/traces'),('counter-combined','traces','cost-temporal-counter/traces'),('settled-combined','settled-base/traces','cost-temporal-settled/traces')]
R=[]
for variant,base,candidate in sets:
 for f in sorted(glob.glob(candidate+'/*')):
  name=pathlib.Path(f).name;D=[json.load(gzip.open(x+'/'+name))for x in [base,candidate]];q=D[0];m=q['meta'];r=q['real'];t=np.arange(len(r['us']))/5;a=m.get('phase_start',m['start'])-m['start'];e=m.get('phase_end',m['end']+1)-m['start'];sl=slice(a,e);at=round(m['turn_t']*5)
  for k in m['cb_slots']:
   p=np.asarray(r['us'])[:,k];X=[p]
   for d in D:
    s=next(z for z in d['shadows']if z['who']==k);rt=np.asarray(s['t']);X.append(np.c_[np.interp(t,rt,np.asarray(s['x'])[:,k]),np.interp(t,rt,np.asarray(s['y'])[:,k])])
   row=dict(variant=variant,id=m['id'],match=m['match'],half=m['half'],side=m['side'],phase_owner=m.get('phase_owner','full'),depth=m.get('depth','full'),who=k,role=m['our_pos'][k],sampled_seconds=(e-a-1)/5)
   for key,x in zip(['professional','base','candidate'],X):
    dx=np.diff(x[sl,0]);row.update({key+'_'+a:round(float(v),5)for a,v in zip(['longitudinal_travel','reversal_travel','mean_path_gap','boundary_x','boundary_y'],[np.abs(dx).sum(),np.abs(dx).sum()-abs(dx.sum()),np.linalg.norm(x[sl]-p[sl],axis=1).mean(),x[at,0],x[at,1]])})
   R.append(row)
with open('RESULTS.csv','w')as f:
 w=csv.DictWriter(f,fieldnames=R[0]);w.writeheader();w.writerows(R)
print('rows',len(R))
