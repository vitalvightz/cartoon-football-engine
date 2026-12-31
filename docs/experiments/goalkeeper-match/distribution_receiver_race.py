"""At the first actual loose-ball thought, check whether the initial reachable race still exists.
No simulation, exact recorded frames, same existing pass_contact.race; no private intention."""
import json,numpy as np
from practice import pass_contact,lab
from matches import ROOT
from live_notes import local
def one(q):
    a=q['row'];g=a['ground_race'];k=a['keeper'];rec=a['recipient'];t=a['t']
    if a['kind']!=2 or not g or g['mate']>=g['opponent'] or rec<0:return None
    r=next((z for z in q['receiver_notes'] if z['relative']>=0 and z['holder']==-1),None)
    if r is None:return None
    row=dict(seed=a['seed'],t=t,hand=a['hand'],label=q['label'],recipient=rec,initial_mate=g['mate'],initial_opp=g['opponent'],initial_mate_id=g['mate_id'],receiver_thought=r,actual_race=None)
    with np.load(ROOT/f'game-{a["seed"]}.npz') as z:f=z['frames']
    # Last frame not later than thought, first two following samples reveal actual early flight only.
    j=int(np.searchsorted(f['t'],r['t'],side='right')-1);j1=j+2;prev=max(0,j-2)
    if j1>=len(f) or f[j1]['t']>=a['first']['t'] or f[j]['t']<t or np.max(f['bz'][j:j1+1])>1:return row
    order=([*range(11,22),*range(11)] if k>=11 else list(range(22)))
    p=np.c_[f[j]['x'][order],f[j]['y'][order]].astype(float);old=np.c_[f[prev]['x'][order],f[prev]['y'][order]].astype(float)
    v=(p-old)/float(f[j]['t']-f[prev]['t'])
    if k>=11:p=[105,68]-p;v=-v
    b=np.array(local(float(f[j]['bx']),float(f[j]['by']),k));b1=np.array(local(float(f[j1]['bx']),float(f[j1]['by']),k))
    vel=(b1-b)/float(f[j1]['t']-f[j]['t'])
    if np.linalg.norm(vel)<2:return row
    times=pass_contact.race(np.c_[p,v],b,vel);times[0]=99
    row['actual_race']=dict(mate=float(np.min(times[1:11])),opponent=float(np.min(times[11:])),mate_id=order[int(np.argmin(times[1:11])+1)],receiver=float(times[order.index(rec)]),frame_t=float(f[j]['t']))
    return row
if __name__=='__main__':
    lab.lib();r=[one(q) for q in json.loads((ROOT/'DISTRIBUTION_TRACE.json').read_text())];r=[x for x in r if x]
    (ROOT/'DISTRIBUTION_RECEIVER_RACE.json').write_text(json.dumps(r,separators=(',',':'),allow_nan=False));print('rows',len(r))
