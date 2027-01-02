"""Inspect the first changed decision and subsequent missed challenge on exact ordinary-match seed."""
import json,sys
from pathlib import Path
from practice import lab
from capture import opt
cases=[(8600171,13,59.492),(8600320,20,30.633),(8600320,20,31.033),(8600178,21,47.425),(8600091,6,59.75),(8600298,8,28.633)]
a=lab.side(level=75,formation='4-3-3')
out=[]
for seed,who,t in cases:
    r=lab.Run(a,a,seed,keeps=True).go(t+1)
    f,_,_,_=r.told()
    z=r.inside(who,t-.01)
    if z is None:out.append(dict(seed=seed,who=who,t=t,missing=True));continue
    n=z.notes
    out.append(dict(seed=seed,who=who,t=float(z.t),holder=int(n.holder),options=[opt(n.options[i]) for i in range(n.n)],felt=list(n.felt)[:n.n],chosen=int(n.chosen),ball=list((n.ball_x,n.ball_y)),kept=bool(n.kept),doubt=float(n.doubt),sure=float(n.sure)))
Path(sys.argv[1]).write_text(json.dumps(out))
