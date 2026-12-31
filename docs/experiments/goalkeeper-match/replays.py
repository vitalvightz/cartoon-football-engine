"""One simulated goalkeeper among the 21 recorded men; existing replay infrastructure."""
from pathlib import Path
import json
import numpy as np
from practice import lab,replay
from measure import GERMAN,ROOT
def select():
    A=replay.attacks(GERMAN);W=replay.spells(GERMAN)
    print('attacks',len(A),'spells',len(W),flush=True)
    jobs=[]
    for mode,spells,bands,count in [('off',A,[(0,20),(20,35),(35,55)],32),('own',W,[(20,45),(45,70),(70,105)],24)]:
        for lo,hi in bands:
            eligible=[]
            for i,q in enumerate(spells):
                n=len(q[2]);at=next((j for j in range(5,n-15) if lo<=q[2][j,0]<hi and q[3][j]>0 and (mode!='own' or not (q[3][j-5:j+16]==0).any())),None)
                if at is not None:eligible.append((i,at-5,q))
            ids=np.linspace(0,len(eligible)-1,min(count,len(eligible)),dtype=int) if eligible else []
            print(mode,lo,hi,'eligible',len(eligible),'selected',len(ids),flush=True)
            for j in ids:
                i,cut,q=eligible[j];jobs.append((mode,lo,hi,i,cut,q,8930001+len(jobs)))
    return jobs
def one(mode,lo,hi,i,cut,q,seed):
    s=slice(cut,cut+21)
    us,them,b,has,hit=(x[s] for x in q[:5])
    if mode=='off':
        v=np.nan_to_num((q[0][cut+1]-q[0][max(0,cut-1)])*5/(1+(cut>0)))
        w=replay.defend((us,them,b,has,hit,v),seed,only=0,ratings={'keeping':75})
        p=w[:,0]
    else:p=replay.offer(q,cut,0,seed,seconds=4,ratings={'keeping':75})
    n=min(len(p),len(b));return dict(mode=mode,lo=lo,hi=hi,spell=i,cut=cut,seed=seed,us=us[:n].tolist(),them=them[:n].tolist(),ball=b[:n].tolist(),has=has[:n].tolist(),hit=hit[:n].tolist(),real=us[:n,0].tolist(),ours=p[:n].tolist())
if __name__=='__main__':
    lab.lib();jobs=select();rows=lab.many([(one,*j) for j in jobs]);(ROOT/'REPLAYS.json').write_text(json.dumps(rows,separators=(',',':')));print('complete',len(rows),flush=True)
