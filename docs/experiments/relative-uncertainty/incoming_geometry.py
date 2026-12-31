import json,math,subprocess
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent
known={}
for c in map(json.loads,(p/'shared-results.jsonl').open()):
 if c['group']=='control' and c['meta'].startswith('incoming'):
  known[c['case']]={r['ordinal']:r for r in c['rows']}
def report(label,rows):
 a=np.array(rows,float)
 if not len(a):print(label,'empty');return
 eps=1e-9
 print(label,len(a),'position RMS actual/pred',round(np.sqrt(np.mean(a[:,0]**2)),3),round(np.sqrt(np.mean(2*a[:,1])),3),'95% position coverage',round(np.mean(a[:,0]**2<=-2*a[:,1]*math.log(.05)),3),'velocity RMS actual/pred',round(np.sqrt(np.mean(a[:,2]**2)),3),round(np.sqrt(np.mean(2*a[:,3])),3),'95% velocity coverage',round(np.mean(a[:,2]**2<=-2*a[:,3]*math.log(.05)),3),'median age',round(np.median(a[:,4]),3))
groups={}
for case,wanted in known.items():
 f=p.parent/'median-persistence-audit/pressure'/f'{case}.bin'
 r=subprocess.run([str(p/'eval/geometry'),str(f)],capture_output=True,text=True,check=True)
 group=case.rsplit('-',1)[0]
 for v in map(json.loads,r.stdout.splitlines()):
  if v['ordinal'] not in wanted:continue
  for a in v['people']:
   j,x,y,vx,vy,var,vvar,cov,tx,ty,tvx,tvy,at,clear,sight=a
   if j in (0,2,11) or math.dist((tx,ty),v['ball_actual'])>20:continue
   rows=groups.setdefault(group,[])
   rows.append([math.dist((x,y),(tx,ty)),var,math.dist((vx,vy),(tvx,tvy)),vvar,v['t']-clear,sight])
for g,rows in sorted(groups.items()):report(g,rows)
# Prior real warm observations only, one horizon to avoid double counting.
real=[]
for r in map(json.loads,(p.parent/'forecast-evidence/warm-covariance-normal.jsonl').open()):
 if abs(r['h']-.9)>.01:continue
 real.extend(zip(r['current_error'],r['current_var'],r['velocity_error'],r['velocity_var'],r['clear_age'],r['sight']))
report('previous real normal warm (near ball)',real)
report('previous real normal age>.7s', [r for r in real if r[4]>.7])
for g,rows in sorted(groups.items()):report(g+' age>.7s',[r for r in rows if r[4]>.7])
