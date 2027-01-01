"""Capture original tracked-run thoughts using existing observer shim."""
import sys,ctypes as C,json
from pathlib import Path
import numpy as np
from practice import lab,replay
from learning import ROOT,jobs
sys.path.insert(0,str(ROOT.parent.parent/'goalkeeper'))
from tracked_probe import lib as capture
def one(i,cut,j,k,q,seed):
    end=min(len(q[2]),cut+21);s=slice(cut,end);us,them,b,has,hit=(x[s] for x in q[:5]);n=len(b)
    v=np.nan_to_num((q[0][cut+1]-q[0][cut-1])*2.5)
    track=np.ascontiguousarray(np.c_[them.reshape(n,22),b,has,hit],dtype=np.float32);mates=np.ascontiguousarray(us.reshape(n,22),dtype=np.float32);speeds=np.ascontiguousarray(np.r_[v,np.zeros((11,2))],dtype=np.float64)
    team=lab.side(level=75,formation='4-3-3',keeping=75);out=[]
    for t in (0,.4,.8):
      r=lab.Run(team,team,seed,lab.start(np.r_[us[0],them[0]].clip([0,0],[105,68]).tolist(),tuple(b[0,:2])),sees_all=False);r._lib();replay.lib().pitch_track(r.w,track.ctypes.data,n,speeds.ctypes.data,mates.ctypes.data,k)
      info=lab.Inside();actual=np.zeros(47,dtype=np.float32)
      if not capture().capture(r.w,t,round((n-1)*24+6),C.byref(info),actual.ctypes.data):continue
      qt=min(info.t*5,n-1);idx=min(int(qt),n-2);f=qt-idx;expected=(1-f)*np.r_[us[idx],them[idx]]+f*np.r_[us[idx+1],them[idx+1]]
      obs=actual[3:].reshape(22,2);mask=np.arange(22)!=k
      assert np.max(np.abs(obs[mask]-expected[mask]))<.01
      note=info.notes
      out.append(dict(t=info.t,actual=int(actual[0]),perceived=note.holder,recipient=int(has[j-cut])+11,alt=note.future_holder,confidence=note.future_weight,chosen=note.chosen,options=[[o.kind,o.who,o.x,o.y,o.pace,o.worth,o.gain,o.price,o.effort,note.felt[h]] for h,o in enumerate(note.options[:note.n])],actual_cb=obs[k].tolist()))
    return dict(seed=seed,notes=out)
if __name__=='__main__':
 lab.lib();capture();rs=lab.many([(one,*r,8955000+k) for k,r in enumerate(jobs())]);(ROOT/(sys.argv[1]+'-learning-notes.json')).write_text(json.dumps(rs,separators=(',',':')))
