"""Screen complete source/actual independent shadow traces. Counts are evidence signals, not causal verdicts."""
import json,gzip,glob,numpy as np,ctypes as C,math
from pathlib import Path
from collections import Counter
from practice import lab
L=lab.lib();L.pitch_forecast_body.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p,C.c_double,C.c_double,C.c_double,C.c_void_p,C.c_double,C.c_int]
def preview(n,opt,dt):
 p=(C.c_double*4)(*n['actual'][n['who']]);fa=C.c_double(n['facing']);lim=lab.Limits(*n['physical']);watch=(C.c_double*2)(*n['ball']);N=round(dt*120)
 if N<1:return list(p)
 L.pitch_forecast_body(p,C.byref(fa),C.byref(lim),opt[2],opt[3],lim.top*opt[4],watch,dt/N,N)
 return list(p)
def runs(mask,holders):
 out=[];a=None
 for i,ok in enumerate(mask):
  if not ok or (a is not None and holders[i]!=holders[i-1]):
   if a is not None and i-a>=4:out.append((a,i,int(holders[a])))
   a=None
  if ok and a is None:a=i
 if a is not None and len(mask)-a>=4:out.append((a,len(mask),int(holders[a])))
 return out
def screen(q,anchors=None):
 r=q['meta'];m=q['real'];u=np.array(m['us']);v=np.array(m['them']);b=np.array(m['ball']);h=np.array(m['holders']);ob=np.array(m['observed_home']);ov=np.array(m['observed_away']);phase=np.array(m['phase']);live=np.array(m['live']);t=np.arange(len(h))/5;tr=r['turn_t'];turn=int(round(tr*5));V=np.gradient(u,0.2,axis=0);A=np.gradient(v,0.2,axis=0);ix=np.arange(len(h));valid=(h>=1)&(h<11)&(phase==1)&live&(t>=tr)&(b[:,0]<=50);actor=np.clip(h,0,10);C0=v[ix,actor];out=[]
 for sh in q['shadows']:
  k=sh['who'];p=u[:,k];sx=np.array(sh['x']);sy=np.array(sh['y']);fi=np.array([int(np.argmin(np.abs(np.array(sh['t'])-ti))) for ti in t]);sxy=np.c_[sx[fi,k],sy[fi,k]]
  # Source direct observation; German finite tracked values, SkillCorner explicit seen flags.
  vis=ob[:,r['cb_slots']].all(1)&ov[ix,actor];relevant=valid&vis&(np.linalg.norm(p-C0,axis=1)<=15)
  PG=C0[:,0]-p[:,0]; SG=C0[:,0]-sxy[:,0];delta=sxy[:,0]-p[:,0]
  neg=runs(relevant&(PG>=.5)&(SG<=0)&(delta>=1),h)
  pos=runs(relevant&(SG>=.5)&(PG<=0)&(delta<=-1),h)
  row=dict(id=r['id'],group=r['group'],who=k,role=r['our_pos'][k],turn=tr,relevant_samples=int(relevant.sum()),relevant_t=float(relevant.sum()/5),adverse=[list(z)for z in neg],positive=[list(z)for z in pos],start_gap=float(delta[0]),turn_gap=float(delta[turn]),t15=float(delta[min(len(delta)-1,turn+15)]),signals=[],limitations=[])
  if not neg:
   if anchors is None or k not in anchors:out.append(row);continue
   e,c=anchors[k];z=e+1
  else:e,z,c=neg[0]
  te=t[e];ca=11+c;row.update(first_exposure=float(te),actor=c,pro_goal_side=float(PG[e]),shadow_goal_side=float(SG[e]),depth_gap=float(delta[e]),exposure_duration=float((z-e)/5),source_actor_at_loss=v[turn,c].tolist(),shadow_at_loss=sxy[turn].tolist(),pro_at_loss=p[turn].tolist(),source_actor_vx=float(A[e,c,0]),pro_vx=float(V[e,k,0]))
  notes=sh['notes'];flags=[];other=next(x for x in r['cb_slots'] if x!=k)
  for ni,n in enumerate(notes):
   nt=n['t'];j=min(len(t)-1,int(round(nt*5)))
   if nt>te+.001:break
   # Evaluate only proximity to relevant eventual actor identifiable in source trajectory.
   if np.linalg.norm(p[j]-v[j,c])>20 or not (ob[j,k] and ob[j,other] and ov[j,c]):continue
   if nt<tr and nt<tr-3:continue # prior rest-defence setup may be earlier; compare start/loss separately
   me=np.array(n['actual'][k]);actual=np.array(n['actual'][ca]);seen=np.array(n['seen'][ca]);mem=np.array(n['memory'][ca][:4]);age=n['age'][ca];unc=n['unsure'][ca];loss_error=float(np.linalg.norm(actual[:2]-seen));vel_error=float(mem[2]-actual[2]);
   # Relevant future carrier selected in hindsight only; actual perceived cue used as recorded.
   chosen=n['chosen'];prvx=float(V[j,k,0]);svx=float(me[2]);carrier_vx=float(A[j,c,0])
   rec=prvx< -1.5 and svx-prvx>=1.5
   toward=chosen[0]==0 and chosen[2]<me[0]-.5
   base=dict(t=nt,pro=p[j].tolist(),source_actor=v[j,c].tolist(),source_actor_vx=carrier_vx,self_actual=me.tolist(),pro_vx=prvx,seen=seen.tolist(),actual_actor=actual.tolist(),memory=mem.tolist(),pos_error=loss_error,velocity_error=vel_error,age=age,unc=unc,sight=n['sight'][ca],ball_age=n['ball_age'],ball=n['ball'],perceived_holder=n['perceived_holder'],chosen=chosen,forecast_actor=[n['forecast'][ca],n['forecast'][22+ca]],forecast_self=[n['forecast'][k],n['forecast'][22+k]],kept=n['kept'],doubt=n['doubt'],sure=n['sure'],place=n['place'],facing=n['facing'],physical=n['physical'],previous=n['previous'])
   # Staleness materially misrepresents the runner (especially newly accelerating).
   if age>=.5 and (loss_error>=2 or vel_error>=2) and (rec or not toward or chosen[4]<=.6):
    flags.append(dict(base,kind='scanning'))
   # Pre-turn anticipation only with known usable near-term evidence, not depth difference alone.
   if nt<tr and rec and carrier_vx<-1 and loss_error<2 and abs(vel_error)<2 and (not toward or chosen[4]<=.6):
    flags.append(dict(base,kind='anticipation'))
   if nt<tr or not rec or chosen[0]!=0:continue
   # One existing alternative for each hypothesis, using actual body stepping and fixed current observed watch.
   # Compare attainable progress before next actual scheduled choice; no per-candidate simulation in production.
   dt=min(.9,max(.1,notes[ni+1]['t']-nt if ni+1<len(notes) else .4));p0=preview(n,chosen,dt)
   qdir=np.array(chosen[2:4])-me[:2];qn=np.linalg.norm(qdir)
   if toward and qn>.1 and chosen[4]<=.61:
    def viable(q):
     a=np.array(q[2:4])-me[:2];return q[0]==0 and q[2]<me[0]-.5 and q[4]>chosen[4]+.05 and np.linalg.norm(a)>.1 and np.dot(a,qdir)/(np.linalg.norm(a)*qn)>.5
    alt=[o for o in n['options'] if viable(o)]
    if alt:
     q1=max(alt,key=lambda o:o[5]);p1=preview(n,q1,dt);extra=p0[0]-p1[0]
     if extra>=.15:flags.append(dict(base,kind='urgency',alternative=q1,body_chosen=p0,body_alternative=p1,body_extra=extra,dt=dt,same_target=bool(np.linalg.norm(np.array(chosen[2:4])-q1[2:4])<.1)))
   if n['kept']:
    # Better raw option that provides extra physically attainable goal-side progress.
    alt=[o for o in n['options'] if o[0]==0 and o[2]<me[0]-.5 and o[5]>chosen[5]+1e-6]
    if alt:
     q1=max(alt,key=lambda o:o[5]);p1=preview(n,q1,dt);extra=p0[0]-p1[0]
     if extra>=.15:flags.append(dict(base,kind='reconsideration',alternative=q1,body_chosen=p0,body_alternative=p1,body_extra=extra,dt=dt,raw_advantage=q1[5]-chosen[5]))
   if toward and chosen[4]>=.85 and p0[0]>(me[0]+prvx*dt)+.15:
    flags.append(dict(base,kind='physical_limit_signal',body_chosen=p0,dt=dt))
  flags.sort(key=lambda a:(a['t'],a['kind']))
  row['signals']=flags
  row['first_signals']=[k for k in sorted({z['kind']for z in flags if flags and z['t']-flags[0]['t']<=.5})]
  row['depth_prior']=('shadow_deeper' if row['turn_gap']<=-1 else 'shadow_shallower' if row['turn_gap']>=1 else 'similar')
  out.append(row)
 return out
def main():
 R=[]
 for p in sorted(Path('traces').glob('*.json.gz')):
  q=json.loads(gzip.decompress(p.read_bytes()));R+=screen(q)
 Path('screen-results.json').write_text(json.dumps(R,separators=(',',':')))
 for grp in ('german','learn'):
  r=[z for z in R if z['group']==grp];a=[z for z in r if z['adverse']];b=[z for z in r if z['positive']];v=[z for z in r if z['relevant_samples']>=3];print(grp,'players',len(r),'relevant',len(v),'adverse',len(a),'positive',len(b),'neutral to adverse',len(v)-len(a), 'passages adverse',len({z['id']for z in a}))
  print('own loss depth among adverse',Counter(z['depth_prior']for z in a))
  print('first signal',Counter(k for z in a for k in z['first_signals']),'overlap',Counter(len(z['first_signals'])for z in a))
  print('all signals',Counter(k for z in a for k in set(a['kind']for a in z['signals'])),'none',sum(not z['signals'] for z in a))
  for kind in ('scanning','anticipation','urgency','reconsideration','physical_limit_signal'):
   print(kind,'examples',[(z['id'],z['who'],round(z['first_exposure'],2),round(z['turn_gap'],2),round(z['depth_gap'],2),round(next(a['t']for a in z['signals']if a['kind']==kind),2)) for z in a if kind in z['first_signals']][:8])
if __name__=='__main__':main()
