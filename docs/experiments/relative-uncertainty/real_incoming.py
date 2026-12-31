from pathlib import Path
from practice import lab,replay,real
from practice.movement_replay import _full_tracking,_velocity,TEAM
import ast,collections,numpy as np,ctypes as C,json,os
p=Path(__file__).resolve().parent
folder=_full_tracking(p.parent/'transition-data/german')
# Exact earlier sampler, same chronological subsample (no reserved).
module=ast.parse((p.parent/'forecast-evidence/sample.py').read_text())
fn=next(n for n in module.body if isinstance(n,ast.FunctionDef) and n.name=='pass_samples')
counts=collections.Counter();env=dict(np=np,replay=replay,real=real,_velocity=_velocity,folder=folder,counts=counts)
exec(compile(ast.Module(body=[fn],type_ignores=[]),'<existing sample function>','exec'),env)
selected=list(env['pass_samples']())[::3]
L=lab.lib();L.audit_capture.argtypes=[C.c_char_p,C.c_char_p];L.audit_capture.restype=None
out=p/'real-incoming'
for index,z in enumerate(selected):
 game,stretch,i,j,pos,ball,me,to,ok,air,way,control,live,slots=z
 end=4+j-i
 if air or not ok or end>=len(control) or control[end]!=slots[to]:counts['not_actual_ground_receiver']+=1;continue
 start=2;limit=min(end+2,len(pos),len(ball),len(control))
 if limit<=end or not np.isfinite(pos[:limit]).all() or not np.isfinite(ball[:limit]).all() or not live[start:end+1].all():counts['missing_geometry']+=1;continue
 if np.any(control[start:4]>=100):counts['previous_opponent_control']+=1;continue
 v0=_velocity(pos,start)
 if np.linalg.norm(v0,axis=1).max()>10:counts['implausible_initial_velocity']+=1;continue
 pl,nm,nt=replay.placed(np.c_[pos[4],_velocity(pos,4),np.arange(22)],me,to)
 order=pl[:,4].astype(int);actual=pos[start:limit,order];bb=ball[start:limit];v=np.ascontiguousarray(v0[order],dtype=np.float64)
 h=np.array([order.tolist().index(list(slots).index(x))+11 if x in slots else -1 for x in control[start:limit]])
 # Existing replay offer protocol: hit from ball velocity change or change of control.
 vel=np.diff(bb,axis=0,prepend=bb[0:1])*real.HZ
 hit=np.r_[0,np.linalg.norm(np.diff(vel,axis=0),axis=1)]>3;hit|=np.r_[False,np.diff(h)!=0]
 track=np.ascontiguousarray(np.c_[actual[:,11:].reshape(len(actual),22),bb,h,hit],dtype=np.float32);mates=np.ascontiguousarray(actual[:,:11].reshape(len(actual),22),dtype=np.float32)
 stem=out/f'{index}';L.audit_capture(os.fsencode(str(stem)+'.bin'),os.fsencode(str(stem)+'.events'))
 side=lab.side(**TEAM);r=lab.Run(side,side,52001+stretch*10000+i,lab.start(actual[0].clip([0,0],[105,68]).tolist(),tuple(bb[0,:2]),(int(h[0])-11)%22 if h[0]>=0 else -1));r._lib()
 replay.lib().pitch_track(r.w,track.ctypes.data,len(track),v.ctypes.data,mates.ctypes.data,nt)
 r.go((end-start)/real.HZ);L.audit_capture(None,None)
 (stem.with_suffix('.json')).write_text(json.dumps(dict(index=index,game=int(game),stretch=int(stretch),launch=int(i),receive=int(j),observer=int(nt),duration=(end-start)/real.HZ)))
 counts['captured']+=1
print('original selected',len(selected),'counts',dict(counts))
