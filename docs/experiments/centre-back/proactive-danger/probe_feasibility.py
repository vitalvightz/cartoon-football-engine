from pathlib import Path
import ctypes as C, json, math, numpy as np
from practice import lab,replay
from freeze import fixture,opt
H=Path(__file__).resolve().parent
def run(a,j,who,delay,gear):
    p,v=fixture(a['case'],a['mirror'])
    active=(0,2,3,11,20,21)
    changes=tuple(lab.change(0,'off',i) for i in range(22) if i not in active)
    side=lab.side(level=75,formation='4-3-3',keeping=75,strict=.5)
    r=lab.Run(side,side,9901000+a['mirror'],lab.start(p.tolist(),tuple(p[20]),20),changes=changes,keeps=False,sees_all=False)
    L=r._lib();L.pitch_coach_start.argtypes=[C.c_void_p];L.pitch_coach_start(r.w)
    rows=[]
    for f in a['frames'][::2]:
        row=np.c_[f['x'][11:],f['y'][11:]].ravel().tolist()
        q=f['holder'];touch=int(any(abs(e[0]-f['t'])<.1 for e in a['events']))
        rows.append(row+f['ball']+[(q+11)%22 if q>=0 else -1,touch])
    rows=np.ascontiguousarray(rows,dtype=np.float32);v=np.ascontiguousarray(v,dtype=np.float64)
    replay.lib().pitch_track(r.w,rows.ctypes.data,len(rows),v.ctypes.data,None,-1)
    n=next(n for n in a['notes'] if n['who']==who)
    o=n['options'][j]
    pace=gear if gear>0 else o[4]
    L.pitch_probe.argtypes=[C.c_int,*[C.c_double]*5]
    L.pitch_probe(who if j>=0 else -1,n['t']+delay,2.0,o[2],o[3],pace)
    F,T,E,_=r.go(3).told()
    return dict(case=a['case'],mirror=a['mirror'],who=who,option=j,delay=delay,pace=pace,option_value=o,
      frames=[dict(t=f.t,x=list(f.x),y=list(f.y),ball=[f.bx,f.by,f.bz],holder=f.holder) for f in F],
      thoughts=[dict(t=t.t,who=t.who,holder=t.holder,chosen=opt(t.chose)) for t in T if t.who in (2,3)])
if __name__=='__main__':
    rows=[a for a in json.load(open(H/'clock-base.json')) if a['cue']=='ordinary' and a['case']=='runner_moves']
    jobs=[]
    for a in rows:
      # Select the deepest sensible existing option per defender: x more goal-side
      # and y within 4m of current perceived carrier lane. Never use future attack path.
      for who in (2,3):
        n=next(n for n in a['notes'] if n['who']==who)
        idx=min((k for k,o in enumerate(n['options']) if o[0]==0 and abs(o[3]-n['ball'][1])<4 and o[2]<n['seen'][who][0]),key=lambda k:n['options'][k][2])
        jobs.extend((run,a,idx,who,d,g) for d in (0,.9) for g in (0,1))
      jobs.append((run,a,-1,3,0,0))
    lab.lib()
    R=lab.many(jobs)
    (H/'FEASIBILITY.json').write_text(json.dumps(R,separators=(',',':')))
    print(len(R))
