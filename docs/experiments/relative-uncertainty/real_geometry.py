from pathlib import Path
import ast,json,math,subprocess
import numpy as np
p=Path(__file__).resolve().parent
m=ast.parse((p/'incoming_geometry.py').read_text());fn=next(n for n in m.body if isinstance(n,ast.FunctionDef) and n.name=='report');exec(compile(ast.Module(body=[fn],type_ignores=[]),'<existing report>','exec'))
early=[];late=[]
for c in map(json.loads,(p/'real-results.jsonl').open()):
 if not c['rows']:continue
 f=p/'real-incoming'/f"{c['case']}.bin";observer=c['meta']['observer']
 q=subprocess.run([str(p/'eval/geometry'),str(f),str(observer)],capture_output=True,text=True,check=True)
 wanted={r['ordinal'] for r in c['rows']}
 for v in map(json.loads,q.stdout.splitlines()):
  if v['ordinal'] not in wanted:continue
  for a in v['people']:
   j,x,y,vx,vy,var,vvar,cov,tx,ty,tvx,tvy,at,clear,sight=a
   if j in (0,observer,11) or math.dist((tx,ty),v['ball_actual'])>20:continue
   (late if c['meta']['game']>=5 else early).append([math.dist((x,y),(tx,ty)),var,math.dist((vx,vy),(tvx,tvy)),vvar,v['t']-clear,sight])
report('real incoming earlier five matches',early);report('real incoming last two matches',late);report('all real incoming',early+late)
report('real incoming age>.7s',[r for r in early+late if r[4]>.7])
