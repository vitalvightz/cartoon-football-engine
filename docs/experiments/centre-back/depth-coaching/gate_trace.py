"""Re-run only the causal adverse ordinary passage, same native seed.
Actual thought traces; no new runtime hypothesis or parameter."""
import sys,json
from pathlib import Path
from practice import lab
ROOT=Path(__file__).resolve().parent
seed=8990211; t=40.958; team=dict(level=75,formation='4-3-3',keeping=75)
r=lab.Run(lab.side(**team),lab.side(**team),seed,sees_all=False).go(43)
F,T,E,c=r.told()
out=[]
for q in T:
 if q.t<t-3 or q.t>t+.3 or q.who not in (1,2,3,4):continue
 z=r.inside(q.who,q.t);n=z.notes
 out.append(dict(t=float(z.t),who=q.who,holder=n.holder,ball=[float(n.ball_x),float(n.ball_y)],self=[float(n.x[q.who]),float(n.y[q.who])],peer=list(n.x[1:5]),future=[n.future_holder,n.future_weight],
  place=[q.place_x,q.place_y],choice=n.chosen,options=[[o.kind,o.who,o.x,o.y,o.pace,o.worth,o.gain,o.price,o.effort,n.felt[i]] for i,o in enumerate(n.options[:n.n])]))
(ROOT/(sys.argv[1]+'-8990211-gate-trace.json')).write_text(json.dumps(out,separators=(',',':')))
