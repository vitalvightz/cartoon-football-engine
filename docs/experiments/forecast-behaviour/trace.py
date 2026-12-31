"""Small causal inspection of the observed adverse and favourable matched live starts."""
import json,sys,ast
import numpy as np
from practice import lab,replay,moving_receiver
from practice.movement_replay import TEAM
CASES=(
 (74102,(0,0),False,False,False,False,False), # unresolved -> opponent, retention lost
 (74101,(0,-5),False,False,False,True,False), # mate -> opponent, same nominated receiver
 (74102,(5,0),False,False,False,True,False),  # unresolved -> receiver, progression gained
)

def play(case):
 seed,motion,wide,pressure,deep,mirror,focus=case
 pos,vel=moving_receiver.setup(motion,wide,pressure,deep,mirror,focus)
 r=lab.Run(lab.side(**TEAM),lab.side(**TEAM),seed,lab.start(pos.tolist(),tuple(pos[6]),6))
 r._lib();replay.lib().pitch_moving(r.w,vel.ctypes.data);r.go(3.5);return r

def action(o): return [int(o.kind),int(o.who),float(o.x),float(o.y),float(o.pace),float(o.worth)]
def record(r):
 f,t,e,_=r.told()
 return dict(thoughts=[[float(x.t),int(x.who),int(x.holder),action(x.chose)] for x in t],
             frames=[[float(x.t),float(x.bx),float(x.by),float(x.bz),int(x.holder),*list(x.x),*list(x.y)] for x in f],
             events=[[float(x.t),int(x.what),int(x.who),int(x.to),int(x.kind),float(x.x),float(x.y),float(x.tx),float(x.ty)] for x in e])

def inspect(r,who,t):
 v=r.inside(who,t-.00005)
 if v is None:return None
 n=v.notes; raw=[action(o) for o in n.options[:n.n]]; vals=[q[-1] for q in raw]
 spread=.5*(max(vals)-sorted(vals)[len(vals)//2]) if vals else None
 return dict(t=float(v.t),who=who,holder=int(n.holder),x=list(n.x),y=list(n.y),age=list(n.age),unsure=list(n.unsure),chosen=int(n.chosen),
             options=raw,felt=list(n.felt[:n.n]),spread=spread,doubt=float(n.doubt),sure=float(n.sure),kept=bool(n.kept))

if __name__=='__main__':
 if len(sys.argv)==1: print(json.dumps([record(play(c)) for c in CASES]))
 else:
    queries=json.load(open(sys.argv[1])); data=[]
    for i,who,t in queries:
        data.append(dict(case=i,info=inspect(play(CASES[i]),who,t)))
    print(json.dumps(data))
