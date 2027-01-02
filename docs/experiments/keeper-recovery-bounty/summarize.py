import json,collections,math,numpy as np
from pathlib import Path
b=json.load(open('controls-base.json'));c=json.load(open('controls-candidate.json'))
assert [x['key']for x in b]==[x['key']for x in c]
def first(x):
 result={}
 for t,w,h,o,n,px,py in x['thoughts']:
  if w not in result:result[w]=(t,h,o,px,py)
 return result
def event(x):
 return list(x['events'])
def ball(x):return x['frames'][-1][1:5]
def count(x):
 e=x['events'];return dict(shots=sum(a[1]==1 and a[4]==5 for a in e),goals=sum(a[1]==8 for a in e),saves=sum(a[1]==6 for a in e),catches=sum(a[1]==7 for a in e),passes=sum(a[1]==1 and a[4] in (2,3) and a[3]>=0 for a in e),turnovers=sum(a[1]==3 for a in e),tackles=sum(a[1]==4 for a in e))
def action(q):return tuple(q[2][:5])
rows=[]
for x,y in zip(b,c):
 a,d=first(x),first(y);same_time=[w for w in a.keys()&d.keys()if a[w][:2]==d[w][:2]]
 changed=[w for w in same_time if action(a[w])!=action(d[w])]
 # exact first times and holder, additionally positions of all 22 at sampled start thought:
 # equal first timestamp and holder does not guarantee same scene, so call early divergence only.
 rows.append(dict(key=x['key'],changed=len(changed),eligible=len(same_time),changed_players=changed,events=event(x)!=event(y),ball=ball(x)!=ball(y),base=count(x),cand=count(y)))
print('pairs',len(rows),'thoughts',sum(x['n']+y['n']for x,y in zip(b,c)),'early changed',sum(x['changed']>0 for x in rows),'event changes',sum(x['events']for x in rows),'final ball changes',sum(x['ball']for x in rows))
for phase in range(3):
 r=[x for x in rows if x['key'][2]==phase];print('phase',phase,len(r),'early changed',sum(x['changed']>0 for x in r),'event changes',sum(x['events']for x in r),'ball changes',sum(x['ball']for x in r))
for mode in ('base','cand'):
 print(mode,collections.Counter({k:sum(r[mode][k]for r in rows)for k in rows[0][mode]}))
for i,(x,y,r) in enumerate(zip(b,c,rows)):
 if x['events']!=y['events']:
  a=x['events'];d=y['events'];j=next((j for j,(p,q) in enumerate(zip(a,d)) if p!=q),min(len(a),len(d)))
  if r['base']['shots']!=r['cand']['shots'] or r['base']['goals']!=r['cand']['goals']:
   print('outcome',i,r['key'],r['base']['shots'],r['cand']['shots'],r['base']['goals'],r['cand']['goals'],'first event diff',a[j:j+2],d[j:j+2])
Path('controls-summary.json').write_text(json.dumps(rows,indent=2))
