"""Render-free direct trace of selected actual C++ passage, same seed and state."""
import sys,json
from pathlib import Path
import numpy as np
from practice import lab,replay
from coaching import fixture,option
def run():
    q=fixture('keeper-out',21);p=np.asarray(q['p']);v=np.ascontiguousarray(q['v'],dtype=np.float64)
    a=dict(level=q['level'],formation=q['formation'],height=q['height'],keeping=75)
    r=lab.Run(lab.side(**a),lab.side(level=q['level'],formation='4-3-3',keeping=75),q['seed'],
       lab.start(p.tolist(),tuple(q['ball']),q['holder']),keeps=True,sees_all=False)
    r._lib();replay.lib().pitch_moving(r.w,v.ctypes.data);r.go(6);F,T,E,_=r.told()
    rows=dict(thoughts=[[float(t.t),int(t.who),int(t.holder),option(t.chose),option(t.nearly),float(t.place_x),float(t.place_y)] for t in T],
      events=[[float(e.t),int(e.what),int(e.who),int(e.to),int(e.kind),float(e.x),float(e.y),float(e.tx),float(e.ty)] for e in E],
      frames=[[float(z.t),list(z.x),list(z.y),z.bx,z.by,z.holder] for z in F])
    if len(sys.argv)>2:
        me,at=int(sys.argv[2]),float(sys.argv[3]);x=r.inside(me,at);n=x.notes
        rows['notes']=dict(t=float(x.t),chosen=int(n.chosen),holder=int(n.holder),ball=[n.ball_x,n.ball_y],x=list(n.x),y=list(n.y),
            future=[n.future_holder,n.future_weight],risk=list(n.risk),uncertain=list(n.unsure),doubt=float(n.doubt),sure=float(n.sure),kept=bool(n.kept),options=[option(o) for o in n.options[:n.n]],felt=list(n.felt[:n.n]))
    Path(sys.argv[1]).write_text(json.dumps(rows,separators=(',',':')))
if __name__=='__main__':run()
