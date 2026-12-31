"""Same event prefix through catch, then actual first divergence; no reruns."""
from pathlib import Path
import json,numpy as np,collections
from summary import load
ROOT=Path(__file__).resolve().parent
a,b=map(load,('base','candidate'));out=[]
for x,y in zip(a,b):
    s=x['seed']
    with np.load(ROOT/'base'/f'game-{s}.npz') as z:ef=z['events']
    with np.load(ROOT/'candidate'/f'game-{s}.npz') as z:eg=z['events']
    for u,v in zip(x['catches'],y['catches']):
        if u['catch']!=v['catch'] or u['keeper']!=v['keeper']:break
        i=np.searchsorted(ef['t'],u['catch'],side='right');j=np.searchsorted(eg['t'],v['catch'],side='right')
        if i!=j or not np.array_equal(ef[:i],eg[:j]):break
        if u['release'] is None or v['release'] is None:continue
        # Compare actual first release and eventual receipt, not nominal same role.
        changed=any(u[k]!=v[k] for k in ('release','receiver','kind','distance','outcome'))
        out.append(dict(seed=s,base=u,candidate=v,changed=changed))
        if changed:break
(ROOT/'FIRST_COMMON.json').write_text(json.dumps(out,separators=(',',':')))
q=[r for r in out if r['changed']]
print('common catches',len(out),'changed first release',len(q),'outcomes',collections.Counter((r['base']['outcome'],r['candidate']['outcome']) for r in q))
print('changed candidate waits',sum(r['candidate']['waits']>0 for r in q),'timing delta median',float(np.median([r['candidate']['duration']-r['base']['duration'] for r in q])) if q else None)
print('lost immediate long lane changed',sum(r['candidate']['long_lane_lost'] for r in q),'/ early long lane',sum(r['candidate']['early_long']>0 for r in q))
