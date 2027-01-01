"""Diagnostic frozen attacker replay; same actual original ball and two attackers, both CBs autonomous.
No collision outcomes inferred, as practice replay follows the original ball.
"""
from pathlib import Path
import json,sys,ctypes as C
import numpy as np
from practice import lab,replay
from clean import fixture,opt
def run(a):
    p,v=fixture(a['case'],a['mirror'])
    active=(0,2,3,11,20,21)
    changes=tuple(lab.change(0,'off',i) for i in range(22) if i not in active)
    side=lab.side(level=75,formation='4-3-3',keeping=75,strict=.5)
    r=lab.Run(side,side,9901000+a['mirror'],lab.start(p.tolist(),tuple(p[20]),20),changes=changes,keeps=False,sees_all=False)
    L=r._lib();L.pitch_coach_start.argtypes=[C.c_void_p];L.pitch_coach_start(r.w)
    rows=[]
    for f in a['frames'][::2]:
        row=np.c_[f['x'][11:],f['y'][11:]].ravel().tolist()
        q=f['holder']; touch=int(any(abs(e[0]-f['t'])<.1 for e in a['events']))
        rows.append(row+f['ball']+[(q+11)%22 if q>=0 else -1,touch])
    rows=np.ascontiguousarray(rows,dtype=np.float32);v=np.ascontiguousarray(v,dtype=np.float64)
    replay.lib().pitch_track(r.w,rows.ctypes.data,len(rows),v.ctypes.data,None,-1)
    F,T,E,_=r.go(3).told()
    return dict(case=a['case'],mirror=a['mirror'],frames=[dict(t=f.t,x=list(f.x),y=list(f.y),ball=[f.bx,f.by,f.bz],holder=f.holder) for f in F],
           thoughts=[dict(t=t.t,who=t.who,holder=t.holder,chosen=opt(t.chose),nearly=opt(t.nearly)) for t in T if t.who in (2,3)])
if __name__=='__main__':
    rows=json.load(open('clean.json'))
    rows=[a for a in rows if a['cue']=='ordinary' and a['case'] in ('runner_moves','support','wide')]
    lab.lib();rs=lab.many([(run,a) for a in rows]);Path(sys.argv[1]).write_text(json.dumps(rs,separators=(',',':')))
