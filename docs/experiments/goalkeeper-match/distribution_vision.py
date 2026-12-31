"""Read-only exact ball beliefs at selected actual receiver thoughts.
The existing race evaluator is an approximation, not the actual choice engine.
"""
import ctypes as C,functools,subprocess,tempfile,json,numpy as np
from pathlib import Path
from practice import lab,pass_contact
from matches import ROOT,TEAM
@functools.cache
def lib():
    with tempfile.TemporaryDirectory() as d:
        src=Path(d)/'vision.cpp';out=Path(d)/'vision.so'
        src.write_text(r'''
#include "world.hpp"
#include "mind/sight.hpp"
using namespace mind;
extern "C" bool capture(void* p,int rec,float at,float* a){
 auto& w=*static_cast<pitch::World*>(p); w.watched=rec; w.inside.t=at;w.run(int((at+.3f)*120));
 if(!w.caught)return false;auto& m=w.minds[rec];auto& n=w.inside.notes;auto s=w.feels(rec);bool away=rec>=SIDE;
 a[0]=w.inside.t;a[1]=n.holder;a[2]=n.options[n.chosen].worth;a[3]=n.options[n.chosen].kind==Kind::win;
 a[4]=m.sees.ball_x;a[5]=m.sees.ball_y;a[6]=m.sees.ball_vx;a[7]=m.sees.ball_vy;a[8]=m.sees.ball_z;a[9]=m.sees.ball_rolls_at;
 a[10]=away?LONG-w.ball.x:w.ball.x;a[11]=away?WIDE-w.ball.y:w.ball.y;a[12]=(away?-1:1)*w.ball.vx;a[13]=(away?-1:1)*w.ball.vy;a[14]=w.ball.z;
 for(int i=0;i<ALL;i++){
  int j=away?(i+SIDE)%ALL:i;Seen z=m.sees.who[i];drift(z,std::max(0.f,float(w.inside.t)-z.at),wanders(far(z.x,z.y,m.sees.ball_x,m.sees.ball_y)));
  int off=15+i*8;a[off]=n.x[i];a[off+1]=n.y[i];a[off+2]=i==s.me?s.vx:z.vx;a[off+3]=i==s.me?s.vy:z.vy;
  a[off+4]=away?LONG-w.men[j].x:w.men[j].x;a[off+5]=away?WIDE-w.men[j].y:w.men[j].y;a[off+6]=(away?-1:1)*w.men[j].vx;a[off+7]=(away?-1:1)*w.men[j].vy;
 }
 return true;
}
''')
        subprocess.run(['g++','-std=c++17','-O2','-shared','-fPIC','-I'+str(lab.HERE),str(src),lab.lib()._name,'-o',str(out)],check=True)
        f=C.CDLL(str(out)).capture;f.argtypes=[C.c_void_p,C.c_int,C.c_float,C.c_void_p];f.restype=C.c_bool;return f
def one(row):
    side=lab.side(**TEAM);run=lab.Run(side,side,row['seed'],sees_all=False);run._lib();a=np.zeros(15+22*8,np.float32)
    assert lib()(run.w,row['receiver'],row['thought']-1e-5,a.ctypes.data)
    assert abs(a[0]-row['thought'])<.002 and abs(a[2]-row['chosen'][5])<1e-6
    s=a[15:].reshape(22,8);me=row['receiver']%11
    def race(p,b,v):
        t=pass_contact.race(p,b,v);t[0]=99
        return [float(t[me]),float(np.min(t[1:11])),float(np.min(t[11:]))]
    actual=race(s[:,4:],a[10:12],a[12:14]);both=race(s[:,:4],a[4:6],a[6:8]);vs=race(s[:,:4],a[4:6],a[12:14]);place=race(s[:,:4],a[10:12],a[12:14])
    return dict(seed=row['seed'],t=row['t'],label=row['label'],receiver=row['receiver'],seen_ball=a[4:10].tolist(),actual_ball=a[10:15].tolist(),actual=actual,seen_all=both,seen_players_true_velocity=vs,seen_players_true_ball=place)
if __name__=='__main__':
    r=json.loads((ROOT/'DISTRIBUTION_CHOICE.json').read_text());lab.lib();out=lab.many([(one,x) for x in r]);(ROOT/'DISTRIBUTION_VISION.json').write_text(json.dumps(out,separators=(',',':'),allow_nan=False));print(json.dumps(out,indent=1))
