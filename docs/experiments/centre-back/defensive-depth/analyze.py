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
    # Match contexts, not runtime targets: same line-gap definition (#132).
    for label,mask in [('near',live&(carrier>0)&(b[:,0]<=30)&(b[:,2]<1)),('mid',live&(carrier>0)&(b[:,0]>=40)&(b[:,0]<=65)&(b[:,2]<1))]:
     ids=np.flatnonzero(mask)[::5]
     if not len(ids):continue
     order=np.argsort(us[ids,1:,0],axis=1); deepest=order[:,0]+1
     x=np.sort(us[ids,1:,0],axis=1);gap=x[:,1]-x[:,0]
     d[label+'_frames']+=len(ids);d[label+'_gap_sum']+=float(gap.sum())
     d[label+'_isolated_cb']+=int(((gap>3)&np.isin(deepest,[2,3])).sum())
     d[label+'_line_sum']+=float(x[:,1].sum())
     # Opponent would be legal now only because of isolated deepest CB (plus ball/half and keeper).
     # Exact onsides are at pass release; this is a visible geometric opportunity proxy.
     u=us[ids,:,0];second=np.sort(u,axis=1)[:,1]
     without=u.copy();without[np.arange(len(ids)),deepest]=999
     other=np.sort(without,axis=1)[:,1]
     legal=np.minimum(np.minimum(second,b[ids,0]),52.5)
     no_cb=np.minimum(np.minimum(other,b[ids,0]),52.5)
     recv=them[ids,:,0];recv[np.arange(len(ids)),carrier[ids]]=999;recv[:,0]=999
     count=((recv>=legal[:,None])&(recv<no_cb[:,None])).sum(1)
     d[label+'_enabled_runners']+=int((count*np.isin(deepest,[2,3])).sum())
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
      # Use nearest prior recorded 10Hz frame only as a geometric release proxy.
      # Rule events remain authoritative for actual offsides.
      idx=max(0,min(len(f)-1,int(np.searchsorted(f['t'],e['t'],side='right')-1)))
      if 0<=e['to']<22 and e['to']//11==side:
       back=1-side; sign=1 if back==0 else -1
       bx=float(f['bx'][idx])
       # Index the actual frame: side in local defending coordinates.
       u=f['x'][idx,back*11:(back+1)*11].astype(float);a=float(f['x'][idx,e['to']])
       if back:u=105-u;a=105-a;bx=105-bx
       if bx<40:
        deepest=int(np.argmin(u[1:])+1);actual=min(np.sort(u)[1],bx,52.5)
        z=u.copy();z[deepest]=999;other=min(np.sort(z)[1],bx,52.5)
        d['release_depth_pass']+=1
        if deepest in (2,3) and actual<=a<other:
         d['release_enabled']+=1;d['release_enabled_received']+=own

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
  assert (a['seed'],a['attack'],a['cut'],a['slot'])==(b['seed'],b['attack'],b['cut'],b['slot'])
  k=a['slot'];r=np.array(a['us']);x=np.array(a['single']);y=np.array(b['single']);f=np.array(a['full']);g=np.array(b['full']);n=min(map(len,(r,x,y,f,g)))
  def metric(w):
   order=np.sort(w[n-1,1:,0]);initial=np.sort(w[0,1:,0])
   return [float(w[n-1,k,0]-w[0,k,0]),float(order[1]-initial[1]),float(order[1]-order[0]),bool(order[1]-order[0]>3)]
  out.append(dict(seed=a['seed'],mode=a['mode'],slot=k,metrics=[metric(w) for w in (r,x,y,f,g)],changed=float(np.linalg.norm(x[:n,k]-y[:n,k],axis=1).max())))
 return out
if __name__=='__main__':
 a=list(rows(ROOT/'base'));b=list(rows(ROOT/'candidate'));assert [r['seed'] for r in a]==[r['seed'] for r in b] and len(a)==320
 metrics={k:CI([r.get(k,0) for r in a],[r.get(k,0) for r in b]) for k in ['live','shots','goals','passes','tackles','offside','clearances','threat_pass','threat_received','threat_shot','release_depth_pass','release_enabled','release_enabled_received']}
 for n,d in [('pass_retained','passes'),('pass_progress','pass_retained'),('threat_received','threat_pass'),('threat_shot','threat_followup'),('open_routes','eligible_routes'),('cb_goal_side','danger_samples')]:metrics[n+'/'+d]=ratio(a,b,n,d)
 for label in ['near','mid']:
  for n,d in [(label+'_gap_sum',label+'_frames'),(label+'_isolated_cb',label+'_frames'),(label+'_line_sum',label+'_frames'),(label+'_enabled_runners',label+'_frames')]:metrics[n+'/'+d]=ratio(a,b,n,d)
 l=learning();out=dict(metrics=metrics,learning=l,base=a,candidate=b);(ROOT/'SUMMARY.json').write_text(json.dumps(out,separators=(',',':')))
 print(json.dumps(metrics,indent=2));print('learning',len(l),'changed',sum(x['changed']>.01 for x in l))
 for mode in ('runner','away','near'):
  z=[x['metrics'] for x in l if x['mode']==mode];print(mode,len(z),np.mean(z,axis=0).tolist() if z else [])
