import json,gzip,glob,numpy as np,collections
pairs=[]; parity=[];live=[]
for f in sorted(glob.glob('bounty3-dual-pro/*.gz')):
 a=json.load(gzip.open(f));b=json.load(gzip.open(f.replace('bounty3-dual-pro','bounty3-pro-candidate')))
 parity.append(all(a[phase][key]==b[phase][key]for phase in ('shadow','live')for key in ('frames','events')) and all([[t['t'],t['holder'],t['chosen']]for t in a[phase]['thoughts']]==[[t['t'],t['holder'],t['chosen']]for t in b[phase]['thoughts']] for phase in ('shadow','live')))
 for phase,Z in [('shadow',pairs),('live',live)]:
  n=a[phase]['dual_notes'];q=a['case']
  for now,base in zip(n[::2],n[1::2]):
   if phase=='shadow' and now['t']>(q['event']-q['a'])/5+.1:continue
   so=lambda x:next((o for o in x['options'] if o[0]==5),None)
   new,old=so(now),so(base);delta=None if not old or not new else new[6]-old[6]
   altnew=max((o[6]for o in now['options'] if o[0]!=5),default=-9)
   altold=max((o[6]for o in base['options'] if o[0]!=5),default=-9)
   Z.append(dict(id=q['id'],t=now['t'],sd=now['unsure'][11],sight=now['sight'][11],age=now['age'][11],chosen=[base['chosen'][0],now['chosen'][0]],old=old,new=new,delta=delta,actual=now['actual'][11][:2],seen=now['seen'][11],forecast=now['forecast'][11],distance=float(np.linalg.norm(np.array(now['ball'])-[105,34])),alt=[altold,altnew],old_best=bool(old and old[6]>=altold),new_best=bool(new and new[6]>=altnew)))
for nm,L in [('shadow',pairs),('live',live)]:
 both=[q for q in L if q['delta'] is not None]
 print(nm,'parity',sum(parity),len(parity),'same-state thoughts',len(L),'both shoots offered',len(both),'increases',sum(q['delta']>0 for q in both),'decreases',sum(q['delta']<0 for q in both),'only base',sum(bool(q['old'] and not q['new']) for q in L),'only candidate',sum(bool(q['new'] and not q['old']) for q in L),'chosen shots',sum(q['chosen'][0]==5 for q in L),sum(q['chosen'][1]==5 for q in L),'raw shot best',sum(q['old_best'] for q in L),sum(q['new_best']for q in L))
 print('biggest increases',sorted(both,key=lambda q:q['delta'])[-3:]);print('biggest decreases',sorted(both,key=lambda q:q['delta'])[:3])
 print('changed shoot',[(q['id'],round(q['t'],3),round(q['sd'],2),q['chosen'],q['delta']) for q in L if (q['chosen'][0]==5)!=(q['chosen'][1]==5)])
json.dump(dict(shadow=pairs,live=live,parity=parity),open('bounty3-professional-same-state.json','w'),indent=1)
