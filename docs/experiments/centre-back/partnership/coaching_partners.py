"""Paired ordinary live coaching starts, using the existing C++ lab.many.
Other players remain live. New families start with different visible motion
and pressure; no defender is assigned a target or a forced action.
"""
import sys, math, gzip, json
from pathlib import Path
import numpy as np
from practice import lab
# Reuse the accepted/rejected depth-coaching fixture and full thought capture.
# Run with its archived directory on PYTHONPATH, not a duplicate simulator.
from coaching import fixture, run, FAMILIES

LESSONS = ('partner_covers','partner_away','partner_static','partner_steps','competing_runner',
           'shared_screen','last_man','blocked_pass')
def partnership(k, family):
    q=fixture('runner-covered',k)
    p=np.asarray(q['p']); v=np.asarray(q['v'])
    # The seed supplies common geometry, mirror, ratings and managerial variation.
    mirror=k%2; sign=-1 if mirror else 1
    delta=p[2,0]-15
    def set_(i,x,y,vx=0,vy=0):
        p[i]=(x+delta,34+sign*(y-34));v[i]=(vx,sign*vy)
    set_(0,4,34)
    set_(2,23,31,.2,0);set_(3,19,42,-1.4,2.5)
    set_(20,28,30,-1.5,.2);set_(21,20,48,-1.2,.4)
    set_(1,24,62);set_(4,26,7);set_(6,33,34,.5,0)
    if family=='partner_away':set_(3,19,42,1.4,-2.5)
    if family=='partner_static':set_(3,19,42)
    if family=='partner_steps':
        set_(2,19,42,-1.4,2.5);set_(3,23,31,.2,0)
    if family=='competing_runner':
        set_(19,18,36,-3,0);set_(3,19,42,-.4,-2.5)
    if family=='shared_screen':
        set_(19,21,45,-1.8,.25)
    if family=='last_man':
        set_(0,11,52);set_(2,11,34,-2,0);set_(3,29,46,1.5,0)
        set_(20,18,33,-3,-.1);set_(21,16,45,-2.8,0)
    if family=='blocked_pass':
        set_(6,24,39,-.1,0)
    q.update(family='pair-'+family,k=k,p=p.tolist(),v=v.tolist(),ball=p[20].tolist(),player=2,
             seed=917000+k)
    return q

def cases(n,old):
    # Exact stored previous 280 starts plus new paired role reversal/controls.
    prior=json.load(gzip.open(old,'rt'))
    return [partnership(k,f) for f in LESSONS for k in range(n)]+prior

if __name__=='__main__':
    label=sys.argv[1]; old=Path(sys.argv[2]); out=Path(sys.argv[3]); n=int(sys.argv[4])
    q=cases(n,old)
    if len(sys.argv)>5 and sys.argv[5]=='new':q=q[:len(LESSONS)*n]
    if len(sys.argv)>5 and sys.argv[5]=='pure':
        # Follow-up: 2v2 local geometry, because the third nearby attacker
        # was frequently the actual future receiver in the original exercise.
        # This changes starts only, never the runtime mechanism or weighting.
        q=[partnership(k,f) for f in LESSONS[:4] for k in range(n)]
        for x in q:
            x['family']='pure-'+x['family']; mirror=x['k']%2; sign=-1 if mirror else 1
            for i,(xx,yy) in {18:(46,20),19:(46,48)}.items():
                x['p'][i]=[xx,34+sign*(yy-34)];x['v'][i]=[0,0]
    # Trace the chosen player across all 22 live bodies; selected early variations
    # also keep exact option-level observations for the causal comparison.
    lab.lib()
    rows=lab.many([(run,x,(('pair-' in x['family']) and x['k']<4)) for x in q])
    with gzip.open(out/f'{label}.json.gz','wt') as f:json.dump(rows,f,separators=(',',':'))
    print(label,len(rows),'six-second live exercises',flush=True)
