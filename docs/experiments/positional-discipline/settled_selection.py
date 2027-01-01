"""Predeclared representative settled-possession phases on full-pitch German learning only.
First chronological complete stable 8s+ phase for each match, own/opponent, ball-depth third.
Source episode begins at actual previous phase/restart and ends at next complete possession event or dead ball.
No filter for model trajectory, counterattack, shot or successful recovery."""
from source_selection import read,source_holder,G
import json,numpy as np
rows=[];counts={}
for name in G:
 found={};tot={}
 for h in (0,1):
  for side in (0,1):
   Q,b,live,has,pos,ids,N,vis=read('german',name,h,side); own,opp=source_holder(Q,b,has)
   boundaries=np.r_[0,np.where((np.diff(has)!=0)|(np.diff(live)!=0))[0]+1,len(has)]
   for j,(a,e) in enumerate(zip(boundaries[:-1],boundaries[1:])):
    if j==0 or j>=len(boundaries)-2 or a<2 or not live[a] or e-a<41:continue
    # Settled ball location representative of that phase, source ownership stable; not a shot/turnover filter.
    depth=int(np.clip(np.median(b[a:e,0])//35,0,2));key=(int(has[a]),depth);tot[key]=tot.get(key,0)+1
    start=int(boundaries[j-1]) if live[boundaries[j-1]] else int(a)
    # Include next full phase through actual next boundary when finite; dead ball is resolution.
    end=int(e if not live[e] else boundaries[j+2]);
    if end>=len(b) or start<1 or not np.isfinite(b[start:end+1]).all():continue
    slots=[np.flatnonzero(np.isfinite(Q[start:end+1,k]).all((0,2))) for k in (0,1)]
    if any(len(x)!=11 or pos[k][x[0]]!='TW' for k,x in enumerate(slots)):continue
    cb=[int(i) for i in slots[0] if pos[0,i] in ('IVR','IVL','IVZ','IV','RCB','LCB','CB')]
    if len(cb)!=2:continue
    # Choose first chronologically across both sides, not side iteration order.
    if key in found and (found[key]['half'],found[key]['phase_start']) <= (h,a):continue
    found[key]=dict(group='german',match=name,half=h,side=side,start=start,turn=int(a),end=end,end_reason='dead_ball' if not live[end] else 'next_source_phase',cb=cb,slots=[x.tolist() for x in slots],source_frames=N[[start,a,end]].tolist(),visible_cues=3,prior_s=(a-start)/5,total_s=(end-start)/5,phase_start=int(a),phase_end=int(e),phase_owner=int(has[a]),depth=depth)
 for k in sorted(found):rows.append(found[k]);
 counts[name]={str(k):v for k,v in tot.items()}; print(name,[(k,v['total_s'])for k,v in sorted(found.items())]);
for j,r in enumerate(rows):r['id']=1000+j
json.dump(rows,open('settled-manifest.json','w'),indent=2);json.dump(counts,open('settled-eligibility.json','w'),indent=2)
