"""Compare the first changed choice; report current observation and raw judgement separately."""
import json,sys, numpy as np
def act(a): return (a[0],a[1],round(a[2],4),round(a[3],4),round(a[4],4) if a[0]==0 else None)
def changed(a,b):
    # The existing brain treats movement aims within .5m as the same intention;
    # pass/carry probability is not a gear. Ignore numerically tiny aim drift.
    return a[:2]!=b[:2] or np.linalg.norm(np.asarray(a[2:4])-b[2:4])>=.5 or (a[0]==0 and a[4]!=b[4])
def query():
 base,cand=(json.load(open(p)) for p in sys.argv[1:3])
 Q=[]
 for i,(a,b) in enumerate(zip(base,cand)):
    aa={(round(q[0],5),q[1]):q for q in a['thoughts']};bb={(round(q[0],5),q[1]):q for q in b['thoughts']}
    keys=sorted(aa.keys()|bb.keys())
    first=next((k for k in keys if k not in aa or k not in bb or changed(aa[k][3],bb[k][3])),None)
    same=next((k for k in keys if k in aa and k in bb and changed(aa[k][3],bb[k][3])),None)
    carrier=next((k for k in keys if k[1]==6 and k in aa and k in bb and changed(aa[k][3],bb[k][3])),None)
    print('case',i,'first divergence',first,'first matched choice',same,'carrier divergence',carrier,file=sys.stderr)
    for k in dict.fromkeys((same,carrier)):
        if k is None:continue
        x,y=aa[k],bb[k]; print('matched thought',k,'actual actions',x[3],y[3],file=sys.stderr)
        frames=lambda r: next(f for f in reversed(r['frames']) if f[0]<=k[0]+1e-5)
        fa,fb=frames(a),frames(b); print('max physical snapshot diff before thought',float(np.max(np.abs(np.array(fa[5:])-np.array(fb[5:])))),'ball',fa[1:4],fb[1:4],file=sys.stderr)
        Q.append((i,k[1],k[0]))
 print(json.dumps(Q))
def notes():
 a,b=(json.load(open(p)) for p in sys.argv[1:3])
 for x,y in zip(a,b):
    p,q=x['info'],y['info'];print('case',x['case'])
    if p is None or q is None:print('inspection unavailable');continue
    print('t/who',p['t'],q['t'],p['who'],'holder',p['holder'],q['holder'],'max observed positions',max(np.max(abs(np.array(p[f])-np.array(q[f]))) for f in ('x','y')),'max age',np.max(abs(np.array(p['age'])-np.array(q['age']))),'max present doubt',np.max(abs(np.array(p['unsure'])-np.array(q['unsure']))))
    print('spread',p['spread'],q['spread'],'kept',p['kept'],q['kept'],'accumulated doubt',p['doubt'],q['doubt'],'required',p['sure'],q['sure'])
    # Match the same route by action, recipient, actual aim, and gear when it is a run.
    # .1m is an inspection tolerance only; report the actual distance. No runtime change.
    def nearest(o,rs):
        cand=[(np.linalg.norm(np.array(o[2:4])-r[2:4]),i) for i,r in enumerate(rs)
              if o[:2]==r[:2] and (o[0]!=0 or o[4]==r[4])]
        if not cand:return None
        d,i=min(cand)
        return (d,i) if d<=.1 else None
    for o in (p['options'][p['chosen']],q['options'][q['chosen']]):
        xmap=nearest(o,p['options']); ymap=nearest(o,q['options'])
        if xmap is not None and ymap is not None:
            d,i=xmap; e,j=ymap
            print('route',act(o),'aim differences',d,e,'base raw/felt',p['options'][i][-1],p['felt'][i],
                  'candidate raw/felt',q['options'][j][-1],q['felt'][j])
        else:print('route',act(o),'not common',xmap,ymap)
    common=[(i,m[1]) for i,o in enumerate(p['options']) if (m:=nearest(o,q['options'])) is not None]
    print('common approximate routes',len(common),'of',len(p['options']),len(q['options']))
    if len(common) and p['spread'] and q['spread']:
        delta=[abs((p['felt'][i]-p['options'][i][-1])/p['spread']-(q['felt'][j]-q['options'][j][-1])/q['spread']) for i,j in common]
        print('standardized felt-minus-raw difference median/max',np.median(delta),max(delta))
if __name__=='__main__': notes() if '--notes' in sys.argv else query()
