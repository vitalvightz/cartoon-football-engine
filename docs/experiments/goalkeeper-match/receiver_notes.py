"""Existing match receiver traces from the exact recorded hand-delivery games."""
import json
from collections import defaultdict
import numpy as np
from practice import lab
from matches import ROOT,TEAM
def run(seed,picks):
    with np.load(ROOT/f'game-{seed}.npz') as z:f0=z['frames'];e0=z['events']
    a=lab.side(**TEAM);r=lab.Run(a,a,seed,sees_all=False).go(120);F,T,E,_=r.told();f=np.frombuffer(F,dtype=lab.Frame);e=np.frombuffer(E,dtype=lab.Event)
    assert np.array_equal(f,f0) and np.array_equal(e,e0)
    rows=[]
    for p in picks:
        kick=next(e for e in e0 if e['what']==1 and abs(e['t']-p['t'])<1e-4 and e['who']%11==0)
        k=int(kick['to']);t=float(kick['t'])
        if k<0:continue
        first=p['first']['t'];ths=[q for q in T if q.who==k and t-.4<=q.t<first]
        chosen=[]
        for v in ths:
            z=r.inside(k,v.t-1e-5)
            if not z or abs(z.t-v.t)>.002:continue
            N=z.notes;o=N.options[N.chosen];j=max(0,np.searchsorted(f['t'],z.t,side='right')-1);fr=f[j]
            at=np.array([fr['x'][k],fr['y'][k]]);b=np.array([fr['bx'],fr['by']])
            if k>=11:at=[105,68]-at;b=[105,68]-b
            chosen.append(dict(t=z.t,relative=z.t-t,kind=int(o.kind),target=[o.x,o.y],worth=o.worth,holder=N.holder,actual_ball=b.tolist(),seen_ball=[N.ball_x,N.ball_y],at=at.tolist(),next_holder=list(N.next_holder),win_options=sum(w.kind==1 for w in N.options[:N.n]),first_win=next(([w.x,w.y,w.worth] for w in N.options[:N.n] if w.kind==1),None)))
        rows.append(dict(seed=seed,t=t,label=p['label'],receiver=k,contact=p['first'],notes=chosen))
    return rows
if __name__=='__main__':
    P=[r for r in json.loads((ROOT/'DIST_RACE.json').read_text()) if r['race']=='valid'];g=defaultdict(list)
    for p in P:g[p['seed']].append(p)
    lab.lib();out=[r for q in lab.many([(run,s,p) for s,p in g.items()]) for r in q]
    (ROOT/'RECEIVER_NOTES.json').write_text(json.dumps(out,separators=(',',':')));print('receivers',len(out),sum(len(r['notes']) for r in out))
