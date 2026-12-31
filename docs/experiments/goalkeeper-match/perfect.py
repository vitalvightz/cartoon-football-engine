"""Bounded paired sight diagnostic on actual match-discovered clips."""
import json,numpy as np
from practice import lab,replay
from replays import select,ROOT
def run(r,label,q):
    mode,cut,seed=r['mode'],r['cut'],r['seed']
    if mode=='off':
        s=slice(cut,cut+21);us,them,b,has,hit=(x[s] for x in q[:5])
        v=np.nan_to_num((q[0][cut+1]-q[0][max(0,cut-1)])*5/(1+(cut>0)))
        w=replay.defend((us,them,b,has,hit,v),seed,only=0,ratings={'keeping':75},sees_all=True)[:,0]
    else:w=replay.offer(q,cut,0,seed,seconds=4,ratings={'keeping':75},sees_all=True)
    return dict(mode=mode,lo=r['lo'],spell=r['spell'],cut=cut,seed=seed,label=label,real=r['real'],normal=r['ours'],perfect=w.tolist())
if __name__=='__main__':
    rows=json.loads((ROOT/'REPLAYS.json').read_text());jobs=select();lookup={(m,i,c):q for m,lo,hi,i,c,q,s in jobs};picks=[]
    for mode,lo,sign in [('off',20,1),('own',45,-1)]:
        p=[r for r in rows if (r['mode'],r['lo'])==(mode,lo)];delta=lambda r:r['ours'][-1][0]-r['real'][-1][0]
        picks.extend((r,'discrepant') for r in p if sign*delta(r)>3)
        picks.extend((r,'near-match') for r in [x for x in p if abs(delta(x))<=1][:2])
    lab.lib();out=lab.many([(run,r,label,lookup[(r['mode'],r['spell'],r['cut'])]) for r,label in picks])
    (ROOT/'PERFECT.json').write_text(json.dumps(out,separators=(',',':')));print('perfect-sight',len(out),flush=True)
