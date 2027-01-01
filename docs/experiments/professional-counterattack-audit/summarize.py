import json,gzip,csv,numpy as np,collections
R=json.load(open('screen-results.json'));M=json.load(open('manifest.json'));P=json.load(open('matched-control-pairs.json'));controls=json.load(open('matched-control-signals.json'))
with open('CB_SCREEN.csv','w') as f:
 w=csv.writer(f);w.writerow(['source_id','group','role','slot','relevant_samples','adverse_episode_source_frame_ranges','positive_episode_source_frame_ranges','loss_depth_difference_m','earliest_adverse_s','earliest_signals','all_signals'])
 for z in R:w.writerow([z['id'],z['group'],z['role'],z['who'],z['relevant_samples'],z['adverse'],z['positive'],z['turn_gap'],z.get('first_exposure',''),z.get('first_signals',[]),sorted({a['kind']for a in z['signals']})])
with open('DEEPER_CASES.csv','w')as f:
 w=csv.writer(f);w.writerow(['source_id','slot','turn_s','exposure_s','loss_depth_difference_m','loss_prof_x_velocity','loss_model_x_velocity','facing','post_loss_model_max_goalward_vx','post_loss_real_max_goalward_vx','chosen_go_pace_sequence','first_signal','exact notes at turn and lead-in and exposure'])
 for z in R:
  if z.get('depth_prior')!='shadow_deeper':continue
  id,k=z['id'],z['who'];q=json.loads(gzip.decompress(open(f'traces/{id:04}.json.gz','rb').read()));s=next(s for s in q['shadows']if s['who']==k);u=np.array(q['real']['us']);tr=z['turn'];e=z['first_exposure'];N=[n for n in s['notes']if tr<=n['t']<=e];n0=min(s['notes'],key=lambda n:abs(n['t']-tr));i=round(tr*5);pv=np.gradient(u[:,k,0],.2)
  detail=[min(s['notes'],key=lambda n:abs(n['t']-t)) for t in [tr,tr+(e-tr)/3,tr+2*(e-tr)/3,e]]
  compact=[]
  for n in detail:
   c=z['actor']+11
   compact.append(dict(t=n['t'],self=n['actual'][k],actual_actor=n['actual'][c],seen_actor=n['seen'][c],memory=n['memory'][c],age=n['age'][c],unc=n['unsure'][c],holder=n['perceived_holder'],chosen=n['chosen'],kept=n['kept'],doubt=n['doubt'],sure=n['sure'],raw_best=max(n['options'],key=lambda o:o[5],default=n['chosen'])))
  w.writerow([id,k,tr,e,z['turn_gap'],pv[i],n0['actual'][k][2],n0['facing'],min([n['actual'][k][2]for n in N]or[0]),pv[i:round(e*5)+1].min(),[n['chosen'][4]for n in N if n['chosen'][0]==0],z['first_signals'],json.dumps(compact)])
