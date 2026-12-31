"""Compact per-case evidence extracted from saved exact notes, not new simulations."""
import csv,json
import numpy as np
from matches import ROOT
def write(name,r):
    with open(ROOT/name,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for x in r for k in x)));w.writeheader();w.writerows(r)
R=json.loads((ROOT/'TRACKED_NOTES.json').read_text());out=[]
for r in R:
    for n in r['notes']:
        a=np.array(n['actual']);p=np.array(n['seen']);o=n['options'][n['chosen']];z=min(n['options'],key=lambda x:np.linalg.norm(np.array(x[2:4])-n['real_future']))
        out.append(dict(mode=r['mode'],spell=r['spell'],cut=r['cut'],seed=r['seed'],label=r['label'],t=n['t'],actual_holder=n['actual_holder'],perceived_holder=n['holder'],ball_error=np.linalg.norm(np.array(n['ball'])-n['actual_ball']),other_player_mean_error=np.linalg.norm(a[1:]-p[1:],axis=1).mean(),actual_x=a[0,0],actual_y=a[0,1],real_x=n['real_keeper'][0],real_y=n['real_keeper'][1],ref_x=n['reference'][0],ref_y=n['reference'][1],chosen_x=o[2],chosen_y=o[3],chosen_raw=o[5],chosen_gain=o[6],chosen_price=o[7],chosen_effort=o[8],candidate_x=z[2],candidate_y=z[3],candidate_raw=z[5],candidate_gain=z[6],candidate_price=z[7],candidate_effort=z[8],future_holder=n['future_holder'],future_weight=n['future_weight']))
write('TRACKED_SUMMARY.csv',out)
R=json.loads((ROOT/'LIVE_NOTES.json').read_text());out=[]
for r in R:
    e=r['event']
    for n in r['notes']:
        a=np.array(n['actual']);p=np.array(n['seen']);o=n['options'][n['chosen']]
        first=next((q for q in r['next_events'] if q['what'] in ('got','caught','blocked','saved','tackled','out','goal','offside')),None)
        out.append(dict(label=r['label'],seed=e['match'],release=e['t'],t=n['t'],frame_t=n['frame_t'],actual_holder=n['actual_holder'],perceived_holder=n['holder'],ball_error=np.linalg.norm(np.array(n['ball'])-n['seen_ball']),other_player_mean_error=np.linalg.norm(a[1:]-p[1:],axis=1).mean(),keeper_x=a[0,0],keeper_y=a[0,1],expected=o[4],raw=o[5],raw_gap=max(x[5] for x in n['options'])-o[5],chosen_kind=o[0],chosen_who=o[1],chosen_x=o[2],chosen_y=o[3],future_holder=n['future_holder'],future_weight=n['future_weight'],first_event=first['what'] if first else '',first_who=first['who'] if first else '',first_t=first['t'] if first else ''))
write('LIVE_SUMMARY.csv',out)
