"""Exact DFL event annotations paired by CalculatedFrame to authorized learning tracking.
Source four matches, no reserved opens. Distances from event metadata, geometry tracking only if verified."""
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np,json,collections,math
rows=[]
allowed={'DFL-MAT-J03WMX','DFL-MAT-J03WN1','DFL-MAT-J03WOH','DFL-MAT-J03WOY'}
for f in sorted(Path('dfl-events').glob('*.xml')):
 assert f.stem in allowed
 z=np.load(f'../transition-data/german/{f.stem}.npz')
 for e in ET.parse(f).getroot().iter('Event'):
  s=e.find('ShotAtGoal')
  if s is None:continue
  at=s.attrib;dist=at.get('DistanceToGoal');xg=at.get('xG');result=next(iter(s)).tag if len(s) else ''
  if not dist:continue
  a=dict(match=f.stem,id=e.get('EventId'),frame=int(e.get('CalculatedFrame','-1')),team=at.get('Team'),shooter=at.get('Player'),distance=float(dist),xg=float(xg) if xg is not None else None,outcome=result,buildup=at.get('BuildUp'),setup=at.get('TakerSetup'),type=at.get('TypeOfShot'),counter=at.get('CounterAttack'),pressure=at.get('Pressure'),defenders=at.get('AmountOfDefenders'))
  a['open']=a['buildup'] in ('crossOpenPlay','passOpenPlay','run','lossOfPossession') and at.get('AfterFreeKick')=='false'
  for half in (0,1):
   frames=z[f'N{half}'];idx=int(np.argmin(np.abs(frames-a['frame'])))
   if abs(frames[idx]-a['frame'])>3:continue
   team=0 if a['team']==str(z['home']) else 1 if a['team']==str(z['away']) else -1
   if team<0:continue
   p=z[f'P{half}'][idx].astype(float);ball=z[f'B{half}'][idx,:2].astype(float);ids=z[f'names{half}'];pos=z[f'pos{half}']
   k=np.flatnonzero(ids[team]==a['shooter']);g=np.flatnonzero(pos[1-team]=='TW')
   if len(k)!=1 or len(g)!=1:continue
   shooter=p[team,k[0]];keeper=p[1-team,g[0]]
   if team:shooter=np.array([105,68])-shooter;keeper=np.array([105,68])-keeper;ball=np.array([105,68])-ball
   if not np.isfinite(np.r_[shooter,keeper,ball]).all():continue
   shotrange=math.dist(shooter,[105,34]);off=abs(np.cross(np.array([105,34])-shooter,keeper-shooter))/max(.01,shotrange)
   # event metadata and tracking may disagree; keep only verified origin for geometry comparison.
   valid=abs(shotrange-a['distance'])<=3 and math.dist(shooter,ball)<=3
   a.update(half=half,trackingframe=int(frames[idx]),tracked_valid=bool(valid),shooter_xy=shooter.tolist(),ball_xy=ball.tolist(),keeper_xy=keeper.tolist(),keeper_depth=float(math.dist(keeper,[105,34])),keeper_lane=float(off),tracked_range=shotrange,ball_player_gap=float(math.dist(shooter,ball)))
  rows.append(a)
print('DFL annotated all',len(rows),'with distance',sum(q['distance']>=0 for q in rows))
for label,A in [('all',rows),('open play',[q for q in rows if q['open']]),('open play nonheader',[q for q in rows if q['open']and q['type']!='head'])]:
 over=[q for q in A if q['distance']>20];print(label,len(A),'distance mean',round(np.mean([q['distance']for q in A]),2),'long',len(over),'share',round(len(over)/len(A),3),'long goals',sum(q['outcome']=='SuccessfulShot'for q in over),'mean long xg',round(np.mean([q['xg']for q in over if q['xg']is not None]),4),'all goals',sum(q['outcome']=='SuccessfulShot'for q in A),'outcomes',dict(collections.Counter(q['outcome']for q in over)))
A=[q for q in rows if q['open'] and q.get('tracked_valid') and q['distance']>20 and q['type']!='head']
print('verified geometry long open non-head',len(A),'keeper mean lane/off depth',np.mean([q['keeper_lane']for q in A]),np.mean([q['keeper_depth']for q in A]))
for q in A:print(q['match'],q['id'],q['distance'],q['keeper_xy'],q['shooter_xy'],round(q['keeper_lane'],2),round(q['keeper_depth'],2),q['xg'],q['outcome'])
Path('professional-shots.json').write_text(json.dumps(rows,indent=1))
