from practice import lab,replay
from practice.movement_replay import TEAM
import numpy as np,json,sys
P=json.load(open(sys.argv[1]));team=lab.side(**TEAM)
for i,t in [(26,.06666667),(37,.025),(19,.05833333)]:
 q=P[i];me=q['me'];men=np.array(q['men']);r=lab.Run(team,team,180001+i,lab.start(men[:,:2].tolist(),tuple(q['ball']),me),keeps=True);r._lib();v=np.ascontiguousarray(men[:,2:],dtype=np.float64);replay.lib().pitch_moving(r.w,v.ctypes.data);r.go(.5);n=r.inside(me,max(0,t-1e-5)).notes
 def row(j,o):return (j,int(o.kind),int(o.who),float(o.x),float(o.y),float(o.worth),float(n.felt[j]))
 opts=[row(j,o) for j,o in enumerate(n.options[:n.n])]; print(json.dumps(dict(i=i,chosen=n.chosen,options=opts)))
