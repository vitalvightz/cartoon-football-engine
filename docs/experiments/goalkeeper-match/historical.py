"""Read-only pre-#152 frozen version; reproduce same selected real replays."""
import json,numpy as np
from practice import lab,replay
from replays import select,ROOT
def run(r,q):
    mode,cut,seed=r['mode'],r['cut'],r['seed']
    if mode=='off':
        s=slice(cut,cut+21);us,them,b,has,hit=(x[s] for x in q[:5])
        v=np.nan_to_num((q[0][cut+1]-q[0][max(0,cut-1)])*5/(1+(cut>0)))
        w=replay.defend((us,them,b,has,hit,v),seed,only=0,ratings={'keeping':75},sees_all=False)[:,0]
    else:w=replay.offer(q,cut,0,seed,seconds=4,ratings={'keeping':75},sees_all=False)
    return dict(mode=mode,lo=r['lo'],spell=r['spell'],cut=cut,seed=seed,label=r['label'],real=r['real'],current=r['normal'],pre_gk=w.tolist())
if __name__=='__main__':
    rows=json.loads((ROOT/'PERFECT.json').read_text());jobs=select();lookup={(m,i,c):q for m,lo,hi,i,c,q,s in jobs}
    lab.lib();out=lab.many([(run,r,lookup[(r['mode'],r['spell'],r['cut'])]) for r in rows])
    (ROOT/'HISTORICAL.json').write_text(json.dumps(out,separators=(',',':')));print('historical',len(out),flush=True)
