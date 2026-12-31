"""Actual tracked notes in selected real clips; no retrospective tracked look_into."""
import ctypes as C,json
from pathlib import Path
import sys
import numpy as np
from practice import lab,replay
from replays import select,ROOT
sys.path.insert(0,str(Path(lab.__file__).resolve().parent.parent/'docs/experiments/goalkeeper'))
from tracked_probe import lib as capture
def choose(rows):
    out=[]
    for mode,lo,sign in [('off',20,1),('own',45,-1)]:
        q=[r for r in rows if (r['mode'],r['lo'])==(mode,lo)]
        delta=lambda r:r['ours'][-1][0]-r['real'][-1][0]
        out += [(r,'discrepant') for r in q if sign*delta(r)>3][:4]
        out += [(r,'near-match') for r in q if abs(delta(r))<=1][:2]
    return out
def one(r,label,q):
    mode,cut,seed=r['mode'],r['cut'],r['seed'];s=slice(cut,cut+21)
    us,them,b,has,hit=(x[s] for x in q[:5]);n=len(b);assert n==21
    v0=np.nan_to_num((q[0][cut+1]-q[0][max(0,cut-1)])*5/(1+(cut>0)))
    if mode=='own':
        v1=np.nan_to_num((q[1][cut+1]-q[1][max(0,cut-1)])*5/(1+(cut>0)))
        speeds=np.r_[v0,v1];holder=np.where(has<0,-1,has+11)
    else:speeds=np.r_[v0,np.zeros((11,2))];holder=has
    track=np.ascontiguousarray(np.c_[them.reshape(n,22),b,holder,hit],dtype=np.float32);mates=np.ascontiguousarray(us.reshape(n,22),dtype=np.float32)
    speeds=np.ascontiguousarray(speeds,dtype=np.float64);side=lab.side(level=75,formation='4-3-3',keeping=75);out=[]
    for t in (1.,2.,3.):
        run=lab.Run(side,side,seed,lab.start(np.r_[us[0],them[0]].clip([0,0],[105,68]).tolist(),tuple(b[0,:2])),sees_all=False);run._lib()
        replay.lib().pitch_track(run.w,track.ctypes.data,n,speeds.ctypes.data,mates.ctypes.data,0)
        info=lab.Inside();actual=np.zeros(47,dtype=np.float32)
        if not capture().capture(run.w,t,486,C.byref(info),actual.ctypes.data):continue
        a=info.t*5;j=min(int(a+1e-6),n-2);f=a-j;expected=np.r_[us[j],them[j]]*(1-f)+np.r_[us[j+1],them[j+1]]*f
        observed=actual[3:].reshape(22,2);want=-1 if has[j]<0 else int(has[j])+(11 if mode=='off' else 0)
        assert int(actual[0])==want and np.max(abs(observed[1:]-expected[1:]))<.002 and np.max(abs(actual[1:3]-(b[j,:2]*(1-f)+b[j+1,:2]*f)))<.002
        N=info.notes
        pp=np.c_[N.x,N.y];ball=np.array([N.ball_x,N.ball_y]);d=max(1,np.linalg.norm(ball-[0,34]));depth=min(d*.6,3+.07*min(d,30)+.28*max(0,d-30)+(5.5 if 0<=N.holder<11 else 0))
        ref=[max(.5,ball[0]/d*depth),34+(ball[1]-34)/d*depth]
        opts=[[int(o.kind),int(o.who),o.x,o.y,o.pace,o.worth,o.gain,o.price,o.effort,N.felt[i]] for i,o in enumerate(N.options[:N.n])]
        out.append(dict(t=info.t,actual_holder=want,holder=N.holder,actual=observed.tolist(),seen=pp.tolist(),age=list(N.age),unsure=list(N.unsure),ball=ball.tolist(),actual_ball=actual[1:3].tolist(),reference=ref,reference_note='derived from perceived ball/holder; loose or misclassified team can differ',real_keeper=expected[0].tolist(),real_future=us[min(j+8,n-1),0].tolist(),chosen=N.chosen,options=opts,future_holder=N.future_holder,future_weight=N.future_weight,risk=list(N.risk),next_holder=list(N.next_holder),next_keeper=[[N.next_x[h*22],N.next_y[h*22]] for h in range(2)]))
    return dict(mode=mode,spell=r['spell'],cut=cut,seed=seed,label=label,depth_residual=r['ours'][-1][0]-r['real'][-1][0],notes=out)
if __name__=='__main__':
    picks=choose(json.loads((ROOT/'REPLAYS.json').read_text()));jobs=select();lookup={(m,i,c):q for m,lo,hi,i,c,q,s in jobs}
    result=[one(r,label,lookup[(r['mode'],r['spell'],r['cut'])]) for r,label in picks]
    (ROOT/'TRACKED_NOTES.json').write_text(json.dumps(result,separators=(',',':')));print('captured',len(result),'clips',sum(len(r['notes']) for r in result),'thoughts',flush=True)
