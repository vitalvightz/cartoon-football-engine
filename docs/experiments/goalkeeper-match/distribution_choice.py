"""Focused existing-choice decomposition of still teammate-first hand releases."""
import json,numpy as np,collections
from practice import lab,pass_contact
from matches import ROOT,TEAM
from live_notes import local
def choose(r,trace):
    rows=[x for x in r if x['hand'] and x['actual_race'] and x['actual_race']['mate']<x['actual_race']['opponent'] and x['actual_race']['mate_id']==x['recipient']]
    losses=[x for x in rows if x['label']=='loss'];pool=[x for x in rows if x['label']=='control'];lookup={(x['row']['seed'],x['row']['t']):x['row'] for x in trace}
    out=[]
    for a in losses:
        out.append(a)
        if pool:
            row=lookup[a['seed'],a['t']]
            b=min(pool,key=lambda x:abs(lookup[x['seed'],x['t']]['length']-row['length']));pool.remove(b);out.append(b)
    return out
def one(a):
    seed=a['seed'];rec=a['recipient'];t=a['receiver_thought']['t'];team=lab.side(**TEAM)
    with np.load(ROOT/f'game-{seed}.npz') as z:f0=z['frames'];e0=z['events']
    run=lab.Run(team,team,seed,sees_all=False).go(t+.25);F,T,E,_=run.told();f=np.frombuffer(F,dtype=lab.Frame);e=np.frombuffer(E,dtype=lab.Event)
    assert np.array_equal(f,f0[:len(f)]) and np.array_equal(e,e0[:len(e)])
    info=run.inside(rec,t-1e-5);assert info and abs(info.t-t)<.002
    N=info.notes;cur=N.options[N.chosen];assert int(cur.kind)==a['receiver_thought']['kind'] and abs(cur.worth-a['receiver_thought']['worth'])<1e-6
    choices=[[int(o.kind),int(o.who),o.x,o.y,o.pace,o.worth,o.gain,o.price,o.effort,N.felt[i]] for i,o in enumerate(N.options[:N.n])]
    wins=[x for x in choices if x[0]==1];chosen=choices[N.chosen]
    j=int(np.searchsorted(f0['t'],t,side='right')-1);prev=max(0,j-2);order=([*range(11,22),*range(11)] if rec>=11 else list(range(22)))
    x=np.c_[f0[j]['x'][order],f0[j]['y'][order]].astype(float);old=np.c_[f0[prev]['x'][order],f0[prev]['y'][order]].astype(float);v=(x-old)/float(f0[j]['t']-f0[prev]['t'])
    if rec>=11:x=[105,68]-x;v=-v
    b=np.array(local(float(f0[j]['bx']),float(f0[j]['by']),rec));b1=np.array(local(float(f0[j+2]['bx']),float(f0[j+2]['by']),rec));vel=(b1-b)/float(f0[j+2]['t']-f0[j]['t'])
    seen=np.c_[N.x,N.y];sb=np.array([N.ball_x,N.ball_y]);times=pass_contact.race(np.c_[seen,v],b,vel);times[0]=99
    timesball=pass_contact.race(np.c_[seen,v],sb,vel);timesball[0]=99
    def races(u):return [float(u[rec%11]),float(np.min(u[1:11])),float(np.min(u[11:]))]
    return dict(seed=seed,t=a['t'],label=a['label'],receiver=rec,thought=t,chosen=chosen,win=max(wins,key=lambda x:x[5]) if wins else None,kept=bool(N.kept),doubt=N.doubt,sure=N.sure,ball_error=float(np.linalg.norm(b-sb)),receiver_error=float(np.linalg.norm(x[rec%11]-seen[rec%11])),player_error=float(np.mean(np.linalg.norm(x[1:]-seen[1:],axis=1))),actual_race=a['actual_race'],seen_pos_true_ball=races(times),seen_pos_seen_ball=races(timesball))
if __name__=='__main__':
    r=json.loads((ROOT/'DISTRIBUTION_RECEIVER_RACE.json').read_text());p=choose(r,json.loads((ROOT/'DISTRIBUTION_TRACE.json').read_text()));lab.lib()
    results=lab.many([(one,a) for a in p]);(ROOT/'DISTRIBUTION_CHOICE.json').write_text(json.dumps(results,separators=(',',':'),allow_nan=False))
    for x in results:print(x)
