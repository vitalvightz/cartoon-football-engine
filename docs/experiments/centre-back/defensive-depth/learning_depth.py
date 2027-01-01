"""Existing #132 line-context selection and near-goal contexts using replay.attacks/defend."""
from pathlib import Path
import sys,json,os
import numpy as np
from practice import lab,replay
ROOT=Path(__file__).resolve().parent
GERMAN=Path(os.environ['GERMAN_LEARNING_FOLDER']).resolve()
FILES={'DFL-MAT-J03WMX.npz','DFL-MAT-J03WN1.npz','DFL-MAT-J03WOH.npz','DFL-MAT-J03WOY.npz','DFL-MAT-J03WPY.npz','DFL-MAT-J03WQQ.npz','DFL-MAT-J03WR9.npz'}
assert GERMAN.name=='german' and not any(x.lower() in ('reserved','spare') for x in GERMAN.parts) and {p.name for p in GERMAN.glob('*.npz')}==FILES and not any(p.is_symlink() for p in GERMAN.glob('*.npz'))
def jobs():
 a=replay.attacks(GERMAN); rows=[];near=[]
 for i,q in enumerate(a):
  us,them,b,has,hit,v=q
  j=10
  if len(b)>=j+11 and has[j]>0 and 40<=b[j,0]<=65 and b[j,2]<1:
   line=np.sort(us[j,1:,0])[1];vel=(them[j+1]-them[j-1])*2.5;bv=(b[j+1,0]-b[j-1,0])*2.5
   eligible=[k for k in range(1,11) if k!=has[j] and 0<=them[j,k,0]-line<=9 and abs(them[j,k,1]-34)<=20 and vel[k,0]<-2.5]
   if eligible and np.min(np.linalg.norm(us[j,1:]-b[j,:2],axis=1))>4 and bv<1:
    k=min(eligible,key=lambda x:them[j,x,0]-line);cb=min(range(1,5),key=lambda x:np.linalg.norm(us[j,x]-them[j,k]));rows.append(('runner',i,j,cb,q))
   elif bv>10/3.6:
    k=int(np.argsort(us[j,1:,0])[1])+1
    if k<=4:rows.append(('away',i,j,k,q))
  # Select at most one near-goal held opponent context per attack, with
  # full tracking. This is descriptive coverage, not based on candidate outcome.
  for j in range(5,max(5,len(b)-10),5):
   if has[j]<=0 or b[j,2]>1 or not 12<=b[j,0]<=35:continue
   k=min((2,3),key=lambda x:us[j,x,0])
   if us[j,k,0]<b[j,0]:
    near.append(('near',i,j,k,q));break
 print('runner',sum(r[0]=='runner' for r in rows),'away',sum(r[0]=='away' for r in rows),'near eligible',len(near),flush=True)
 if len(near)>64:near=[near[k] for k in np.linspace(0,len(near)-1,64,dtype=int)]
 return rows+near
def one(mode,i,j,k,q):
 s=slice(j,j+11);us,them,b,has,hit=(x[s] for x in q[:5]);v=np.nan_to_num((q[0][j+1]-q[0][j-1])*2.5);seed=8400001+i
 args=(us,them,b,has,hit,v)
 single=replay.defend(args,seed,only=k);full=replay.defend(args,seed)
 n=min(len(single),len(full),len(b));return dict(mode=mode,attack=i,cut=j,slot=k,seed=seed,us=us[:n].tolist(),them=them[:n].tolist(),ball=b[:n].tolist(),has=has[:n].tolist(),single=single[:n].tolist(),full=full[:n].tolist())
if __name__=='__main__':
 lab.lib();rows=lab.many([(one,*q) for q in jobs()]);(ROOT/(sys.argv[1]+'-learning.json')).write_text(json.dumps(rows,separators=(',',':')));print('complete',len(rows),flush=True)
