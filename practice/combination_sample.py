"""Offline screening of quick ground exchanges and near-side runs, not intent labels."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import sys

import numpy as np

from practice import lab, real, replay
from practice.movement_replay import TEAM, _full_tracking
from practice.receiving_sample import learning


def context(ball, rivals):
    return int(ball[0]//35), bool(np.nanmin(np.linalg.norm(rivals-ball[:2], axis=1)) < 3)


def exchanges(players, ball, carrier, has, live, side, events=None):
    """The same low, short, uninterrupted control proxy for both sources.
    In practice also require a unique directed kick and first contact by its target.
    """
    at = np.flatnonzero(carrier > 0)
    for i, j in zip(at, at[1:]):
        a, b = map(int, carrier[[i, j]])
        if a == b or not 1 <= j-i <= 10 or not (live[i:j+1] & (has[i:j+1] == side)).all():
            continue
        if not 4 <= np.linalg.norm(ball[j,:2]-ball[i,:2]) <= 25 or ball[i:j+1,2].max() > 1.5:
            continue
        if not np.isfinite(players[i:j+1,0,[a,b]]).all():
            continue
        linked = None
        if events is not None:
            hits = np.flatnonzero((events['what'] == 1) & (events['who'] == 11*side+a)
                                  & (abs(events['t']-i/real.HZ) <= .4) & (events['t'] <= j/real.HZ+.1))
            linked = False
            if len(hits) == 1:
                k = hits[0]
                kick = events[k]
                tail = events[k+1:]
                contact = tail[np.isin(tail['what'], (1,2,4,6,7,8,9,10,11,12))]
                linked = (kick['kind'] == 2 and kick['to'] == 11*side+b and len(contact)
                          and contact[0]['what'] in (2,7) and contact[0]['who'] == 11*side+b
                          and abs(contact[0]['t']-j/real.HZ) <= .4)
        yield i, j, a, b, linked


def chains(stretch, events=None, starts=None):
    P, B, has, live = stretch
    for side in range(2):
        p, b = real.mine(P, B, side)
        c = real.carrier(P, B, has, side)
        e = list(exchanges(p,b,c,has,live,side,events))
        for first, second in zip(e,e[1:]):
            i,j,a,m,l1 = first
            k,z,m2,n,l2 = second
            if m != m2 or not 0 <= k-j <= 10 or not (live[j:k+1] & (has[j:k+1] == side)).all():
                continue
            if not (c[j:k+1] == m).all() or not np.isfinite(p[i:z+1,0,n]).all():
                continue
            if not np.isfinite(p[i,1]).any() or np.linalg.norm(p[i,0,n]-b[i,:2]) > 25:
                continue
            advance = p[z,0,n,0]-p[i,0,n,0]
            before = p[j,0,n,0]-p[i,0,n,0]
            if starts is not None and k >= 2:
                # Match at the second exchange's inferred departure, not its outcome.
                slots = [np.flatnonzero(np.isfinite(p[k-2:k+1,t]).all(axis=(0,2))) for t in (0,1)]
                if all(len(ids)==11 and ids[0]==0 for ids in slots):
                    own,opp=slots
                    if a in own and m in own and n in own:
                        now=np.concatenate([p[k,0,own],p[k,1,opp]])
                        prev=np.concatenate([p[k-2,0,own],p[k-2,1,opp]])
                        men=np.c_[now,(now-prev)/.4]
                        if np.linalg.norm(men[:,2:],axis=1).max() <= 13:
                            group='return' if a==n else 'third moves early' if before>=2 and advance>=2 else 'other third'
                            starts[group].append((men,list(own).index(m),list(own).index(n),b[k,:2]))
            yield context(b[i],p[i,1]), (a == n, advance >= 2, before >= 2,
                    float(b[z,0]-b[i,0]), bool(l1 and l2))


def wide(stretch, broadcast=False):
    """Non-overlapping windows with the same carrier. Candidate chosen at start by proximity."""
    P,B,has,live=stretch
    for side in range(2):
        p,b=real.mine(P,B,side)
        c=real.carrier(P,B,has,side)
        for i in np.flatnonzero(real.steady(live & (c>0),12))[::13]:
            if i<2 or i+12>=len(c) or not (c[i:i+13]==c[i]).all():
                continue
            h=int(c[i]); x=b[i,0]; sign=np.sign(b[i,1]-34)
            if not 15<x<90 or abs(b[i,1]-34)<10 or b[i:i+13,2].max()>1:
                continue
            q=p[i:i+13]; ball=b[i:i+13]
            start=q[0,0]-q[0,0,h]
            room=np.linalg.norm(start,axis=-1)
            eligible=(start[:,0]<=-2)&(start[:,0]>=-10)&(abs(start[:,1])<=10)&(room>=4)&(room<=15)
            eligible &= np.isfinite(q[:,0]).all(axis=(0,2))
            eligible[0]=eligible[h]=False
            if not eligible.any():
                continue
            r=int(np.argmin(np.where(eligible,room,np.inf)))
            if broadcast:
                if np.linalg.norm(q[:,0,r]-ball[:,:2],axis=1).max()>20:
                    continue
                # A nearby opponent must be detected at every sampled moment.
                if not (np.nanmin(np.linalg.norm(q[:,1]-ball[:,None,:2],axis=-1),axis=1)<8).all():
                    continue
            if not np.isfinite(q[:,1]).any(axis=(1,2)).all():
                continue
            v=(p[i, :, :, :]-p[i-2,:,:,:])/.4
            if not broadcast:
                slots = [np.flatnonzero(np.isfinite(q[:,team]).all(axis=(0,2))) for team in (0,1)]
                if any(len(k)!=11 or k[0]!=0 for k in slots):
                    continue
                a,d=slots
                v=np.array([v[0,a],v[1,d]])
                if not np.isfinite(v).all():
                    continue
                h,r=list(a).index(h),list(a).index(r)
                yield q[:,0,a],q[:,1,d],ball,h,r,sign,v
            else:
                yield q[:,0],q[:,1],ball,h,r,sign,v


def wide_stats(us,them,b,h,r,sign,full):
    dx=us[-1,r,0]-us[0,r,0]; end=us[-1,r]-us[-1,h]
    cross=dx>=4 and end[0]>=2 and abs(end[1])>=2
    mode=('outside' if end[1]*sign>0 else 'inside') if cross else 'no crossing'
    _,free=real.offers(us,them,b[:,:2],np.full(len(b),h))
    if full:
        line=np.sort(them[...,0],axis=1)[:,-2]
        free &= us[...,0]<=np.maximum(np.maximum(line,b[:,0]),52.5)[:,None]
    free[:,[h,0]]=False
    runner_open=free[-1,r]
    free[:,r]=False
    # Broadcast can only compare the very same detected teammates at both endpoints.
    visible=np.isfinite(us).all(axis=(0,2))
    other_delta=int(free[-1,visible].sum()-free[0,visible].sum())
    return mode,dx,runner_open,other_delta


def game(seed):
    a=lab.side(**TEAM)
    F,T,E,_=lab.play(a,a,180,seed)
    events=np.frombuffer(E,dtype=lab.Event)
    q=np.frombuffer(F,dtype=lab.Frame)[::2]
    p=np.stack([q['x'],q['y']],-1).reshape(-1,2,11,2)
    s=q['side'].astype(int)
    ball=np.c_[q['bx'],q['by'],q['bz']]
    still=np.linalg.norm(np.diff(ball[:,:2],axis=0,append=np.nan),axis=1)*real.HZ<.05
    stretch=p,ball,s,(s>=0)&~still&(q['t']>15)
    return list(chains(stretch,events)), [wide_stats(*row[:6],True) for row in wide(stretch)]


def replay_run(row,seed,perfect):
    us,them,b,h,r,sign,v=row
    init=np.c_[np.concatenate([us[0],them[0]]),v.reshape(22,2),np.arange(22)]
    men,hh,rr=replay.placed(init,h,r)
    order=men[:11,4].astype(int)
    opposition=men[11:,4].astype(int)-11
    q=us[:,order],them[:,opposition],b,np.full(len(b),hh),np.zeros(len(b))
    # Existing solo attacker in a recorded attack. The first pair of real samples
    # supplies the initial velocity used by offer; its motion is not a private plan.
    ours=replay.offer(q,0,rr,seed=seed,seconds=3,sees_all=perfect)
    actual=us.copy(); actual[:,r]=ours
    return wide_stats(actual,them,b,h,r,sign,True)



def second_exchange(row,seed):
    """Live second-choice restart, preserving movement but not inventing pass history."""
    men,holder,target,ball=row
    men,holder,target=replay.placed(men,holder,target)
    v=np.ascontiguousarray(men[:,2:],dtype=np.float64)
    a=lab.side(**TEAM)
    run=lab.Run(a,a,seed,lab.start(men[:,:2].tolist(),tuple(ball),holder))
    run._lib()
    replay.lib().pitch_moving(run.w,v.ctypes.data)
    run.go(3)
    _,_,e,_=run.told()
    kicks=[x for x in e if x.what==1 and x.who==holder]
    kick=kicks[0] if kicks else None
    info=run.inside(holder,0)
    n=info.notes if info else None
    if n is None or n.holder != holder or n.n==0:
        return None
    options=n.options[:n.n]
    same=[o.worth for o in options if o.kind in (2,3) and o.who==target]
    best=max(o.worth for o in options)
    best_pass=max((o.worth for o in options if o.kind in (2,3)),default=np.nan)
    return (bool(same), max(same)-best if same else np.nan,
            max(same)-best_pass if same else np.nan,
            bool(kick and kick.to==target),
            bool(kick and kick.kind==2))

def report_second(stretches):
    starts=defaultdict(list)
    for stretch in stretches:
        list(chains(stretch,starts=starts))
    rng=np.random.default_rng(8512)
    for group,rows in sorted(starts.items()):
        rng.shuffle(rows)
        played=lab.many([(second_exchange,row,8530000+i) for i,row in enumerate(rows[:32])])
        q=np.array([p for p in played if p is not None],float)
        print('Second-choice live start',group,len(rows),'tested',len(played),'valid',len(q),
              'target considered, mean shortfall vs best all / best pass, target kicked, ground kick',
              [int(q[:,0].sum()),*np.nanmean(q[:,1:3],axis=0).round(5),*q[:,3:].sum(0).astype(int)] if len(q) else 'none')

def report_chain(label,rows,linked=False):
    print(label,'candidate pairs',len(rows),'both linked',sum(v[-1] for _,v in rows) if linked else 'not labelled')
    rows=[(k,v) for k,v in rows if not linked or v[-1]]
    for zone in (None,0,1,2):
        q=[v for k,v in rows if zone is None or k[0]==zone]
        if q:
            print('zone',zone,'pairs',len(q),'returns',sum(v[0] for v in q),
                  'forward-moving returns',sum(v[0] and v[1] for v in q),
                  'third players moving forward before middle received and overall',sum(not v[0] and v[1] and v[2] for v in q),
                  'ball progress',round(np.mean([v[3] for v in q]),2))


def report_wide(label,stats):
    print(label, 'opportunities',len(stats))
    for mode in ('outside','inside','no crossing'):
        q=[s for s in stats if s[0]==mode]
        if q:
            print(mode,len(q), 'runner dx, open at end, change in other open outlets',
                  np.mean([s[1:] for s in q],axis=0).round(3))


def controls():
    """Mirrored, diagnostic geometry and live-choice probes (no forced pass)."""
    # A central third man behind a defender's cover shadow. Only the runner and
    # the marker's location change. No new rule or assertion about actual intent.
    base=np.array([(5,34),(37,10),(37,26),(37,42),(37,58),(51,16),(60,30),(52,54),(64,36),(72,38),(72,58),
                   (102,34),(82,10),(80,25),(80,42),(82,58),(68,17),(65,34),(68,54),(56,12),(55,44),(58,58)],float)
    h,r,c,d=6,8,9,17
    def ranks(pos):
        men=np.c_[pos,np.zeros((22,2))]
        w=replay.ways(men,h,pos[h])
        def best(i):
            a=w[4*i:4*i+2]; v=a[:,3]*a[:,4]-(1-a[:,3])*a[:,5]
            return max(v[a[:,0]>0],default=0),max(a[:,3]*a[:,0])
        return np.array([lab.moment(men[:11],men[11:],h)[0],*best(r),*best(c)])
    for mirror in (False,True):
        for move,follow in ((0,0),(8,0),(8,2),(8,4),(8,8)):
            p=base.copy(); p[r,1]+=move; p[d,1]+=follow
            if mirror:p[:,1]=68-p[:,1]
            print('decoy geometry',mirror,move,follow,'moment,runner value,chance,other value,chance',ranks(p).round(5))

    # A wide carrier and a runner starting from behind, with a defender
    # either screening an outside lane or the inside lane. The runner starts
    # with the same forward velocity in every comparison; both teams free.
    base=np.array([(5,34),(43,10),(43,27),(43,43),(43,58),(55,20),(55,34),(55,54),(63,15),(72,34),(73,54),
                   (102,34),(80,8),(80,25),(80,43),(80,58),(72,23),(70,33),(72,53),(66,12),(60,42),(61,56)],float)
    h,r=8,5
    a=lab.side(**TEAM)
    def run(lane,mirror,seed):
        p=base.copy(); p[19]=[68,8 if lane=='outside' else 23]; p[15]=[79,24] # no artificial result
        v=np.zeros_like(p); v[r,0]=4
        if mirror:p[:,1]=68-p[:,1]
        R=lab.Run(a,a,seed,lab.start(p.tolist(),tuple(p[h]),h),sees_all=True); R._lib(); replay.lib().pitch_moving(R.w,np.ascontiguousarray(v).ctypes.data)
        R.go(3)
        f=np.frombuffer(R.told()[0],dtype=lab.Frame); e=np.frombuffer(R.told()[2],dtype=lab.Event)
        T=np.frombuffer(R.told()[1],dtype=lab.Thought)
        own=T[(T['who']==r)&(T['holder']==h)]
        if not len(own):return None
        t=own[0]; point=np.array([t['chose']['x'], t['chose']['y']])
        if mirror:point[1]=68-point[1]
        n=R.inside(r,0).notes
        # compare candidate go options towards the two sides, not only chosen target
        best=[]
        for side in (-1,1):
            possible=[q for q in n.options[:n.n] if q.kind==0 and q.x>p[r,0]+2 and side*((68-q.y if mirror else q.y)-base[r,1])>2]
            q=max(possible,key=lambda q:q.worth,default=None)
            best.append((q.worth,q.gain,q.price,q.effort) if q else (np.nan,)*4)
        kicks=[(float(k['t']),int(k['who']),int(k['to'])) for k in e if k['what']==1 and k['kind']==2 and k['who']<11]
        return point.tolist(),np.array(best), (float(f['x'][-1,r]-p[r,0]), float((f['y'][-1,r]-p[r,1])*(-1 if mirror else 1))),kicks
    for lane in ('outside','inside'):
        rows=[run(lane,m,s) for m,s in product((False,True),range(8520001,8520005))]
        rows=[q for q in rows if q is not None]
        print('live lane defender',lane,'n',len(rows),'aim',np.mean([q[0] for q in rows],0).round(3),'outside,inside option worth/gain/price/effort',np.nanmean([q[1] for q in rows],0).round(5),'dx dy',np.mean([q[2] for q in rows],0).round(3),'kicks', [q[3] for q in rows])

    # Relay geometry: change the opponent beyond B, then ask from A and B.
    p=np.array([(5,34),(32,10),(32,27),(32,43),(32,58),(43,20),(50,34),(47,53),(60,43),(73,40),(70,56),
                (102,34),(82,10),(81,25),(81,43),(82,58),(66,41),(58,36),(69,55),(55,12),(48,57),(51,25)],float)
    def value(p,h,k):
        a=replay.ways(np.c_[p,np.zeros((22,2))],h,p[h])[4*k:4*k+2]
        net=a[:,3]*a[:,4]-(1-a[:,3])*a[:,5]
        return (np.max(a[:,3]*a[:,0]),np.max(net[a[:,0]>0],initial=0))
    for mirror,block in product((False,True),repeat=2):
        q=p.copy(); q[16,1]=41 if block else 51
        if mirror: q[:,1]=68-q[:,1]
        print('relay',mirror,block,'A-B',value(q,6,8),'A-C',value(q,6,9),'B-C',value(q,8,9))

    # Hold the recorded carrier and compare the same runner while a defender
    # either holds or moves inside at 6 m/s after .8 s.
    p=base.copy(); p[19]=[68,8]; p[15]=[79,24]
    times=np.arange(16)/5
    for mode in ('hold','close'):
        paths=[]
        for mirror,seed in product((False,True),range(8521001,8521005)):
            x=np.repeat(p[None],len(times),axis=0); x[:,r,0]+=4*times
            if mode=='close': x[:,19,1]+=np.clip((times-.8)*6,0,13)
            if mirror: x[...,1]=68-x[...,1]
            ball=np.c_[x[:,h],np.full(len(times),.11)]
            y=replay.offer((x[:,:11],x[:,11:],ball,np.full(len(times),h),np.zeros(len(times))),
                           0,r,seed=seed,seconds=3)
            if mirror: y[:,1]=68-y[:,1]
            paths.append(y[[0,4,8,15]]-y[0])
        print('replay',mode,np.mean(paths,0).round(2))


if __name__=='__main__':
    if sys.argv[1:] == ['--controls']:
        controls()
        sys.exit()
    german,skill=map(Path,sys.argv[1:3])
    g=real.real(_full_tracking(german))
    if '--second-only' in sys.argv:
        report_second(g)
        sys.exit()
    for name,data,broadcast in [('German',g,False),('SkillCorner visible',list(learning(skill)),True)]:
        report_chain(name,[row for stretch in data for row in chains(stretch)])
        rows=[row for stretch in data for row in wide(stretch,broadcast)]
        report_wide(name,[wide_stats(*row[:6],not broadcast) for row in rows])
        if not broadcast: german_rows=rows
    lab.lib()
    if '--no-sim' not in sys.argv:
        sim=lab.many([(game,8500000+i) for i in range(1,33)])
        report_chain('Practice proxy',[row for rows,_ in sim for row in rows])
        report_chain('Practice linked',[row for rows,_ in sim for row in rows],True)
        report_wide('Practice',[row for _,rows in sim for row in rows])
    groups=defaultdict(list)
    for row in german_rows:
        groups[wide_stats(*row[:6],True)[0]].append(row)
    samples=[]
    rng=np.random.default_rng(8500)
    for mode,rows in groups.items():
        rng.shuffle(rows)
        samples.extend(rows[:32])
    pairs=lab.many([(replay_run,row,8510000+i,perfect) for i,row in enumerate(samples) for perfect in (False,True)])
    for mode in ('outside','inside','no crossing'):
        k=[i for i,row in enumerate(samples) if wide_stats(*row[:6],True)[0]==mode]
        if not k: continue
        print('Paired starts selected by real',mode,len(k))
        for name,stats in [('real',[wide_stats(*samples[i][:6],True) for i in k]),
                           ('normal',[pairs[2*i] for i in k]),('perfect',[pairs[2*i+1] for i in k])]:
            print(name,Counter(v[0] for v in stats),np.mean([v[1:] for v in stats],axis=0).round(3))
