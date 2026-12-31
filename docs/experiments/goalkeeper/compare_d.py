"""Compare unchanged recorded A-D controls against a rerun, not a new benchmark.
Use from root: python3 docs/experiments/goalkeeper/compare_d.py /path/new.json.
"""
import json,sys,statistics
from pathlib import Path
old=json.loads(Path(__file__).with_name('RESULTS.json').read_text())['starts']
new=json.loads(Path(sys.argv[1]).read_text())
fields=('case','variant','geometry','mirror','seed')
lookup={tuple(r[k] for k in fields):r for r in old}
keys=[tuple(r[k] for k in fields) for r in new]
if len(lookup)!=len(old) or len(keys)!=len(set(keys)) or set(keys)!=set(lookup):
    raise SystemExit('Incomplete or duplicate matched-start keys; comparison refused.')
def first(r):
    t=r['traces'][0];a=t['opts'];o=a[t['choice']];stay=a[0];adv=max((q for q in a if q[0]==0 and q[2]>r['position'][0][0]+2),key=lambda q:q[5],default=stay)
    return dict(choice=o,advance_gap=adv[5]-stay[5],advance_gain=adv[6]-stay[6],stay=stay[5])
records=[]
for r in new:
    b=lookup[tuple(r[k] for k in fields)];m=first(r);u=b['metrics']
    records.append(dict(**{k:r[k] for k in fields},old=b['choice'],new=m['choice'],old_gap=u['advance_gap'],new_gap=m['advance_gap'],old_gain=u['advance_gain'],new_gain=m['advance_gain'],old_stay=u['stay'],new_stay=m['stay'],events=r['events']))
for c in 'ABCD':
    for v in (0,1):
        rr=[r for r in records if r['case']==c and r['variant']==v]
        unchanged=sum(all(abs(float(a)-float(b))<1e-5 for a,b in zip(r['old'][:5],r['new'][:5])) for r in rr)
        print(c,v,'unchanged aim',unchanged,'/',len(rr),'mean advance gap old/new',*[round(statistics.mean(r[k] for r in rr),6) for k in ('old_gap','new_gap')],'gain',*[round(statistics.mean(r[k] for r in rr),6) for k in ('old_gain','new_gain')],'max abs stay delta',max(abs(r['new_stay']-r['old_stay']) for r in rr))
Path(sys.argv[1]).with_name('keeper-d-comparison.json').write_text(json.dumps(records,separators=(',',':')))
