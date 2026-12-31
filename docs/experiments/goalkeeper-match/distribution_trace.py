"""Actual keeper and intended-recipient thoughts in the same frozen run."""
import json,collections,math,numpy as np
from practice import lab
from matches import ROOT,TEAM,FIRST
from live_notes import local
def picks(rows):
    # All additional hand losses; use original prior 11 separately.
    hands=[r for r in rows if r['hand'] and r['original']=='opponent' and r['seed']>=FIRST+64]
    feet=[]
    for kind in (2,3):
        g=[r for r in rows if not r['hand'] and r['original']=='opponent' and r['kind']==kind]
        feet.extend([g[j] for j in np.linspace(0,len(g)-1,min(6,len(g)),dtype=int)] if g else [])
    failed=hands+feet;out=[(r,'loss') for r in failed]
    good=[r for r in rows if r['original']=='own' and r['control']=='own']
    for a in failed:
        q=[r for r in good if r['hand']==a['hand'] and r['kind']==a['kind'] and (not a['hand'] or r['seed']>=FIRST+64)]
        if not q:continue
        # Match intended length foremost, pressure tie then origin. Preserve no replacement.
        b=min(q,key=lambda r:(abs(r['length']-a['length']),abs(r['pressure']-a['pressure']),abs(r['origin'][0]-a['origin'][0]),r['seed'],r['t']))
        good.remove(b);out.append((b,'control'))
    return out
def trace(seed,rows):
    with np.load(ROOT/f'game-{seed}.npz') as z:f0=z['frames'];e0=z['events']
    a=lab.side(**TEAM);run=lab.Run(a,a,seed,sees_all=False).go(120);F,T,E,_=run.told();f=np.frombuffer(F,dtype=lab.Frame);e=np.frombuffer(E,dtype=lab.Event)
    assert np.array_equal(f,f0) and np.array_equal(e,e0),(seed,'runtime mismatch')
    out=[]
    for row,label in rows:
        k=row['keeper'];t=row['t'];rec=row['recipient'];last=[v for v in T if v.who==k and v.t<t-1e-5]
        if not last:continue
        at=last[-1].t;inside=run.inside(k,at-1e-5)
        if not inside or abs(inside.t-at)>.002:continue
        n=inside.notes;o=n.options[n.chosen];j=max(0,np.searchsorted(f['t'],inside.t,side='right')-1);fr=f[j]
        order=([*range(11,22),*range(11)] if k>=11 else list(range(22)))
        actual=[local(float(fr['x'][i]),float(fr['y'][i]),k) for i in order]
        actualball=local(float(fr['bx']),float(fr['by']),k)
        ops=[[int(v.kind),int(v.who),v.x,v.y,v.pace,v.worth,n.felt[i]] for i,v in enumerate(n.options[:n.n])]
        target=row['target'];match=int(o.who)==(rec%11 if rec>=0 else -1) and int(o.kind)==row['kind'] and np.linalg.norm(np.array([o.x,o.y])-target)<.01
        # Preserve mismatch rather than attributing an unrelated thought.
        notes=dict(t=inside.t,frame_t=float(fr['t']),holder=n.holder,choice=n.chosen,options=ops,match=bool(match),seen=list(map(list,zip(n.x,n.y))),actual=actual,ball=list(actualball),seen_ball=[n.ball_x,n.ball_y],uncertainty=list(n.unsure),age=list(n.age),when=list(n.when),next_receiver=[n.next_x[22+rec%11],n.next_y[22+rec%11]] if rec>=0 else None)
        contact=row['first'];end=contact['t'] if contact else t+3
        th=[v for v in T if v.who==rec and t-.4<=v.t<end] if rec>=0 else []
        # Last pre and first two post, plus last if distinct (avoid redundant notes).
        pre=[v for v in th if v.t<t];post=[v for v in th if v.t>=t];selected=(pre[-1:] if pre else [])+post[:2]+(post[-1:] if len(post)>2 else [])
        receiver=[]
        for v in selected:
            info=run.inside(rec,v.t-1e-5)
            if not info or abs(info.t-v.t)>.002:continue
            N=info.notes;p=N.options[N.chosen];jj=max(0,np.searchsorted(f['t'],info.t,side='right')-1);ff=f[jj]
            here=local(float(ff['x'][rec]),float(ff['y'][rec]),rec);ball=local(float(ff['bx']),float(ff['by']),rec)
            wins=[q for q in N.options[:N.n] if q.kind==1]
            receiver.append(dict(t=info.t,relative=info.t-t,kind=int(p.kind),target=[p.x,p.y],worth=p.worth,holder=N.holder,actual_ball=list(ball),seen_ball=[N.ball_x,N.ball_y],at=list(here),next_holder=list(N.next_holder),future=N.future_holder,future_weight=N.future_weight,win_options=len(wins),best_win=max([q.worth for q in wins],default=None)))
        out.append(dict(row=row,label=label,keeper_notes=notes,receiver_notes=receiver))
    return out
if __name__=='__main__':
    rows=json.loads((ROOT/'DISTRIBUTION_ALL.json').read_text());p=picks(rows);g=collections.defaultdict(list)
    for r,tag in p:g[r['seed']].append((r,tag))
    print('selected',len(p),'games',len(g),collections.Counter((r['hand'],tag) for r,tag in p),flush=True)
    lab.lib();results=[v for z in lab.many([(trace,s,q) for s,q in sorted(g.items())]) for v in z]
    (ROOT/'DISTRIBUTION_TRACE.json').write_text(json.dumps(results,separators=(',',':'),allow_nan=False));print('traced',len(results),'exact option matches',sum(x['keeper_notes']['match'] for x in results),'recipient notes',sum(len(x['receiver_notes']) for x in results),flush=True)
