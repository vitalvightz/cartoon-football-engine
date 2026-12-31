"""Summarise matched starts. Descriptive effects only; mirrors share scene conditions."""
import collections, json, sys, ast
import numpy as np

def load(path): return {r['key']:r for r in map(json.loads,open(path))}
B,C=map(load,sys.argv[1:3])
assert B.keys()==C.keys() and len(B)==645
def pairs(prefix):return [(a,C[k]) for k,a in B.items() if k.startswith(prefix+'/')]
def avg(rows,fn):return [float(np.mean([fn(r) for r in group])) for group in zip(*rows)]
def count(rows,fn):return [dict(collections.Counter(fn(r) for r in group)) for group in zip(*rows)]
def meanvec(rows,field):return np.array([np.mean([r[field] for r in group],axis=0) for group in zip(*rows)]).round(5).tolist()
def boot(rows,fn,cluster):
    groups=collections.defaultdict(list)
    for a,b in rows:
        try: d=float(fn(b))-float(fn(a))
        except (KeyError,TypeError):continue
        if np.isfinite(d):groups[cluster(a)].append(d)
    m=np.array([np.mean(x) for x in groups.values()])
    if not len(m):return None
    samples=np.random.default_rng(413).choice(m,(4000,len(m)),replace=True).mean(1)
    return dict(clusters=len(m),mean=round(float(m.mean()),5),descriptive95=np.quantile(samples,[.025,.975]).round(5).tolist())
print('Matched keys:',len(B))
live=pairs('live')
for level in (40,75,95):
    for pressure in (None,False,True):
        rr=[(a,b) for a,b in live if a['decision']==level and (pressure is None or a['pressure']==pressure)]
        print('live',level,pressure,len(rr),'release',count(rr,lambda a:a['release']),'outcome',count(rr,lambda a:a.get('outcome')),
              'retain',avg(rr,lambda a:a['retained']),'switch',avg(rr,lambda a:a['switch']),
              'progress',avg(rr,lambda a:a['progress']),'initial regret',avg(rr,lambda a:a['aim']['regret']))
rr=[(a,b) for a,b in live if a['decision']==75]
def cluster(a):
    t=ast.literal_eval(a['key'].split('/')[1]);return (*t[:5],t[-1]) # mirror excluded
for label,fn in [('progress',lambda a:a['progress']),('retained',lambda a:a['retained']),
                 ('receiver',lambda a:a.get('outcome')=='receiver'),('opponent',lambda a:a.get('outcome')=='opponent'),
                 ('switch',lambda a:a['switch']),('pass forward',lambda a:a['forward'])]:
    print('live75 mirror-cluster contrast',label,boot(rr,fn,cluster))
print('initial chosen semantic differences',sum(tuple(a['aim'][k] for k in ('kind','who','x','y'))!=tuple(b['aim'][k] for k in ('kind','who','x','y')) for a,b in rr))
vals=[]
for a,b in rr:
    x={tuple(o[:4]):o for o in a['aim']['options'] if o[0] in (2,3)}
    y={tuple(o[:4]):o for o in b['aim']['options'] if o[0] in (2,3)}
    assert x.keys()==y.keys()
    vals.extend((y[k][4]-x[k][4],y[k][5]-x[k][5]) for k in x)
v=np.asarray(vals)
print('initial identical pass options',len(v),'probability delta up/down/within 1e-6, worth same diagnostic',
      [(int((v[:,i]>1e-6).sum()),int((v[:,i]<-1e-6).sum()),int((abs(v[:,i])<=1e-6).sum()),float(v[:,i].mean())) for i in (0,1)])
rows=pairs('actual')
for sight in ('normal','perfect'):
    rr=[(a,b) for a,b in rows if a[sight] is not None and b[sight] is not None]
    common=[(a,b) for a,b in rr if a[sight]['offered'] and b[sight]['offered']]
    print('real starts',sight,len(rr),'offered',avg(rr,lambda a:a[sight]['offered']),'common',len(common),
          'selected',avg(rr,lambda a:a[sight]['chosen']),'top3',avg(rr,lambda a:a[sight]['rank'] is not None and a[sight]['rank']<=3),
          'mean probability',avg(common,lambda a:a[sight]['prob']),'actual receiver',avg(common,lambda a:a['actual']),
          'team Brier',avg(common,lambda a:(a[sight]['prob']-a['team_ok'])**2),
          'intended receiver Brier',avg(common,lambda a:(a[sight]['prob']-a['actual'])**2))
print('same prescribed launch',count(rows,lambda a:a['forced']))
rows=pairs('defend')
for quiet in (None,True,False):
    rr=[(a,b) for a,b in rows if quiet is None or a['quiet']==quiet]
    print('defensive runner',quiet,len(rr),'real',np.mean([a['real'] for a,b in rr],axis=0).round(5).tolist(),'sim',meanvec(rr,'sim'))
print('open eligible lane without cover changed',sum(a['sim'][-1]!=b['sim'][-1] for a,b in rows))
rows=pairs('reversal')
for mode in ('cross','hold','stop','reverse'):
    rr=[(a,b) for a,b in rows if a['mode']==mode]
    print('defensive movement controls',mode,len(rr),'late',meanvec(rr,'tail'),'exact late counts',sum(a['tail']==b['tail'] for a,b in rr))
rows=pairs('private')
for f in ('identical','early_pursuit','early_false_read','actual_read','late_directed'):
    print('private target and actual release',f,[sum(r[f] is True for r in group) for group in zip(*rows)])
rows=pairs('offball')
rr=[(a,b) for a,b in rows if a['data'] and b['data']]
print('real offball replays, pairs with observations',len(rr),'rank, real dist/free/speed, ours dist/free/speed',
      [np.mean([np.mean(x['data'],axis=0) for x in group],axis=0).round(5).tolist() for group in zip(*rr)])
rows=pairs('future')
for mode in ('credible','blocked','immediate','unsafe'):
    rr=[(a,b) for a,b in rows if a['key'].startswith('future/'+mode+'/') and a['data'] and b['data']]
    print('future holder',mode,len(rr),'weight',avg(rr,lambda a:a['data']['row'][1]),
          'identical movement choices',sum(a['data']['row'][2:4]==b['data']['row'][2:4] for a,b in rr))
for mode in ('misleading','abandoned'):
    rr=[(a,b) for a,b in rows if a['key'].startswith('future/'+mode+'/')]
    print('future holder track',mode,len(rr),'identical paths',sum(a['data']['path']==b['data']['path'] for a,b in rr))
