"""Deterministically revisit selected ordinary-match seeds without saving all 640 replays."""
import json,sys
from pathlib import Path
from practice import lab
def record(seed):
    a=lab.side(level=75,formation='4-3-3')
    f,t,e,_=lab.play(a,a,120,seed)
    return dict(seed=seed,frames=[(round(float(x.t),3),int(x.holder),float(x.bx),float(x.by),[float(v) for v in x.x],[float(v)for v in x.y]) for x in f],
      thoughts=[(round(float(x.t),3),int(x.who),int(x.holder),int(x.chose.kind),float(x.chose.x),float(x.chose.y),float(x.chose.pace),float(x.chose.gain),float(x.chose.price),float(x.chose.effort),float(x.chose.worth),float(x.place_x),float(x.place_y))for x in t],
      events=[(round(float(x.t),3),int(x.what),int(x.who),int(x.to),int(x.kind))for x in e])
if __name__=='__main__':
    out,*seeds=sys.argv[1:]
    Path(out).write_text(json.dumps([record(int(s))for s in seeds]))
