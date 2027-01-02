from pathlib import Path
import sys,json,collections,math
import numpy as np
from practice import lab
sys.path.insert(0,str(Path('../bounty-tackle/docs/experiments/tackle-outcomes').resolve()))
from validate import events
SEEDS=list(range(8621001,8621321))
# Existing 320 root baseline summary exactly same run options. Rich goalkeeper
# metrics additionally paired for FIRST 40 predeclared ordinary seeds.
def match(seed):
 a=lab.side(level=75,formation='4-3-3');F,T,E,_=lab.play(a,a,120,seed)
 out=events(F,T,E,120);out['seed']=seed
 if seed<8621041:
  f=np.frombuffer(F,dtype=lab.Frame); e=list(E);shots=[]
  for j,x in enumerate(e):
   if x.what!=1 or x.kind!=5 or x.who<0:continue
   side=x.who//11;k=(1-side)*11
   i=max(0,min(len(f)-1,int(np.searchsorted(f['t'],x.t,side='right')-1)))
   q=f[i]; ball=np.array([x.x,x.y]);g=np.array([105 if side==0 else 0,34.]);kp=np.array([q['x'][k],q['y'][k]])
   origin=g-ball;d=np.linalg.norm(origin);line=np.cross(origin,kp-ball)/max(d,.001)
   nxt=next((xx.what for xx in e[j+1:] if xx.t<=x.t+5 and xx.what in (2,6,7,8,9,10,11)),None)
   shots.append([float(x.t),int(side),float(d),float(abs(line)),float(np.linalg.norm(kp-g)),nxt])
  out['keeper_shots']=shots
  out['catches']=sum(x.what==7 for x in e);out['saves']=sum(x.what==6 for x in e)
 return out
if __name__=='__main__':
 lab.lib(); seeds=SEEDS
 
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(max_workers=6) as pool:rows=list(pool.map(match,seeds));Path(sys.argv[2]).write_text(json.dumps(rows));print(len(rows),flush=True)
