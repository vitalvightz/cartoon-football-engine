import json, pathlib, math, statistics as st
from collections import defaultdict
root=pathlib.Path(__file__).resolve().parents[1]/'world-rng-audit/reassess-trace'
def q(x):
 x=sorted(x)
 return [round(x[int((len(x)-1)*p)],4) for p in [0,.1,.5,.9,1]]
counts=defaultdict(int); ratios=defaultdict(list); diffs=[]
for side,nat in [('base',0),('candidate',1)]:
 for case in range(4):
  refs={}
  for r in map(json.loads,(root/f'{side}-captures/{case}.eval.jsonl').open()):
   for c in r['modes'][nat]['choice']:
    purpose=c['purpose']; key=(r['player'],purpose)
    # emulate reference on actual natural trajectory, not counterfactual rollouts.
    # Treat before=.6 and non-reception as fresh material news (existing news resets W.sure).
    fresh=c['current']<0 or key not in refs or abs(c['before']-.6)<1e-6
    s=c['natural']+1e-6
    ref=s if fresh else refs[key]
    if not fresh:
     ratios[purpose].append(ref/s)
     oo={o['slot']:o for o in c['options']}
     best=max(c['options'],key=lambda o:(o['o'][5]+c['heat']*(1.5-c['skill'])*(ref-1e-6)*o['draw'],o['draw'],-o['slot']))
     old=oo[c['liked']]; cur=oo[c['current']]
     old_margin=max(0,old['o'][5]-cur['o'][5])
     # Infer decayed prior from recorded arithmetic (rather than assume thought cadence).
     prior=c['doubt']-old_margin/s
     oldscale=c['natural']
     for name,liked in [('persistence-only',old),('both',best)]:
      margin=max(0,liked['o'][5]-cur['o'][5]); doubt=prior+margin/ref
      pick=c['current'] if doubt<c['sure'] else liked['slot']
      counts[(purpose,name,'total')]+=1
      if pick!=c['chosen']:
       counts[(purpose,name,'different')]+=1
       if c['chosen']==c['current']: counts[(purpose,name,'earlier switch')]+=1
       if pick==c['current']: counts[(purpose,name,'later switch')]+=1
       diffs.append((side,case,r['player'],r['t'],purpose,name,c['current'],c['chosen'],pick,ref/s,old_margin,margin))
    refs[key]=s if c['chosen']!=c['current'] or fresh else ref
for purpose,x in ratios.items(): print('purpose',purpose,'n',len(x),'ref/current quantiles',q(x),'factor>2 or <.5',sum(v>2 or v<.5 for v in x))
for k,v in counts.items():print(k,v)
for row in diffs:
 if row[0]=='base' and row[1]==2 and row[2]==6: print('case2',row)
print('largest absolute multiplicative reference differences among changed cases')
for row in sorted(diffs,key=lambda r:-abs(math.log(r[9])))[:12]:print(row)
