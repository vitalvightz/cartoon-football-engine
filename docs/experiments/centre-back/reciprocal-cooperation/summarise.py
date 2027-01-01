"""Compact paired first-thought evidence and exact live path/action checks."""
import json,csv,gzip,sys
from pathlib import Path
p=Path(sys.argv[1]); sets=[json.load(open(p/(f+'.json'))) for f in ('base','candidate','temporal')]
with open(p/'INITIAL.csv','w') as f:
 w=csv.writer(f);w.writerow(['case','mirror','observer','holder','peer_v1','way_v1','screens_v1','options_v1','evidence_v1','response_m_v1','peer_v2','way_v2','screens_v2','options_v2','evidence_v2','response_m_v2','max_abs_value_delta_v1','max_abs_value_delta_v2','initial_same_action_v1','initial_same_action_v2'])
 for a,b,c in zip(*sets):
  for own in (2,3):
   n,z,q=[next(x for x in case['notes'] if x['me']==own and x['t']<.1 and x['holder']>=11) for case in (a,b,c)]
   def change(m):
    orig={(o[0],o[1],*o[2:5]):o for o in n['options']}
    cmp=[(o,orig[(o[0],o[1],*o[2:5])]) for o in m['options'] if (o[0],o[1],*o[2:5]) in orig]
    return max(abs(o[5]-z[5]) for o,z in cmp),m['options'][m['choice']][:5]==n['options'][n['choice']][:5]
   d1,c1=change(z);d2,c2=change(q)
   def peer(t):return [t['partner'][i] for i in [0,1,3,2,4,5]]
   w.writerow([a['family'],a['k'],own,n['holder'],*peer(z),*peer(q),d1,d2,c1,c2])
with open(p/'PARITY.csv','w') as f:
 w=csv.writer(f);w.writerow(['case','mirror','frames_v1','events_v1','actions_v1','frames_v2','events_v2','actions_v2'])
 for a,b,c in zip(*sets):
  def checks(x):return a['frames']==x['frames'],a['events']==x['events'],[(t[:3],t[3][:5]) for t in a['thoughts']]==[(t[:3],t[3][:5]) for t in x['thoughts']]
  w.writerow([a['family'],a['k'],*checks(b),*checks(c)])
# Trace exact initial and first divergent options; preserve all native instrumented records.
with gzip.open(p/'TRACE.csv.gz','wt') as f:
 for line in open(p/'trace-candidate.log'):
  if line.startswith('TRACE,'):f.write(line)
with gzip.open(p/'PERSISTENCE.json.gz','wt') as f:
 out={}
 for tag in ['base','candidate']:
  row=json.load(open(p/('persistence-'+tag+'.json')))[-1]
  out[tag]=dict(notes=[n for n in row['notes'] if n['me']==2 and n['t']>3],events=row['events'])
 json.dump(out,f,separators=(',',':'))
