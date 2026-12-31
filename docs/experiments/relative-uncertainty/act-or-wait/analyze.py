from pathlib import Path
import json, numpy as np, collections as C
from scipy.stats import spearmanr
p=Path(__file__).resolve().parent
ref={r['case']:r for r in map(json.loads,(p.parent/'pair-sensitivity-audit/reference-results.jsonl').open())}
m=[r for r in map(json.loads,(p/'movement.jsonl').open())]
def quant(x):
 a=np.asarray(x);return np.quantile(a,[.1,.5,.9]).round(7).tolist() if len(a) else []
def delta(q,j=5):return q['a'][j]-q['b'][j]
def same(a,b,endpoint=.5,gear=True):
 return a[0]==b[0] and a[1]==b[1] and np.linalg.norm(np.array(a[2:4])-b[2:4])<endpoint and (not gear or abs(a[4]-b[4])<1e-6)
def net(a):return a[6]-a[7]
def netd(a):return a[0]-a[1]
assert len(m)==len(ref)==96
print('fixed cases',len(m),'same identity',sum(r['player']==ref[r['case']]['player'] and r['time']==ref[r['case']]['time'] for r in m),'max nominal margin difference',max(abs(delta(r['nominal'])-ref[r['case']]['base']) for r in m),'max truth margin difference',max(abs(delta(r['truth'])-ref[r['case']]['truth']) for r in m),'recorded exact',sum(same(r['recorded'],r['eval_selected']) for r in m))
print('zero delay max gain/price error',max(abs(r['zero'][i][j+6]-r['zero']['delayed'][k][j]) for r in m for k,i in enumerate(('a','b')) for j in (0,1)))
print('scheduled delay',quant([r['scheduled'] for r in m]),'next actual',quant([r['next_time']-r['time'] for r in m if 'next_time' in r]))
print('switch retained',C.Counter(r['old_switch'] for r in m),'recorded same target/gear as incumbent when retained',sum(not r['old_switch'] and same(r['recorded'],r['nominal']['b']) for r in m),'same target only',sum(not r['old_switch'] and same(r['recorded'],r['nominal']['b'],gear=False) for r in m))
for label,z in [('all',m),('kept',[r for r in m if not r['old_switch']]),('switched',[r for r in m if r['old_switch']])]:
 print('MOVEMENT',label,len(z))
 aligned=[]
 for r in z:
  q=r['truth'];ad=net(q['a'])-netd(q['delayed'][0]);bd=net(q['b'])-netd(q['delayed'][1])
  aligned.append([ad,bd,ad-bd,delta(q),delta(q,6),-delta(q,7),-delta(q,8)])
 a=np.array(aligned)
 print(' aligned tactical-minus-price action delay loss',quant(a[:,0]),'same-path split control',quant(a[:,1]),'difference',quant(a[:,2]),'action delay loss > abs control',sum(a[:,0]>abs(a[:,1])),'delay helps > abs control',sum(a[:,0]<-abs(a[:,1])))
 print(' initial actual net gain',quant(a[:,3]),'tactical gain',quant(a[:,4]),'price saving',quant(a[:,5]),'effort saving',quant(a[:,6]))
 nxt=[r for r in z if r.get('next_truth') and r.get('next_nominal')]
 same_side=[r for r in nxt if r['next_perceived_side']==r['perceived_side'] and r['next_holder']==r['holder']]
 same_status=[r for r in same_side if r['next_perceived_holder']==r['perceived_holder']]
 print(' next evaluated',len(nxt),'same actual holder and perceived side',len(same_side),'same perceived holder too',len(same_status),'next news',sum(r.get('next_news',0) for r in nxt))
 for name,rr in [('same context',same_status),('all next',nxt)]:
  if not rr:continue
  start=np.array([delta(r['truth']) for r in rr]);end=np.array([delta(r['next_truth']) for r in rr]);err0=np.array([abs(delta(r['truth'])-delta(r['nominal'])) for r in rr]);err1=np.array([abs(delta(r['next_truth'])-delta(r['next_nominal'])) for r in rr])
  print(' ',name,len(rr),'positive start→end',sum(start>0),sum(end>0),'lost sign',sum((start>0)&(end<=0)),'gained sign',sum((start<=0)&(end>0)),'margin change',quant(end-start),'error decreases',sum(err1<err0),'MAE',err0.mean(),err1.mean(),'sign correct',sum((start>0)==(np.array([delta(r['nominal']) for r in rr])>0)),sum((end>0)==(np.array([delta(r['next_nominal']) for r in rr])>0)))
  if label=='kept' and name=='same context':
   print('   actual held original target/gear',sum(same(r['recorded'],r['nominal']['b']) for r in rr))
   for r in rr:
    if delta(r['truth'])>0 and delta(r['next_truth'])<=0 or delta(r['truth'])<0 and delta(r['next_truth'])>0:
     print('   example',r['case'],r['player'],r['time'],r['next_time'],delta(r['truth']),delta(r['next_truth']),delta(r['nominal']),delta(r['next_nominal']),same(r['recorded'],r['nominal']['b']))
caps=list(map(json.loads,(p/'ball.jsonl').open()))
def opts(q):return {o['slot']:o for o in q['options']} if q else {}
def best_release(q):
 r=[o for o in q['options'] if o['opt'][0] in (2,3,5)]
 return max(r,key=lambda o:o['opt'][5]) if r else None
def val(o):return o['opt'][5]
def strict_match(a,b):return bool(a and b and same(a['opt'],b['opt'],gear=False))
def semantic_match(a,b):return bool(a and b and a['opt'][:2]==b['opt'][:2])
def describe(label,rows):
 counts=C.Counter();stats=[];rev=[];later=[]
 for j,r in enumerate(rows):
  n=r['nominal'];q=opts(n);b=best_release(n);w=q.get(n['wait'])
  counts['all']+=1
  if n['purpose']==4 and w and b:
   counts['wait_release_available']+=1
   stats.append((n['ball'][0],n['ball'][2],n['ball'][3],val(b)-val(w),w['opt'][4],n['chosen']==n['wait'],n['liked']==n['wait'],r['time']))
  if n['current'] in q and n['liked'] in q and n['current']!=n['liked'] and n['chosen']==n['current']:
   a,c=q[n['liked']],q[n['current']]
   if val(a)<=val(c):continue
   counts['positive_retained']+=1
   counts['positive_retained_release' if a['opt'][0] in (2,3,5) else 'positive_retained_other']+=1
   if c['opt'][0]==4 and a['opt'][0] in (2,3,5):
    counts['carry_to_release_held']+=1
    truth=opts(r['truth']);ta,tc=truth.get(a['slot']),truth.get(c['slot'])
    strict=strict_match(a,ta) and strict_match(c,tc);sem=semantic_match(a,ta) and semantic_match(c,tc)
    counts['truth_strict']+=strict;counts['truth_semantic']+=sem
    nowtruth=val(ta)-val(tc) if sem else None
    row=(r['case'],r['player'],r['time'],a['slot'],c['slot'],val(a)-val(c),nowtruth,n['ball'][3],n['ball'][0],n['purpose'])
    rev.append(row)
    future=next((x for x in rows[j+1:] if x['player']==r['player'] and x['case']==r['case']),None)
    if future:
     fn=future['nominal'];fo=opts(fn);fa=fo.get(a['slot']);fc=fo.get(c['slot'])
     sameowner=r['actual_holder']==r['player']==future['actual_holder'] and n['purpose']==fn['purpose']==4 and not fn['news']
     counts['next_same_possession_no_news']+=bool(sameowner)
     if sameowner:
      counts['next_release_semantic']+=semantic_match(a,fa);counts['next_release_strict']+=strict_match(a,fa)
      if semantic_match(a,fa):
       nexttruth=opts(future['truth']);fta,ftc=nexttruth.get(a['slot']),nexttruth.get(c['slot'])
       nextmargin=val(fta)-val(ftc) if semantic_match(a,fta) and semantic_match(c,ftc) else None
       later.append(row+(future['time'],val(fa)-val(a),nextmargin,fn['chosen'],fn['ball'][3],strict_match(a,fa),strict))
 print('BALL',label,dict(counts))
 if stats:
  s=np.array(stats);print(' wait compared with best immediate release: survival .7',quant(s[:,1]),'survival until next cadence',quant(s[:,2]),'release−wait',quant(s[:,3]),'wait raw better',sum(s[:,3]<0),'wait chosen',sum(s[:,5]),'wait liked',sum(s[:,6]))
  for i,k in enumerate(('opponent time','survival .7','survival next')):
   if len(s)>1:print('  Spearman',k,'vs release margin',float(spearmanr(s[:,i],s[:,3]).statistic))
  print(' near vs far opponent time split at sample median (descriptive only)')
  for name,x in [('near',s[s[:,0]<=np.median(s[:,0])]),('far',s[s[:,0]>np.median(s[:,0])])]:
   if len(x):print('  ',name,len(x),'opponent seconds',quant(x[:,0]),'wait survival',quant(x[:,1]),'release more valuable',sum(x[:,3]>0)/len(x),'wait chosen share',x[:,5].mean())
 if rev:
  print(' retained carry vs release',len(rev),'actual-geometry positive',sum(r[6] is not None and r[6]>0 for r in rev),'examples largest/lowest margin')
  for r in sorted(rev,key=lambda x:x[5],reverse=True)[:5]+sorted(rev,key=lambda x:x[5])[:3]:print('  ',r)
 if later:
  print(' matched next same possession/semantic release',len(later))
  for r in later:print(' ',r)
for group in ('panel','pressure'):
 for purpose in (4,5):
  rows=[{**r,'case':c['case']} for c in caps if c['group']==group for r in c['rows'] if r['nominal']['purpose']==purpose]
  describe(group+str(purpose),rows)
