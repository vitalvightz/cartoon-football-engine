"""Secondary matched non-adverse controls, no outcome tuning or runtime change."""
import json,gzip,numpy as np
from pathlib import Path
from collections import Counter
from screen import screen
R=json.load(open('screen-results.json'));data={int(p.stem.split('.')[0]):json.loads(gzip.decompress(p.read_bytes())) for p in Path('traces').glob('*.json.gz')}
def features(q,k,i):
 r=q['meta'];m=q['real'];u=np.array(m['us']);v=np.array(m['them']);b=np.array(m['ball']);h=np.array(m['holders']);t=i/5;act=int(h[i]);j=max(0,min(len(h)-1,i));l=max(0,j-1);e=min(len(h)-1,j+1);dt=(e-l)*.2
 c=v[j,act];p=u[j,k];vel=(v[e,act]-v[l,act])/dt;pv=(u[e,k]-u[l,k])/dt;near=float(np.linalg.norm(c-p));peer=next(x for x in r['cb_slots'] if x!=k);dist2=np.linalg.norm(c-u[j,peer])
 return np.array([t-r['turn_t'],b[j,0],near,vel[0],pv[0],float(near>dist2)]),act
A=[r for r in R if r['group']=='german' and r['adverse']]
C=[r for r in R if r['group']=='german' and not r['adverse'] and r['relevant_samples']>=3]
controls={}
for r in C:
 q=data[r['id']];m=q['real'];k=r['who'];U=np.array(m['us']);V=np.array(m['them']);H=np.array(m['holders']);B=np.array(m['ball']);P=np.array(m['phase']);vis=np.array(m['observed_home']);vis2=np.array(m['observed_away']);sh=next(s for s in q['shadows'] if s['who']==k);SX=np.array(sh['x']);fi=[int(np.argmin(np.abs(np.array(sh['t'])-i/5)))for i in range(len(H))];tt=np.arange(len(H))/5
 cand=[]
 for i,h in enumerate(H):
  if h<=0 or h>=11 or P[i]!=1 or B[i,0]>50 or tt[i]<r['turn'] or not(vis[i,q['meta']['cb_slots']].all() and vis2[i,h]):continue
  c=V[i,h];p=U[i,k];sp=SX[fi[i],k]
  if np.linalg.norm(c-p)>15 or c[0]-p[0]<.5 or c[0]-sp<0:continue
  f,act=features(q,k,i);cand.append((i,act,f))
 if cand:controls[(r['id'],k)]=cand
X=np.array([features(data[r['id']],r['who'],r['adverse'][0][0])[0] for r in A]);scale=np.maximum(np.std(X,axis=0),[.2,.2,.2,.2,.2,.5])
# deterministic greedily select minimum match distance, one control defender per adverse, same phase feature dimensions. No signal information used.
pairs=[];matches=[];remain=set(range(len(A)));left=set(controls)
while remain and left:
 best=None
 for ai in sorted(remain):
  x=X[ai]
  for key in sorted(left):
   cand=controls[key];ds=[float(np.linalg.norm((f-x)/scale)) for _,_,f in cand];ci=int(np.argmin(ds));t=(ds[ci],ai,key,ci)
   if best is None or t<best:best=t
 d,ai,key,ci=best;remain.remove(ai);left.remove(key);r=A[ai];i,act,f=controls[key][ci];pairs.append(dict(adverse=[r['id'],r['who'],r['adverse'][0][0]],control=[*key,i,act],distance=d,adverse_features=X[ai].tolist(),control_features=f.tolist()))
for r in pairs:
 i,k,j,act=r['control'];result=next(x for x in screen(data[i],{k:(j,act)}) if x['who']==k);matches.append(result)
Path('matched-control-pairs.json').write_text(json.dumps(pairs,indent=2));Path('matched-control-signals.json').write_text(json.dumps(matches,separators=(',',':')))
AA=[next(x for x in A if [x['id'],x['who']]==p['adverse'][:2]) for p in pairs]
for k,r in [('adverse',AA),('control',matches)]:
 print(k,len(r),'first',Counter(z for a in r for z in a['first_signals']),'all',Counter(z for a in r for z in set(q['kind'] for q in a['signals'])),'none',sum(not a['signals']for a in r))
 print('opportunity',sum(max(0,a['first_exposure']-a['turn'])+min(3,a['turn'])for a in r))
print('distance median/max',np.median([p['distance']for p in pairs]),max(p['distance']for p in pairs),'unmatched',len(remain),'eligible controls',len(controls))
