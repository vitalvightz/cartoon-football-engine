"""Summarise matched causal and learning evidence without copying whole tracks."""
from pathlib import Path
import json
import numpy as np
P=Path(__file__).resolve().parent
def read(s):return json.loads((P/s).read_text())
a,b=read('control-base.json'),read('control-candidate.json')
c=[]
for x,y in zip(a['starts'],b['starts']):
 A=x['traces'][0];B=y['traces'][0]
 c.append(dict(geometry=x['geometry'],variant=x['variant'],mirror=x['mirror'],seed=x['seed'],future=B['future'],identical=all(A[k]==B[k] for k in ('saw','age','unsure','risk','risk_xy','next','ball','sight')),price_effort_same=[o[7:9] for o in A['opts']]==[o[7:9] for o in B['opts']],options_same=[o[:5] for o in A['opts']]==[o[:5] for o in B['opts']],base_choice=A['choice'],candidate_choice=B['choice'],base_raw=[o[5] for o in A['opts']],candidate_raw=[o[5] for o in B['opts']],base_selected=A['opts'][A['choice']],candidate_selected=B['opts'][B['choice']]))
t=[]
for x,y in zip(a['revision'],b['revision']):
 t.append(dict(geometry=x['geometry'],variant=x['variant'],mirror=x['mirror'],seed=x['seed'],base=[None if n is None else dict(t=n['t'],future=n['future'],risk=n['risk']) for n in x['traces']],candidate=[None if n is None else dict(t=n['t'],future=n['future'],risk=n['risk']) for n in y['traces']]))
a,b=read('base-learning.json'),read('candidate-learning.json');A,B=read('base-learning-notes.json'),read('candidate-learning-notes.json');l=[]
for x,y,p,q in zip(a,b,A,B):
 assert x['seed']==y['seed']==p['seed']==q['seed']; j=x['arrival'];r=np.array(x['real']);base=np.array(x['ours']);cand=np.array(y['ours']);ball=np.array(x['ball']);err=float(np.linalg.norm(base-cand,axis=1).max())
 l.append(dict(seed=x['seed'],spell=x['spell'],cut=x['cut'],slot=x['slot'],arrival=j,dist=[float(np.linalg.norm(w[j]-ball[j,:2])) for w in (r,base,cand)],goal_side=[bool(w[j,0]<ball[j,0]) for w in (r,base,cand)],error=[float(np.linalg.norm(w-r,axis=1).mean()) for w in (base,cand)],max_changed=err,base_notes=[{**{k:v for k,v in n.items() if k!='options'},'selected':n['options'][n['chosen']]} for n in p['notes']],candidate_notes=[{**{k:v for k,v in n.items() if k!='options'},'selected':n['options'][n['chosen']]} for n in q['notes']],paths=dict(real=x['real'],base=x['ours'],candidate=y['ours'],ball=x['ball']) if err>.01 else None))
(P/'CAUSAL_LEARNING.json').write_text(json.dumps(dict(controls=c,tracked=t,learning=l),separators=(',',':')))
