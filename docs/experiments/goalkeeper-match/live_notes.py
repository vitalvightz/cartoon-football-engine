"""Trace actual original-seed decisions before keeper distributions and shots."""
import csv,json
from collections import defaultdict
import numpy as np
from practice import lab
from matches import ROOT,TEAM,FIRST,COUNT
def distance(r):return np.hypot(float(r['tx'])-float(r['x']),float(r['ty'])-float(r['y']))
def select():
    E=list(csv.DictReader(open(ROOT/'EVENTS.csv')))
    failed=[r for r in E if r['what']=='distribution' and r['hands']=='True' and r['outcome']=='opponent']
    good=[r for r in E if r['what']=='distribution' and r['hands']=='True' and r['outcome']=='own']
    picks=[(r,'hand-loss') for r in failed]
    for a in failed:
        same=[r for r in good if r['kind']==a['kind']]
        if same:
            b=min(same,key=lambda r:abs(distance(r)-distance(a)));good.remove(b);picks.append((b,'hand-control'))
    shots=[]
    for seed in range(FIRST,FIRST+COUNT):
        with np.load(ROOT/f'game-{seed}.npz') as z:
            e=z['events'];f=z['frames']
            for i,q in enumerate(e):
                if q['t']<=15 or q['what']!=1 or q['kind']!=5:continue
                after=[v for v in e[i+1:] if v['t']<q['t']+5]
                end=next((j for j,v in enumerate(after) if v['what'] in (1,2,4,7,8,10,11)),len(after))
                # Saved and blocked can precede a catch; classify only first resolution.
                segment=after[:min(end+1,len(after))]; names=[lab.EVENTS[v['what']] for v in segment]
                state='goal' if 'goal' in names else 'save/catch' if 'saved' in names or 'caught' in names else 'other'
                w=int(q['who']);keeper=11 if w<11 else 0;frame=f[max(0,np.searchsorted(f['t'],q['t'],side='right')-1)]
                shotx=float(105-q['x'] if keeper==11 else q['x']);shoty=float(68-q['y'] if keeper==11 else q['y'])
                kx=float(105-frame['x'][keeper] if keeper==11 else frame['x'][keeper]);ky=float(68-frame['y'][keeper] if keeper==11 else frame['y'][keeper])
                shots.append(dict(match=str(seed),t=float(q['t']),what='shot',who=w,keeper=keeper,x=shotx,y=shoty,kx=kx,ky=ky,outcome=state,tx=float(q['tx']),ty=float(q['ty'])))
    (ROOT/'SHOTS.json').write_text(json.dumps(shots))
    goals=[s for s in shots if s['outcome']=='goal'][:12];save=[s for s in shots if s['outcome']=='save/catch']
    for a in goals:
        picks.append((a,'shot-goal'))
        if save:
            b=min(save,key=lambda x:abs(np.hypot(x['x'],x['y']-34)-np.hypot(a['x'],a['y']-34)));save.remove(b);picks.append((b,'shot-save'))
    return picks
def local(x,y,k):return (105-x,68-y) if k>=11 else (x,y)
def trace(seed,picks):
    with np.load(ROOT/f'game-{seed}.npz') as z:f0=z['frames'];e0=z['events']
    side=lab.side(**TEAM);r=lab.Run(side,side,seed,sees_all=False).go(120);F,T,E,_=r.told();f=np.frombuffer(F,dtype=lab.Frame);e=np.frombuffer(E,dtype=lab.Event)
    assert np.array_equal(f,f0) and np.array_equal(e,e0),(seed,'original run differs')
    out=[]
    for event,label in picks:
        t=float(event['t']);k=int(event['keeper'] if 'keeper' in event else event['who'])
        # Last thought strictly before release; also earlier history for actual shots.
        q=[v for v in T if v.who==k and v.t<t-1e-5]
        if not q:continue
        times=[q[-1].t]
        if event['what']=='shot':
            p=[v for v in q if v.t<t-.7]
            if p:times.insert(0,p[-1].t)
        records=[]
        for at in times:
            info=r.inside(k,at-1e-5)
            if not info or abs(info.t-at)>.002:continue
            n=info.notes;opt=[[int(o.kind),int(o.who),o.x,o.y,o.pace,o.worth,o.gain,o.price,o.effort,n.felt[i]] for i,o in enumerate(n.options[:n.n])]
            j=max(0,np.searchsorted(f['t'],info.t,side='right')-1);frame=f[j]
            order=([*range(11,22),*range(11)] if k>=11 else list(range(22)))
            actual=[local(float(frame['x'][i]),float(frame['y'][i]),k) for i in order]
            ball=local(float(frame['bx']),float(frame['by']),k)
            records.append(dict(t=info.t,frame_t=float(frame['t']),holder=n.holder,actual_holder=(int(frame['holder'])+11)%22 if k>=11 and frame['holder']>=0 else int(frame['holder']),actual=actual,seen=list(map(list,zip(n.x,n.y))),age=list(n.age),ball=list(ball),seen_ball=[n.ball_x,n.ball_y],chosen=n.chosen,options=opt,future_holder=n.future_holder,future_weight=n.future_weight,risk=list(n.risk)))
        idx=np.flatnonzero((e['what']==1)&(e['who']==int(event['who']))&(abs(e['t']-t)<1e-4));assert len(idx)==1,(seed,t,idx)
        next_events=[dict(t=float(v['t']),what=lab.EVENTS[v['what']],who=int(v['who']),to=int(v['to']),kind=int(v['kind']),x=float(v['x']),y=float(v['y'])) for v in e[int(idx[0])+1:] if v['t']<=t+5]
        # Positions at release, ball path next 2s.
        fr=f[(f['t']>=t-.1)&(f['t']<=t+2)]
        path=[dict(t=float(v['t']),ball=local(float(v['bx']),float(v['by']),k),keeper=local(float(v['x'][k]),float(v['y'][k]),k),holder=int(v['holder'])) for v in fr]
        out.append(dict(event=event,label=label,notes=records,next_events=next_events,path=path))
    return out
if __name__=='__main__':
    picks=select();groups=defaultdict(list)
    for r,label in picks:groups[int(r['match'])].append((r,label))
    lab.lib();runs=lab.many([(trace,s,q) for s,q in groups.items()]);result=[x for run in runs for x in run]
    (ROOT/'LIVE_NOTES.json').write_text(json.dumps(result,separators=(',',':')));print('trace',len(result),'cases',sum(len(r['notes']) for r in result),'thoughts',flush=True)
