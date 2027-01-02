import json,numpy as np, collections
B=json.load(open('bounty3-match-base.json'));C=json.load(open('bounty3-match-candidate.json'))
assert len(B)==len(C)==320 and [r['seed']for r in B]==[r['seed']for r in C]
keys=set().union(*(set(x)for x in B+C))-{'seed','keeper_shots','catches','saves'}
rng=np.random.default_rng(186);i=rng.integers(0,len(B),(10000,len(B)))
for k in sorted(keys):
 b=np.array([x.get(k,0)for x in B]);c=np.array([x.get(k,0)for x in C]);d=c-b
 print(k,int(b.sum()),int(c.sum()),'diff',int(d.sum()),'paired bootstrap95 (total)',np.percentile(d[i].sum(1),[2.5,97.5]).round(1).tolist())
for tag,A in [('base',B),('candidate',C)]:
 shots=[s for x in A[:40] for s in x['keeper_shots']];near=[s for s in shots if s[2]<=20];far=[s for s in shots if s[2]>20]
 goal=lambda a:sum(s[-1]==8 for s in a)
 print(tag,'retention',sum(x.get('retained',0)for x in A)/sum(x.get('passes',0)for x in A),'conversion',sum(x.get('goals',0)for x in A)/sum(x.get('shots',0)for x in A))
 print(tag,'rich',40,'shots',len(shots),'goals next event',goal(shots),'near shots',len(near),'long shots',len(far),'long share',len(far)/max(1,len(shots)),'near goals',goal(near),'long goals',goal(far),'mean range',np.mean([s[2]for s in shots]),'mean near keeper lane-off',np.mean([s[3]for s in near]),'mean near keeper depth',np.mean([s[4]for s in near]),'saves',sum(x['saves']for x in A[:40]),'catches',sum(x['catches']for x in A[:40]))
 print(tag,'long distance',np.mean([s[2]for s in far]),'long keeper depth',np.mean([s[4]for s in far]),'long keeper off',np.mean([s[3]for s in far]))
print('largest goals difference',[(B[j]['seed'],B[j].get('goals',0),C[j].get('goals',0),B[j].get('shots',0),C[j].get('shots',0))for j in sorted(range(len(B)),key=lambda j:abs(C[j].get('goals',0)-B[j].get('goals',0)),reverse=True)[:8]])
print('first40 with changed long count',[(b['seed'],sum(s[2]>20 for s in b['keeper_shots']),sum(s[2]>20 for s in c['keeper_shots']),b.get('goals',0),c.get('goals',0))for b,c in zip(B[:40],C[:40]) if sum(s[2]>20 for s in b['keeper_shots'])!=sum(s[2]>20 for s in c['keeper_shots'])])
