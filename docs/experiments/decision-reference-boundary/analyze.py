"""Archived clearance replay arithmetic and #146 frozen scale crossover summaries."""
import json,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
def read(path):return list(map(json.loads,path.open()))
def S(q):
 q=sorted(q);return .5*(q[-1]-q[len(q)//2])
b={r['i']:r for r in read(p.parent/'clearance-evidence/decision-base.jsonl')}
f={r['i']:r for r in read(p.parent/'clearance-evidence/decision-final.jsonl')}
for k in b:
 a={tuple(x[1:5]):x for x in b[k]['options']};z={tuple(x[1:5]):x for x in f[k]['options']};common=a.keys()&z.keys()
 s=S([x[5] for x in a.values()]);t=S([x[5] for x in z.values()]);ss=S([z[q][5] for q in a if q in z])
 print('clearance replay',k,len(a),len(z),len(common),'max diff',max(abs(a[q][5]-z[q][5]) for q in common),'reference',s,'enlarged',t,'same reference in enlarged',ss,'extras',[x[5] for q,x in z.items() if q not in a])
caps=read(p/'crossover.jsonl');print('captures',len(caps))
rows=[{**r,'case':c['case']} for c in caps for r in c['rows']]
for group in [3,4,5,'all']:
 z=[r for r in rows if group=='all' or r['purpose']==group];both=[r for r in z if r['both']];change=[r for r in both if r['changed']];pure=[r for r in change if r['restore_old'] and r['recreate_new']];rest=[r for r in change if r['restore_old']]
 print('group',group,'total',len(z),'both',len(both),'same semantic menu',sum(r['menu'] for r in both),'strict menu',sum(r['strict_menu'] for r in both),'material change',len(change),'both crosses',len(pure),'restored',len(rest),'same menu both crosses',sum(r['strict_menu'] for r in pure),'same liked/current both crosses',sum(r['same_liked'] and r['same_current'] for r in pure))
 for label,c in [('changed',change),('scale sufficient',pure),('scale sufficient strict menu',[r for r in pure if r['strict_menu']]),('not restored',[r for r in change if not r['restore_old']])]:
  a=[r['truth'] for r in c if r.get('truth') is not None]
  print(' ',label,len(c),'strict truth',len(a),'positive',sum(x>0 for x in a),'negative',sum(x<0 for x in a),'zero',sum(x==0 for x in a),'mean',np.mean(a) if a else None,'sum',sum(a),'median',np.median(a) if a else None)
 if group=='all':
  for r in pure:print('scale-alone example',r)
