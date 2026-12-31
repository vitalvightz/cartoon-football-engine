"""Actual fresh common-catch cases; inspect at genuine thought times, never alter replay."""
import sys,json,numpy as np
from pathlib import Path
from practice import lab
ROOT=Path(__file__).resolve().parent
SEEDS=(8940156,8940180,8940249,8940206) # adverse progression case plus successful retention and favourable progression control
TEAM=dict(level=75,formation='4-3-3',keeping=75)
def one(q,mode):
 r=q[mode];seed=q['seed'];k=r['keeper'];a=lab.side(**TEAM);w=lab.Run(a,a,seed,sees_all=False).go(r['release']+.25);F,T,E,_=w.told()
 with np.load(ROOT/mode/f'game-{seed}.npz') as z:
    assert np.array_equal(np.frombuffer(F,dtype=lab.Frame),z['frames'][:len(F)]) and np.array_equal(np.frombuffer(E,dtype=lab.Event),z['events'][:len(E)])
 out=[]
 for t in T:
    if t.who!=k or t.holder!=0 or not r['catch']<=t.t<r['release']:continue
    n=w.inside(k,t.t-1e-5);assert n and abs(n.t-t.t)<.002
    N=n.notes;c=N.options[N.chosen];assert abs(c.worth-t.chose.worth)<1e-6
    opts=[(int(v.kind),int(v.who),v.x,v.y,v.worth,N.felt[i]) for i,v in enumerate(N.options[:N.n])]
    release=max((v for v in opts if v[0] in (2,3)),key=lambda x:x[4],default=None)
    wait=next((v for v in opts if v[0]==4),None)
    out.append(dict(t=float(t.t),age=float(t.t-r['catch']),chosen=opts[N.chosen],release=release,wait=wait,kept=bool(N.kept),doubt=N.doubt,sure=N.sure))
 return dict(seed=seed,mode=mode,catch=r['catch'],duration=r['duration'],progress10=r['progress10'],outcome=r['outcome'],thoughts=out)
if __name__=='__main__':
 mode=sys.argv[1];q=[x for x in json.loads((ROOT/'FIRST_COMMON.json').read_text()) if x['seed'] in SEEDS and x['changed'] and x['candidate']['long_lane_lost']]
 lab.lib();r=lab.many([(one,x,mode) for x in q]);(ROOT/f'FRESH_TRACE_{mode.upper()}.json').write_text(json.dumps(r,separators=(',',':')));print(mode,len(r),sum(len(x['thoughts']) for x in r))
