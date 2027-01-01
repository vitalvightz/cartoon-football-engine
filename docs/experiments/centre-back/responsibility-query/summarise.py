"""Summarise recognition query evidence without claiming a task or intent."""
import json,gzip,sys
from pathlib import Path
p=Path(sys.argv[1]); old=Path(sys.argv[2]); out=Path(sys.argv[3]); rows=[]
for batch,base in [('live-small','base'),('live-manager','base'),('live-unit','base-unit')]:
    a=json.load(open(p/(batch+'.json')))
    b={(x['family'],x['k']):x for src in ([base+'.json','base-screen-legal.json'] if batch=='live-small' else [base+'.json']) for x in json.load(open(old/src))}
    for x in a:
        y=b[x['family'],x['k']]
        assert all(x[k]==y[k] for k in ('frames','thoughts','events'))
        cases=[]
        for n in x['notes']:
            if 'body_screen' not in n:continue
            routes=[]
            for j in range(11):
                if n['legal'][j]:
                    routes.append(dict(receiver=j+11,target=[n['target_x'][j],n['target_y'][j]],chance=n['route_chance'][j],
                      peers=[[i,n['body_screen'][j*11+i],n['possible_stop'][j*11+i],n['arrival'][j*11+i],n['after_hold'][j*11+i],n['forecast_stop'][j*11+i]] for i in range(11)]))
            cases.append(dict(t=n['t'],me=n['me'],holder=n['holder'],ball=n['ball'],positions=list(zip(n['x'],n['y'])),motion=list(zip(n['known_vx'],n['known_vy'])),age=n['age'],unsure=n['unsure'],role=list(zip(n['role_x'],n['role_y'])),pressure=n['base_pressure'],delay=n['base_hold'],choice=n['options'][n['choice']],routes=routes))
        rows.append(dict(batch=batch,family=x['family'],mirror=x['k'],exact_parity=True,roles=x['roles'],observations=len(x['notes']),eligible=cases))
with gzip.open(out,'wt') as f:json.dump(rows,f,separators=(',',':'))
print('Exact paths/thoughts/events',len(rows),'eligible',sum(len(r['eligible']) for r in rows))
