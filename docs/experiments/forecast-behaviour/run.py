"""Paired behavioural diagnostics against existing learning starts. No runtime switches or new model."""
from collections import Counter
from itertools import product
from pathlib import Path
import ast, json, math, sys
import numpy as np
from practice import lab, replay, real, future_holder, runner_cover, moving_receiver, pass_intention
from practice.movement_replay import TEAM, _full_tracking, _velocity

CARRIER = moving_receiver.CARRIER
PASS = (2, 3)
END = (2, 7, 8, 9, 10, 11)
def arr(x): return np.asarray(x).tolist()
def row(key, **data): return dict(key=key, **data)
def opts(view):
    if view is None or not 0 <= view.notes.chosen < view.notes.n: return None
    n=view.notes; o=n.options[n.chosen]; all_=n.options[:n.n]
    return dict(t=float(view.t), holder=int(n.holder), kind=int(o.kind), who=int(o.who), x=float(o.x), y=float(o.y),
                pace=float(o.pace), worth=float(o.worth), gain=float(o.gain), price=float(o.price), effort=float(o.effort),
                regret=float(max(q.worth for q in all_)-o.worth), n=int(n.n), kept=bool(n.kept), doubt=float(n.doubt),
                options=[[int(q.kind),int(q.who),float(q.x),float(q.y),float(q.pace),float(q.worth)] for q in all_])

def first_control(events, kick, intended):
    end=next((e for e in events if e.t>kick.t and e.what in END), None)
    if end is None: return 'unresolved'
    if end.what not in (2,7): return 'dead'
    return 'receiver' if end.who==intended else 'mate' if end.who<11 else 'opponent'

def live(case, decision):
    seed,motion,wide,pressure,deep,mirror,focus=case
    p,v=moving_receiver.setup(motion,wide,pressure,deep,mirror,focus)
    side=lab.side(**TEAM); side.who[CARRIER].decision=decision/99
    run=lab.Run(side,lab.side(**TEAM),seed,lab.start(p.tolist(),tuple(p[CARRIER]),CARRIER))
    run._lib(); replay.lib().pitch_moving(run.w,v.ctypes.data)
    frames,thoughts,events,_=run.go(3.5).told()
    e=next((e for e in events if e.who==CARRIER and e.what in (1,3)),None)
    cap=float(e.t) if e else 3.5
    choices=[(float(t.t),int(t.chose.kind),int(t.chose.who),float(t.chose.x),float(t.chose.y))
             for t in thoughts if t.who==CARRIER and t.t<=cap and t.holder==CARRIER]
    switches=sum(a[1:3]!=b[1:3] for a,b in zip(choices,choices[1:]))
    first=opts(run.inside(CARRIER,0))
    release='held' if e is None else 'lost' if e.what==3 else 'pass' if e.kind in PASS else 'other'
    final=frames[-1]
    result=dict(decision=decision,pressure=pressure,deep=deep,motion=motion,wide=wide,release=release,
                aim=first,choices=choices,switch=switches,t_release=cap,nthoughts=len(choices),
                retained=bool(final.side==0),progress=float(final.bx-p[CARRIER,0]))
    if release=='pass':
        result.update(outcome=first_control(events,e,e.to),forward=float(e.tx-e.x),length=float(math.hypot(e.tx-e.x,e.ty-e.y)),target=int(e.to))
        # Descriptive quick follow-up kick, not verified first-time strike.
        result['first_time']=bool(any(g.what==1 and g.who==e.to and g.t>e.t and g.t<=e.t+2.5 for g in events))
    return row(f'live/{case}/{decision}',**result)

def actual_pass_starts(folder):
    # Reuse the exact sampler from the existing forecast reliability audit, without
    # importing its disposable native instrumentation or rerunning the forecast audit.
    path=Path(__file__).resolve().parents[1]/'forecast-reliability'/'sample.py'
    module=ast.parse(path.read_text())
    fn=next(x for x in module.body if isinstance(x,ast.FunctionDef) and x.name=='pass_samples')
    env=dict(np=np,replay=replay,real=real,_velocity=_velocity,folder=folder,counts=Counter())
    exec(compile(ast.Module(body=[fn],type_ignores=[]),str(path),'exec'),env)
    sample=list(env['pass_samples']())
    # Systematic 1/3 of the previously selected pass launches, same indices in both versions.
    return sample[::3]

def actual_pass(sample):
    game,stretch,i,j,pos,ball,me,to,ok,air,way,control,live_,slots=sample
    placed,nm,nt=replay.placed(np.c_[pos[4],_velocity(pos,4),np.arange(22)],me,to)
    p=placed[:,:2]; v=np.ascontiguousarray(placed[:,2:4],dtype=np.float64); b=ball[4,:2]
    seed=52001+stretch*10000+i; side=lab.side(**TEAM)
    # First thought with causal extrapolated track only; no future information supplied.
    following=p+v/real.HZ; carrier=(nm+11)%22
    tracks=np.ascontiguousarray([[*p[11:].ravel(),*b,.11,carrier,0],[*following[11:].ravel(),*(b+v[nm]/real.HZ),.11,carrier,0]],dtype=np.float32)
    mates=np.ascontiguousarray([p[:11].ravel(),following[:11].ravel()],dtype=np.float32)
    results={}
    for perfect in (False,True):
        r=lab.Run(side,side,seed,lab.start(p.tolist(),tuple(b),nm),sees_all=perfect);r._lib()
        replay.lib().pitch_track(r.w,tracks.ctypes.data,len(tracks),v.ctypes.data,mates.ctypes.data,nm)
        view=r.go(.1).inside(nm,0); q=opts(view)
        if q is None or q['holder']!=nm: results[str(perfect)]=None;continue
        targets=[o for o in q['options'] if o[0] in PASS and o[1]==nt and (o[0]==3)==air]
        def angle(o):
            dx=np.array(o[2:4])-b
            return abs(np.angle(np.exp(1j*(np.arctan2(dx[1],dx[0])-np.arctan2(way[1],way[0])))))
        target=min(targets,key=angle) if targets else None
        rank=[]
        for o in sorted(q['options'],key=lambda x:-x[5]):
            if o[0] in PASS and o[1] not in rank: rank.append(o[1])
        results[str(perfect)]=dict(offered=target is not None,prob=target[4] if target is not None else None,
                                   rank=rank.index(nt)+1 if nt in rank else None,chosen=q['who']==nt and q['kind'] in PASS,
                                   regret=q['regret'],options=q['n'])
    # Forced identical observable pass using the existing moment_ways and pitch_strike;
    # neither runtime covariance nor a different choice is allowed to change this initial kick.
    ways=replay.ways(placed[:,:4],nm,b)
    indexes=[w for w in range(4*nt+2*air,4*nt+2*air+2) if ways[w,0]]
    def wayangle(w):
        dx=ways[w,1:3]-b
        return abs(np.angle(np.exp(1j*(np.arctan2(dx[1],dx[0])-np.arctan2(way[1],way[0])))))
    forced=None
    if indexes:
        w=min(indexes,key=wayangle)
        r=lab.Run(side,side,seed,lab.start(p.tolist(),tuple(b),nm),keeps=False);r._lib()
        replay.lib().pitch_strike(r.w,nm,nt,float(ways[w,1]),float(ways[w,2]),air,v.ctypes.data)
        events=r.go(4).told()[2];kick=next((e for e in events if e.what==1 and e.who==nm and abs(e.t)<1e-6),None)
        forced=first_control(events,kick,nt) if kick is not None else 'invalid_launch'
    actual=bool(ok and control[4+j-i]==slots[to])
    return row(f'actual/{stretch}/{i}',game=int(game),air=bool(air),actual=actual,team_ok=bool(ok),normal=results['False'],
               perfect=results['True'],forced=forced,pressure=float(np.linalg.norm(p[11:]-b,axis=1).min()))

def defender(idx,q):
    return row(f'defend/{idx}',real=arr(runner_cover.coverage(*q[1:7])),
               sim=arr(runner_cover.play(q,53034+idx)),quiet=runner_cover.group(q)[2])

def reversal(mode,press,other,mirror,seed):
    a,b,notes=runner_cover.controlled(mode,press,other,mirror,seed)
    return row(f'reversal/{mode}/{press}/{other}/{mirror}/{seed}',mode=mode,press=press,other=other,all=arr(a),tail=arr(b),notes=arr(notes))

def private(defender,outcome,mirror,seed):
    a=pass_intention.trial(seed,mirror,defender,1,outcome)
    b=pass_intention.trial(seed,mirror,defender,-1,outcome)
    path=np.array([p[1:] for p in a[2]]); after=[(t,kind,dy) for t,kind,_,_,dy,_ in a[1] if t>=.6]
    return row(f'private/{defender}/{outcome}/{mirror}/{seed}',defender=defender,outcome=outcome,
               identical=a==b,early_pursuit=any(t<.6 and k==1 for t,k,*_ in a[1]),
               actual_read=any(y*outcome>3/3.6 for _,y in a[0][pass_intention.RELEASE:]) if outcome else None,
               early_false_read=any(abs(y)>3/3.6 for _,y in a[0][:pass_intention.RELEASE]),
               late_directed=any(k==1 and dy*outcome>0 for _,k,dy in after) if outcome else None,
               move=arr(path[-1]-path[0]),actions=a[1])

def offball(idx,job):
    i,cut,k,rank,q=job
    data=replay._offering(i,cut,k,rank,q)
    return row(f'offball/{idx}',data=data)

def main(folder):
    folder=_full_tracking(folder)
    jobs=list(moving_receiver.cases()); jobs=[c for c in jobs if not c[-1]]
    live_jobs=[(live,c,75) for c in jobs]
    live_jobs += [(live,c,skill) for c in jobs[::3] for skill in (40,95)]
    suites=[live_jobs,[(actual_pass,r) for r in actual_pass_starts(folder)]]
    rows=list(runner_cover.sequences(real.real(folder)));np.random.default_rng(53033).shuffle(rows)
    suites.append([(defender,i,r) for i,r in enumerate(rows[:96])])
    suites.append([(reversal,*case) for case in product(('cross','hold','stop','reverse'),(False,True),(False,True),(False,True),(53034,53035))])
    suites.append([(private,*case) for case in product((False,True),(1,0,-1),(False,True),range(86401,86405))])
    available=[]
    for i,q in enumerate(replay.spells(folder)):
        for cut in range(0,len(q[2])-15,15):
            h=q[3][cut]
            if h>0:
                d=np.linalg.norm(q[0][cut]-q[2][cut,:2],axis=1);d[0]=d[h]=99;rank=(i+cut//15)%5
                available.append((i,cut,int(d.argsort()[rank]),rank+1,q))
    indexes=np.linspace(0,len(available)-1,min(96,len(available)),dtype=int)
    suites.append([(offball,int(i),available[i]) for i in indexes])
    for group in suites[1:] if '--skip-live' in sys.argv else suites:
        for record in lab.many(group):print(json.dumps(record,default=lambda v:v.item() if isinstance(v,np.generic) else arr(v)),flush=True)
        print('completed',group[0][0].__name__,len(group),file=sys.stderr,flush=True)
    for k,data in future_holder.samples(True).items():print(json.dumps(row('future/'+k,data=data)),flush=True)
    print('completed future-holder',file=sys.stderr,flush=True)

if __name__=='__main__':main(sys.argv[1])
