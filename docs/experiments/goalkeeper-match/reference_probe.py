"""Read-only exact reference/forecast capture. No simulation changes."""
import ctypes as C,functools,subprocess,tempfile,json
from pathlib import Path
import numpy as np
from practice import lab,replay
from replays import select,ROOT
@functools.cache
def lib():
    with tempfile.TemporaryDirectory() as d:
        src=Path(d)/'reference.cpp';out=Path(d)/'reference.so'
        src.write_text(r"""
#include "world.hpp"
#include "mind/sight.hpp"
#include "mind/worth.hpp"
using namespace mind;
extern "C" bool capture_ref(void* p,float at,int until,float* a) {
    auto& w=*static_cast<pitch::World*>(p);w.watched=0;w.inside.t=at;w.run(until);
    if(!w.caught)return false;
    auto& m=w.minds[0];const Notes& n=w.inside.notes;int h=n.holder;
    a[0]=w.inside.t;a[1]=w.holder;a[2]=h;a[3]=m.place_x;a[4]=m.place_y;
    a[5]=n.future_holder;a[6]=n.future_weight;a[7]=n.ball_x;a[8]=n.ball_y;
    if(h<SIDE||h>=ALL||n.next_holder[1]!=h||m.sees.restart||m.sees.in_hands!=NOBODY)return true;
    const Seen raw=m.sees.who[h];Seen k=raw;drift(k,std::max(0.f,float(w.inside.t)-k.at),wanders(far(k.x,k.y,n.ball_x,n.ball_y)));
    float uncovered=1, line=LONG;
    for(int i=1;i<SIDE;i++)if(m.sees.playing[i]){Seen z=m.sees.who[i];drift(z,std::max(0.f,float(w.inside.t)-z.at),wanders(far(z.x,z.y,n.ball_x,n.ball_y)));uncovered*=1-in_his_way(n.x[i],n.y[i],z.vx,z.vy,n.unsure[i]*n.unsure[i],n.x[h],n.y[h],0);line=std::min(line,n.x[i]);}
    // Existing constants, not new parameters. Recompute the original reference solely as a parity guard.
    Point old=keeps_goal(n.ball_x+k.vx*carries(1.5f),n.ball_y+k.vy*carries(1.5f),false);
    Point inertial{clamp(n.x[h]+k.vx*carries(1.6f),0,LONG),clamp(n.y[h]+k.vy*carries(1.6f),0,WIDE)};
    float to=far(n.x[h],n.y[h],0,MIDDLE)+.1f;
    float more=.55f*uncovered*clamp((to-20)/10,0,1)*1.6f*1.6f;
    Point pred{clamp(n.x[h]+k.vx*carries(1.6f)-n.x[h]/to*more,0,LONG),clamp(n.y[h]+k.vy*carries(1.6f)+(MIDDLE-n.y[h])/to*more,0,WIDE)};
    Point exact{n.next_x[1][h],n.next_y[1][h]};
    Point anchor=keeps_goal(exact.x,exact.y,false), inert=keeps_goal(inertial.x,inertial.y,false);
    a[9]=old.x;a[10]=old.y;a[11]=anchor.x;a[12]=anchor.y;a[13]=inert.x;a[14]=inert.y;a[15]=uncovered;a[16]=line;
    a[17]=exact.x;a[18]=exact.y;a[19]=pred.x;a[20]=pred.y;a[21]=n.x[h];a[22]=n.y[h];
    a[23]=w.ball.x;a[24]=w.ball.y;a[25]=m.doing.x;a[26]=m.doing.y;a[27]=1;
    return true;
}
""")
        subprocess.run(['g++','-std=c++17','-O2','-shared','-fPIC','-I'+str(lab.HERE),str(src),lab.lib()._name,'-o',str(out)],check=True)
        f=C.CDLL(str(out)).capture_ref;f.argtypes=[C.c_void_p,C.c_float,C.c_int,C.c_void_p];f.restype=C.c_bool
        return f
def capture(run,t,until):
    a=np.zeros(28,np.float32)
    if not lib()(run.w,t,until,a.ctypes.data):return None
    if a[27]:
        assert np.linalg.norm(a[3:5]-a[9:11])<.002,(a[3:5],a[9:11])
        assert np.linalg.norm(a[17:19]-a[19:21])<.002,(a[17:19],a[19:21])
    return a.tolist()
def real_clip(r,q):
    cut=r['cut'];sl=slice(cut,cut+21);us,them,b,has,hit=(x[sl] for x in q[:5]);n=len(b)
    v=np.nan_to_num((q[0][cut+1]-q[0][max(0,cut-1)])*5/(1+(cut>0)))
    track=np.ascontiguousarray(np.c_[them.reshape(n,22),b,has,hit],dtype=np.float32)
    mates=np.ascontiguousarray(us.reshape(n,22),dtype=np.float32);speeds=np.ascontiguousarray(np.r_[v,np.zeros((11,2))],dtype=np.float64);side=lab.side(level=75,formation='4-3-3',keeping=75)
    out=[]
    for t in (1.,2.,3.):
        run=lab.Run(side,side,r['seed'],lab.start(np.r_[us[0],them[0]].clip([0,0],[105,68]).tolist(),tuple(b[0,:2])),sees_all=False);run._lib()
        replay.lib().pitch_track(run.w,track.ctypes.data,n,speeds.ctypes.data,mates.ctypes.data,0)
        a=capture(run,t,486)
        if a is None:continue
        j=min(int(a[0]*5+1e-6),n-2);f=a[0]*5-j
        # Same actual track guard, holder plus ball for eligible rows.
        assert int(a[1])==(-1 if has[j]<0 else int(has[j])+11)
        if a[27]:assert np.max(abs(np.array(a[23:25])-(b[j,:2]*(1-f)+b[j+1,:2]*f)))<.002
        out.append(dict(spell=r['spell'],cut=cut,seed=r['seed'],end_residual=r['ours'][-1][0]-r['real'][-1][0],values=a))
    return out
def control(r,t,seed,shift):
    j=round(t*5);p=np.r_[r['us'][j],r['them'][j]];p[0]=r['ours'][j];b=np.array(r['ball'][j][:2]);h=r['has'][j]+11
    four=np.argsort(p[1:11,0])[:4]+1;p[four,0]+=shift
    d=np.linalg.norm(p[:,None]-p[None],axis=2)+np.eye(22)*999
    if np.min(d)<.8 or (p<0).any() or (p>[105,68]).any():return None
    side=lab.side(level=75,formation='4-3-3',keeping=75)
    run=lab.Run(side,side,seed,lab.start(p.tolist(),tuple(b),h),sees_all=False);run._lib()
    return dict(spell=r['spell'],time=t,seed=seed,shift=shift,values=capture(run,0,10))
if __name__=='__main__':
    rows=[r for r in json.loads((ROOT/'REPLAYS.json').read_text()) if r['mode']=='off' and r['lo']==20]
    by={r['spell']:r for r in rows};jobs=select();lookup={(m,i,c):q for m,lo,hi,i,c,q,s in jobs}
    orig={ (r['spell'],r['cut'],n['t']):n for r in json.loads((ROOT/'CONTEXT_NOTES.json').read_text()) for n in r['notes']}
    lab.lib();results=[z for batch in lab.many([(real_clip,r,lookup[('off',r['spell'],r['cut'])]) for r in rows]) for z in batch]
    for r in results:
        a=r['values'];old=orig[r['spell'],r['cut'],a[0]]
        assert a[1]==old['actual_holder'] and a[2]==old['holder'] and a[5]==old['future_holder'] and abs(a[6]-old['future_weight'])<1e-6
    controls=[control(by[c],t,8940100+s,h) for c,t in ((156,3),(251,2),(590,3)) for s in range(4) for h in (-3,0,3)]
    (ROOT/'REFERENCE_PROBE.json').write_text(json.dumps(dict(tracked=results,controls=controls),separators=(',',':')))
    print('read-only captured',len(results),'controls',sum(x is not None for x in controls))
