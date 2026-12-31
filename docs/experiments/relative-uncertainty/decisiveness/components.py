"""Aggregate the extra exact gain-component observation and earlier paired skill controls."""
from pathlib import Path
import json, numpy as np, collections
root=Path(__file__).resolve().parent.parent
def load(path):return {x['case']:x for x in map(json.loads,path.open())}
r=load(root/'decisiveness-audit/gain-parts.jsonl')
ref=load(root/'pair-sensitivity-audit/reference-results.jsonl')
assert len(r)==len(ref)==96
print('count',len(r),'total recompile max difference',max(abs(np.array(x['total'])-np.array(ref[k]['total'])).max() for k,x in r.items()),'component sum max difference',max(abs(np.array(x['parts']).sum(1)-np.array(x['gain'])).max() for x in r.values()))
print('max SD relative difference',max(abs(np.std(x['total'],ddof=1)/np.std(ref[k]['total'],ddof=1)-1) for k,x in r.items()))
a=[]
for k,x in r.items():
    parts=np.array(x['parts']);g=np.array(x['gain']);pr=np.array(x['price']);total=np.array(x['total'])
    a.append([k,np.std(g,ddof=1),np.std(pr,ddof=1),np.std(total,ddof=1),*parts.std(axis=0,ddof=1),*(np.std(pr+parts[:,j],ddof=1)/np.std(total,ddof=1) for j in range(4))])
a=np.array(a);dom=a[:,1]>a[:,2];names=['HERE','routes','ground','loss']
for label,z in [('all',a),('gain-dominant',a[dom])]:
    print(label,len(z),'largest component',{n:int(sum(np.argmax(z[:,4:8],axis=1)==i)) for i,n in enumerate(names)},'component/gain SD median',np.median(z[:,4:8]/z[:,1,None],axis=0))
    for i,n in enumerate(names):
        ratio=z[:,8+i];print(n,'price+component within2',sum((ratio>=.5)&(ratio<=2)),'/',len(z),'median SD ratio',np.median(ratio))
    print('price within2',sum((z[:,2]/z[:,3]>=.5)&(z[:,2]/z[:,3]<=2)))
for x in a[dom]:print('case',int(x[0]),'gain','%.7g'%x[1],'components',np.round(x[4:8]/x[1],3))
for f in ['reaffirm-behaviour.jsonl','forecast-reaffirm-behaviour.jsonl']:
    rows=list(map(json.loads,(root/'median-persistence-audit'/f).open()))
    for skill in [40,95]:
        x=[r for r in rows if r.get('decision')==skill];regret=np.array([r['aim']['regret'] for r in x]);time=[r['aim']['t'] for r in x]
        print(f,skill,len(x),'first best',sum(regret<1e-7),'mean initial model regret',regret.mean(),'median first thought',np.median(time),'switches',sum(r['switch'] for r in x),'median release',np.median([r['t_release'] for r in x if r['t_release'] is not None]))
# Look for incumbent-favouring evidence that leaves old reconsideration evidence alive.
counts=collections.Counter();examples=[]
for f in sorted((root/'median-persistence-audit').glob('base-*.jsonl')):
    past={}
    for r in map(json.loads,f.open()):
        for q in r['modes'][0]['choice']:
            key=(r['player'],q['purpose']);cur=q['current'];liked=q['liked'];sel=q['chosen'];opts={a['slot']:a['o'][5] for a in q['options']}
            if cur not in opts or len(opts)<2:past.pop(key,None);continue
            counts['current']+=1
            rawgap=opts[cur]-max(v for s,v in opts.items() if s!=cur)
            if rawgap>0 and liked==cur and sel==cur and 0<q['doubt']<q['sure']:
                counts['incumbent_best_retained_positive_doubt']+=1
                if q['doubt']<=q['before'] and not r['modes'][0]['news']:
                    signed=max(0,q['doubt']-rawgap/(q['used']+1e-6))
                    past[key]=(r['t'],q['doubt'],signed,rawgap,q['used'],cur)
            else:
                if key in past:
                    prev=past.pop(key)
                    if sel!=cur and liked!=cur and opts[liked]>opts[cur]:
                        gain=(opts[liked]-opts[cur])/(q['used']+1e-6)
                        if gain<q['sure'] and q['doubt']>=q['sure'] and not r['modes'][0]['news']:
                            counts['later_switch_needs_prior']+=1
                            examples.append((f.name,r['player'],q['purpose'],prev,r['t'],cur,liked,gain,q['sure'],q['before'],q['doubt']))
print(counts);print(*examples,sep='\n')
