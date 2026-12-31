"""Diagnose unchanged sandbox no-contact edit fixture. No threshold/fixture edits."""
from practice import lab
import math
sides=lab.side(),lab.side('Titans')
plain=lab.play(*sides,10,3);q=plain[0][50]
dest=(60,5)
for key,point in [('source',(q.x[5],q.y[5])),('destination',dest)]:
 d,i=min((math.dist(point,(q.x[i],q.y[i])),i) for i in range(22) if i!=5)
 print(key,'nearest',d,i,'ball',math.dist(point,(q.bx,q.by)))
slow=lab.side();slow.who[9].pace=.05
for edit in (lab.change(5,'place',5,*dest),lab.change(5,'tired',5,.9),lab.change(5,'sides',sides=(slow,sides[1])),lab.change(5,'off',5),lab.change(5,'give',5)):
 out=lab.play(*sides,5.2,3,changes=(edit,))
 a,b=out[0][51],plain[0][51]
 distances=[(math.dist((a.x[i],a.y[i]),(b.x[i],b.y[i])),i) for i in range(22) if i!=5]
 d,i=max(distances);print('edit',edit.what,'max',d,'player',i,'start source distance',math.dist((q.x[i],q.y[i]),(q.x[5],q.y[5])))
