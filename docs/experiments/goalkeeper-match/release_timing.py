"""Diagnostic held-ball forks only; untouched production, same actual pre-release checkpoint."""
import ctypes as C,functools,subprocess,tempfile,json,numpy as np
from pathlib import Path
from practice import lab
from matches import ROOT,TEAM
@functools.cache
def probe():
    with tempfile.TemporaryDirectory() as d:
        src=Path(d)/'probe.cpp';out=Path(d)/'probe.so'
        src.write_text(r'''
#include "world.hpp"
#include "mind/think.cpp"
using namespace mind;
using pitch::World;
static void opt(const Option& o,float* a){a[0]=int(o.kind);a[1]=o.who;a[2]=o.x;a[3]=o.y;a[4]=o.pace;a[5]=o.worth;}
extern "C" bool prospective(void* p,int rec,float at,float* a){
 auto& w=*static_cast<World*>(p);w.watched=rec;w.inside.t=at;w.run(int((at+.3f)*120));if(!w.caught)return false;
 auto& m=w.minds[rec];auto& z=w.inside.notes;auto s=w.feels(rec);const auto& tm=w.sides[rec/SIDE].plan;const auto& g=tm.plan;
 float now=w.inside.t;Now n{};place_everyone(m,s,tm,now,n);for(int i=0;i<ALL;i++)n.x[i]=z.x[i],n.y[i]=z.y[i],n.doubt[i]=z.unsure[i]*z.unsure[i];
 // Diagnostic reuse of existing standing-wait horizon, hope and time/trust discount, only keep safe=true with ball held.
 const Taste taste{(1.6f-1.2f*g.directness)*(1+std::exp(-(now-m.turned_over_at)/4)*(.6f-1.2f*g.on_win)),0};
 Moment here,there;here.imagine(moment(m,n,s.me,.15f,s.me,{m.sees.ball_x,m.sees.ball_y},.15f),taste,s.rated.passing);
 float as_it_is=here.worth(),lets_go=-1;for(int i=0;i<z.n;i++)lets_go=std::max(lets_go,z.options[i].gain);
 const float t=.7f;Scene c=moment(m,n,s.me,t,s.me,{m.sees.ball_x,m.sees.ball_y},t);c.safe=true;c.vx[s.me]=c.vy[s.me]=0;
 there.imagine(c,taste);float future=there.worth(),sure=trust(t),hope=std::max(0.f,as_it_is-lets_go);
 a[0]=now;a[1]=z.holder;a[2]=z.options[z.chosen].worth;a[3]=lets_go;a[4]=as_it_is;a[5]=future;a[6]=hope;a[7]=(sure*future+(1-sure)*as_it_is)*std::exp(-W.later*2*g.tempo*t)-hope;a[8]=W.later*2*g.tempo;a[9]=w.in_hands==rec;return true;
}
extern "C" int branches(void* p,int rec,float release,float caught,float* a,float* events){
 auto& orig=*static_cast<World*>(p);if(orig.in_hands!=rec||orig.holder!=rec)return -1;
 World held{};static_cast<pitch::State&>(held)=orig;held.ready_at=caught+7.5;held.run(int(std::ceil((caught+7.5)*120))-1);
 int n=0;for(const auto& t:held.thoughts){if(t.who!=rec||t.holder!=0||n>=32)continue;float* q=a+13*n++;q[0]=t.t;opt(t.chose,q+1);opt(t.nearly,q+7);}
 // Single fixed diagnostic delay, not selected using future information.
 World delayed{};static_cast<pitch::State&>(delayed)=orig;delayed.ready_at=release+.7;delayed.run(int(std::ceil((release+.7+5)*120)));
 int i=0;for(const auto& e:delayed.events){if(i>=80)break;float* q=events+8*i++;q[0]=e.t;q[1]=e.what;q[2]=e.who;q[3]=e.to;q[4]=e.kind;q[5]=e.x;q[6]=e.y;q[7]=1;}
 return n;
}''')
        subprocess.run(['g++','-std=c++17','-O3','-ffast-math','-fno-associative-math','-march=x86-64-v3','-shared','-fPIC','-I'+str(lab.HERE),str(src),lab.lib()._name,'-o',str(out)],check=True)
        h=C.CDLL(str(out));h.prospective.argtypes=[C.c_void_p,C.c_int,C.c_float,C.c_void_p];h.prospective.restype=C.c_bool
        h.branches.argtypes=[C.c_void_p,C.c_int,C.c_float,C.c_float,C.c_void_p,C.c_void_p];h.branches.restype=C.c_int;return h
def one(q):
    r=q['row'];k=r['keeper'];seed=r['seed'];t=r['t'];catch=t-r['held'];nt=q['keeper_notes']['t'];side=lab.side(**TEAM);fork=(round(t*120)-1)/120
    with np.load(ROOT/f'game-{seed}.npz') as z:f0=z['frames'];e0=z['events']
    run=lab.Run(side,side,seed,sees_all=False).go(fork);F,T,E,_=run.told();f=np.frombuffer(F,dtype=lab.Frame);e=np.frombuffer(E,dtype=lab.Event)
    assert np.array_equal(f,f0[:len(f)]) and np.array_equal(e,e0[:len(e)]),(seed,t)
    assert any(x['what']==7 and x['who']==k and abs(x['t']-catch)<.002 for x in e)
    original=q['keeper_notes']['options'][q['keeper_notes']['choice']]
    best=max((x for x in q['keeper_notes']['options'] if x[0] in (2,3)),key=lambda x:x[5])
    a=np.zeros((32,13),np.float32);events=np.zeros((80,8),np.float32)
    run._lib();n=probe().branches(run.w,k,t,catch,a.ctypes.data,events.ctypes.data);assert n>=0
    rr=lab.Run(side,side,seed,sees_all=False);rr._lib();p=np.zeros(10,np.float32)
    assert probe().prospective(rr.w,k,nt-1e-5,p.ctypes.data)
    assert abs(p[0]-nt)<.002 and abs(p[2]-original[5])<1e-6 and p[9]==1,(seed,t,p,original)
    possible=[]
    for row in a[:n]:
        # best raw offered release (chosen/nearby, exactly as recorded), not a new option.
        opts=[row[1:7],row[7:13]];o=max(opts,key=lambda v:v[5])
        if int(o[0]) not in (2,3) or int(o[1])<0:continue
        delay=float(row[0]-t);possible.append(dict(time=float(row[0]),delay=delay,kind=int(o[0]),who=int(o[1]),x=float(o[2]),y=float(o[3]),chance=float(o[4]),value=float(o[5]),discounted=float(o[5]*np.exp(-p[8]*max(0,delay)))))
    events=events[events[:,7]>0]
    releases=[(i,v) for i,v in enumerate(events) if int(v[1])==1 and int(v[2])==k]
    release=None;control='unresolved';first=None
    if releases:
        i,v=releases[0];release=v.tolist();team=k//11
        for e in events[i+1:]:
            if e[0]>v[0]+5 or int(e[1]) in (1,8,9,10,11):break
            if int(e[1]) in (2,7):first=e.tolist();control='own' if int(e[2])//11==team else 'opponent';break
    return dict(seed=seed,t=t,catch=catch,keeper=k,label=q['label'],kind=r['kind'],original_control=r['control'],original_choice=original,original_best=best,prospective=dict(zip('thought holder chosen best current_scene future_scene hope wait later safe'.split(),map(float,p))),opportunities=possible,delayed_release=release,delayed_control=control,delayed_first=first)
if __name__=='__main__':
    q=[x for x in json.loads((ROOT/'DISTRIBUTION_TRACE.json').read_text()) if x['row']['hand']]
    lab.lib();probe();r=lab.many([(one,x) for x in q]);(ROOT/'RELEASE_TIMING.json').write_text(json.dumps(r,separators=(',',':'),allow_nan=False));print('rows',len(r))
    for x in r:
        vals=x['opportunities'];base=x['original_best'][5];short=[v for v in vals if v['delay']<=.7];best=max(vals,key=lambda v:v['discounted'],default=None);sh=max(short,key=lambda v:v['discounted'],default=None)
        print(x['seed'],x['label'],'base',round(base,5),'wait',round(x['prospective']['wait'],5),'short',round(sh['discounted'],5) if sh else None,'best',round(best['discounted'],5) if best else None,'delay',round(best['delay'],2) if best else None,'fixed',x['delayed_control'],'release delay',round(x['delayed_release'][0]-x['t'],2) if x['delayed_release'] else None)
