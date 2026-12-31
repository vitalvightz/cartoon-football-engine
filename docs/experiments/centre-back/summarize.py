"""Prove diagnostic parity, then retain concise per-start / revision evidence.
Raw notes (including all options and frames) regenerate with probe.py.
"""
import csv, copy, json, sys
from pathlib import Path
import numpy as np

base,diag=map(lambda p:json.loads(Path(p).read_text()),sys.argv[1:3])
slim=copy.deepcopy(diag)
for k in slim:
    for r in slim[k]:
        for t in r['traces']:
            if t:t.pop('diag')
    assert slim[k]==base[k], f'{k} parity failed'
print('Exact parity:',len(base['starts']),'live starts;',len(base['revision']),'tracked starts')
out=[]
for key in ('starts','revision'):
    for r in diag[key]:
        for i,t in enumerate(r['traces']):
            if t is None:continue
            o=np.array(t['opts']); a=np.array(t['diag']['options']); q=t['diag']['summary']
            ix=np.where(o[:,0]==0)[0]; b=ix[o[ix,5].argmax()]; coast=ix[a[ix,3].argmax()]
            assert np.max(abs(a[ix,1]-o[ix,5]))<1e-6
            f=ix[a[ix,6].argmin()] if q[2]>=0 and q[7]<=1.6 and q[3]>0 else -1
            z=dict(case=r.get('case','A-revision'),geometry=r['geometry'],variant=r['variant'],mirror=int(r['mirror']),seed=r['seed'],query=i,t=t['t'],holder=t['holder'],future=t['future'][0],weight=t['future'][1],risk21=t['risk'][10], keeper_x=t['saw'][0][0],keeper_y=t['saw'][0][1],keeper_age=t['age'][0],keeper_uncertainty=t['unsure'][0],forecast_keeper_x=t['forecasts'][0][0][0],forecast_keeper_y=t['forecasts'][0][0][1],
                   launch_route=q[2],launch_chance=q[8],launch_net=q[3],launch_gain=q[9],launch_harm=q[10],arrives=q[7],current_shot=q[4],receiver_shot=q[13],early_default_shot=q[14],early_coast_shot=q[15],late_default_shot=q[18],late_coast_shot=q[19], chosen=t['choice'],chosen_x=o[t['choice'],2],chosen_y=o[t['choice'],3],
                   best=b,best_x=o[b,2],best_y=o[b,3],best_net=o[b,5],best_gain=o[b,6],best_price=o[b,7],best_effort=o[b,8],best_felt=o[b,9],stay_net=o[0,5],stay_gain=o[0,6],stay_price=o[0,7],stay_effort=o[0,8],
                   receiver_after_stay=a[0,6],receiver_after_best=a[b,6],receiver_shot_stay=a[0,7],receiver_shot_best=a[b,7],late_lane_stay=a[0,10],late_lane_best=a[b,10],late_direct_stay=a[0,4],late_direct_best=a[b,4],conditional_best=f,conditional_worth=a[f,6] if f>=0 else '',coast_best=coast,coast_best_net=a[coast,3],coast_original_best_net=a[b,3],
                   observed_cb_x=t.get('actual_cb',['',''])[0],observed_cb_y=t.get('actual_cb',['',''])[1],observed_screen_x=t.get('actual_screen',['',''])[0],observed_screen_y=t.get('actual_screen',['',''])[1])
            out.append(z)
with open(sys.argv[3],'w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=out[0]);writer.writeheader()
    writer.writerows({k:round(float(v),7) if isinstance(v,(float,np.floating)) else v for k,v in r.items()} for r in out)
print('Rows:',len(out),'; exact original option net values reproduced within 1e-6')
