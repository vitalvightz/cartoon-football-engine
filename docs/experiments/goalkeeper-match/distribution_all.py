"""Recorded delivery chronology and physical geometry, no new gameplay."""
import csv,json,collections
import numpy as np
from matches import ROOT,FIRST
from practice import lab,pass_contact
from live_notes import local
TERMINAL=(1,2,4,6,7,8,9,10,11,12)
def asrow(v):
    return dict(t=float(v['t']),what=lab.EVENTS[v['what']],who=int(v['who']),to=int(v['to']),kind=int(v['kind']),x=float(v['x']),y=float(v['y']))
def one(seed):
    with np.load(ROOT/f'game-{seed}.npz') as z:
        f,e=z['frames'],z['events'];out=[]
        for i,q in enumerate(e):
            if q['t']<=15 or q['what']!=1 or q['who']<0 or q['who']%11!=0 or q['kind'] not in (2,3):continue
            k=int(q['who']);t=float(q['t']);rec=int(q['to']);team=k//11
            prev=[v for v in e[:i] if v['who']==k and v['what'] in (1,7)]
            hands=bool(prev and prev[-1]['what']==7 and not any(v['what'] in (8,10,11) for v in e[:i] if v['t']>prev[-1]['t']))
            # Original measure outcome; audit separately first actual contact/control (don't promote a tackle/deflection to control).
            orig=next((v for v in e[i+1:] if v['t']<=t+5 and v['what'] in (2,4,7,8,10,11)),None)
            outcome='unresolved' if orig is None else 'own' if orig['what'] in (2,7) and orig['who']//11==team else 'opponent' if orig['what'] in (2,4,7) and orig['who']//11!=team else 'stopped/other'
            after=[v for v in e[i+1:] if v['t']<=t+5]
            first=next((v for v in after if v['what'] in TERMINAL),None)
            control=None
            for v in after:
                if v['what'] in (1,8,9,10,11):break
                if v['what'] in (2,7):control=v;break
            strict='unresolved' if control is None else ('own' if control['who']//11==team else 'opponent')
            j=int(np.searchsorted(f['t'],t,side='left'))-1;assert j>=2
            p=np.array(local(float(q['x']),float(q['y']),k));target=np.array(local(float(q['tx']),float(q['ty']),k));direction=target-p;length=float(np.linalg.norm(direction));direction/=max(length,1e-6)
            order=([*range(11,22),*range(11)] if k>=11 else list(range(22)))
            a=np.c_[f[j]['x'][order],f[j]['y'][order]].astype(float);b=np.c_[f[j-2]['x'][order],f[j-2]['y'][order]].astype(float)
            v=(a-b)/(float(f[j]['t']-f[j-2]['t']))
            if k>=11:a=[105,68]-a;v=-v
            pressure=float(np.min(np.linalg.norm(a[11:]-p,axis=1)))
            row=dict(seed=seed,t=t,keeper=k,kind=int(q['kind']),recipient=rec,hand=hands,original=outcome,control=strict,first=asrow(first) if first is not None else None,first_control=asrow(control) if control is not None else None,origin=p.tolist(),target=target.tolist(),length=length,progress=float(target[0]-p[0]),pressure=pressure,held=float(t-prev[-1]['t']) if hands else None,ground_race=None)
            j0=int(np.searchsorted(f['t'],t,side='left'));j1=j0+3;limit=float(first['t']) if first is not None else t+5
            idx=np.flatnonzero((f['t']>=t)&(f['t']<=limit))
            if len(idx) and rec>=0:row['recipient_min']=float(np.min(np.hypot(f['x'][idx,rec]-f['bx'][idx],f['y'][idx,rec]-f['by'][idx])))
            if first is not None:
                hit=np.array(local(float(first['x']),float(first['y']),k));d=hit-p
                row.update(first_along=float(d@direction),first_lateral=float(abs(direction[0]*d[1]-direction[1]*d[0])),first_time=limit-t)
            if q['kind']==2 and j1<len(f) and f[j1]['t']<limit and np.max(f['bz'][j0:j1+1])<=1:
                z0=np.array(local(float(f[j0]['bx']),float(f[j0]['by']),k));z1=np.array(local(float(f[j1]['bx']),float(f[j1]['by']),k));vel=(z1-z0)/float(f[j1]['t']-f[j0]['t'])
                if np.linalg.norm(vel)>=2:
                    row['flight_speed']=float(np.linalg.norm(vel));row['flight_angle_error_deg']=float(np.degrees(np.arctan2(abs(direction[0]*vel[1]-direction[1]*vel[0]),direction@vel)))
                    times=pass_contact.race(np.c_[a+v*(float(f[j0]['t'])-float(f[j]['t'])),v],z0,vel);times[0]=99
                    row['ground_race']=dict(mate=float(np.min(times[1:11])),opponent=float(np.min(times[11:])),mate_id=order[int(np.argmin(times[1:11])+1)],opponent_id=order[int(np.argmin(times[11:])+11)],receiver=float(times[order.index(rec)]) if rec in order else None)
            out.append(row)
    return out
if __name__=='__main__':
    lab.lib();rows=[r for s in range(FIRST,FIRST+320) for r in one(s)]
    (ROOT/'DISTRIBUTION_ALL.json').write_text(json.dumps(rows,separators=(',',':'),allow_nan=False));print('all actual named or space deliveries',len(rows))
