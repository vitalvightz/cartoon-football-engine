"""Check intended receiving player and authoritative event after geometric pass-release proxy."""
from pathlib import Path
from collections import Counter
import json,numpy as np
from analyze import CI
ROOT=Path(__file__).resolve().parent
def rows(folder):
 out=[];cases=[]
 for p in sorted(folder.glob('game-*.npz')):
  s=int(p.stem.split('-')[1]);d=Counter()
  with np.load(p) as z:
   f=z['frames'];E=z['events']
   for i,e in enumerate(E):
    if e['t']<=15 or (e['what'],e['kind'])!=(1,2) or not 0<=e['to']<22 or e['to']//11!=e['who']//11:continue
    back=1-e['who']//11;idx=max(0,int(np.searchsorted(f['t'],e['t'],side='right')-1));u=f['x'][idx,back*11:(back+1)*11].astype(float);a=float(f['x'][idx,e['to']]);bx=float(f['bx'][idx])
    if back:u=105-u;a=105-a;bx=105-bx
    if bx>=40:continue
    deepest=int(np.argmin(u[1:])+1);actual=min(np.sort(u)[1],bx,52.5);v=u.copy();v[deepest]=999;other=min(np.sort(v)[1],bx,52.5)
    if not(deepest in (2,3) and actual<=a<other):continue
    d['release']+=1;rec=next((v for v in E[i+1:] if v['t']<=e['t']+5 and v['what'] in (2,4,7,8,10,11)),None)
    intended=bool(rec is not None and rec['what']==2 and rec['who']==e['to'])
    in_side=bool(rec is not None and rec['what'] in (2,7) and rec['who']//11==e['who']//11)
    d['intended']+=int(intended);d['in_side']+=int(in_side)
    later=int(intended and any(v['what']==1 and v['kind']==5 and v['who']//11==e['who']//11 and rec['t']<v['t']<=rec['t']+5 for v in E[i+1:]));d['later_shot']+=later
    cases.append(dict(seed=s,time=float(e['t']),passer=int(e['who']),receiver=int(e['to']),line=actual,without=other,receiver_depth=a,back=u[1:5].tolist(),intended=intended,shot=later))
  out.append(dict(seed=s,**d))
 return out,cases
if __name__=='__main__':
 A,a=rows(ROOT/'base');B,b=rows(ROOT/'candidate');m={}
 for k in ('release','intended','in_side','later_shot'):
  m[k]=[v*len(A) for v in CI([r.get(k,0) for r in A],[r.get(k,0) for r in B])]
 print(m);(ROOT/'RELEASE.json').write_text(json.dumps(dict(metrics=m,base=A,candidate=B,base_cases=a,candidate_cases=b),separators=(',',':')))
