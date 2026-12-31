"""New read-only motion proxy on the previously selected tracks and 320 saved games."""
import csv,json,collections
import numpy as np
from matches import ROOT,FIRST
from practice import lab
def tracks():
    data={(r['mode'],r['lo'],r['spell'],r['cut']):r for r in json.loads((ROOT/'REPLAYS.json').read_text())}
    rows=[]
    for q in json.loads((ROOT/'CONTEXT_VALUES.json').read_text()):
        r=data['off',q['lo'],q['spell'],q['cut']];i=round(q['t']*5)
        a,b=np.array(r['ours']),np.array(r['real'])
        assert np.max(np.abs(a[i]-q['ours']))<.002 and np.max(np.abs(b[i]-q['real']))<.002
        aa=(a[i]-a[i-2])*2.5;bb=(b[i]-b[i-2])*2.5
        # mean displacement, not readiness; no future positions used.
        rows.append(dict(spell=q['spell'],cut=q['cut'],lo=q['lo'],t=q['t'],cover=q['cover'],line=q['line'],end_residual=q['end_residual'],ball_x=q['ball'][0],ball_y=q['ball'][1],practice_x=a[i,0],practice_y=a[i,1],real_x=b[i,0],real_y=b[i,1],practice_vx=aa[0],practice_vy=aa[1],real_vx=bb[0],real_vy=bb[1],practice_speed=np.linalg.norm(aa),real_speed=np.linalg.norm(bb),shot_both_omitted=int(max(q['a'][1],q['c'][1])<=.01),practice_shot=q['a'][1],real_shot=q['c'][1]))
    return rows
def shots():
    rows=[]
    for seed in range(FIRST,FIRST+320):
        with np.load(ROOT/f'game-{seed}.npz') as z:
            F,E=z['frames'],z['events'];times=F['t']
            for j,e in enumerate(E):
                if e['t']<=15 or e['what']!=1 or e['kind']!=5 or e['who']<0:continue
                who=int(e['who']);side=who//11;k=(1-side)*11;t=float(e['t'])
                i=np.searchsorted(times,t,side='left')-1;p=np.searchsorted(times,t-.4,side='right')-1
                if p<0 or i<=p:continue
                x,y=float(e['x']),float(e['y']);sgn=1 if side==1 else -1
                x=x if side==1 else 105-x;y=y if side==1 else 68-y
                g=np.array([F[i]['x'][k],F[i]['y'][k]],float);old=np.array([F[p]['x'][k],F[p]['y'][k]],float)
                if side==0:g=np.array([105,68])-g;old=np.array([105,68])-old
                v=(g-old)/(float(times[i])-float(times[p]))
                dx=F[i]['x'][k+1:k+11] if side==1 else 105-F[i]['x'][k+1:k+11]
                cover=int((dx<x).sum())
                nxt=next((c for c in E[j+1:] if c['t']<=t+3 and c['what'] in (1,2,4,6,7,8,9,10,11,12)),None)
                out='other'
                if nxt is not None:
                    typ=lab.EVENTS[int(nxt['what'])]
                    if typ=='goal':out='goal'
                    elif typ in ('saved','caught') and int(nxt['who'])==k:out='saved'
                rows.append(dict(seed=seed,t=t,origin_x=x,origin_y=y,range=np.hypot(x,y-34),cover=cover,keeper_x=g[0],keeper_y=g[1],vx=v[0],vy=v[1],speed=np.linalg.norm(v),outcome=out))
    return rows
def save(name,rows):
    with (ROOT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':
    a=tracks();b=shots();save('PURPOSE_TRACKS.csv',a);save('PURPOSE_SHOTS.csv',b);print(len(a),len(b))
