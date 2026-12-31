"""Fresh frozen ordinary matches, same seed list and runtime. Existing lab/real functions."""
import sys,os,json,collections
from pathlib import Path
import numpy as np
from practice import lab,real
ROOT=Path(__file__).resolve().parent
TEAM=dict(level=75,formation='4-3-3',keeping=75)
FIRST=8940001; N=320
def lane(f,who):
    p=np.c_[f['x'],f['y']];b=np.array([f['bx'],f['by']]);team=who//11
    if team:p= [105,68]-p;b=[105,68]-b
    us=p[team*11+1:team*11+11];them=p[(1-team)*11:(2-team)*11]
    d=np.linalg.norm(us-b,axis=1);open_=real.open_way(b[None],us[None],them[None])[0][0]
    return int((open_&(d>=30)&(us[:,0]>b[0])).sum()),int((open_&(us[:,0]>b[0])).sum())
def match(seed,folder):
    a=lab.side(**TEAM);F,T,E,c=lab.play(a,a,120,seed,sees_all=False)
    f=np.frombuffer(F,dtype=lab.Frame).copy();e=np.frombuffer(E,dtype=lab.Event).copy()
    np.savez_compressed(folder/f'game-{seed}.npz',frames=f,events=e)
    out=[];events=list(E);thoughts=list(T);cnt=collections.Counter()
    for v in events:
        if v.t<=15:continue
        cnt['shot']+=v.what==1 and v.kind==5;cnt['goal']+=v.what==8;cnt['pass']+=v.what==1 and v.kind in (2,3);cnt['tackle']+=v.what==4;cnt['clear']+=v.what==1 and v.kind in (2,3) and v.to<0;cnt['offside']+=v.what==11
        cnt['hand_expiry']+=v.what==10 and v.kind==1 and v.to==1
    for j,g in enumerate(events):
        if g.what!=7 or g.t<=15:continue
        who=g.who;team=who//11; sign=1-2*team
        stop=next(((i,v) for i,v in enumerate(events[j+1:],j+1) if (v.what==1 and v.who==who) or v.what in (8,10,11)),None)
        if not stop or stop[1].what!=1:
            out.append(dict(catch=g.t,keeper=who,release=None,outcome='censored' if stop is None else 'restart',expiry=bool(stop and stop[1].what==10 and stop[1].kind==1),waits=0));continue
        i,v=stop
        control=None
        for x in events[i+1:]:
            if x.t>v.t+5 or x.what in (1,8,9,10,11):break
            if x.what in (2,7):control=x;break
        own=control is not None and control.who//11==team
        outcome='unresolved' if control is None else 'own' if own else 'opponent'
        later=events[i+1:];shot_after=bool(control and not own and any(x.what==1 and x.kind==5 and x.who//11!=team and control.t<x.t<=control.t+10 for x in later))
        ti=lambda t:max(0,min(len(f)-1,int(np.searchsorted(f['t'],t,side='right')-1)))
        j0=ti(min(g.t+1.5,v.t));j1=ti(v.t-1e-5);j10=ti(g.t+10)
        before=lane(f[j0],who);after=lane(f[j1],who);dist=float(np.hypot(v.tx-v.x,v.ty-v.y));waits=[t for t in thoughts if t.who==who and t.holder==0 and g.t<=t.t<v.t and t.chose.kind==4]
        out.append(dict(catch=float(g.t),keeper=who,release=float(v.t),duration=float(v.t-g.t),waits=len(waits),expiry=False,outcome=outcome,kind=int(v.kind),receiver=int(v.to),distance=dist,aim_progress=float(sign*(v.tx-v.x)),control_progress=float(sign*(control.x-v.x)) if own else None,early_long=before[0],late_long=after[0],early_forward=before[1],late_forward=after[1],long_lane_lost=bool(before[0] and not after[0]),progress10=float(sign*(f[j10]['bx']-g.x)) if g.t+10<120 else None,shot_after_loss=shot_after,shot10=bool(g.t+10<120 and any(x.what==1 and x.kind==5 and x.who//11==team and g.t<x.t<=g.t+10 for x in events[j+1:]))))
    return dict(seed=seed,catches=out,team=dict(cnt))
if __name__=='__main__':
 folder=ROOT/sys.argv[1];folder.mkdir(exist_ok=True);lab.lib()
 # modest workers inherited from lab.many, chunks conserve useful checkpoints
 for first in range(FIRST,FIRST+N,40):
    rows=lab.many([(match,s,folder) for s in range(first,first+40)])
    (folder/f'rows-{first}.json').write_text(json.dumps(rows,separators=(',',':'),allow_nan=False));print(sys.argv[1],first+39,'done',flush=True)
