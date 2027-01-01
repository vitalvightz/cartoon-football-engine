"""Select comparable professional learning passages by opening geometry/carry, not outcomes."""
from pathlib import Path
import json, numpy as np
from practice import replay
P=Path(__file__).resolve().parent
D=P.parent/'transition-data/german'
EXPECTED={'DFL-MAT-J03WMX.npz','DFL-MAT-J03WN1.npz','DFL-MAT-J03WOH.npz','DFL-MAT-J03WOY.npz','DFL-MAT-J03WPY.npz','DFL-MAT-J03WQQ.npz','DFL-MAT-J03WR9.npz'}
assert {p.name for p in D.glob('*.npz')}==EXPECTED and not any(p.is_symlink() for p in D.glob('*.npz'))
rows=[]
for spell,q in enumerate(replay.attacks(D)):
 us,them,b,has,hit,v=q
 for i in range(3,len(b)-25):
  h=int(has[i])
  if h<=0 or not 20<b[i,0]<35 or not (has[i:i+6]==h).all():continue
  if b[i:i+6,2].max()>1 or b[i,0]-b[i+5,0]<2.5:continue
  d=np.linalg.norm(us[i,2:4]-b[i,:2],axis=1);near=2+int(np.argmin(d));other=5-near
  if d.min()>4 or d.max()>11 or us[i,near,0]>b[i,0]:continue
  line=min(us[i,1:,0].min(),b[i,0])
  receivers=[j for j in range(1,11) if j!=h and them[i,j,0]>=line and 4<=np.linalg.norm(them[i,j]-b[i,:2])<=18]
  if not receivers:continue
  runner=min(receivers,key=lambda j:np.linalg.norm(them[i,j]-us[i,other]))
  start=max(0,i-5);end=min(len(b),i+26)
  rows.append(dict(spell=spell,start=start,cue=i-start,near=near,other=other,runner=runner,carrier=h,us=us[start:end].tolist(),them=them[start:end].tolist(),ball=b[start:end].tolist(),holders=has[start:end].tolist(),match=(float(d.min()),float(d.max()))))
  break
# only first few selected from actual starting geometry, no outcome filter
print('eligible',len(rows))
(P/'PRO_CARRIES.json').write_text(json.dumps(rows[:6],separators=(',',':')))
