import gzip,json,glob,numpy as np
rows=[];allnotes=[]
for f in sorted(glob.glob('settled-base/traces/*')):
 q=json.load(gzip.open(f));m=q['meta'];r=q['real'];a=m['phase_start']-m['start'];e=m['phase_end']-m['start'];phase=m['phase_owner']
 for s in q['shadows']:
  k=s['who'];curr=[]
  def save():
   if len(curr)<3:return
   N=curr[:]; t=np.array([x['t'] for x in N]);i=np.array([round(x*5) for x in t]);
   if t[-1]-t[0]<.6:return
   own=np.array([n['actual'][k][:2] for n in N]);pro=np.array(r['us'])[i,k];p=np.array([n['place'] for n in N]);tar=np.array([n['chosen'][2:4]for n in N]);ball=np.array(r['ball'])[i,:2];
   def rev(x):dx=np.diff(x[:,0]);return float(np.abs(dx).sum()-abs(dx.sum()))
   def trav(x):return float(np.abs(np.diff(x[:,0])).sum())
   rows.append(dict(id=m['id'],k=k,phase=phase,holder=int(N[0]['perceived_holder']),start=float(t[0]),end=float(t[-1]),n=len(N),pro=rev(pro),own=rev(own),anchor=rev(p),target=rev(tar),bal=rev(ball),pro_travel=trav(pro),own_travel=trav(own),anchor_travel=trav(p),target_travel=trav(tar)))
  for n in s['notes']:
   j=round(n['t']*5);h=n['perceived_holder'];actual=r['holders'][j];# recorded holder indices are swapped from mind: own 11..21, theirs 0..10
   match=actual>=0 and h==(actual-11 if actual>=11 else actual+11) and a<=j<e and h!=k
   if not match or curr and (h!=curr[-1]['perceived_holder'] or n['t']-curr[-1]['t']>.8):save();curr=[]
   if match:curr.append(n)
  save()
for side in [0,1]:
 a=[r for r in rows if r['phase']==side];print('side',side,'n',len(a),'sec',sum(z['end']-z['start']for z in a),'totals',[(k,round(sum(z[k]for z in a),2))for k in ['pro','own','anchor','target','bal','pro_travel','own_travel','anchor_travel','target_travel']]);print('max excess reversal',sorted(a,key=lambda x:x['own']-x['pro'],reverse=True)[:5]);print('max anchor reversal',sorted(a,key=lambda x:x['anchor'],reverse=True)[:5]);
json.dump(rows,open('ANCHOR.json','w'),indent=2)
