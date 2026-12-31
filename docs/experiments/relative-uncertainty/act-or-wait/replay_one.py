"""One diagnostic permission to reconsider; no runtime decision policy."""
from practice import lab,replay,moving_receiver
from practice.movement_replay import TEAM
from pathlib import Path
import json, ctypes as C, math, numpy as np
p=Path(__file__).resolve().parent.parent
M={r['case']:r for r in map(json.loads,(p/'movement.jsonl').open())}
R={r['case']:r for r in map(json.loads,(p/'opportunity-relative.jsonl').open())}
P={r['case']:r for r in map(json.loads,(p.parent/'pair-sensitivity-audit/nonlinear-held-results.jsonl').open())}
L=lab.lib();L.audit_act_now.argtypes=[C.c_uint32,C.c_int];L.audit_act_hits.restype=C.c_int;L.audit_endpoint.argtypes=[C.c_void_p,C.POINTER(C.c_double)]
def snapshot(run,who,target):
 a=(C.c_double*(6+4*22))();L.audit_endpoint(run.w,a);z=np.array(a);m=z[6:].reshape(22,4);holder=int(z[1]);side=who//11
 # Existing moment_worth from the holder's perspective. No actual outcome inference.
 scene=None
 if holder>=0:
  if holder>=11:mm=np.concatenate((m[11:],m[:11])).copy();mm[:,:2]=[105,68]-mm[:,:2];mm[:,2:]*=-1
  else:mm=m
  moment=lab.moment(mm[:11],mm[11:],holder%11)[0]
  scene=moment if holder//11==side else -moment
 pos=m[who,:2] if side==0 else np.array([105,68])-m[who,:2]
 return dict(t=z[0],holder=holder,last=int(z[2]),ball=z[3:6].tolist(),pos=pos.tolist(),target_dist=float(np.linalg.norm(pos-target)),ran=run.c.ran[who],scene=scene)
def act(o):return [int(o.kind),int(o.who),float(o.x),float(o.y),float(o.pace),float(o.worth)]
def thoughts(T):return [[float(t.t),int(t.who),int(t.holder),act(t.chose)] for t in T]
def events(E):return [[float(e.t),int(e.what),int(e.who),int(e.to),int(e.kind),float(e.x),float(e.y),float(e.tx),float(e.ty)] for e in E]
def run(k,force):
 row=M[k];meta=json.loads((p.parent/'median-persistence-audit/panel'/f'{k}.json').read_text());seed,motion,wide,pressure,deep,mirror,focus=meta['case']
 pos,v=moving_receiver.setup(motion,wide,pressure,deep,mirror,focus);who=row['player'];tick=round(row['time']*120);target=np.array(row['nominal']['a'][2:4])
 L.audit_act_now(seed*1000003+who*7919+1 if force else 0,tick if force else -1)
 run=lab.Run(lab.side(**TEAM),lab.side(**TEAM),seed,lab.start(pos.tolist(),tuple(pos[6]),6))
 run._lib();replay.lib().pitch_moving(run.w,v.ctypes.data)
 end=(tick+192)/120
 if end>3.5:
  run.go(3.5);z=snapshot(run,who,target);run.go(end);e=snapshot(run,who,target)
 else:
  run.go(end);e=snapshot(run,who,target);run.go(3.5);z=snapshot(run,who,target)
 F,T,E,_=run.told()
 return dict(hit=L.audit_act_hits(),endpoint=e,finish=z,thoughts=thoughts(T),events=events(E)),meta
def identical(a,b):
 return len(a)==len(b) and all(x[:3]==y[:3] and x[3][:2]==y[3][:2] and max(abs(u-v) for u,v in zip(x[3][2:],y[3][2:]))<1e-5 for x,y in zip(a,b))
import sys
for k,r in sorted(R.items()):
 if len(sys.argv)>1 and k<int(sys.argv[1]):continue
 orig,meta=run(k,False);early,_=run(k,True)
 assert identical([x for x in orig['thoughts'] if x[0]<3.5-1e-6],meta['thoughts']),('baseline',k,len(orig['thoughts']),len(meta['thoughts']))
 t=M[k]['time'];before=lambda z:[q for q in z['thoughts'] if q[0]<t-1e-6 or abs(q[0]-t)<1e-6 and q[1]<M[k]['player']]
 assert identical(before(orig),before(early)),('pre',k)
 assert orig['hit']==0 and early['hit']==1,(k,early['hit'])
 a=np.array(r['samples']);d=a[:,0]-a[:,1];nom=np.array(r['nominal']);ec=M[k]['nominal']['a'][8]-M[k]['nominal']['b'][8]
 slope=r['delay']*(nom[5]-nom[4])/.7+nom[7]-nom[8]-ec
 q=np.array(P[k]['samples'][:8]);cheap=q.mean()-np.maximum(q-slope,0).mean()>0
 # Keep aggregate for all 39, not just favourable or chosen.
 def brief(z):
  es=[e for e in z['events'] if t<=e[0]<=t+1.6]
  return dict(endpoint=z['endpoint'],finish=z['finish'],event_counts={what:sum(e[1]==what for e in es) for what in range(1,13)},selected=next(o for o in z['thoughts'] if abs(o[0]-t)<1e-6 and o[1]==M[k]['player']))
 print(json.dumps(dict(case=k,player=M[k]['player'],time=t,cheap_act=bool(cheap),base=brief(orig),early=brief(early))),flush=True)
