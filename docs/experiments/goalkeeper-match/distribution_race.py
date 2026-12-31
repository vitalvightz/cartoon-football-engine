"""Use #137/#138 offline C++ reach diagnostic on recorded hand distributions.
No new gameplay. Change only player positions from perceived to actual at the last thought,
using identical actual early ground flight and causal measured velocities in both estimates.
"""
import json,numpy as np
from practice import pass_contact
from matches import ROOT
def local(v,k):return np.array([105,68])-v if k>=11 else v
if __name__=='__main__':
    rows=json.loads((ROOT/'LIVE_NOTES.json').read_text());out=[]
    for row in rows:
        if not row['label'].startswith('hand') or not row['notes']:continue
        e=row['event'];k=int(e['who']);t=float(e['t']);n=row['notes'][-1];op=n['options'][n['chosen']]
        summary=dict(seed=int(e['match']),t=t,label=row['label'],kind=int(e['kind']),expected=op[4],raw_gap=max(o[5] for o in n['options'])-op[5],recipient=int(e['to'])%11 if int(e['to'])>=0 else -1)
        contacts=[q for q in row['next_events'] if q['what'] in ('got','caught','blocked','saved','tackled','out','goal','offside')]
        first=contacts[0] if contacts else None
        summary['first']=first
        if int(e['kind'])!=2 or not first or first['t']-t<.4:
            summary['race']='loft/immediate contact/unresolved';out.append(summary);continue
        with np.load(ROOT/f'game-{e["match"]}.npz') as z:
            f=z['frames'];j=np.searchsorted(f['t'],n['frame_t']-1e-5);a=max(0,j-2);dt=f['t'][j]-f['t'][a]
            order=([*range(11,22),*range(11)] if k>=11 else list(range(22)))
            v=np.stack([(f[j]['x'][order]-f[a]['x'][order])/dt,(f[j]['y'][order]-f[a]['y'][order])/dt],axis=1)*(-1 if k>=11 else 1)
            j0=np.searchsorted(f['t'],t);j1=j0+3
            if j1>=len(f) or f['t'][j1]>=first['t'] or np.max(f['bz'][j0:j1+1])>1:
                summary['race']='insufficient early ground path';out.append(summary);continue
            p=local(np.array([f[j0]['bx'],f[j0]['by']]),k)
            w=local(np.array([f[j1]['bx'],f[j1]['by']]),k)
            vel=(w-p)/(f['t'][j1]-f['t'][j0])
            if np.linalg.norm(vel)<2:summary['race']='slow/unclear path';out.append(summary);continue
            # Evaluate at last-thought geometry; propagate both by same velocity to first-flight sample.
            dt2=f['t'][j0]-n['frame_t']
            for label in ('actual','seen'):
                pos=np.array(n[label])+v*dt2
                times=pass_contact.race(np.c_[pos,v],p,vel);times[0]=99
                summary[label]=[float(np.min(times[1:11])),float(np.min(times[11:]))]
                summary[label+'_who']=[int(np.argmin(times[1:11])+1),int(np.argmin(times[11:])+11)]
            summary['race']='valid'
            fidx=np.flatnonzero((f['t']>=t)&(f['t']<=first['t']))
            best=summary['actual_who'][0];dist=np.hypot(f['x'][fidx,order[best]]-f['bx'][fidx],f['y'][fidx,order[best]]-f['by'][fidx]);summary['best_mate_actual_min_distance']=float(dist.min()) if len(dist) else None
            if summary['recipient']>=0:
                rec=order[summary['recipient']];dist=np.hypot(f['x'][fidx,rec]-f['bx'][fidx],f['y'][fidx,rec]-f['by'][fidx]);summary['receiver_actual_min_distance']=float(dist.min()) if len(dist) else None
        out.append(summary)
    (ROOT/'DIST_RACE.json').write_text(json.dumps(out,separators=(',',':')))
    for r in out:print(r)
