import sys,json
from practice import lab
from pathlib import Path
root=Path(__file__).resolve().parent
seed=int(sys.argv[2]);seconds=float(sys.argv[3]);team=dict(level=75,formation='4-3-3',keeping=75)
r=lab.Run(lab.side(**team),lab.side(**team),seed,sees_all=False).go(seconds)
F,T,E,c=r.told()
out=[]
for t in T:
 if t.t<seconds-8 or t.who not in (1,2,3,4,12,13,14,15):continue
 v=r.inside(t.who,t.t);n=v.notes
 out.append(dict(t=v.t,who=t.who,holder=n.holder,ball=[n.ball_x,n.ball_y],px=list(n.x),py=list(n.y),unsure=list(n.unsure),next=[n.future_holder,n.future_weight],choice=n.chosen,opts=[[o.kind,o.who,o.x,o.y,o.worth,o.gain,o.price,o.effort,n.felt[i]] for i,o in enumerate(n.options[:n.n])]))
(root/f'{sys.argv[1]}-{seed}-adverse.json').write_text(json.dumps(out,separators=(',',':')))
