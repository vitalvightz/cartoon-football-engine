"""Archive compact actual live thought evidence; exact native contrast is CSV."""
import json,gzip,sys
from pathlib import Path
import numpy as np
P=Path(sys.argv[1]);out=Path(sys.argv[2]); cases=[];notes=[]
for label in ('','-screen-legal','-unit'):
    A=json.load(open(P/('base'+label+'.json')));B=json.load(open(P/('diagnostic'+label+'.json')))
    for a,b in zip(A,B):
        assert (a['family'],a['k'])==(b['family'],b['k'])
        assert all(a[x]==b[x] for x in ('frames','thoughts','events'))
        cases.append(dict(batch=label or 'initial',family=b['family'],k=b['k'],roles=b['roles'],start=b['start'],manager_dx=b['manager_dx'],manager_dy=b['manager_dy'],
            observations=len(b['notes']),held=sum('base_pressure' in n for n in b['notes']),paths_thoughts_events_identical=True))
        for n in b['notes']:
            if 'base_pressure' not in n:continue
            # Actual computed pressure and per-route evidence for distinct IDs.
            routes=[]
            for j in range(1,11):
                if not n['legal'][j]:continue
                body=n['body_screen'][j*11:(j+1)*11];stop=n['possible_stop'][j*11:(j+1)*11];future=n['forecast_stop'][j*11:(j+1)*11];arrival=n['arrival'][j*11:(j+1)*11]
                def best(values):return sorted(range(1,11),key=lambda i:-values[i])[:3]
                cb=[i for i,r in enumerate(b['roles']) if r=='CB']
                keep=sorted(set([*cb,*best(body),*best(stop),*best(future)]))
                routes.append(dict(receiver=11+j,target=[n['target_x'][j],n['target_y'][j]],chance=n['route_chance'][j],nearest_other=n['runner_peer'][j],gap=n['runner_gap'][j],nearest_variance=n['runner_doubt'][j],
                    estimates=[[i,body[i],stop[i],future[i],arrival[i]] for i in keep]))
            notes.append(dict(batch=label or 'initial',family=b['family'],k=b['k'],observer=n['me'],t=n['t'],holder=n['holder'],ball=n['ball'],
                observed=[n['x'],n['y'],n['known_vx'],n['known_vy']],age=n['age'],variance=n['unsure'],
                shape_target=[n['role_x'],n['role_y']],nearest_slot=n['slot_peer'],nearest_slot_gap=n['slot_gap'],press=n['base_pressure'],delay=n['base_hold'],arrival_ball=n['base_arrival'],forecast_press=n['forecast_pressure'],forecast_delay=n['forecast_hold'],
                route_evidence=routes,chosen=n['options'][n['choice']],future=n['future']))
with gzip.open(out,'wt',compresslevel=9) as f:json.dump(dict(cases=cases,notes=notes),f,separators=(',',':'))
print(len(cases),'paired live cases,',sum(c['observations'] for c in cases),'notes,',len(notes),'usable opponent-held notes')
# Smaller repository summaries; full results above retain exact raw derived values.
def clean(x):
    if isinstance(x,float):return round(x,3)
    if isinstance(x,list):return [clean(v) for v in x]
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    return x
d=clean(dict(cases=cases,notes=notes))
roles={(c['batch'],c['family'],c['k']):c['roles'] for c in d['cases']}
for n in d['notes']:
    cb=[i for i,r in enumerate(roles[n['batch'],n['family'],n['k']]) if r=='CB']
    ids=sorted(set([n['observer'],*cb,*sorted(range(1,11),key=lambda i:-n['press'][i])[:2]]))
    x,y,vx,vy=n.pop('observed');age=n.pop('age');u=n.pop('variance')
    n['observed_neighbours']=[[i,x[i],y[i],vx[i],vy[i],age[i],u[i]]for i in ids]
    for r in n['route_evidence']:
        e=r['estimates'];r['strongest']=[[max(e,key=lambda z:z[j])[0],max(z[j] for z in e)]for j in (1,2,3)]
        if r['receiver'] not in (19,21,n['future'][0]):r.pop('estimates')
for batch,name in [('initial','LIVE_INITIAL'),('-screen-legal','LIVE_SCREEN'),('-unit','LIVE_UNIT')]:
    with gzip.open(out.parent/(name+'.json.gz'),'wt',compresslevel=9) as f:
        json.dump({k:[q for q in v if q['batch']==batch]for k,v in d.items()},f,separators=(',',':'))
