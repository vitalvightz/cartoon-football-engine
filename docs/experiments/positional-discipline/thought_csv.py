import json,gzip,csv,math,numpy as np
D=[];O=[];F=[]
for case,k,d in [(225,2,'thought-diag-counter'),(58,2,'thought-diag-counter'),(1006,3,'thought-diag-settled'),(1008,3,'thought-diag-settled')]:
 q=json.load(gzip.open(f'{d}/traces/{case:04d}.json.gz'));s=next(x for x in q['shadows']if x['who']==k);r=q['real'];m=q['meta'];logs={};opts={}
 for l in open(f'{d}/{case}.log'):
  z=l.strip().split(',');kind=z[0]
  if kind not in ('DISC','OPTION'):continue
  a=list(map(float,z[1:]));
  if int(a[1])!=k:continue
  t=round(a[0],4)
  if kind=='DISC':logs[t]=a[2:]
  else:opts.setdefault(t,[]).append(a[2:])
 def match(o,recs):
  x=[a for a in recs if int(a[0])==int(o[0])and abs(a[1]-o[2])<.0001 and abs(a[2]-o[3])<.0001]
  return min(x,key=lambda a:abs(a[3]-o[4])+100*abs(a[6]-o[6]))if x else None
 for j,n in enumerate(s['notes']):
  t=min(logs,key=lambda x:abs(x-n['t']));matched=abs(t-n['t'])<.0001
  L=logs[t] if matched else [n['perceived_holder'],1,'','','','','',n['place'][0]];options=opts[t] if matched else [];c=n['chosen'];cl=match(c,options);a=n['actual'][k];i=math.floor(n['t']*5+1e-8);i=min(i,len(r['us'])-1);p=r['us'][i][k];f0,f1=n['next_holder'];fc=np.asarray(n['forecast']);th=int(np.argmax(n['risk']));risk=n['risk'][th];prev=s['notes'][j-1]if j else None
  base=dict(case=case,role=m['our_pos'][k],who=k,thought=j+1,t=n['t']);
  row=dict(**base,source_frame_t=i/5,source_phase=r['phase'][i],source_holder_proxy=r['holders'][i],pro_x=p[0],pro_y=p[1],self_x=a[0],self_y=a[1],self_vx=a[2],self_vy=a[3],actual_ball_x=n['actual_ball'][0],actual_ball_y=n['actual_ball'][1],actual_ball_z=n['actual_ball'][2],perceived_ball_x=n['ball'][0],perceived_ball_y=n['ball'][1],ball_age=n['ball_age'],perceived_holder=n['perceived_holder'],role_side=L[1],p_without=L[2],p_with=L[3],reach_self=L[4],reach_mate=L[5],reach_opp=L[6],role_x=n['place'][0],role_y=n['place'][1],next_holder_early=f0,next_holder_late=f1,early_scene_t=max(.9,L[5] if f0<11 else L[6])if n['perceived_holder']<0 and f0>=0 else n['when'][0],late_scene_t=max(1.6,L[5]if f1<11 else L[6])if n['perceived_holder']<0 and f1>=0 else n['when'][1],early_holder_x=fc[f0,0]if f0>=0 else '',early_holder_y=fc[f0,1]if f0>=0 else '',late_holder_x=fc[22+f1,0]if f1>=0 else '',late_holder_y=fc[22+f1,1]if f1>=0 else '',highest_receiver_risk=risk,risk_actor=th+11 if risk>0 else '',risk_actor_age=n['age'][th+11]if risk>0 else '',risk_actor_uncertainty_m=n['unsure'][th+11]if risk>0 else '',risk_receiver_x=n['risk_x'][th]if risk>0 else '',risk_receiver_y=n['risk_y'][th]if risk>0 else '',future_optional_holder=n['future'][0],future_weight=n['future'][1],doubt=n['doubt'],switch_threshold=n['sure'],kept=n['kept'],chosen_kind=c[0],chosen_target_x=c[2],chosen_target_y=c[3],chosen_pace_or_win_probability=c[4],chosen_raw=c[5],chosen_gain=c[6],chosen_price=c[7],chosen_effort=c[8],chosen_held_early=cl[4]if cl else '',chosen_held_late=cl[5]if cl else '',chosen_felt_menu=n['felt'][n['choice']],previous_target_x=prev['chosen'][2]if prev else '',previous_target_y=prev['chosen'][3]if prev else '')
  D.append(row)
  for i,o in enumerate(n['options']):
   a=match(o,options);O.append(dict(**base,index=i,chosen_menu=i==n['choice'],kind=o[0],receiver=o[1],target_x=o[2],target_y=o[3],pace_or_win_prob=o[4],raw=o[5],gain=o[6],price=o[7],effort=o[8],felt=n['felt'][i],held_early=a[4]if a else '',held_late=a[5]if a else '',forecast_x_late=a[10]if a else ''))
for name,rows in [('ACTUAL_THOUGHTS.csv',D),('ACTUAL_OPTIONS.csv',O)]:
 with open(name,'w')as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print('thoughts',len(D),'menu options',len(O),'held missing',sum(x['held_early']==''for x in O),'final held missing',sum(x['chosen_held_early']==''for x in D))
