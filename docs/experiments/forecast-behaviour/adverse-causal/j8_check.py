"""Original J8 plus a predeclared explicit-start fixture; no test edits."""
from practice import lab
import ctypes as C, os, sys, math
from pathlib import Path
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
sides=lab.side(),lab.side('Titans');slow=lab.side();slow.who[9].pace=.05
# Explicit spacious geometry: player 5 and relocation point distant from every other player/ball.
# Start movement naturally for half a second; never search a seed or lower guard.
points=[(5,34),(20,10),(20,26),(20,42),(20,58),(35,10),(52.5,34),(35,58),(70,15),(72,35),(70,55),
        (100,34),(88,10),(88,26),(88,42),(88,54),(75,8),(76,34),(75,60),(57,19),(58,34),(57,49)]
lib=lab.lib();lib.audit_capture.argtypes=[C.c_char_p,C.c_char_p];lib.audit_capture.restype=None

def play(label,t,begin,change=None):
 path=out/(label+'.events')
 lib.audit_capture(None,os.fsencode(path))
 F,T,E,c=lab.play(*sides,10,3,begin=begin,changes=() if change is None else (change,))
 lib.audit_capture(None,None)
 collisions=[]
 for line in path.read_text().splitlines():
  z=line.split()
  if z[0]=='C' and t-1e-6<=float(z[1])<=t+.1+1e-6:collisions.append(line)
 return F,collisions
def compare(label,t,begin):
 f,coll=play(label+'-plain',t,begin);k=round(t*10);q=f[k];dest=(60,5)
 guards=[]
 for p in ((q.x[5],q.y[5]),dest):
  guards.append((min(math.dist(p,(q.x[i],q.y[i])) for i in range(22) if i!=5),math.dist(p,(q.bx,q.by))))
 speeds=[math.dist((q.x[j],q.y[j]),(f[k-1].x[j],f[k-1].y[j]))*10 for j in range(22)]
 print(label,'source/dest guards',guards,'moving >1.5m/s',sum(v>1.5 for v in speeds),'plain contacts involving edited player',coll)
 for edit in (lab.change(t,'place',5,*dest),lab.change(t,'tired',5,.9),lab.change(t,'sides',sides=(slow,sides[1])),lab.change(t,'off',5),lab.change(t,'give',5)):
  F,contacts=play(label+'-'+str(edit.what),t,begin,edit)
  a,b=F[k+1],f[k+1]
  distances=[(math.dist((a.x[i],a.y[i]),(b.x[i],b.y[i])),i) for i in range(22) if i!=5]
  dist,i=max(distances)
  def told(q): return (q.t,q.bx,q.by,q.holder,*q.x,*q.y,*q.tired)
  pre=all(told(x)==told(y) for x,y in zip(F[:k],f[:k]))
  change=any(told(x)!=told(y) for x,y in zip(F[k:],f[k:]))
  print(label,'edit',edit.what,'max',dist,'player',i,'prefix exact',pre,'changed',change,'contacts',contacts,'strict pass',dist<.08)
compare('original',5,None)
compare('explicit',.5,lab.start(points,points[6],6))
