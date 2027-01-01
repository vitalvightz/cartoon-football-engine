"""Compact evidence from the paired coaching output and diagnostic-only inspected thoughts."""
import json,gzip,sys
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
E=Path(sys.argv[1]);old=Path(sys.argv[2]);out=Path(sys.argv[3])
def read(s):return json.load(gzip.open(E/s,'rt'))
base=read('base.json.gz')+json.load(open(old))+read('base-pure.json.gz')
cand=read('candidate.json.gz')+read('candidate-pure.json.gz')
by={(r['family'],r['k']):r for r in base}
rows=[];notes=[]
for x in cand:
    a=by[x['family'],x['k']]
    assert (a['seed'],a['player'])==(x['seed'],x['player'])
    p=np.array([np.c_[f[1],f[2]] for f in a['frames']]);q=np.array([np.c_[f[1],f[2]] for f in x['frames']])
    diff=np.linalg.norm(p-q,axis=-1)
    def counts(z):
        return [sum(e[1]==1 and e[4]==5 and e[2]>=11 for e in z['events']),
                sum(e[1]==8 and e[2]>=11 for e in z['events']),
                sum(f[-1]>=11 and min(f[1][1:11])>=f[3] for f in z['frames'])]
    rows.append(dict(family=x['family'],k=x['k'],seed=x['seed'],observer=x['player'],observer_max_m=float(diff[:,x['player']].max()),
        pair_max_m=float(diff[:,2:4].max()),all_max_m=float(diff.max()),first_choice_same=a['thoughts'][0][4][:5]==x['thoughts'][0][4][:5],
        events_same=a['events']==x['events'],base=counts(a),candidate=counts(x)))
    for u,v in zip(a.get('notes',[]),x.get('notes',[])):
        if u['t']!=v['t'] or any(u[k]!=v[k] for k in ('holder','ball','peer','py','uncertain','future','risk')):continue
        aa=np.asarray(u['options']);bb=np.asarray(v['options'])
        if aa.shape!=bb.shape:continue
        same=np.all(aa[:,:5]==bb[:,:5],axis=1)
        if not same.any():continue
        d=np.abs(aa[same,6]-bb[same,6]);cost=np.abs(aa[same,7]-bb[same,7]);eff=np.abs(aa[same,8]-bb[same,8]);
        notes.append(dict(family=x['family'],k=x['k'],t=u['t'],future=u['future'],matching=int(same.sum()),
                 gain_changed_over_1e8=int((d>1e-8).sum()),max_gain=float(d.max()),max_price=float(cost.max()),max_effort=float(eff.max())))
diag=[]
for x in read('diag-new.json.gz')+read('diag-pure.json.gz'):
    # Verify diagnostic-only build matches the production candidate path.
    original=next(r for r in cand if (r['family'],r['k'])==(x['family'],x['k']))
    assert all(original[k]==x[k] for k in ('frames','events','thoughts'))
    for n in x['notes']:diag.append(dict(family=x['family'],k=x['k'],t=n['t'],future=n['future'],partner=n['partner']))
adverse={}
for label in ('base','candidate'):
    r=json.load(open(E/f'adverse-{label}-notes.json'))
    adverse[label]=dict(notes=r['notes'],events=r['events'],frames=r['frames'][::5])
adverse['diagnostic']=json.load(open(E/'adverse-diag.json'))['notes']
assert adverse['diagnostic']['options']==adverse['candidate']['notes']['options']
out.write_text(json.dumps(dict(metric_names=['opposition shots','opposition goals','samples opponent-held with no outfielder goal-side'],starts=rows,option_notes=notes,diagnostic_notes=diag,adverse=adverse),separators=(',',':')))
print(len(rows),'pairs;',sum(r['all_max_m']!=0 for r in rows),'path variations;',len(notes),'paired inspected notes;',len(diag),'diagnostic notes')
