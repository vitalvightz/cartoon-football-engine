"""Select first eligible complete professional learning transition, without using candidate outcome.
Input is the repository's predeclared SkillCorner learning split only."""
from pathlib import Path
import numpy as np,json
from practice import real
D=Path('../transition-data/learn').resolve()
S=json.loads((Path(real.__file__).parent/'matches.json').read_text())
assert {p.stem for p in D.glob('*.npz')}==set(S['learn'])
assert not any(p.is_symlink() for p in D.glob('*.npz'))
# Candidate opening: established possession before turnover, carrier approaching final third
# and both real CBs initially goal-side, then pressure/cover opportunity. No match outcome selected.
rows=[]
for p in sorted(D.glob('*.npz')):
 z=np.load(p)
 for h in (0,1):
  P=z[f'P{h}'];B=z[f'B{h}'];pos=z[f'pos{h}'];seen=z[f'seen{h}'];has=z[f'has{h}'];live=z[f'live{h}']==1
  for side in (0,1):
   Q,b=real.mine(P,B,side)
   masks=seen if side==0 else seen[:,::-1]
   op=real.carrier(Q,b,has,1-side) if side==0 else real.carrier(Q,b,1-has,1)  # Q reordered; possession labels transformed
   # For side=0 opponent is side1; side1 transforms actual ownership to 1-has.
   team_pos=pos if side==0 else pos[::-1]
   changes=np.r_[0, np.where(np.diff(has)!=0)[0]+1,len(has)]
   for a,e in zip(changes[1:-1],changes[2:]):
    if has[a]!=1-side or a<16 or e-a<25 or not live[a-16:a+25].all() or not (has[a-15:a]==side).all():continue
    # Entire live opponent possession to first turnover or dead-ball, include confirmed recovery.
    stop=np.where(~live[a:e])[0];end=int(a+stop[0]) if len(stop) else int(e)
    if end-a<25 or end-a>150:continue
    start=int(a-15);finish=min(len(b)-1,end+10)
    k=[np.where(np.isfinite(Q[start:finish+1,q]).all((0,2)))[0] for q in (0,1)]
    if any(len(x)!=11 or team_pos[q][x[0]]!='TW' for q,x in enumerate(k)):continue
    # Actual CB labels (not nearest anonymous slot).
    cb=[j for j in k[0] if team_pos[0][j] in ('RCB','LCB','CB')]
    if len(cb)!=2:continue
    for i in range(a,min(end-10,a+45)):
     c=int(op[i])
     if c<1 or c not in k[1] or not (op[i:i+6]==c).all():continue
     if not 22<=b[i,0]<=48 or b[i,0]-b[i+5,0]<2:continue
     if any(Q[i,0,j,0]>=Q[i,1,c,0] for j in cb):continue
     dist=np.linalg.norm(Q[i,0,cb]-Q[i,1,c],axis=1)
     if dist.min()>7 or dist.max()>15:continue
     # Need genuinely observed involved players at pressure moment.
     if not (masks[i:i+6,0,cb].all() and masks[i:i+6,1,c].all()):continue
     rows.append(dict(match=p.stem,name=S['learn'][p.stem],half=h,defending_side=side,start=start,arrival=int(a),cue=int(i),end=end,finish=finish,carrier=c,cb=cb,slots=[x.tolist() for x in k],initial_dist=dist.tolist(),source_frames=[int(z[f'N{h}'][x]) for x in (start,a,i,end,finish)],observed_core=float(masks[start:finish+1,0,cb].mean())))
     break
print('eligible',len(rows))
for r in rows[:8]:print(r)
Path('learning_selection.json').write_text(json.dumps(rows,indent=2,default=lambda x:x.item()))
