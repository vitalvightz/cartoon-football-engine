import json,collections,numpy as np
from pathlib import Path
B=json.load(open('../bounty-tackle-results/match-base.json'));C=json.load(open('matches-candidate.json'));R=json.load(open('matches-base-rich.json'))
assert [r['seed']for r in B]==[r['seed']for r in C]
assert [r['seed']for r in B[:40]]==[r['seed']for r in R]
keys=set().union(*(set(x)for x in B)) - {'seed'}
assert all({k:v for k,v in r.items()if k not in ('keeper_shots','catches','saves')}==b for r,b in zip(R,B[:40])), "same seed baseline parity failed"
print('fresh matched',len(B),'rich subset native tally exact baseline',len(R))
rng=np.random.default_rng(183);i=rng.integers(0,len(B),(10000,len(B)))
for k in sorted(keys):
 b=np.array([x.get(k,0)for x in B]);c=np.array([x.get(k,0)for x in C]);d=c-b
 ci=np.percentile(d[i].mean(1)*len(B),[2.5,97.5])
 print(k,int(b.sum()),int(c.sum()),'diff',int(d.sum()),'paired bootstrap95 (total)',ci.round(1).tolist())
for tag,A in [('base',R),('candidate',C[:40])]:
 shots=[s for x in A for s in x['keeper_shots']];near=[s for s in shots if s[2]<=20]
 goal=lambda a:sum(s[-1]==8 for s in a)
 print(tag,'rich',len(A),'shots',len(shots),'goals next event',goal(shots),'near shots',len(near),'near goals',goal(near),'mean range',np.mean([s[2]for s in shots]),'mean keeper lane-off',np.mean([s[3]for s in near]),'mean near keeper depth',np.mean([s[4]for s in near]),'saves',sum(x['saves']for x in A),'catches',sum(x['catches']for x in A))
# inspect largest paired goal and shot change regardless which version.
key=sorted(range(len(B)),key=lambda i:abs(C[i].get('goals',0)-B[i].get('goals',0)),reverse=True)
print('largest goals difference',[(B[i]['seed'],B[i].get('goals',0),C[i].get('goals',0),B[i].get('shots',0),C[i].get('shots',0))for i in key[:8]])
