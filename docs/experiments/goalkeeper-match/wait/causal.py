"""Same pre-thought State from original match; candidate sees identical world and beliefs.
No new gameplay parameters; State layout checked across versions."""
import ctypes as C, functools,subprocess,tempfile,json,sys
from pathlib import Path
from practice import lab
import numpy as np
ROOT=Path(__file__).resolve().parent; OLD=ROOT.parent/'gk-match-validation'
TEAM=dict(level=75,formation='4-3-3',keeping=75)
@functools.cache
def probe():
 with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'probe.cpp';so=Path(d)/'probe.so'
    p.write_text(r'''
#include "world.hpp"
#include <cstring>
using namespace pitch;using namespace mind;
extern "C" size_t size(){return sizeof(State);}
extern "C" bool dump(void* ptr,void* out,int k){auto& w=*static_cast<World*>(ptr);if(w.in_hands!=k)return false;std::memcpy(out,static_cast<State*>(&w),sizeof(State));return true;}
extern "C" bool observe(void* in,int k,float at,double catch_at,Inside* out){
 World w{};std::memcpy(static_cast<State*>(&w),in,sizeof(State));w.held_since=catch_at;w.watched=k;w.inside.t=at-1e-5f;w.run(w.now_tick+36);if(!w.caught)return false;*out=w.inside;return true;
}
extern "C" int play(void* in,int k,double catch_at,float* out){
 World w{};std::memcpy(static_cast<State*>(&w),in,sizeof(State));w.held_since=catch_at;w.run(int((catch_at+13)*120));int n=0;
 for(const auto& t:w.thoughts){if(t.who!=k||t.holder!=0||n>=40)continue;float* a=out+9*n++;a[0]=t.t;a[1]=int(t.chose.kind);a[2]=t.chose.who;a[3]=t.chose.worth;a[4]=t.chose.pace;a[5]=t.nearly.worth;a[6]=t.chose.x;a[7]=t.chose.y;a[8]=1;}
 for(size_t i=0;i<w.events.size();i++){auto e=w.events[i];if(e.what!=KICKED||e.who!=k)continue;float* a=out+9*40;a[0]=e.t;a[1]=e.kind;a[2]=e.to;a[3]=e.x;a[4]=e.y;a[5]=e.tx;a[6]=e.ty;a[7]=1;
 for(size_t j=i+1;j<w.events.size();j++){auto x=w.events[j];if(x.t>e.t+5||x.what==KICKED||x.what==GOAL||x.what==WIDE_OF||x.what==OUT||x.what==OFFSIDE)break;if(x.what==GOT||x.what==CAUGHT){a[8]=x.who/SIDE==k/SIDE?1:-1;break;}}
 break;}
 return n;
}''')
    subprocess.run(['g++','-std=c++17','-O3','-ffast-math','-fno-associative-math','-march=x86-64-v3','-shared','-fPIC','-I'+str(lab.HERE),str(p),lab.lib()._name,'-o',str(so)],check=True)
    h=C.CDLL(str(so));h.size.restype=C.c_size_t;h.dump.argtypes=[C.c_void_p,C.c_void_p,C.c_int];h.dump.restype=C.c_bool
    h.observe.argtypes=[C.c_void_p,C.c_int,C.c_float,C.c_double,C.c_void_p];h.observe.restype=C.c_bool
    h.play.argtypes=[C.c_void_p,C.c_int,C.c_double,C.c_void_p];h.play.restype=C.c_int
    return h
def one(task):
 idx,q,mode=task;r=q['row'];k=r['keeper'];seed=r['seed'];at=q['keeper_notes']['t'];caught=r['t']-r['held'];h=probe();p=ROOT/'states'/f'{idx}.bin'
 if mode=='base':
    a=lab.side(**TEAM);run=lab.Run(a,a,seed,sees_all=False).go(round(at*120)/120);f,_,e,_=run.told()
    with np.load(OLD/f'game-{seed}.npz') as z:assert np.array_equal(np.frombuffer(f,dtype=lab.Frame),z['frames'][:len(f)]) and np.array_equal(np.frombuffer(e,dtype=lab.Event),z['events'][:len(e)])
    state=C.create_string_buffer(h.size());assert h.dump(run.w,state,k);p.write_bytes(state.raw)
 else:
    b=p.read_bytes();assert len(b)==h.size();state=C.create_string_buffer(b,len(b))
 inside=lab.Inside();assert h.observe(state,k,at,caught,C.byref(inside));assert abs(inside.t-at)<.002;N=inside.notes
 options=[[int(v.kind),int(v.who),v.x,v.y,v.pace,v.worth,v.gain,v.price,v.effort,N.felt[i]] for i,v in enumerate(N.options[:N.n])]
 if mode=='base':
    old=q['keeper_notes']['options'][q['keeper_notes']['choice']];assert abs(options[N.chosen][5]-old[5])<1e-6 and options[N.chosen][:2]==old[:2]
 a=np.zeros((41,9),np.float32);n=h.play(state,k,caught,a.ctypes.data);release=a[40].tolist() if a[40,7] else None
 if mode=='base':assert release and abs(release[0]-r['t'])<.002 and int(release[2])==r['recipient'],(r,release)
 return dict(i=idx,seed=seed,label=q['label'],catch=caught,original_release=r['t'],keeper=k,thought=at,options=options,chosen=N.chosen,kept=bool(N.kept),thoughts=a[:n].tolist(),release=release)
if __name__=='__main__':
 mode=sys.argv[1];(ROOT/'states').mkdir(exist_ok=True);q=[x for x in json.loads((OLD/'DISTRIBUTION_TRACE.json').read_text()) if x['row']['hand']]
 lab.lib();probe();r=lab.many([(one,(i,x,mode)) for i,x in enumerate(q)])
 (ROOT/f'CAUSAL_{mode.upper()}.json').write_text(json.dumps(r,separators=(',',':'),allow_nan=False));print(mode,len(r),flush=True)
