from pathlib import Path
import subprocess, json, math, collections, concurrent.futures,numpy as np
p=Path(__file__).resolve().parent
def case(path):
 group=path.stem.rsplit('-',1)[0]; incoming=group.startswith('incoming')
 proc=subprocess.Popen([str(p/'eval/relative'),str(path)],stdout=subprocess.PIPE,text=True)
 rows=[]; ncount=collections.Counter()
 for l in proc.stdout:
  r=json.loads(l); a,b=r['modes']; player=r['player']; purpose=5 if incoming else 4
  if player!=(2 if incoming else 1):continue
  n=next((x for x in a['choice'] if x['purpose']==purpose),None)
  o=next((x for x in b['choice'] if x['purpose']==purpose),None)
  if not n:continue
  ncount['observations']+=1
  if not o: ncount['different_purpose']+=1;continue
  x={v['slot']:v for v in n['options']};y={v['slot']:v for v in o['options']}
  keys=[k for k in x.keys()&y.keys() if x[k]['o'][:2]==y[k]['o'][:2] and math.dist(x[k]['o'][2:4],y[k]['o'][2:4])<.5]
  if len(keys)<2:ncount['endpoint_excluded']+=1;continue
  top,second=sorted(keys,key=lambda k:(-x[k]['o'][5],k))[:2]; cur=n['current'];second=cur if cur in keys and cur!=top else second
  d=x[top]['o'][5]-x[second]['o'][5];v=y[top]['o'][5]-y[second]['o'][5]
  rows.append((group,purpose,d-v,n['natural'],d,v,cur in keys and cur!=top))
 assert proc.wait()==0
 return rows,ncount
paths=list((p/'pressure').glob('*.bin'));assert len(paths)==72,len(paths)
rows=collections.defaultdict(list);counts=collections.defaultdict(collections.Counter)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as e:
 for path,(v,n) in zip(paths,e.map(case,paths)):
  group=path.stem.rsplit('-',1)[0];rows[group].extend(v);counts[group].update(n)
for g in sorted(rows):
 if not rows[g]: print(g,"no matched fixed-endpoint pair",counts[g]);continue
 x=np.array([v[1:] for v in rows[g]],float);purpose=int(x[0,0]);error=x[:,1];ref={4:.00040932296578834323,5:.0008239658377431487}[purpose]
 print(g,'n',len(x),'counts',counts[g],'RMS',np.sqrt(np.mean(error*error)),'relative fitted',np.sqrt(np.mean(error*error))/ref,'old med',np.median(x[:,2]),'old evidence ratio new',np.median((x[:,2]+1e-6)/(ref+1e-6)),'truth reversal',sum(x[:,4]<0))
