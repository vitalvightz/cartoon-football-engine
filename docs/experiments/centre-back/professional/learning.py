"""Same 21 tracked players plus real ball; reuse replay.attacks/defend.
Select actual short opposing transfers into shooting range, not successful
simulation outcomes. Seven learning matches only."""
from pathlib import Path
import sys,json,os
import numpy as np
from practice import lab,replay,real
ROOT=Path(__file__).resolve().parent
GERMAN=Path(os.environ['GERMAN_LEARNING_FOLDER']).resolve()
FILES={'DFL-MAT-J03WMX.npz','DFL-MAT-J03WN1.npz','DFL-MAT-J03WOH.npz','DFL-MAT-J03WOY.npz','DFL-MAT-J03WPY.npz','DFL-MAT-J03WQQ.npz','DFL-MAT-J03WR9.npz'}
assert GERMAN.name=='german' and not any(x.lower() in ('reserved','spare') for x in GERMAN.parts)
assert {p.name for p in GERMAN.glob('*.npz')}==FILES and not any(p.is_symlink() for p in GERMAN.glob('*.npz'))
def jobs():
    a=replay.attacks(GERMAN); rows=[]
    for i,q in enumerate(a):
        us,them,b,has,hit,v=q
        for j in range(4,len(b)-6):
            h=int(has[j]);prev=np.flatnonzero(has[max(0,j-8):j]>=0)
            if h<=0 or has[j-1]>=0 or not len(prev) or b[j,0]>30 or b[j,2]>1:continue
            pre=max(0,j-8)+int(prev[-1]);old=int(has[pre]);cut=pre-3
            if old<=0 or old==h or cut<1 or has[cut]!=old or np.linalg.norm(b[pre,:2]-b[j,:2])>22:continue
            if not np.isfinite(b[cut:j+6]).all() or not np.isfinite(us[cut:j+6]).all() or not np.isfinite(them[cut:j+6]).all():continue
            k=min((2,3),key=lambda k:np.linalg.norm(us[cut,k]-b[j,:2]))
            rows.append((i,cut,j,k,q));break
    print('eligible clips',len(rows),flush=True)
    if len(rows)>96:rows=[rows[k] for k in np.linspace(0,len(rows)-1,96,dtype=int)]
    return rows
def one(i,cut,j,k,q,seed):
    end=min(len(q[2]),cut+21);s=slice(cut,end)
    v=np.nan_to_num((q[0][cut+1]-q[0][cut-1])*2.5)
    us,them,b,has,hit=(x[s] for x in q[:5]); out=replay.defend((us,them,b,has,hit,v),seed,only=k,ratings=dict(keeping=75))
    n=min(len(out),len(b));return dict(spell=i,cut=cut,arrival=j-cut,slot=k,seed=seed,us=us[:n].tolist(),them=them[:n].tolist(),ball=b[:n].tolist(),holders=has[:n].tolist(),ours=out[:n,k].tolist(),real=us[:n,k].tolist())
if __name__=='__main__':
 lab.lib(); rows=lab.many([(one,*r,8955000+k) for k,r in enumerate(jobs())]);(ROOT/(sys.argv[1]+'-learning.json')).write_text(json.dumps(rows,separators=(',',':')));print('done',len(rows))
