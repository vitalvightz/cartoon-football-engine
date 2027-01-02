"""Paired native practice validation for the tackle-outcome correction.
Call from either checkout with PYTHONPATH set to that checkout, same inputs.
Only historical German learning matches; do not open reserved.
"""
import argparse, collections, ctypes as C, json, math, pathlib, sys
import numpy as np
from practice import lab, replay
def select(folder, excluded=(), fresh=False):
    cases=[]
    for i,q in enumerate(replay.attacks(folder,most=18)):
        if i in excluded: continue
        us,them,b,has,hit,_=q
        # Find a close challenge after a visible approach, not a pre-beaten defender.
        # At most one start per professional possession passage.
        for j in range(5,len(b)-20):
            if has[j]<1 or has[j-5]<1 or has[j-5]!=has[j]: continue
            d=np.linalg.norm(us[j,1:]-b[j,:2],axis=1)
            who=1+int(d.argmin())
            cut=j-5
            initial=np.linalg.norm(us[cut,who]-b[cut,:2])
            if fresh:
                # New source passages, including already-engaged defenders,
                # a carrier changing pace and a close jockeying opportunity.
                if d.min()>3.5 or not .6<initial<7: continue
            elif d.min()>2.5 or not 1.6<initial<9 or initial<d.min()+.25: continue
            v=np.concatenate([(us[cut+1]-us[cut-1])*2.5 if cut else q[5],(them[cut+1]-them[max(cut-1,0)])*5/(1+(cut>0))])
            if not np.isfinite(v).all(): continue
            speed=np.linalg.norm(v[11+has[cut]])
            cover=int((np.linalg.norm(us[cut,1:]-b[cut,:2],axis=1)<6).sum())>1
            zone=int(b[cut,0]//25); angle=np.dot(us[cut,who]-b[cut,:2],v[11+has[cut]])/(initial*max(speed,.01))
            cases.append(dict(i=i,cut=cut,who=who,zone=zone,cover=cover,speed=float(speed),angle=float(angle),near=float(initial)))
            break
    # Round robin through physical context strata, not repetitions of a single layout.
    K=collections.defaultdict(list)
    for c in cases:K[(c['zone'],c['cover'],c['speed']>=3,c['angle']>0)].append(c)
    chosen=[]
    limit=240 if fresh else 320
    while any(K.values()) and len(chosen)<limit:
        for group in K.values():
            if group and len(chosen)<limit:chosen.append(group.pop(0))
    return chosen

def events(F,T,E,seconds):
    count=collections.Counter()
    for j,e in enumerate(E):
        if e.what==4: count['won']+=1
        if e.what==5: count['beaten']+=1
        if e.what==1 and e.kind==5: count['shots']+=1
        if e.what==8: count['goals']+=1
        if e.what==1 and e.kind in (2,3) and e.to>=0:
            count['passes']+=1
            end=next((x for x in E[j+1:j+30] if x.what in (2,7,4,8,10,11)),None)
            count['retained']+=bool(end and end.what in (2,7) and end.who//11==e.who//11)
        if e.what==5:
            count['beaten_followed_shot']+=any(x.what==1 and x.kind==5 and x.who//11!=e.who//11 for x in E[j+1:] if x.t<=e.t+5)
    count['held_frames']=sum(f.holder>=0 for f in F)
    count['frames']=len(F)
    return dict(count)

def live_run(c,q,keeps=False,seconds=8):
    us,them,b,has,hit,_=q; cut=c['cut']; k=c['who']
    v=np.concatenate([(us[cut+1]-us[cut-1])*2.5 if cut else q[5],(them[cut+1]-them[max(cut-1,0)])*5/(1+(cut>0))])
    men=np.concatenate([us[cut],them[cut]])
    men=np.c_[men,v]
    men,holder,observer=replay.placed(men,11+int(has[cut]),k,first_with_ball=False)
    a=lab.side(level=75,formation='4-3-3',defend=c['ability'])
    opp=lab.side(level=75,formation='4-3-3')
    r=lab.Run(a,opp,c['seed'],lab.start(men[:,:2].clip([0,0],[105,68]).tolist(),b[cut,:2],holder),keeps=keeps)
    replay.lib().pitch_moving(r.w,np.ascontiguousarray(men[:,2:],np.float64).ctypes.data)
    return r.go(seconds),observer

def live_job(c,q):
    r,k=live_run(c,q); f,t,e,_=r.told()
    a=events(f,t,e,8)
    a.update(i=c['i'],seed=c['seed'],ability=c['ability'],
       defender=k,win=sum(x.what==4 and x.who==k for x in e),
       miss=sum(x.what==5 and x.who==k for x in e),
       chose=sum(x.who==k and x.chose.kind==1 and x.holder>=11 for x in t))
    a['first_choice']=next((int(x.chose.kind) for x in t if x.who==k),-1)
    a['first_attempt']=next(((float(x.t),int(x.what)) for x in e if x.who==k and x.what in (4,5)),None)
    return a

def shadow_job(c,q):
    cut=c['cut']; k=c['who']; us,them,b,has,hit,_=q
    # retain the next recorded phase, all other players on their real paths
    stop=min(len(b),cut+41); v=(us[cut+1]-us[cut-1])*2.5 if cut else q[5]
    r=replay.defend((us[cut:stop],them[cut:stop],b[cut:stop],has[cut:stop],hit[cut:stop],v),seed=c['seed'],only=k,inspect=True)
    f,t,e,_=r.told(); th=[x for x in t if x.who==k and x.holder>=11]
    return dict(i=c['i'],seed=c['seed'],n=len(th),wins=sum(x.chose.kind==1 for x in th),
        first=next((int(x.chose.kind) for x in th),-1),
        real_gap=float(np.linalg.norm(us[cut:stop,k]-b[cut:stop,:2],axis=1).mean()),
        simulated_gap=float(np.mean([math.hypot(x.x[k]-x.bx,x.y[k]-x.by) for x in f])),
        chosen=[(round(float(x.t),3),int(x.chose.kind),float(x.chose.price),float(x.chose.gain),float(x.chose.pace)) for x in th[:16]])

def match(seed):
    a=lab.side(level=75,formation='4-3-3')
    f,t,e,_=lab.play(a,a,120,seed)
    a=events(f,t,e,120);a.update(seed=seed);return a

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['select','live','shadow','match']);p.add_argument('folder');p.add_argument('cases');p.add_argument('out');p.add_argument('--exclude');p.add_argument('--first',type=int,default=8600001);a=p.parse_args()
    if a.mode=='select':
        excluded={c['i'] for c in json.load(open(a.exclude))} if a.exclude else set()
        cases=select(a.folder,excluded,bool(a.exclude))
        for i,c in enumerate(cases):c.update(seed=(8410001 if a.exclude else 8400001)+i,ability=[40,75,90][i%3])
        pathlib.Path(a.cases).write_text(json.dumps([dict(c,ability=ability) for c in cases for ability in (40,75,90)]));print(len(cases),collections.Counter((c['zone'],c['cover'],c['speed']>=3) for c in cases));return
    lab.lib()
    if a.mode=='match': jobs=[(match,a.first+i) for i in range(320)]
    else:
        q=replay.attacks(a.folder,most=18); cases=json.loads(pathlib.Path(a.cases).read_text())
        if a.mode=='shadow':cases=cases[::4]
        jobs=[(live_job if a.mode=='live' else shadow_job,c,q[c['i']]) for c in cases]
    result=lab.many(jobs)
    pathlib.Path(a.out).write_text(json.dumps(result))
    print(a.mode,len(result),flush=True)
if __name__=='__main__':main()
