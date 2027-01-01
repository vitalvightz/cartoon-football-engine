"""Full German development cohort. Use #179 preparation and the existing native parallel pitch."""
import json,sys,gzip
from pathlib import Path
import numpy as np
from practice import lab,replay
from availability_anchor_counter import preparation

def simulate(r,team):
    q,m,_=preparation(r)
    pro=q[0]
    slots=m['cb_slots']
    if team:
        xy=replay.defend(q,seed=m['seed'])
    else:
        xy=pro.copy()
        for k in slots:
            xy[:,k]=replay.defend(q,seed=m['seed'],only=k)[:,k]
    return dict(case=r['id'],slots=slots,seed=m['seed'],model=xy.tolist(),pro=pro.tolist(),ball=q[2].tolist(),opposition=q[1].tolist(),holder=q[3].tolist())

if __name__=='__main__':
    lab.lib()
    rows=[r for file in ('manifest.json','settled-manifest.json') for r in json.load(open(file)) if r['group']=='german' and r['visible_cues']>=3]
    if sys.argv[2] in ('forward','forward-team'):
        rows=json.load(open('forward.json'))
    if sys.argv[2]=='validation':
        rows=json.load(open('validation.json'))
    if sys.argv[2]=='team':
        rows=[r for r in rows if r['id'] in (25,43,58,68,102,130,156,225,242,1002,1004,1006,1008,1015)]
    outcomes=lab.many([(simulate,r,sys.argv[2] in ('team','forward-team')) for r in rows])
    with gzip.open(sys.argv[1],'wt',compresslevel=2) as out:
        json.dump(outcomes,out,separators=(',',':'))
    print(len(outcomes),sys.argv,flush=True)
