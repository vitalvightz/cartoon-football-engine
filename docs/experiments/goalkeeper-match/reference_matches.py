"""Extend only original positioning comparison; no distribution investigation."""
import csv,json,collections
import numpy as np
from matches import ROOT,FIRST
import measure,summarize
def main():
    original=list(csv.DictReader((ROOT/'POSITION.csv').open()))
    measure.FIRST=FIRST+64;measure.COUNT=256
    extra,_,_,_=measure.inspect_set('practice',measure.practice())
    rows=original+extra
    measure.save('POSITION_320.csv',rows)
    key=lambda r:(str(r['lateral']),str(r['cover']),str(r['approach']),str(r['phase']))
    fields=[(k,summarize.fn(k)) for k in ('kx','ray','line_gap','dx1')]
    results=[]
    for mode in ('off','own'):
        for depth in range(6):
            q=[r for r in rows if r['mode']==mode and int(r['depth'])==depth]
            a=summarize.matched(q,key,fields,boot=500 if (mode,depth) in [('off',2),('off',3),('own',3),('own',5)] else 0)
            results.append(dict(mode=mode,depth=depth,**a))
    a=[r for r in rows if r['mode']=='off' and int(r['depth'])==2]
    def ref(r):
        x,y=float(r['ballx']),float(r['bally'])-34;d=max(1,np.hypot(x,y));return max(.5,min(d*.6,3+.07*min(d,30)+.28*max(0,d-30))*x/d)
    def line(r):return float(r['kx'])+float(r['line_gap'])
    def sub(field,fn,edges):
        out=[]
        for j in range(3):
            q=[r for r in a if np.digitize(fn(r),edges)==j]
            m=summarize.matched(q,key,[('kx',summarize.fn('kx')),('ref_residual',lambda r:float(r['kx'])-ref(r))],boot=500)
            out.append(dict(field=field,bin=j,**m))
        return out
    strata=sub('line',line,[10,20])+sub('nearest',lambda r:float(r['near']),[3,6])+sub('lateral',lambda r:abs(float(r['bally'])-34),[10,20])+sub('cover',lambda r:int(r['cover']),[1,2])
    paired={}
    for source in ('real','practice'):
        d={(r['match'],r['side'],int(r['i'])):r for r in a if r['source']==source}
        # Match-level and episode denominators rather than treating frames independently.
        groups=collections.Counter((m,s) for (m,s,i) in d if (m,s,i-5) not in d)
        out=[];below=0
        for (m,s,i),r in d.items():
            below+=line(r)<ref(r)
            q=d.get((m,s,i+5))
            if q is None:continue
            b=lambda a:np.array([float(a['ballx']),float(a['bally'])])
            if np.linalg.norm(b(q)-b(r))>2 or r['phase']!='settled' or q['phase']!='settled':continue
            dl=line(q)-line(r);dk=float(q['kx'])-float(r['kx'])
            if abs(dl)>1:out.append((m,dl,dk))
        paired[source]=dict(frames=len(d),episodes=sum(groups.values()),games=len({m.split('-h')[0] for m,s in groups}),line_below_reference=below,changes=[dict(sign=z,n=len(q),mean=list(np.mean([r[1:] for r in q],axis=0)) if q else []) for z in (-1,1) for q in [[r for r in out if z*r[1]>0]]])
    report=dict(positions=results,strata=strata,paired=paired)
    print(json.dumps(report,indent=1,default=float));(ROOT/'REFERENCE_MATCHES.json').write_text(json.dumps(report,indent=1,default=float))
if __name__=='__main__':main()
