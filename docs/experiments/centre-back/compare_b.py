"""Compare approved centre-back B experiment with its exact saved inputs.
Pass the base/candidate diagnostic JSON, other-observer JSON and keeper runs.
Original no-hook/hook parity is checked separately by summarize.py.
"""
import csv,json,sys
from pathlib import Path
import numpy as np
def read(p):return json.loads(Path(p).read_text())
base,trial,other_base,other_trial,ad,sc=map(read,sys.argv[1:7])
keeper=Path(__file__).resolve().parent.parent/'goalkeeper'
old=read(keeper/'C_RESULTS.json')
def key(r,fields):return tuple(r[f] for f in fields)
def matched(a,b,fields):
    ix={key(x,fields):x for x in a}; keys=[key(x,fields) for x in b]
    assert len(ix)==len(a)==len(set(keys)) and set(ix)==set(keys)
    return [(ix[key(y,fields)],y) for y in b]
def aim(t):return t['opts'][t['choice']]
def first(r):return r['traces'][0]
def keeper_first(a,b,fields,trace):
    pairs=matched(a,b,fields)
    for x,y in pairs:
        x=x['after'];y=trace(y)
        assert x['aim']==aim(y) and x['future']==y['future'] and x['risk21']==y['risk'][10] and x['current']==y['next_holder']
    print('Keeper first-thought exact:',len(pairs))
keeper_first(old['original'],ad,('case','geometry','variant','seed','mirror'),first)
keeper_first(old['short_controls'],sc['starts'],('geometry','screen','seed','mirror'),lambda r:r['trace'])
rev=read(keeper/'TRACKED_REVISION.json')['c'];n=0
for name,field in [('short','closure'),('abandoned','abandoned')]:
    for x,y in matched(rev[name],sc[field],('mirror','seed','close')):
        assert len(x['trace'])==len(y['trace'])
        for a,b in zip(x['trace'],y['trace']):
            if a is None or b is None: assert a is None and b is None
            else:assert a['t']==b['t'] and a['holder']==b['holder'] and a['future']==b['future'] and a['aim']==aim(b)
            n+=1
print('Keeper tracked queries exact (includes originally missing):',n)
rows=[]
for a,b in matched(base['starts'],trial['starts'],('case','geometry','variant','seed','mirror')):
    x,y=first(a),first(b); assert x['saw']==y['saw'] and x['unsure']==y['unsure']
    o,p=np.asarray(x['opts']),np.asarray(y['opts']); z=np.asarray(y['diag']['options']); assert o.shape==p.shape and np.allclose(o[:,:5],p[:,:5],atol=1e-6,rtol=0)
    ix=np.where(o[:,0]==0)[0]; oldbest=ix[o[ix,5].argmax()]; best=ix[p[ix,5].argmax()]
    r=dict(**{k:a[k] for k in ('case','geometry','variant','mirror','seed')},observer=2,
           base_early=x['diag']['summary'][14],trial_early=y['diag']['summary'][14],base_late=x['diag']['summary'][18],trial_late=y['diag']['summary'][18],
           base_risk=x['risk'][10],trial_risk=y['risk'][10],choice_changed=int(not np.allclose(aim(x)[:5],aim(y)[:5],atol=1e-4,rtol=0)),rank_changed=int(best!=oldbest),
           trial_oldbest_net=p[oldbest,5],trial_best_net=p[best,5],conditional_worth_improvement=z[0,6]-z[best,6],conditional_shot_improvement=z[0,7]-z[best,7],
           keeper_forecast_early_y=y['forecasts'][0][0][1],keeper_forecast_late_y=y['forecasts'][1][0][1])
    rows.append(r)
for group in sorted({(r['case'],r['geometry'],r['variant']) for r in rows}):
    rr=[r for r in rows if (r['case'],r['geometry'],r['variant'])==group]
    print(group,'mean shot early then late, base/trial',*[round(np.mean([r[f] for r in rr]),6) for f in ('base_early','trial_early','base_late','trial_late')],'choice/rank changed',sum(r['choice_changed'] for r in rr),sum(r['rank_changed'] for r in rr))
out=[]
for a,b in matched(other_base,other_trial,('who','variant','seed','mirror')):
    x,y=a['trace'],b['trace'];assert x['saw']==y['saw'] and x['unsure']==y['unsure']
    out.append(dict(who=a['who'],variant=a['variant'],mirror=a['mirror'],seed=a['seed'],base_keeper_early=x['forecasts'][0][0][1],trial_keeper_early=y['forecasts'][0][0][1],trial_keeper_late=y['forecasts'][1][0][1],base_choice=aim(x)[:5],trial_choice=aim(y)[:5]))
for r in out:print('other',r) if r['base_choice']!=r['trial_choice'] else None
with open(sys.argv[7],'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
with open(sys.argv[8],'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
