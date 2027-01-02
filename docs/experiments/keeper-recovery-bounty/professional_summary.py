import gzip,json,glob,numpy as np,collections
rows=[]
def lerp(P,t):
 x=np.clip(t*5,0,len(P)-1);a=int(x);b=min(a+1,len(P)-1);return P[a]*(1-(x-a))+P[b]*(x-a)
def opt(q):return tuple(q['chosen'][:5])
for f in sorted(glob.glob('professional-base/*.json.gz')):
 b=json.load(gzip.open(f));c=json.load(gzip.open(f.replace('professional-base','professional-candidate')))
 real=b['real'];m=b['meta'];U=np.asarray(real['us']);V=np.asarray(real['them']);K=np.stack([U[:,0],V[:,0]],1);H=np.array(real['holders']);B=np.asarray(real['ball'])
 for s,z in zip(b['shadows'],c['shadows']):
  k=s['who'];assert z['who']==k
  # only exact shared thought timestamp, holder and actual observed self position.
  a={round(n['t'],5):n for n in s['notes']};d={round(n['t'],5):n for n in z['notes']};shared=sorted(a.keys()&d.keys())
  own=np.array([np.interp(np.arange(len(U))/5,s['t'],np.array(s['x'])[:,k]),np.interp(np.arange(len(U))/5,s['t'],np.array(s['y'])[:,k])]).T
  trial=np.array([np.interp(np.arange(len(U))/5,z['t'],np.array(z['x'])[:,k]),np.interp(np.arange(len(U))/5,z['t'],np.array(z['y'])[:,k])]).T
  changed=0; errors=collections.defaultdict(list);direct=[]
  for t in shared:
   n,q=a[t],d[t];changed+=opt(n)!=opt(q)
   idx=min(round(t*5),len(H)-1)
   if n['perceived_holder']!=q['perceived_holder'] or H[idx]<0:continue
   actual=((H[idx]+11)%22);hld=n['perceived_holder']
   if hld!=actual:continue
   keeper=0 if hld>=11 else 11
   if not (n['seen'][keeper]==q['seen'][keeper] and n['age'][keeper]==q['age'][keeper] and n['memory'][keeper]==q['memory'][keeper]):continue
   for h in range(2):
    t_next=t+n['when'][h]
    if t_next>(len(H)-1)/5:continue
    idx2=min(round(t_next*5),len(H)-1)
    # known current-holder plus unchanged actual phase and holder, not projected loose-contact horizon.
    if H[idx2]!=H[idx] or n['next_holder'][h]!=hld or q['next_holder'][h]!=hld:continue
    i=keeper//11
    actual_k=lerp(K[:,i],t_next)
    base=np.array(n['forecast'][h*22+keeper]);cand=np.array(q['forecast'][h*22+keeper])
    if np.linalg.norm(base-cand)>1e-4:
     direct.append(dict(t=t,h=h,keeper=keeper,base=base.tolist(),candidate=cand.tolist(),actual=actual_k.tolist(),base_error=float(np.linalg.norm(base-actual_k)),candidate_error=float(np.linalg.norm(cand-actual_k)),base_choice=n['chosen'],candidate_choice=q['chosen']))
    errors[(keeper,h)].append([np.linalg.norm(base-actual_k),np.linalg.norm(cand-actual_k)])
  r=dict(case=m['id'],who=k,shared=len(shared),changed=changed,base_gap=float(np.linalg.norm(own-U[:,k],axis=1).mean()),candidate_gap=float(np.linalg.norm(trial-U[:,k],axis=1).mean()),errors={str(q):[len(v),*np.mean(v,axis=0).tolist()]for q,v in errors.items()},changed_forecasts=direct)
  rows.append(r);print({k:v for k,v in r.items()if k!='changed_forecasts'},'changed forecasts',len(direct))
json.dump(rows,open('professional-summary.json','w'),indent=2)
