"""Diagnostic matched starts for a possible future receiver, not scripted play in the brain."""
from itertools import product
import json
import sys
import numpy as np
from practice import lab, replay
from practice.movement_intent import _lineup
from practice.movement_replay import TEAM

A, B, C = 6, 9, 8


def lineup(mode, mirror):
    p = _lineup()
    # Direct route to the observer is screened, while the nearby central mate
    # could receive. Only the named geometry changes in each control.
    p[20] = (55, 38)
    if mode == 'blocked':
        p[18] = (56, 30)
    elif mode == 'immediate':
        p[20] = (55, 48)
    elif mode == 'unsafe':
        p[1:5, 0] += 25
    if mirror:
        p[:, 1] = 68-p[:, 1]
    return p


def future_value(p, pos):
    p=p.copy(); p[C]=pos
    w=replay.ways(np.c_[p,np.zeros((22,2))],B,p[B])[4*C:4*C+2]
    v=w[:,3]*w[:,4]-(1-w[:,3])*w[:,5]
    return max(v[w[:,0]>0],default=0)


def initial(mode, mirror, seed, perfect, detail=False):
    p=lineup(mode,mirror); a=lab.side(**TEAM)
    run=lab.Run(a,a,seed,lab.start(p.tolist(),tuple(p[A]),A),sees_all=perfect).go(.3)
    info=run.inside(C,0)
    if info is None or info.notes.holder!=A:
        return None
    n=info.notes; o=n.options[n.chosen]; pt=np.array([n.next_x[C],n.next_y[C]])
    end=np.array([n.next_x[22+C],n.next_y[22+C]])
    row = (getattr(n,'future_holder',-1),getattr(n,'future_weight',0.0),
            o.x,68-o.y if mirror else o.y,o.worth,o.gain,o.price,o.effort,
            end[0]-p[C,0],(end[1]-p[C,1])*(-1 if mirror else 1),
            future_value(p,pt),future_value(p,end),
            getattr(n,'future_candidate',-1),getattr(n,'candidate_weight',0.0))
    if not detail: return row
    return dict(row=np.asarray(row,dtype=float).tolist(), chosen=n.chosen,
                options=[[int(q.kind),int(q.who),q.x,68-q.y if mirror else q.y,q.pace,q.worth,q.gain,q.price,q.effort] for q in n.options[:n.n]])


def track(mode,mirror,seed,detail=False):
    """One free observer, recorded other players. No actual first pass."""
    p=lineup('credible',mirror); p[18]=(56,46 if mirror else 22); times=np.arange(16)/5
    x=np.repeat(p[None],len(times),axis=0)
    if mode=='abandoned':
        # Move another defender from his original position toward the first lane.
        target=np.array([56,38 if mirror else 30])
        d=target-p[18]; length=np.linalg.norm(d)
        x[:,18]+=np.minimum(np.maximum(times-.4,0)*5/length,1)[:,None]*d
    ball=np.c_[x[:,A],np.full(len(times),.11)]
    def inspect(run):
        rows=[]
        for t in (0,.8,1.6,2.4,2.8):
            info=run.inside(C,t)
            if info is None: continue
            n=info.notes; o=n.options[n.chosen]
            rows.append([info.t,n.holder,getattr(n,'future_holder',-1),getattr(n,'future_weight',0.0),getattr(n,'future_candidate',-1),getattr(n,'candidate_weight',0.0),o.x,68-o.y if mirror else o.y,o.gain,o.price,o.effort])
        return rows
    result=replay.offer((x[:,:11],x[:,11:],ball,np.full(len(times),A),np.zeros(len(times))),0,C,seed=seed,seconds=3,inspect=inspect if detail else None)
    pos,trace=result if detail else (result,None)
    if mirror: pos[:,1]=68-pos[:,1]
    path=pos[[0,4,8,15]]-pos[0]
    return dict(path=path.tolist(),trace=trace) if detail else path


def samples(detail=False):
    seeds=range(8600001,8600005); result={}
    for mode in ('credible','blocked','immediate','unsafe'):
        for perfect in (True,False):
            for mirror,seed in product((False,True),seeds):
                row=initial(mode,mirror,seed,perfect,detail)
                result[f'{mode}/{perfect}/{mirror}/{seed}']=None if row is None else row if detail else np.asarray(row,dtype=float).tolist()
    for mode in ('misleading','abandoned'):
        for mirror,seed in product((False,True),seeds):
            result[f'{mode}/{mirror}/{seed}']=track(mode,mirror,seed,True) if detail else track(mode,mirror,seed).tolist()
    return result


def report(data):
    for mode in ('credible','blocked','immediate','unsafe'):
        for perfect in (True,False):
            rows=[r for k,r in data.items() if k.startswith(f'{mode}/{perfect}/') and r is not None]
            print(mode,perfect,len(rows),'holder/weight',[(x[0],round(x[1],3)) for x in rows],
                  'aim x,y, worth/gain/price/effort, dx/dy, B->C .9/1.6 value',
                  np.mean([x[2:12] for x in rows],axis=0).round(5) if rows else '-')
            print('eligible candidate/weight',[(int(x[12]),round(x[13],6)) for x in rows])
    for mode in ('misleading','abandoned'):
        paths=[r for k,r in data.items() if k.startswith(f'{mode}/')]
        print('prescribed held ball',mode,'positions relative to start',np.mean(paths,axis=0).round(3))

if __name__=='__main__':
    data=samples('--details' in sys.argv)
    if '--json' in sys.argv or '--details' in sys.argv:
        print(json.dumps(data))
    else:
        report(data)
