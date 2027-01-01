"""Outcome-independent complete source possession transitions; no runtime changes."""
from pathlib import Path
import json,numpy as np
from practice import real
D=Path('../transition-data').resolve()
G=['DFL-MAT-J03WMX','DFL-MAT-J03WN1','DFL-MAT-J03WOH','DFL-MAT-J03WOY']
S=json.loads((Path(real.__file__).parent/'matches.json').read_text())
assert {p.stem for p in (D/'learn').glob('*.npz')}==set(S['learn'])
FILES=[('german',x) for x in G]+[('learn',x) for x in sorted(S['learn'])]
def read(group,name,h,side):
 p=D/group/(name+'.npz');assert (group,name) in FILES and p.is_file() and not p.is_symlink()
 z=np.load(p);P,B,live,has,pos,ids,N=[z[f'{k}{h}'].copy() for k in ['P','B','live','has','pos','names','N']]
 obs=z[f'seen{h}'].copy() if group=='learn' else np.isfinite(P).all(-1)
 for team in (0,1):
  k=list(pos[team]).index('TW');P[:,team,[0,k]]=P[:,team,[k,0]];pos[team,[0,k]]=pos[team,[k,0]];ids[team,[0,k]]=ids[team,[k,0]];obs[:,team,[0,k]]=obs[:,team,[k,0]]
 Q,b=real.mine(P,B,side);vis=obs if side==0 else obs[:,::-1];pos=pos if side==0 else pos[::-1];ids=ids if side==0 else ids[::-1];has=has if side==0 else 1-has
 return Q,b,live.astype(bool),has,pos,ids,N,vis
def source_holder(Q,b,has):return real.carrier(Q,b,has,0),real.carrier(Q,b,has,1)
def resolve(a,has,live,b,own,opp):
 # Scan actual source through a real phase resolution, never a fixed clip duration.
 for i in range(a+1,len(b)-10):
  if not live[i]:return i,'dead_ball'
  if i>=a+10 and (has[i-10:i+1]==0).all() and (own[i-5:i+1]>=0).all():return i,'defending_secured_proxy'
  if i>=a+15 and (has[i-15:i+1]==1).all() and (opp[i-5:i+1]>=0).all() and b[i,0]>35 and np.ptp(b[i-15:i+1,0])<=5 and np.isfinite(b[i-15:i+1]).all():return i,'opposition_settled_proxy'
 return None,'incomplete'
def main():
 rows=[];counts={}
 for group,name in FILES:
  cnt={k:0 for k in ['turnovers','prior_live','counter_entry','entry_below_progress','entry_3_to_5m','entry_short_opp_spell','complete','roster','cb_labels','eligible','visible_core']}
  for h in (0,1):
   for s in (0,1):
    Q,b,live,has,pos,ids,N,vis=read(group,name,h,s);own,opp=source_holder(Q,b,has)
    changes=np.r_[0,np.where(np.diff(has)!=0)[0]+1,len(has)]
    for idx,(a,e) in enumerate(zip(changes[1:-1],changes[2:])):
     if has[a]!=1:continue
     cnt['turnovers']+=1
     if a<16 or not live[a-15:a+1].all() or not (has[a-15:a]==0).all():continue
     cnt['prior_live']+=1
     prior=int(changes[idx]);dead=np.flatnonzero(~live[prior:a]);start=prior+int(dead[-1])+1 if len(dead) else prior
     if a-start<15 or start<1:continue
     # Eligibility uses initial counter movement, bounded discovery only; complete recording end resolved independently.
     stop=min(a+16,e,len(b));stop0=np.where(~live[a:stop])[0];stop=a+stop0[0] if len(stop0) else stop
     if stop<=a or not np.isfinite(b[a:stop]).all():continue
     progress=float(b[a,0]-np.min(b[a:stop,0]))
     if not (progress>=5 or (b[a,0]<=35 and (opp[a:stop]>=0).any())):
      cnt['entry_below_progress']+=1
      if 3<=progress<5:cnt['entry_3_to_5m']+=1
      if e-a<15:cnt['entry_short_opp_spell']+=1
      continue
     cnt['counter_entry']+=1
     end,reason=resolve(a,has,live,b,own,opp)
     if end is None or not np.isfinite(b[start:end+1]).all():continue
     cnt['complete']+=1
     slots=[np.flatnonzero(np.isfinite(Q[start:end+1,k]).all((0,2))) for k in (0,1)]
     if any(len(x)!=11 or pos[k][x[0]]!='TW' for k,x in enumerate(slots)):continue
     cnt['roster']+=1
     cb=[int(j) for j in slots[0] if pos[0,j] in ('IVR','IVL','IVZ','IV','RCB','LCB','CB')]
     if len(cb)!=2:continue
     cnt['cb_labels']+=1
     # Source role involvement is descriptive, not an acceptance filter. Need directly observed important actors for SkillCorner.
     cue=[]
     for i in range(a,end+1):
      carrier=int(opp[i])
      if carrier<1 or carrier not in slots[1]:continue
      if np.min(np.linalg.norm(Q[i,0,cb]-Q[i,1,carrier],axis=1))<=15 and b[i,0]<=50:
       direct=bool(vis[i,0,cb].all() and vis[i,1,carrier]);cue.append((int(i),carrier,direct))
     # General cohort eligible even if no near-CB carrier (valid neutral comparison), but track count of relevant visible cues.
     cnt['eligible']+=1;vis_core=sum(q[2] for q in cue)
     if vis_core>=3:cnt['visible_core']+=1
     rows.append(dict(group=group,match=name,half=h,side=s,start=int(start),turn=int(a),end=int(end),end_reason=reason,cb=cb,slots=[x.tolist() for x in slots],progress3=progress,close_loss=float(b[a,0])<=35,source_frames=N[[start,a,end]].tolist(),cues=len(cue),visible_cues=int(vis_core),prior_s=float((a-start)/5),total_s=float((end-start)/5)))
  counts[group+'/'+name]=cnt
  print(group,name,cnt,flush=True)
 for group in ('german','learn'):
  x=[r for r in rows if r['group']==group];print(group,'eligible total',len(x),'directly visible relevant',sum(r['visible_cues']>=3 for r in x),'all seconds',sum(r['total_s'] for r in x),flush=True)
 for j,r in enumerate(rows):r['id']=j
 Path('manifest.json').write_text(json.dumps(rows,indent=2));Path('eligibility.json').write_text(json.dumps(counts,indent=2))
if __name__=='__main__':main()
