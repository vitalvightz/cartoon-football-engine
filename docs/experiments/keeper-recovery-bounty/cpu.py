"""Fixed cumulative gate using existing practice.compare timed/think.
96 interleaved 25s seeds (40 minutes simulated per build), same reference as Bounty #1."""
import pathlib,sys,json
from practice.compare import timed,think
D=[pathlib.Path(x).resolve()for x in sys.argv[1:]]
P=[timed(p)for p in D];sums=[[0.,0.]for p in P]
for m in range(96):
 for k in (range(len(P))if m%2==0 else reversed(range(len(P)))):
  a=think(P[k],91001+m)
  for j,v in enumerate(a):sums[k][j]+=v
 if (m+1)%12==0:print(m+1,sums,flush=True)
for p in P:p.stdin.close();p.wait()
print(json.dumps(dict(folders=[str(d)for d in D],totals=sums,ratio=[100*q[0]/sums[0][0]for q in sums],ms=[1000*q[0]/q[1]for q in sums],thoughts_s_player=[q[1]/(2400*22)for q in sums])),flush=True)
