import sys,os,json,ctypes as C,hashlib
import numpy as np
from pathlib import Path
from practice import replay,lab
sys.path.insert(0,str(Path('../whole-passage').resolve()))
from motion_diagnostic import Trace,decode,opt
def run(case,version):
 q=json.load(open('controls-'+version+'.json'))[case]
 p=q['initial'];v=np.array(q['velocity']);b=q['ball'];h=q['holder'];drift=q['key'][3]
 L=lab.lib();L.pitch_mixed_size.restype=C.c_size_t;L.pitch_mixed_trace.argtypes=[C.c_uint,C.c_char_p,C.c_char_p];assert L.pitch_mixed_size()==C.sizeof(Trace)
 path=Path(f'live-{version}-{case}.bin')
 L.pitch_mixed_trace((1<<20)|(1<<0),str(path.resolve()).encode(),None)
 a=lab.side(level=60 if drift==0 else 85,keeping=60 if drift==0 else 85,formation='4-3-3')
 r=lab.Run(a,a,q['seed'],lab.start(p,tuple(b),h),sees_all=False);r._lib();replay.lib().pitch_moving(r.w,np.ascontiguousarray(v).ctypes.data);r.go(4)
 F,T,E,_=r.told();L.pitch_mixed_trace(0,None,None);decode(path)
 actual=[[t.t,t.who,t.holder,opt(t.chose),opt(t.nearly),t.place_x,t.place_y]for t in T]
 assert actual==q['thoughts'],(case,version,'full scheduled thought divergence')
 events=[[e.t,e.what,e.who,e.to,e.kind,e.x,e.y,e.tx,e.ty]for e in E]
 assert events==q['events']
 frames=[[f.t,f.bx,f.by,f.bz,f.holder,list(f.x),list(f.y)]for f in F]
 assert frames==q['frames']
 path.unlink()
 print(case,version,len(T),len(E),len(F),flush=True)
if __name__=='__main__':
 for c in (14,22):run(c,sys.argv[1])
