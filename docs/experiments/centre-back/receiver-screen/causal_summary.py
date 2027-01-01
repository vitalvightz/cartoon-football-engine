from pathlib import Path
import json,numpy as np
P=Path(__file__).resolve().parent
A=json.loads((P/'control-base.json').read_text());B=json.loads((P/'control-candidate.json').read_text());out=[]
for a,b in zip(A['starts'],B['starts']):
 x,y=a['traces'][0],b['traces'][0];assert all(x[k]==y[k] for k in ('saw','age','unsure','risk','risk_xy','holder','ball','sight','future','next'))
 n=len(x['opts']);assert y['opts'][:n]==x['opts'],(a['seed'],a['geometry'],a['variant'])
 extra=y['opts'][n:]; assert len(extra)<=1
 if y['choice']<n: assert y['choice']==x['choice']
 out.append(dict(geometry=a['geometry'],variant=a['variant'],mirror=a['mirror'],seed=a['seed'],future=x['future'],base_count=n,base_best=max(o[5] for o in x['opts']),base_chosen=x['opts'][x['choice']],candidate_chosen=y['opts'][y['choice']],extra=extra[0] if extra else None,selected=y['choice']>=n))
for g in range(3):
 for v in range(2):
  q=[r for r in out if r['geometry']==g and r['variant']==v];print(g,v,'available',sum(r['extra']!=None for r in q),'selected',sum(r['selected'] for r in q),'raw better',sum(r['extra'] is not None and r['extra'][5]>r['base_best'] for r in q),'mean margin',np.mean([r['extra'][5]-r['base_best'] for r in q if r['extra'] is not None]))
track=[]
for a,b in zip(A['revision'],B['revision']):
 track.append(dict(geometry=a['geometry'],variant=a['variant'],mirror=a['mirror'],seed=a['seed'],base=[None if r is None else dict(t=r['t'],future=r['future'],choice=r['opts'][r['choice']],n=len(r['opts'])) for r in a['traces']],candidate=[None if r is None else dict(t=r['t'],future=r['future'],choice=r['opts'][r['choice']],n=len(r['opts'])) for r in b['traces']]))
(P/'CAUSAL_SUMMARY.json').write_text(json.dumps(dict(controls=out,tracked=track),separators=(',',':')))
