"""Offline capture during a real pitch_track run, never World.look_into.
The original inspector restores State without the track pointers. The tiny
temporary shim uses the public World fields/methods only; production unchanged.
"""
import ctypes as C
import functools, subprocess, tempfile
from pathlib import Path
import numpy as np
from practice import lab,replay
from practice.movement_replay import TEAM
from keeper_probe import describe

@functools.cache
def lib():
    with tempfile.TemporaryDirectory() as d:
        src=Path(d)/'capture.cpp';out=Path(d)/'capture.so'
        src.write_text('''#include "world.hpp"
extern "C" bool capture(void* p, float at, int until, pitch::Inside* out, float* actual) {
    auto& w=*static_cast<pitch::World*>(p);
    w.watched=w.only; w.inside.t=at; w.run(until);
    if(!w.caught)return false;
    *out=w.inside;
    actual[0]=w.holder; actual[1]=w.ball.x; actual[2]=w.ball.y;
    for(int i=0;i<mind::ALL;i++){actual[3+2*i]=w.men[i].x;actual[4+2*i]=w.men[i].y;}
    return true;
}
''')
        subprocess.run(['g++','-std=c++17','-O2','-shared','-fPIC','-I'+str(lab.HERE),str(src),lab.lib()._name,'-o',str(out)],check=True)
        L=C.CDLL(str(out));L.capture.argtypes=[C.c_void_p,C.c_float,C.c_int,C.c_void_p,C.c_void_p];L.capture.restype=C.c_bool
        return L

def tracked_notes(q,seed,mirror,times):
    us,them,b,has,hit,v=q;n=len(b)
    track=np.ascontiguousarray(np.c_[them.reshape(n,22),b,has,hit],dtype=np.float32)
    mates=np.ascontiguousarray(us.reshape(n,22),dtype=np.float32)
    speeds=np.ascontiguousarray(np.r_[v,np.zeros((11,2))],dtype=np.float64)
    a=lab.side(**TEAM,keeping=75);out=[]
    for t in times:
        # Fresh replay for each timestamp: the note capture stops before the
        # movement tick, so restarting avoids replaying one thought.
        r=lab.Run(a,a,seed,lab.start(np.r_[us[0],them[0]].tolist(),tuple(b[0,:2])),sees_all=False)
        r._lib();replay.lib().pitch_track(r.w,track.ctypes.data,n,speeds.ctypes.data,mates.ctypes.data,0)
        info=lab.Inside();actual=np.zeros(47,dtype=np.float32)
        if not lib().capture(r.w,t,round((n-1)*24+6),C.byref(info),actual.ctypes.data):
            out.append(None);continue
        qtime=min(info.t*5,n-1);i=min(int(qtime),n-2);f=qtime-i
        expected=(1-f)*np.r_[us[i],them[i]]+f*np.r_[us[i+1],them[i+1]]
        observed=actual[3:].reshape(22,2)
        assert int(actual[0])==11+int(has[i])
        assert np.max(np.abs(observed[1:]-expected[1:]))<.001
        assert np.max(np.abs(actual[1:3]-((1-f)*b[i,:2]+f*b[i+1,:2])))<.001
        row=describe(info,mirror);row['actual_holder']=int(actual[0]);row['actual_defender']=observed[3].tolist();row['actual_receiver']=observed[21].tolist()
        if mirror:
            row['actual_defender'][1]=68-row['actual_defender'][1];row['actual_receiver'][1]=68-row['actual_receiver'][1]
        out.append(row)
    return out
