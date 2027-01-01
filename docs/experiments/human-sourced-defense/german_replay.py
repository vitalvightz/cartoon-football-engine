"""Source-backed full professional phase, preserving source movement and possession.
Single-focal-player shadow replay using original practice/replay.py. No production edits."""
from pathlib import Path
import json,numpy as np
from scipy.optimize import linear_sum_assignment as match
from practice import lab,real,replay
import ctypes as C,sys
sys.path.insert(0,str(Path('../whole-passage').resolve()))
from diagnostic import Trace,decode
D=Path('../transition-data/german').resolve()
LEARN={'DFL-MAT-J03WMX','DFL-MAT-J03WN1','DFL-MAT-J03WOH','DFL-MAT-J03WOY'}
R=json.load(open('german_selection.json'))[0]
assert R['match'] in LEARN
path=D/(R['match']+'.npz');assert path.is_file() and not path.is_symlink()
z=np.load(path);h,s=R['half'],R['defending_side']
P,B,live,has,pos,ids,N=[z[f'{k}{h}'].copy() for k in ['P','B','live','has','pos','names','N']]
for team in (0,1):
 k=list(pos[team]).index('TW');P[:,team,[0,k]]=P[:,team,[k,0]];pos[team,[0,k]]=pos[team,[k,0]];ids[team,[0,k]]=ids[team,[k,0]]
Q,b=real.mine(P,B,s);vis=np.isfinite(Q).all(-1);pos=pos if s==0 else pos[::-1];ids=ids if s==0 else ids[::-1];has=has if s==0 else 1-has
a=R['arrival'];start=R['start'];end=int(a+np.flatnonzero(live[a:]==0)[0])
assert (has[start:a]==0).all() and live[start:end].all() and not live[end]
slots=[np.array(k) for k in R['slots']]
assert all(np.isfinite(Q[start:end+1,q][:,slots[q]]).all() for q in (0,1))
# Reuse existing replay.attacks formation matching against stable real roster;
# this offline assignment describes roles, not any new observation supplied to brain.
shape=lab.side(level=75,formation='4-3-3').plan.without
places=np.c_[np.array(shape.dx)[1:],np.array(shape.dy)[1:]]
mid=np.nanmean(Q[max(0,a-3000):a+3000,0][:,slots[0][1:]],0);mid-=mid.mean(0)
r,c=match(((mid[:,None]-places[None])**2).sum(-1));o=np.empty(10,int);o[c]=r
ours=np.r_[0,slots[0][1:][o]];theirs=slots[1]
print('source',R['name'],'half',h+1,'start/turnover/cue/end seconds',[(i-start)/5 for i in [start,a,R['cue'],end]],'frame IDs',N[[start,a,R['cue'],end]],flush=True)
print('role map home',list(zip(range(11),ours.tolist(),pos[0,ours].tolist())),flush=True)
cb=[int(np.where(ours==j)[0][0]) for j in R['cb']]
assert len(cb)==2
# Preserve actual source path through stoppage. No claim that inferred possession/hidden positions are true.
sl=slice(start,end+1);U=Q[sl,0][:,ours];A=Q[sl,1][:,theirs];ball=b[sl];source_own=real.carrier(Q,b,has,0)[sl];source_opp=real.carrier(Q,b,has,1)[sl]
holders=np.array([11+int(np.where(ours==u)[0][0]) if u in ours else int(np.where(theirs==v)[0][0]) if v in theirs else -1 for u,v in zip(source_own,source_opp)])
vb=np.gradient(b[:,:2],.2,axis=0);hit=np.r_[0,np.linalg.norm(np.diff(vb[sl],axis=0),axis=1)]>3;hit|=np.r_[False,np.diff(holders)!=0]
# Actual source velocity for both focal and others. No invented momentum.
V=np.nan_to_num((Q[start+1,0,ours]-Q[start-1,0,ours])*2.5)
q=(U,A,ball,holders,hit,V)
out=dict(meta={**R,'extended_start':start,'source_frame_start':int(N[start]),'source_frame_end':int(N[end]),'slot_order_home':ours.tolist(),'slot_order_away':theirs.tolist(),'home_positions':pos[0,ours].tolist(),'home_ids':ids[0,ours].tolist(),'away_positions':pos[1,theirs].tolist(),'away_ids':ids[1,theirs].tolist(),'focal_cb_slots':cb,'mode':'one simulated defender amid 21 recorded players; same recorded ball; no actual counterfactual tackle/contact/outcome','data':'Bassek et al 2025 fixed-camera German full-pitch tracking, original first four fitted files only; finite tracked positions, possession estimate not human intention; 5 Hz analysis'},real=dict(us=U.tolist(),them=A.tolist(),ball=ball.tolist(),holders=holders.tolist(),observed_home=vis[sl,0][:,ours].tolist(),observed_away=vis[sl,1][:,theirs].tolist(),phase=has[sl].tolist(),live=live[sl].tolist(),source_frames=N[sl].tolist()),shadows=[])
for k in cb:
 # Existing replay includes preceding own possession: original memory accumulates from 9.2s before turnover.
 direct=hasattr(lab.lib(),'pitch_mixed_trace')
 if direct:
  L=lab.lib();L.pitch_mixed_size.restype=C.c_size_t;L.pitch_mixed_trace.argtypes=[C.c_uint,C.c_char_p,C.c_char_p]
  assert L.pitch_mixed_size()==C.sizeof(Trace)
  path=Path(f'german-shadow-{k}.bin').resolve();L.pitch_mixed_trace(1<<k,str(path).encode(),None)
 rr=replay.defend(q,seed=7800001,only=k,inspect=True)
 if direct:L.pitch_mixed_trace(0,None,None);decode(path)
 F,T,E,_=rr.told();ff=np.frombuffer(F,dtype=lab.Frame).copy();tt=[]
 for t in T:
  if t.who!=k:continue
  tt.append(dict(t=float(t.t),holder=int(t.holder),option=[int(t.chose.kind),int(t.chose.who),t.chose.x,t.chose.y,t.chose.pace,t.chose.worth,t.chose.gain,t.chose.price,t.chose.effort],place=[t.place_x,t.place_y],seen=list(t.sees)))
 notes=json.loads(path.with_suffix('.json').read_text()) if direct else []
 out['shadows'].append(dict(who=k,t=ff['t'].tolist(),x=ff['x'].tolist(),y=ff['y'].tolist(),ball=np.c_[ff['bx'],ff['by'],ff['bz']].tolist(),thoughts=tt,notes=notes))
 print('shadow',k,'thoughts',len(tt),'frames',len(ff),flush=True)
Path('german-passage-direct.json' if direct else 'german-passage-native.json').write_text(json.dumps(out,separators=(',',':')))
