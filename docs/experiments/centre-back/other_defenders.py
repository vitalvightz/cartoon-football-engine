"""Same central B controls, other outfield observers, short unforced starts."""
import itertools,json
import numpy as np
from practice import lab,replay
from practice.movement_replay import TEAM
from probe import setup,describe
def trial(who,variant,mirror,seed):
    p,v,b=setup('B',0,variant,mirror)
    side=lab.side(**TEAM,keeping=75)
    r=lab.Run(side,side,seed,lab.start(p.tolist(),tuple(b),20),sees_all=False)
    r._lib();replay.lib().pitch_moving(r.w,np.ascontiguousarray(v).ctypes.data);r.go(.7)
    return dict(who=who,variant=variant,mirror=mirror,seed=seed,trace=describe(r.inside(who,0),mirror))
if __name__=='__main__':
    print(json.dumps([trial(*a) for a in itertools.product((1,3,6,9),range(4),(False,True),range(88001,88003))],separators=(',',':')))
