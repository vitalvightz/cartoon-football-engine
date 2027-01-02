"""Exact defined-field digest across full native ordinary matches."""
import json,sys,hashlib,numpy as np
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from practice import lab
def run(seed):
 a=lab.side(level=75,formation='4-3-3');F,T,E,_=lab.play(a,a,120,seed)
 h=hashlib.sha256()
 for arr,typ in ((F,lab.Frame),(T,lab.Thought),(E,lab.Event)):
  z=np.frombuffer(arr,dtype=typ)
  for k in z.dtype.names:h.update(z[k].tobytes())
 return dict(seed=seed,digest=h.hexdigest(),frames=len(F),thoughts=len(T),events=len(E))
if __name__=='__main__':
 lab.lib();seeds=list(range(8621001,8621013))+list(range(8621313,8621321))
 with ProcessPoolExecutor(max_workers=2) as pool:
  results=[]
  for r in pool.map(run,seeds):results.append(r);print(r,flush=True)
 Path(sys.argv[1]).write_text(json.dumps(results,indent=1))
