"""Offline use of the existing Moment and shot (no runtime edits)."""
import ctypes as C, functools, subprocess,tempfile,json
from pathlib import Path
import numpy as np
from practice import lab
from matches import ROOT
@functools.cache
def library():
    with tempfile.TemporaryDirectory() as d:
        src=Path(d)/'context.cpp'; out=Path(d)/'context.so'
        src.write_text(r"""
#include "mind/worth.hpp"
using namespace mind;
extern "C" void evaluate(const float* p,const float* v,int h,const float* ball,float* result) {
    Scene s{}; s.holder=h-11; s.stays=1;
    for(int i=0;i<ALL;i++){int j=(i+SIDE)%ALL; s.x[i]=LONG-p[2*j];s.y[i]=WIDE-p[2*j+1];s.vx[i]=-v[2*j];s.vy[i]=-v[2*j+1];}
    s.ball_x=LONG-ball[0];s.ball_y=WIDE-ball[1];
    Moment m;m.imagine(s,Taste{1.f,.05f});
    float chance[Moment::WAYS],good[Moment::WAYS],harm[Moment::WAYS];m.weigh(chance,good,harm);
    float hurried=m.hurried(), cur=shot(s,s.ball_x,s.ball_y,.75f,hurried);
    result[0]=m.worth();result[1]=cur;result[2]=good[Moment::HERE];result[3]=hurried;result[4]=m.loses(chance);
    // C eligibility and ranking on this static snapshot, not actual forecast or calibrated probability.
    float best=0;int target=-1;
    if(pass_can_reach_shot(LONG-s.ball_x,WIDE-s.ball_y,1.6f))
      for(int w=0;w<Moment::CARRY;w++)if(m.on[w]&&!m.loft[w]&&.15f+m.there[w]<=1.6f
           &&shot(s,m.tx[w],m.ty[w],.75f,0)>0) {
        float q=chance[w]*good[w]-(1-chance[w])*harm[w];if(q>best){best=q;target=w;}
      }
    result[5]=target;result[6]=best;
    if(target>=0){result[7]=chance[target];result[8]=LONG-m.tx[target];result[9]=WIDE-m.ty[target];result[10]=shot(s,m.tx[target],m.ty[target],.75f,0);result[11]=m.there[target];}
    // Evaluate each reachable receiver at same destination without selecting according to keeper position.
    for(int w=0;w<Moment::CARRY;w++){int k=12+5*w;result[k]=m.on[w]&&!m.loft[w]&&.15f+m.there[w]<=1.6f;result[k+1]=chance[w]*good[w]-(1-chance[w])*harm[w];result[k+2]=shot(s,m.tx[w],m.ty[w],.75f,0);result[k+3]=LONG-m.tx[w];result[k+4]=WIDE-m.ty[w];}
}
""")
        subprocess.run(['g++','-std=c++17','-O2','-shared','-fPIC','-I'+str(lab.HERE),str(src),lab.lib()._name,'-o',str(out)],check=True)
        f=C.CDLL(str(out)).evaluate;f.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p];f.restype=None
        return f
def evaluate(p,v,h,b):
    p,v,b=(np.ascontiguousarray(x,dtype=np.float32) for x in (p,v,b));r=np.full(232,np.nan,dtype=np.float32)
    library()(p.ctypes.data,v.ctypes.data,h,b.ctypes.data,r.ctypes.data)
    return r
def main():
    rows=[];data=json.loads((ROOT/'REPLAYS.json').read_text())
    for r in data:
        if r['mode']!='off' or r['lo'] not in (0,20):continue
        n=min(len(r['real']),len(r['ours'])); P=np.concatenate([r['us'],r['them']],axis=1); B=np.array(r['ball'])
        for j in (5,10,15):
            if j>=n:continue
            h=r['has'][j]
            if h<=0 or B[j,2]>1:continue
            p=P[j].copy();v=(P[j]-P[j-1])*5;v[0]=0
            b=B[j,:2];u=p.copy();u[0]=r['ours'][j];real=p[0].copy()
            assert np.max(abs(real-r['real'][j]))<.002
            a=evaluate(u,v,h+11,b);c=evaluate(p,v,h+11,b);target=int(a[5]);k=12+5*target if target>=0 else None
            # Defender screening diagnostic: nearest goal-side defender moved away from shot lane, solely offline.
            d=(p[1:11,0]<b[0]);line=p[1:11,0].min()
            dx=b[0];dy=b[1]-34;rad=np.hypot(dx,dy)
            proj=(p[1:11,0]*dx+(p[1:11,1]-34)*dy)/max(rad,.001)
            off=np.abs(p[1:11,0]*dy-(p[1:11,1]-34)*dx)/max(rad,.001)
            screen=np.where((proj>0)&(proj<rad),off,np.inf);s=int(np.argmin(screen))+1
            an=cn=None
            if screen[s-1]<2:
                pu=u.copy();pr=p.copy();pu[s]=pr[s]=(p[s,0], 1 if p[s,1]>34 else 67)
                an=evaluate(pu,v,h+11,b);cn=evaluate(pr,v,h+11,b)
            rows.append(dict(spell=r['spell'],cut=r['cut'],lo=r['lo'],t=j/5,holder=h+11,ball=b.tolist(),real=real.tolist(),ours=u[0].tolist(),end_residual=r['ours'][-1][0]-r['real'][-1][0],rad=rad,angle=float(np.arctan2(abs(dy),dx)),cover=int(d.sum()),line=float(line),screen=float(screen[s-1]) if np.isfinite(screen[s-1]) else None,
                 a=a[:12].tolist(),c=c[:12].tolist(),same_next=[float(a[k+i]) for i in range(5)] if k else None,real_same_next=[float(c[k+i]) for i in range(5)] if k else None,
                 screen_out_a=an[:5].tolist() if an is not None else None,screen_out_c=cn[:5].tolist() if cn is not None else None))
    # JSON null for unused NaNs
    def clean(x):
        if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
        if isinstance(x,list):return [clean(v) for v in x]
        if isinstance(x,float) and not np.isfinite(x):return None
        return x
    (ROOT/'CONTEXT_VALUES.json').write_text(json.dumps(clean(rows),separators=(',',':'),allow_nan=False))
    print('controlled snapshots',len(rows))
if __name__=='__main__':main()
