"""Two opposite ordinary-match examples. Replay only to the observed initial divergence."""
from pathlib import Path
import sys,json
import numpy as np
from practice import lab
ROOT=Path(__file__).resolve().parent
TEAM=dict(level=75,formation='4-3-3',keeping=75)
CASES=[(8960060,13,20.4),(8960068,14,30.8)]
def run(seed,k,t):
 a=lab.side(**TEAM);r=lab.Run(a,a,seed,sees_all=False).go(t+1.2);F,T,E,_=r.told()
 # Assert native replay matches already recorded normal run up to its covered duration.
 f=np.frombuffer(F,dtype=lab.Frame); e=np.frombuffer(E,dtype=lab.Event)
 with np.load(ROOT/sys.argv[1]/f'game-{seed}.npz') as z:
  assert np.array_equal(f,z['frames'][:len(f)])
  assert np.array_equal(e,z['events'][:len(e)])
 rows=[]
 for q in T:
  if q.who!=k or not t-.8<=q.t<=t+.2:continue
  z=r.inside(k,q.t-.0001)
  if not z:continue
  n=z.notes
  o=lambda w:[w.kind,w.who,w.x,w.y,w.pace,w.worth,w.gain,w.price,w.effort]
  rows.append(dict(t=z.t,holder=n.holder,alternative=n.future_holder,confidence=n.future_weight,chosen=n.chosen,options=[o(w)+[n.felt[i]] for i,w in enumerate(n.options[:n.n])],perceived=[[n.x[j],n.y[j],n.unsure[j]] for j in range(22)],ball=[n.ball_x,n.ball_y]))
 return dict(seed=seed,slot=k,divergence=t,notes=rows)
if __name__=='__main__':(ROOT/(sys.argv[1]+'-LIVE_TRACE.json')).write_text(json.dumps([run(*c) for c in CASES],separators=(',',':')))
