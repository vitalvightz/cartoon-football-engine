"""Short comparative CPU diagnostic only; not the fixed 40-min cumulative gate."""
import pathlib,json,sys
sys.path.insert(0,str(pathlib.Path('thought-diag').resolve()))
from practice.compare import timed,think
folders=[pathlib.Path(x).resolve() for x in sys.argv[1:]]
P=[timed(d) for d in folders]; totals=[[0.,0.]for _ in P]; rows=[]
for m in range(12):
 r=[None]*len(P)
 for k in (range(len(P))if m%2==0 else reversed(range(len(P)))):
  a=think(P[k],91001+m);r[k]=a
  for j,v in enumerate(a):totals[k][j]+=v
 rows.append(r)
 print(m+1,r,flush=True)
for p in P:p.stdin.close();p.wait()
print(json.dumps(dict(folders=[p.name for p in folders],totals=totals,ratio=[100*s[0]/totals[0][0]for s in totals],ms=[1000*s[0]/s[1]for s in totals],rows=rows)),flush=True)
