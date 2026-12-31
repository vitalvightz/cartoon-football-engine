"""Clearance experiment: matched full-pitch learning starts and simulated match seeds.

python -m practice.clearance_sample sample starts.json GERMAN_FOLDER
python -m practice.clearance_sample replay starts.json results.json
python -m practice.clearance_sample match match-results.json

For the unchanged baseline run the same script with PYTHONPATH set to its checkout.
Counts describe recorded events or explicit proxies, not private human intentions.
"""
from practice import lab, real, replay
from practice.movement_replay import _full_tracking, _velocity, TEAM
import numpy as np, json, collections, sys, pathlib, concurrent.futures
E=dict((n,i) for i,n in enumerate(lab.EVENTS))
def sample(folder):
    groups={True:[],False:[]}
    for game,(P,B,has,live) in enumerate(real.real(_full_tracking(folder))):
      for side in (0,1):
        Q,b=real.mine(P,B,side); carrier=real.carrier(P,B,has,side); near=np.nanmin(np.linalg.norm(Q[:,1]-b[:,None,:2],axis=-1),axis=1)
        last=-99
        for i in np.flatnonzero(live & (carrier>0) & (b[:,0]<35) & ((near<3)|(near>8))):
            if i<4 or i+61>=len(B) or i-last<10 or not live[i-4:i+1].all() or carrier[i-1]==carrier[i]: continue
            k=[replay.eleven(Q[:,j],i) for j in (0,1)]
            if any(z is None for z in k):continue
            hist=np.concatenate([Q[i-4:i+1,j][:,k[j]] for j in (0,1)],axis=1)
            if not np.isfinite(hist).all():continue
            men=np.c_[hist[-1], _velocity(hist,4)]
            if np.linalg.norm(men[:,2:],axis=1).max()>10:continue
            me=list(k[0]).index(carrier[i]); men,me,_=replay.placed(men,me,me)
            if np.linalg.norm(men[me,:2]-b[i,:2])>1.0:continue
            # Need 12s of observed continuation to report point possession at the corresponding horizons.
            groups[near[i]<3].append(dict(game=game,frame=int(i),men=men.tolist(),me=int(me),ball=b[i,:2].tolist(),pressure=float(near[i]),real_retained2=bool(has[i+10]==side),real_retained5=bool(has[i+25]==side)))
            last=i
    # Systematically spaced across all eligible windows; no selection on later outcomes.
    result=[]
    for pressed,g in groups.items():
        print('eligible',pressed,len(g),file=sys.stderr)
        for k in np.linspace(0,len(g)-1,min(48,len(g)),dtype=int): result.append(g[k])
    return result

def measures(F,Evs,starts_at=0):
    """Recorded touches/possession, not inferred hidden intent. No restart is scored as control."""
    C=collections.Counter(); frames=list(F); end=frames[-1].t
    def frame(t): return frames[min(len(frames)-1,max(0,int(round(t*10))))]
    def danger(x,y,side): return (x if side==0 else 105-x)<24 and abs(y-34)<20.16
    def pressure(e):
        f=frame(e.t); side=e.who//11; x=np.array(f.x[11*(1-side):11*(2-side)]); y=np.array(f.y[11*(1-side):11*(2-side)]); return np.hypot(x-e.x,y-e.y).min()
    # First actual opponent holder after our last established possession (not loose-ball touches).
    losses=[]; previous=None
    for f in frames:
        if f.holder<0:continue
        side=f.holder//11
        if previous is not None and previous[0]!=side and f.t>=starts_at:
            # locate loss at last observed controlled frame of losing side
            old=previous[1]
            if not any(e.what in (E['goal'],E['out'],E['wide'],E['offside']) and old.t<=e.t<=f.t for e in Evs):
                losses.append((side^1,old.t,f.t,old.bx,old.by,old.holder)); C['losses']+=1
                C['dangerous_losses']+=danger(old.bx,old.by,side^1)
        previous=(side,f)
    for side,t,arrival,x,y,who in losses:
        if arrival+10>end:continue
        C['losses_observed_10s']+=1
        C['shots_after_loss']+=any(e.what==E['kicked'] and e.kind==5 and e.who//11!=side and arrival<=e.t<=arrival+10 for e in Evs)
        if danger(x,y,side):
            C['danger_losses_observed_10s']+=1; C['shots_after_danger_loss']+=any(e.what==E['kicked'] and e.kind==5 and e.who//11!=side and arrival<=e.t<=arrival+10 for e in Evs)
    for j,e in enumerate(Evs):
        if e.t<starts_at or e.who<0:continue
        side=e.who//11
        if e.what==E['kicked']:
            if e.kind in (2,3) and e.to<0:C['clearance_kicks']+=1
            elif e.kind in (2,3): C['named_passes']+=1
            elif e.kind==5: C['shots']+=1
        if e.what==E['tackled'] and e.to>=0:
            C['dispossessions']+=1; C['dangerous_dispossessions']+=danger(e.x,e.y,e.to//11)
        if e.what!=E['got'] or e.who%11==0:continue
        first_time=j+1<len(Evs) and Evs[j+1].what==E['kicked'] and Evs[j+1].who==e.who and abs(Evs[j+1].t-e.t)<1e-5
        if first_time:C['first_time']+=1;continue
        C['controls']+=1
        # operational proxy: acquired control under pressure, then confirmed opponent control within 2 s.
        if pressure(e)<3:
            C['pressed_controls']+=1
            if e.t+2<=end:
                C['pressed_controls_observed']+=1; C['pressed_controls_followed_loss']+=any(l[0]==side and e.t<=l[2]<=e.t+2 for l in losses)
                C['failed_pressed_controls']+=any(l[5]==e.who and e.t<=l[2]<=e.t+2 and not any(k.who==e.who and k.what==E['kicked'] and e.t<k.t<=l[2] for k in Evs) for l in losses)
        elif pressure(e)>8 and e.t+2<=end:
            C['safe_controls_observed']+=1; C['safe_controls_retained']+=frame(e.t+2).holder>=0 and frame(e.t+2).holder//11==side and not any(l[0]==side and e.t<=l[2]<=e.t+2 for l in losses)
    return C

def replay_one(job):
    i,q=job; team=lab.side(**TEAM); me=q['me']; men=np.array(q['men']); r=lab.Run(team,team,180001+i,lab.start(men[:,:2].tolist(),tuple(q['ball']),me),keeps=True);r._lib(); v=np.ascontiguousarray(men[:,2:],dtype=np.float64);replay.lib().pitch_moving(r.w,v.ctypes.data);F,T,events,c=r.go(12.5).told(); t=next((x for x in T if x.who==me and x.holder==me),None)
    first_kick=next((e for e in events if e.what==E['kicked'] and e.who==me),None)
    def retained(h): return min(F,key=lambda f:abs(f.t-h)).side==0 and not any(f.holder>=11 for f in F if f.t<=h)
    metrics=measures(F,events); metrics['retained2']=retained(2);metrics['retained5']=retained(5)
    metrics['first_clearance']=bool(first_kick and first_kick.kind in (2,3) and first_kick.to<0)
    metrics['first_choice_clearance']=bool(t and t.chose.kind in (2,3) and t.chose.who<0)
    metrics['first_choice_control']=bool(t and t.chose.kind==4)
    return dict(i=i,pressure=q['pressure'],metrics=dict(metrics),real_retained2=q['real_retained2'],real_retained5=q['real_retained5'])

def match_one(seed):
    team=lab.side(**TEAM); F,T,ev,c=lab.play(team,team,90,seed); C=measures(F,ev,15);C['running_m']=sum(c.ran)/22;C['thoughts']=c.thoughts;return dict(seed=seed,metrics=dict(C))

if __name__=='__main__':
    mode,filename=sys.argv[1:3]
    if mode=='sample':pathlib.Path(filename).write_text(json.dumps(sample(sys.argv[3])));sys.exit()
    if mode=='replay':
      data=json.loads(pathlib.Path(filename).read_text());fun=replay_one;items=list(enumerate(data));out=sys.argv[3]
    else: fun=match_one;items=list(range(230001,230049));out=filename
    lab.lib()
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool: rows=list(pool.map(fun,items))
    pathlib.Path(out).write_text(json.dumps(rows))
    for key in ('all','pressed','safe') if mode=='replay' else ('all',):
        selected=[x for x in rows if key=='all' or (key=='pressed')==(x['pressure']<3)]; C=sum((collections.Counter(x['metrics']) for x in selected),collections.Counter());print(key,len(selected),dict(C),flush=True)
