"""Exact ordinary thoughts; existing race reconstructed from captured notes; no runtime edits."""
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
static void summarize(const Mind& m, const Self& s, Now n, float* a) {
    race(m,s,n);
    float m0=n.first_mates;
    bool called=m.sees.calls!=NOBODY && n.t_caller<n.first_me+1;
    if(!called && n.first_me<n.first_mates){float left=LEFT_TO_ME*clamp((n.first_mates-n.first_me)/UNSURE,0,1)*(1-m.beyond[s.me]);n.t_mates+=left;n.first_mates+=left;n.mates_at_him+=left;}
    a[0]=n.t_me;a[1]=n.first_me;a[2]=m0;a[3]=n.first_mates;a[4]=n.first_them;a[5]=n.mine.x;a[6]=n.mine.y;a[7]=n.mate;a[8]=n.theirs;
    a[9]=likely(ours_leads(n,false)+n.start,n.out)*(1-m.beyond[n.mate]);
    a[10]=likely(ours_leads(n,true)+n.start,n.out)*(1-m.beyond[n.first_me<n.first_mates?s.me:n.mate]);
    a[11]=1-likely(leads(n.first_me,n.first_them,n.them_at_mine,n.me_at_him)+n.start,n.out)*likely(n.first_mates-n.first_me);
    a[12]=n.out;a[13]=n.start;a[14]=m.beyond[s.me];a[15]=m.sees.calls;
}
extern "C" bool capture_race(void* p,int rec,float at,float* a){
 auto& w=*static_cast<pitch::World*>(p);w.watched=rec;w.inside.t=at;w.run(int((at+.3f)*120));if(!w.caught)return false;
 auto& m=w.minds[rec];auto& z=w.inside.notes;auto s=w.feels(rec);bool away=rec>=SIDE;const auto& tm=w.sides[rec/SIDE].plan;
 a[0]=w.inside.t;a[1]=z.holder;a[2]=z.options[z.chosen].worth;a[3]=int(z.options[z.chosen].kind);a[4]=w.minds[rec].first.kind==Kind::go?0:1;
 a[5]=m.sees.ball_x;a[6]=m.sees.ball_y;a[7]=m.sees.ball_vx;a[8]=m.sees.ball_vy;
 a[9]=away?LONG-w.ball.x:w.ball.x;a[10]=away?WIDE-w.ball.y:w.ball.y;a[11]=(away?-1:1)*w.ball.vx;a[12]=(away?-1:1)*w.ball.vy;
 Now n{};place_everyone(m,s,tm,w.inside.t,n);for(int i=0;i<ALL;i++)n.x[i]=z.x[i],n.y[i]=z.y[i],n.doubt[i]=z.unsure[i]*z.unsure[i];
 summarize(m,s,n,a+13);
 Mind actual=m;auto& b=actual.sees;b.ball_x=a[9];b.ball_y=a[10];b.ball_vx=a[11];b.ball_vy=a[12];b.ball_z=w.ball.z;b.ball_vz=w.ball.vz;b.ball_rolls_at=w.ball.rolls_at;
 for(int i=0;i<ALL;i++){int j=away?(i+SIDE)%ALL:i;n.x[i]=away?LONG-w.men[j].x:w.men[j].x;n.y[i]=away?WIDE-w.men[j].y:w.men[j].y;n.vx[i]=(away?-1:1)*w.men[j].vx;n.vy[i]=(away?-1:1)*w.men[j].vy;}
 summarize(actual,s,n,a+29);return true;
}''')
        subprocess.run(['g++','-std=c++17','-O3','-ffast-math','-fno-associative-math','-march=x86-64-v3','-shared','-fPIC','-I'+str(lab.HERE),str(src),lab.lib()._name,'-o',str(out)],check=True)
        f=C.CDLL(str(out)).capture_race;f.argtypes=[C.c_void_p,C.c_int,C.c_float,C.c_void_p];f.restype=C.c_bool;return f
def option(o):return list(map(float,[o.kind,o.who,o.x,o.y,o.pace,o.worth,o.gain,o.price,o.effort]))
def one(task):
    q,thought=task;r=q['row'];seed=r['seed'];rec=r['recipient'];t=thought['t'];side=lab.side(**TEAM)
    with np.load(ROOT/f'game-{seed}.npz') as v:f0=v['frames'];e0=v['events']
    run=lab.Run(side,side,seed,sees_all=False).go(t+.25);F,T,E,_=run.told();f=np.frombuffer(F,dtype=lab.Frame);e=np.frombuffer(E,dtype=lab.Event)
    assert np.array_equal(f,f0[:len(f)]) and np.array_equal(e,e0[:len(e)])
    info=run.inside(rec,t-1e-5);assert info and abs(info.t-t)<.002;N=info.notes;chosen=N.options[N.chosen];assert abs(chosen.worth-thought['worth'])<1e-6
    a=np.zeros(45,np.float32);rr=lab.Run(side,side,seed,sees_all=False);rr._lib();assert probe()(rr.w,rec,t-1e-5,a.ctypes.data)
    assert abs(a[0]-t)<.002 and abs(a[2]-chosen.worth)<1e-6 and a[3]==int(chosen.kind)
    wins=[(i,v) for i,v in enumerate(N.options[:N.n]) if v.kind==1];go=[(i,v) for i,v in enumerate(N.options[:N.n]) if v.kind!=1]
    win=max(wins,key=lambda x:x[1].worth) if wins else None;other=max(go,key=lambda x:x[1].worth) if go else None
    names='t_me first_me unadjusted_mate first_mate first_opponent target_x target_y mate opponent p_without p_with price_fraction uncertainty prior offside call'.split()
    seen=dict(zip(names,map(float,a[13:29])));actual=dict(zip(names,map(float,a[29:45])))
    parity=win is None or np.hypot(seen['target_x']-win[1].x,seen['target_y']-win[1].y)<.01
    return dict(seed=seed,release=r['t'],label=q['label'],recipient=rec,t=t,relative=thought['relative'],first_contact=r['first_time'],recipient_min=r['recipient_min'],contact=r['first'],chosen=option(chosen),win=option(win[1]) if win else None,other=option(other[1]) if other else None,win_felt=float(N.felt[win[0]]) if win else None,other_felt=float(N.felt[other[0]]) if other else None,kept=bool(N.kept),doubt=N.doubt,sure=N.sure,ball_seen=a[5:9].tolist(),ball_actual=a[9:13].tolist(),seen=seen,actual=actual,target_parity=bool(parity))
if __name__=='__main__':
    cases=json.loads((ROOT/'DISTRIBUTION_CHOICE.json').read_text());keys={(x['seed'],x['t']) for x in cases}
    q=[x for x in json.loads((ROOT/'DISTRIBUTION_TRACE.json').read_text()) if (x['row']['seed'],x['row']['t']) in keys]
    tasks=[(x,t) for x in q for t in x['receiver_notes'] if t['holder']==-1 and t['relative']>=0]
    lab.lib();probe();r=lab.many([(one,t) for t in tasks]);(ROOT/'RECEIVING_RESPONSIBILITY.json').write_text(json.dumps(r,separators=(',',':'),allow_nan=False));print('cases',len(q),'thoughts',len(r),'parity',sum(x['target_parity'] for x in r))
    for x in r:
        print(x['seed'],x['label'],round(x['relative'],2),'chosen',x['chosen'][0],'W',*[round(v,5) for v in (x['win'] or [0]*9)[5:]],'GO',*[round(v,5) for v in x['other'][5:]],'kept',x['kept'],'seen',*[round(x['seen'][k],3) for k in ['first_me','first_mate','first_opponent','p_with','p_without','price_fraction']],'actual',*[round(x['actual'][k],3) for k in ['first_me','first_mate','first_opponent']],'target',x['target_parity'])
