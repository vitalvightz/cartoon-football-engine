"""Replay a previously discovered actual ordinary native match from kickoff, no invented start."""
from practice import lab
from pathlib import Path
import numpy as np,json,sys
name=sys.argv[1];seed=8990291
a=dict(level=75,formation='4-3-3',keeping=75)
r=lab.Run(lab.side(**a),lab.side(**a),seed,sees_all=False).go(21)
F,T,E,_=r.told()
f=np.frombuffer(F,dtype=lab.Frame).copy();e=np.frombuffer(E,dtype=lab.Event).copy()
old=np.load(f'../cb-depth-coaching/evidence/{name}/game-{seed}.npz')
def exact(a,b):return a.dtype==b.dtype and all(np.array_equal(a[k],b[k]) for k in a.dtype.names)
assert exact(f,old['frames'][:len(f)]),('frame mismatch',name)
assert exact(e,old['events'][:len(e)]),('event mismatch',name)
def opt(o):return [int(o.kind),int(o.who),o.x,o.y,o.pace,o.worth,o.gain,o.price,o.effort]
out=dict(match_seed=seed,version=name,source='original #162 ordinary 320-match evidence; former rejected candidate, not #171',frame_parity=True,event_parity=True,frames=[dict(t=float(q.t),x=list(q.x),y=list(q.y),ball=[q.bx,q.by,q.bz],holder=int(q.holder)) for q in F],events=[[e.t,int(e.what),int(e.who),int(e.to),int(e.kind),e.x,e.y,e.tx,e.ty] for e in E],thoughts=[dict(t=q.t,who=int(q.who),holder=int(q.holder),option=opt(q.chose),stay=opt(q.stay),nearly=opt(q.nearly),place=[q.place_x,q.place_y],seen=list(q.sees)) for q in T])
Path('ordinary-'+name+'.json').write_text(json.dumps(out,separators=(',',':')))
print(name,'exact prior frame/event prefix',len(f),len(e),'thoughts',len(T),flush=True)
