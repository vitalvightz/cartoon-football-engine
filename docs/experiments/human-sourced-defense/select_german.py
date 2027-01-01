"""Same geometry/phase eligibility on first four historically fitted full-pitch German matches only.
Use actual continuous source phase and no outcome criterion."""
from pathlib import Path
import numpy as np,json
from practice import real
D=Path('../transition-data/german').resolve()
# Previous BRAIN_FOUNDATIONS defines first four fitted, final three historically set aside.
LEARN=['DFL-MAT-J03WMX','DFL-MAT-J03WN1','DFL-MAT-J03WOH','DFL-MAT-J03WOY']
rows=[]
for name in LEARN:
 p=D/(name+'.npz');assert p.is_file() and not p.is_symlink()
 z=np.load(p)
 for h in (0,1):
  P=z[f'P{h}'].copy();B=z[f'B{h}'];pos=z[f'pos{h}'].copy();ids=z[f'names{h}'].copy();has=z[f'has{h}']; live=z[f'live{h}']==1
  for t in (0,1):
   k=list(pos[t]).index('TW');P[:,t,[0,k]]=P[:,t,[k,0]];pos[t,[0,k]]=pos[t,[k,0]];ids[t,[0,k]]=ids[t,[k,0]]
  for side in (0,1):
   Q,b=real.mine(P,B,side);team_pos=pos if side==0 else pos[::-1];own=has if side==0 else 1-has;op=real.carrier(Q,b,own,1)
   changes=np.r_[0,np.where(np.diff(has)!=0)[0]+1,len(has)]
   for idx,(a,e) in enumerate(zip(changes[1:-1],changes[2:])):
    if has[a]!=1-side or a<16 or e-a<25 or not live[a-16:a+25].all() or not (has[a-15:a]==side).all():continue
    stop=np.where(~live[a:e])[0];end=int(a+stop[0]) if len(stop) else int(e)
    if end-a<25 or end-a>150:continue
    prev=int(changes[idx]);dead=np.where(~live[prev:a])[0];start=prev+int(dead[-1])+1 if len(dead) else prev
    if a-start<15 or start<1:continue
    # For visibility: all positions and ball finite start through resolved phase; fixed camera not broadcast inferred.
    finish=min(len(b)-1,end+10);k=[np.where(np.isfinite(Q[start:finish+1,q]).all((0,2)))[0] for q in (0,1)]
    if any(len(x)!=11 or team_pos[q][x[0]]!='TW' for q,x in enumerate(k)) or not np.isfinite(b[start:finish+1]).all():continue
    cb=[int(j) for j in k[0] if team_pos[0][j] in ('IVR','IVL','IVZ','IV','RCB','LCB','CB')]
    if len(cb)!=2:continue
    for i in range(a,min(end-10,a+45)):
     c=int(op[i])
     if c<1 or c not in k[1] or not (op[i:i+6]==c).all():continue
     if not 22<=b[i,0]<=48 or b[i,0]-b[i+5,0]<2:continue
     if any(Q[i,0,j,0]>=Q[i,1,c,0] for j in cb):continue
     ds=np.linalg.norm(Q[i,0,cb]-Q[i,1,c],axis=1)
     if ds.min()>7 or ds.max()>15:continue
     rows.append(dict(match=name,name=str(z['home'])+' v '+str(z['away']),half=h,defending_side=side,start=int(start),arrival=int(a),cue=int(i),end=end,finish=finish,carrier=c,cb=cb,slots=[x.tolist() for x in k],initial_dist=ds.tolist(),source_frames=[int(z[f'N{h}'][x]) for x in (start,a,i,end,finish)]))
     break
print('eligible',len(rows));print(*rows[:3],sep='\n');Path('german_selection.json').write_text(json.dumps(rows,indent=2))
