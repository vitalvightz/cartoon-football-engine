"""Causal valuation audit, not runtime perfect-information proposal.
At same actual candidate prethought, hold all other option values fixed and replace only keeper's release position
with actual-current pose as a hindsight diagnostic (not complete shot execution). Exact chosen shot direction.
"""
import glob,json,math,collections,numpy as np
def factor(b,keeper,aim):
 x,y=b;dx=105-x;dy=aim-y;length=math.hypot(dx,dy)+1e-3
 along=((keeper[0]-x)*dx+(keeper[1]-y)*dy)/length
 off=abs((keeper[0]-x)*dy-(keeper[1]-y)*dx)/length
 if along<.3 or along>length+1:return 1,along,off
 covers=1+min(1.6,max(0,(along/24-.24)*6))
 return 1-.8/(1+math.exp((off-covers)/.5)),along,off
rows=[]
for f in sorted(glob.glob('ordinary-long-*.json')):
 # excerpt is not raw even though matches glob
 if f.endswith('excerpt.json'):continue
 z=json.load(open(f))
 for a,b in zip(z[::2],z[1::2]):
  s=a['who']//11;p=a['actual'][(1-s)*11];actual=np.array(p[:2]);vel=np.array(p[2:])
  if s:actual=np.array([105,68])-actual;vel=-vel
  shot=next(o for o in a['options']if o[0]==5)
  other=max([o for o in a['options']if o[0]!=5],key=lambda o:o[6])
  current,_,off=factor(a['ball'],a['forecast'][11],shot[3]);true,along,actualoff=factor(a['ball'],actual,shot[3])
  flight=along/24; reach=1+min(1.6,max(0,(flight-.24)*6)); residual=max(0,actualoff-reach)
  # Existing shot model reach and nominal flight time. Check additional movement
  # toward beam as a directional physical possibility (not a calibrated extra stop).
  origin=np.array(a['ball']); ray=np.array([105.,shot[3]])-origin;ray/=np.linalg.norm(ray); foot=origin+along*ray; direction=(foot-actual)/max(.001,np.linalg.norm(foot-actual)); toward=float(vel@direction); target=actual+residual*direction
  dx,dy=target-actual;d=math.hypot(dx,dy)+.001;to=(vel[0]*dx+vel[1]*dy)/d;across=float(vel@vel)-to*to;rest=min(1.03,math.sqrt(2*d/5.8+d*d/8.9**2)*.36);d=max(0,d+.30*min(0,to)**2+.15*across-max(0,to)*rest-.48);movement=math.sqrt(2*d/5.8+d*d/8.9**2)
  possible=residual==0 or movement+.2<=flight
  # identical actual shooter ball/other defenders/turn/pressure, current keeper only,
  # taste.loss=1 for balanced symmetric 4-3-3: raw gain delta 1.006 * shot pace delta.
  truth=shot[6]+1.006*shot[4]*(true/current-1)
  rows.append(dict(seed=int(f.split('-')[-1].split('.')[0]),t=a['t'],who=a['who'],age=a['age'][11],actual_x=actual[0],actual_y=actual[1],actual_v=vel.tolist(),aim=shot[3],actual_off=actualoff,assumed_off=off,shot_gain=shot[6],actual_keeper_only_gain=truth,other=other,remains_best_raw=bool(truth>=other[6]),old_kind=b['chosen'][0],distance=math.dist(a['ball'],[105,34]),flight=flight,existing_reach=reach,residual=residual,toward=toward,movement_time=movement,possible_additional_motion=bool(possible)))
print('actual-current keeper substituted only, no other geometry or role changed')
for r in rows:print(r['seed'],round(r['t'],3),'age',round(r['age'],2),'range',round(r['distance'],1),'off',round(r['assumed_off'],1),'->',round(r['actual_off'],1),'shot',round(r['shot_gain'],5),'->',round(r['actual_keeper_only_gain'],5),'best nonshot',round(r['other'][6],5),'still best',r['remains_best_raw'])
print('existing dive envelope covers actual',sum(r['residual']<=0 for r in rows),'possible extra movement within existing nominal flight clock',sum(r['possible_additional_motion']for r in rows));
for r in rows:
 if r['remains_best_raw']:print('raw best',r['seed'],round(r['t'],3), 'flight',round(r['flight'],2), 'reach',round(r['existing_reach'],2),'actual off',round(r['actual_off'],2),'velocity toward',round(r['toward'],2),'additional movement time',round(r['movement_time'],2),'possible',r['possible_additional_motion'])
print('remains raw best',sum(r['remains_best_raw']for r in rows),len(rows),'current forecast initial raw best',sum(r['shot_gain']>=r['other'][6]for r in rows))
json.dump(rows,open('actual_keeper_shot_diagnostic.json','w'),indent=2)
