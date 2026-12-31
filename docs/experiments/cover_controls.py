"""Paired live decisions with the other players prescribed, using #139 replay tools."""
import json
import sys
from itertools import product
import numpy as np
from practice import lab, replay, real

# Observer A and teammate B. Carrier and both possible runners are held
# at fixed positions: this tests the judgement of A, not the attacker AI.
A, B, R, Q, H = 2, 3, 8, 9, 6
def scene(mode, mirror):
    us=np.array([(5,34),(20,6),(32,30.5),(36,37.5),(20,62),
                 (55,10),(55,50),(66,60),(76,8),(80,25),(80,52)],float)
    them=np.array([(102,34),(89,5),(89,25),(89,45),(89,63),(68,8),
                   (46,34),(70,60),(34,30),(34,38),(80,56)],float)
    # R's projected goal-side point is near (32,30.2).
    v=np.zeros((11,2))
    ts=np.arange(21)/5
    if mode in ('toward','away','farther','reverse'):
        them[Q]=(80,43)
        us[B]=(38,30.2) if mode in ('toward','reverse') else (26,30.2) if mode=='away' else (40.5,30.2)
        v[B,0]=-4 if mode!='farther' else -2
    elif mode=='close_away':
        them[Q]=(80,43); us[B]=(34,30.2); v[B,0]=5
    elif mode in ('shared','shared_moving','shared_lost','shared_moving_away','shared_lost_away'):
        us[A]=(36,30.5); us[B]=(44.5,34)
    # busy and separate: B screens Q, while A screens R.
    # busy contrasts the same B with no second dangerous runner.
    elif mode=='free':
        us[A]=(36,30.5); them[Q]=(80,43)
    elif mode=='busy':
        us[A]=(36,30.5)
    if mode in ('shared_moving','shared_lost','shared_moving_away','shared_lost_away'):
        v[B,0]=2.5 if mode.endswith("_away") else -2.5
    path=us[None]+ts[:,None,None]*v[None]
    attack=np.repeat(them[None],len(ts),0)
    if mode in ('shared_moving','shared_lost','shared_moving_away','shared_lost_away'):
        # The carrier, receivers and screen translate together; only the
        # screen's later sideways turn differs between the two controls.
        attack[:,[H,R,Q],0]+=v[B,0]*ts[:,None]
        if mode.startswith('shared_lost'):
            path[:,B,1]+=3*np.maximum(ts-.8,0)
    if mode=='reverse':
        path[:,B,0]=us[B,0]-4*np.minimum(ts,.8)+4*np.maximum(ts-.8,0)
    if mirror:
        path[:,:,1]=68-path[:,:,1]; attack[:,:,1]=68-attack[:,:,1]; v[:,1]*=-1
    ball=np.c_[attack[:,H],np.full(len(ts),.11)]
    return path,attack,ball,np.full(len(ts),H),np.zeros(len(ts)),v

def run(mode, mirror, seed, perfect):
    path,attack,ball,has,touch,v=scene(mode,mirror)
    r=replay.defend((path,attack,ball,has,touch,v),seed=seed,only=A,inspect=True,sees_all=perfect)
    f=np.frombuffer(r.told()[0],dtype=lab.Frame)[::2]
    defence=np.stack([f['x'][:len(ball),:11],f['y'][:len(ball),:11]],-1)
    lanes=real.open_way(ball[:len(defence),:2],attack[:len(defence),[R,Q]],defence)[0]
    rows=[]
    for t in (0,.8,1.6,2.4,3.2):
        ins=r.inside(A,t)
        if ins is None: continue
        n=ins.notes
        # Compare every option and the relative price to staying. No selection
        # on observed changes. Risk already weighs the carrier's alternatives.
        options=[[int(o.kind),int(o.who),float(o.x),float(o.y),float(o.pace),float(o.gain),float(o.price),float(o.effort),float(o.worth)] for o in n.options[:n.n]]
        rows.append(dict(t=ins.t,holder=n.holder,chosen=n.chosen,options=options,
                         mate=[n.x[B],n.y[B],n.age[B],n.unsure[B]],risk=list(n.risk)))
    # Whether the prescribed teammate alone screens each lane. Exclude
    # the observer and any other defenders from the diagnostic.
    screen=real.open_way(ball[:len(defence),:2],attack[:len(defence),[R,Q]],path[:len(defence),B:B+1])[0]
    return dict(rows=rows, lanes=np.mean(lanes,0).tolist(), both=float(np.mean(lanes.all(1))), either=float(np.mean(lanes.any(1))),
                screen=screen.tolist(), observed_lanes=lanes.tolist(),
                path=defence[:,A].tolist())

if __name__=='__main__':
    data={}
    for mode,mirror,seed,perfect in product(sys.argv[1:] or ('toward','away','farther','close_away','free','busy','reverse','shared'),(False,True),range(8610001,8610005),(True,False)):
        data[f'{mode}/{mirror}/{seed}/{perfect}']=run(mode,mirror,seed,perfect)
    print(json.dumps(data))
