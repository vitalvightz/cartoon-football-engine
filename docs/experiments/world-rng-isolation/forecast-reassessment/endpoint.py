"""Check exact 3.5s endpoint, since the archived driver uses the last 3.4s frame.
Reuse the 96 existing live starts, advance a single additional tick to emit the
3.5s snapshot. Check the penultimate frame against the archived pair, not a new
seed search or new gameplay metric. Record last-touch side and actual holder separately.
"""
import json
from practice import lab,replay,moving_receiver
from practice.movement_replay import TEAM
def endpoint(case):
    p,v=moving_receiver.setup(case[1],*case[2:])
    s=lab.side(**TEAM);s.who[6].decision=75/99
    r=lab.Run(s,lab.side(**TEAM),case[0],lab.start(p.tolist(),tuple(p[6]),6))
    r._lib();replay.lib().pitch_moving(r.w,v.ctypes.data)
    f,t,e,c=r.go(3.5+1/120).told()
    def frame(q):return dict(time=float(q.t),side=int(q.side),holder=int(q.holder),progress=float(q.bx-p[6,0]))
    return dict(key=f'live/{case}/75',before=frame(f[-2]),at=frame(f[-1]),last_window=[[float(z.t),int(z.what),int(z.who),int(z.to)] for z in e if 3.4<float(z.t)<=3.50001])
if __name__=='__main__':
    for r in lab.many([(endpoint,c) for c in moving_receiver.cases() if not c[-1]]):print(json.dumps(r))
