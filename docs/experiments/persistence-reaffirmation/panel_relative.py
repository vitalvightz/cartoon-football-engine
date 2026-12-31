import pathlib, subprocess, json, math, collections, concurrent.futures
import numpy as np
p=pathlib.Path(__file__).resolve().parent
def case(path):
 info=json.loads(path.with_suffix('.json').read_text())['case']; seed,motion,wide,pressure,deep,mirror,focus=info
 proc=subprocess.Popen([str(p/'eval/relative'),str(path)],stdout=subprocess.PIPE,text=True)
 rows=[]; skipped=collections.Counter()
 for line in proc.stdout:
  r=json.loads(line); a,b=r['modes']
  ba={x['purpose']:x for x in b['choice']}
  for q in a['choice']:
   kind=q['purpose']; skipped[kind,'all']+=1
   if kind not in ba:skipped[kind,'purpose']+=1;continue
   x={o['slot']:o for o in q['options']}; y={o['slot']:o for o in ba[kind]['options']}
   keys=[k for k in x.keys()&y.keys() if x[k]['o'][:2]==y[k]['o'][:2] and math.dist(x[k]['o'][2:4],y[k]['o'][2:4])<.5]
   if len(keys)<2:skipped[kind,'endpoints']+=1;continue
   # strongest compared with incumbent when valid, else next strongest
   top,second=sorted(keys,key=lambda k:(-x[k]['o'][5],k))[:2]
   cur=q['current']; second=cur if cur in keys and cur!=top else second
   d=x[top]['o'][5]-x[second]['o'][5]; v=y[top]['o'][5]-y[second]['o'][5]; e=d-v
   rms=float(np.sqrt(np.mean(np.square([x[k]['o'][5]-y[k]['o'][5] for k in keys]))))
   un=float(np.sqrt(np.mean(np.square([u for j,u in enumerate(a['uncertainty'][:22]) if j!=r['player']%11]))))
   rows.append([int(path.stem),seed,kind,pressure,deep,wide,mirror,r['t'],r['player'],d,v,e,rms,q['natural'],un,cur in keys and cur!=top])
 assert proc.wait()==0
 return rows,dict((str(k),v) for k,v in skipped.items())
paths=sorted((p/'panel').glob('*.bin'),key=lambda x:int(x.stem))
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as e:
 with (p/'panel-relative.jsonl').open('w') as out:
  for rows,skip in e.map(case,paths):
   print(json.dumps({'rows':rows,'skip':skip}),file=out,flush=True)
