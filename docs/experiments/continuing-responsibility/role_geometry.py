import gzip,json,glob,numpy as np
from practice import lab
plan=lab.side(level=75,formation='4-3-3').plan; shapes=[plan.with_ball,plan.without]
R=[]
for f in sorted(glob.glob('settled-base/traces/*')+glob.glob('../counterattack-audit/traces/*')):
 q=json.load(gzip.open(f));m=q['meta'];real=q['real'];
 if m['group']!='german':continue
 for s in q['shadows']:
  k=s['who'];lastside=None; rows=[]
  for n in s['notes']:
   j=max(0,min(len(real['us'])-1,int(n['t']*5)));h=n['perceived_holder'];
   if h>=0:lastside=0 if h<11 else 1
   if lastside is None:continue
   phase=int(real['phase'][j]);shape=shapes[lastside];xy=np.array(n['seen']);sy=np.array(shape.dy);sx=np.array(shape.dx);row=[i for i in range(1,11)if i!=k and abs(sx[i]-sx[k])<.0001 and n['playing'][i]]
   if not row:continue
   vals=np.array([xy[i,1]-(sy[i]-sy[k])for i in row]);actual_pro=np.array(real['us'][j][k]);
   age=np.asarray(n['age'])[row];unc=np.asarray(n['unsure'])[row];estimate=np.median(vals);nom=n['place'][1];actual=actual_pro[1];
   # Diagnostic only: compare unweighted manager-row implied y and exact anchor with actual source focal player y; not a runtime rule.
   a=dict(id=m['id'],k=k,t=n['t'],phase=phase,holder=h,lastside=lastside,nom=nom,pro=float(actual),implied=float(estimate),row=row,vals=vals.tolist(),ages=age.tolist(),unc=unc.tolist(),shadow=n['actual'][k][1],target=n['chosen'][3],ball=n['ball'][1]);R.append(a)
for kind in ['counter','settled']:
 print(kind)
 for side in [0,1]:
  b=[r for r in R if ((r['id']>=1000)==(kind=='settled')) and r['phase']==side];print(side,len(b),'nom mae',np.mean([abs(r['nom']-r['pro'])for r in b]),'row mae',np.mean([abs(r['implied']-r['pro'])for r in b]),'when row closer',sum(abs(r['implied']-r['pro'])<abs(r['nom']-r['pro'])for r in b),'row >5m spread',sum(np.ptp(r['vals'])>5 for r in b))
for case,k in [(1008,3),(1006,3),(225,2),(58,2),(1002,3)]:
 d=[r for r in R if r['id']==case and r['k']==k];print('case',case,k)
 for r in d[::max(1,len(d)//9)]:print(round(r['t'],2),*[round(r[x],1)for x in ['nom','implied','pro','shadow','target','ball']],'vals', [round(v,1)for v in r['vals']],'age',[round(v,1)for v in r['ages']])
json.dump(R,open('RELATIVE_ROLE.json','w'),separators=(',',':'))
