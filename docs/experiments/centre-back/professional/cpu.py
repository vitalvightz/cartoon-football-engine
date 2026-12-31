"""Fixed practice.compare --cost --all, across checked-out runtime trees.
Same 96 seeds and 25-second jobs, alternating order; no concurrent workloads."""
import sys,json
from pathlib import Path
from practice import compare
root=Path(__file__).resolve().parent;paths=[Path(x).resolve() for x in sys.argv[1:]]; assert len(paths)==3 # reference 4859ec6, frozen Mainn, candidate
P=[compare.timed(p) for p in paths];S=[[0.,0.] for _ in P];raw=[]
try:
 for m in range(96):
    row=[None]*3
    for k in (range(3) if m%2==0 else reversed(range(3))):
        row[k]=compare.think(P[k],91001+m)
        for q,v in enumerate(row[k]):S[k][q]+=v
    raw.append(row)
    if (m+1)%12==0:print(m+1,[round(100*s[0]/S[0][0],2) for s in S],flush=True)
finally:
 for p in P:p.stdin.close();p.wait()
out=dict(seeds=list(range(91001,91097)),totals=S,ratios=[100*s[0]/S[0][0] for s in S],runs=raw)
(root/'CPU.json').write_text(json.dumps(out,separators=(',',':')))
print(out['ratios'],flush=True)
