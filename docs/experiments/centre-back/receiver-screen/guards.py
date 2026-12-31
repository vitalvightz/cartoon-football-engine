"""Negative controls use existing centre-back scenarios, without changing inputs."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import probe
rows=[]
for who,c,g,v in [(2,'B',2,0),(2,'B',2,3),(0,'A',0,0),(0,'A',1,1),(0,'A',2,0)]:
 probe.OBSERVER=who
 for mirror in (False,True):
  for seed in (88001,88002):
   z=probe.live(c,g,v,mirror,seed);r=z['traces'][0];rows.append(dict(observer=who,case=c,geometry=g,variant=v,mirror=mirror,seed=seed,initial=r))
print(json.dumps(rows,separators=(',',':')))
