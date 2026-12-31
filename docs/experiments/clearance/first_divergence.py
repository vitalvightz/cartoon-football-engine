"""No runtime edits; pair the recorded decisions only until first material event difference."""
import collections,json,math,sys
from pathlib import Path
from practice import lab
from practice.movement_replay import TEAM
def target(e):return e[7:9]
def material(e,f):return e[1:5]!=f[1:5] or abs(e[0]-f[0])>.1 or math.dist(e[5:7],f[5:7])>.5 or math.dist(target(e),target(f))>.5
def opt(o):return [int(o.kind),int(o.who),float(o.x),float(o.y),float(o.pace),float(o.worth)]
def capture(job):
 seed,end=job;team=lab.side(**TEAM);r=lab.Run(team,team,seed,keeps=True).go(end)
 F,T,E,C=r.told()
 # all actual thoughts to this bounded point: identity/time, chosen raw value, perceived positions
 return {'seed':seed,'thoughts':[[round(q.t*120),int(q.who),int(q.holder),opt(q.chose)] for q in T],
         'frames':[[float(f.t),float(f.bx),float(f.by),int(f.holder),*f.x,*f.y] for f in F]}
if __name__=='__main__':
 a,b,output=sys.argv[1:]
 X,Y=[json.load(open(z)) for z in (a,b)];jobs=[]
 for x,y in zip(X,Y):
  if len(y['episodes'])<=len(x['episodes']):continue
  i=next((i for i,(e,f) in enumerate(zip(x['events'],y['events'])) if material(e,f)),min(len(x['events']),len(y['events'])))
  last=max(x['events'][i][0],y['events'][i][0]);jobs.append((x['seed'],min(90,last+.2)))
 lab.lib()
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(max_workers=4) as p: rows=list(p.map(capture,jobs))
 Path(output).write_text(json.dumps(rows,separators=(',',':')))
