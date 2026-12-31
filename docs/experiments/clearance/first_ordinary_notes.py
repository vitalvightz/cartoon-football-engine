import json,sys
from practice import lab
from practice.movement_replay import TEAM
for seed,who,t in json.load(open(sys.argv[1])):
 team=lab.side(**TEAM);r=lab.Run(team,team,seed,keeps=True).go(t+.2)
 v=r.inside(who,max(0,t-1e-5));assert v
 n=v.notes; rows=[[int(o.kind),int(o.who),float(o.x),float(o.y),float(o.pace),float(o.worth),float(n.felt[j])] for j,o in enumerate(n.options[:n.n])];print(json.dumps(dict(seed=seed,t=float(v.t),who=who,selected=n.chosen,options=rows,doubt=float(n.doubt),sure=float(n.sure))),flush=True)
