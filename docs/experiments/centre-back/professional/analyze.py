"""Matched seed-block summaries; descriptive geometry, not a tuning target."""
from pathlib import Path
import json,sys
from collections import Counter
import numpy as np
from practice import lab,real
ROOT=Path(__file__).resolve().parent
def rows(folder):
 for p in sorted(folder.glob('game-*.npz')):
  with np.load(p) as z:
   f=z['frames']; E=z['events']; d=Counter()
   t=f[::2];P=np.stack([np.stack([t['x'][:,:11],t['x'][:,11:]],1),np.stack([t['y'][:,:11],t['y'][:,11:]],1)],-1)
   B=np.c_[t['bx'],t['by'],t['bz']];has=t['side'];live=(has>=0)&(t['t']>15)&(np.linalg.norm(np.diff(B[:,:2],axis=0,append=np.nan),axis=1)*5>=.05)
   d['live']=live.sum()/300
   for s in (0,1):
    Q,b=real.mine(P,B,s);carrier=real.carrier(P,B,has,1-s); us=Q[:,0];them=Q[:,1]
    # Only opponent controlled ground possession. Descriptive pass-lane proxy from existing real.py.
    ok=live&(carrier>0)&(b[:,0]<=30)&(b[:,2]<1)
    ids=np.flatnonzero(ok)[::5]
    if len(ids):
     a=b[ids,:2];m=them[ids];m[:,0]=900;m[np.arange(len(ids)),carrier[ids]]=900
     open_,dist=real.open_way(a,m,us[ids]);eligible=(dist>4)&(dist<=20)&(m[...,0]<=30)
     d['danger_samples']+=len(ids);d['eligible_routes']+=int(eligible.sum());d['open_routes']+=int((eligible&open_).sum())
     d['cb_goal_side']+=int((us[ids,2:4,0]<a[:,None,0]).sum());d['cb_mag']+=float(np.linalg.norm(us[ids,2:4]-a[:,None],axis=-1).sum())
   for i,e in enumerate(E):
    if e['t']<=15:continue
    what=int(e['what']);kind=int(e['kind']);who=int(e['who']);side=who//11
    d['goals']+=what==8;d['shots']+=what==1 and kind==5;d['tackles']+=what==4;d['offside']+=what==11
    if what==1 and kind in (2,3) and e['to']<0:d['clearances']+=1
    if what==1 and kind in (2,3) and e['to']>=0:
     d['passes']+=1
     rec=next((v for v in E[i+1:] if v['t']<=e['t']+5 and v['what'] in (2,4,7,8,10,11)),None)
     own=bool(rec is not None and rec['what'] in (2,7) and rec['who']//11==side)
     d['pass_retained']+=own
     if own:d['pass_progress']+=(float(rec['x'])-float(e['x']))*(1-2*side)
     if kind==2 and e['to']>=0:
      launch_depth=105-e['x'] if side==0 else e['x']; dest_depth=105-e['tx'] if side==0 else e['tx']
      if launch_depth<=45 and dest_depth<=30 and np.hypot(e['tx']-e['x'],e['ty']-e['y'])<=22:
       d['threat_pass']+=1;d['threat_received']+=own
       if own and rec['t']<=115:
        d['threat_followup']+=1
        d['threat_shot']+=any(x['what']==1 and x['kind']==5 and x['who']//11==side and rec['t']<x['t']<=rec['t']+5 for x in E[i+1:])
       elif own:d['right_censored']+=1
   yield dict(seed=int(p.stem.split('-')[1]),**d)
def CI(a,b):
 dif=np.asarray(b)-np.asarray(a); rng=np.random.default_rng(20261231); sample=dif[rng.integers(len(dif),size=(2000,len(dif)))].mean(1)
 return [float(np.mean(a)),float(np.mean(b)),float(dif.mean()),*map(float,np.quantile(sample,[.025,.975]))]
def ratio(a,b,n,d):
 A=np.array([[r.get(n,0),r.get(d,0)] for r in a]);B=np.array([[r.get(n,0),r.get(d,0)] for r in b]);rng=np.random.default_rng(20261231);idx=rng.integers(len(A),size=(2000,len(A)));P=A[idx].sum(1);Q=B[idx].sum(1);R=Q[:,0]/Q[:,1]-P[:,0]/P[:,1];x=A.sum(0);y=B.sum(0);return [x.tolist(),y.tolist(),float(x[0]/x[1]),float(y[0]/y[1]),*map(float,np.quantile(R,[.025,.975]))]
def learning():
 A=json.loads((ROOT/'base-learning.json').read_text());B=json.loads((ROOT/'candidate-learning.json').read_text());out=[]
 for a,b in zip(A,B):
  assert (a['seed'],a['spell'],a['cut'],a['slot'])==(b['seed'],b['spell'],b['cut'],b['slot'])
  j=a['arrival'];k=a['slot'];n=min(len(a['ours']),len(b['ours']))
  if j>=n:continue
  ball=np.array(a['ball']);rec=ball[j,:2];r=np.array(a['real']);x=np.array(a['ours']);y=np.array(b['ours'])
  # distance to receiving threat and lateral/goal-side relation at reception; no claim nearer is always superior
  out.append(dict(seed=a['seed'],arrival=j,dist=[float(np.linalg.norm(w[j]-rec)) for w in (r,x,y)],goal_side=[bool(w[j,0]<rec[0]) for w in (r,x,y)],path_error=[float(np.linalg.norm(w[:n]-r[:n],axis=1).mean()) for w in (x,y)],changed=float(np.linalg.norm(x[:n]-y[:n],axis=1).max())))
 return out
if __name__=='__main__':
 a=list(rows(ROOT/'base'));b=list(rows(ROOT/'candidate'));assert [r['seed'] for r in a]==[r['seed'] for r in b] and len(a)==320
 metrics={k:CI([r.get(k,0) for r in a],[r.get(k,0) for r in b]) for k in ['live','shots','goals','passes','tackles','offside','clearances','threat_pass','threat_received','threat_shot']}
 for n,d in [('pass_retained','passes'),('pass_progress','pass_retained'),('threat_received','threat_pass'),('threat_shot','threat_followup'),('open_routes','eligible_routes'),('cb_goal_side','danger_samples')]:metrics[n+'/'+d]=ratio(a,b,n,d)
 l=learning();out=dict(metrics=metrics,learning=l,base=a,candidate=b);(ROOT/'SUMMARY.json').write_text(json.dumps(out,separators=(',',':')))
 print(json.dumps(metrics,indent=2));print('learning',len(l),'changed',sum(x['changed']>.01 for x in l),'mean distance',np.mean([x['dist'] for x in l],axis=0),'goal side',np.mean([x['goal_side'] for x in l],axis=0),'mean path error',np.mean([x['path_error'] for x in l],axis=0))
