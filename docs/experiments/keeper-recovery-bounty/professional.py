import os,sys,gzip,json,ctypes as C,hashlib
from pathlib import Path
import numpy as np
from practice import replay,lab
sys.path.insert(0,str(Path('../whole-passage').resolve()))
from motion_diagnostic import Trace,decode,opt
sys.path.insert(0,str(Path('../counterattack-audit').resolve()))
from batch_replay import preparation
H=Path(os.environ['OUTDIR']).resolve()
def digest(F,T,E):
 h=hashlib.sha256()
 for data,typ in ((F,lab.Frame),(T,lab.Thought),(E,lab.Event)):
  a=np.frombuffer(data,dtype=typ)
  for k in a.dtype.names:h.update(a[k].tobytes())
 return h.hexdigest()
def run(row):
 q=json.load(gzip.open(row['source'])); m=q['meta']; r=q['real']
 us,them,b,holders=map(np.array,(r['us'],r['them'],r['ball'],r['holders']))
 vb=np.gradient(b[:,:2],.2,axis=0);hit=np.r_[0,np.linalg.norm(np.diff(vb,axis=0),axis=1)>3];hit|=np.r_[False,np.diff(holders)!=0]
 v=np.array(m['initial_velocity'])
 source,meta,real=preparation(m)
 assert np.array_equal(source[0],us) and np.array_equal(source[1],them) and np.array_equal(source[2],b) and np.array_equal(source[3],holders) and np.array_equal(source[5],v)
 out=dict(meta=m,real=r,shadows=[])
 L=lab.lib();direct=hasattr(L,'pitch_mixed_trace');sig=[]
 for k in m['cb_slots']:
  if direct:
   L.pitch_mixed_size.restype=C.c_size_t;L.pitch_mixed_trace.argtypes=[C.c_uint,C.c_char_p,C.c_char_p];assert L.pitch_mixed_size()==C.sizeof(Trace)
   path=H/f"{row['id']}-{k}.bin";L.pitch_mixed_trace(1<<k,str(path).encode(),None)
  rr=replay.defend(source,seed=m['seed'],only=k,inspect=True)
  if direct:L.pitch_mixed_trace(0,None,None);decode(path)
  F,T,E,_=rr.told();sig.append(dict(who=k,sha=digest(F,T,E),frames=len(F),thoughts=len(T),events=len(E)))
  if direct:
   f=np.frombuffer(F,dtype=lab.Frame).copy();notes=json.loads(path.with_suffix('.json').read_text())
   assert len(notes)==len(T) and [n['t'] for n in notes]==[float(t.t) for t in T]
   assert all(n['chosen']==opt(t.chose) for n,t in zip(notes,T))
   out['shadows'].append(dict(who=k,t=f['t'].tolist(),x=f['x'].tolist(),y=f['y'].tolist(),ball=np.c_[f['bx'],f['by'],f['bz']].tolist(),notes=notes))
   path.unlink();path.with_suffix('.json').unlink()
 if direct:
  prior=json.loads((H/f"{row['id']}.json").read_text());assert prior==sig,(row['id'],prior,sig)
  out['sig']=sig;(H/f"{row['id']}.json.gz").write_bytes(gzip.compress(json.dumps(out,separators=(',',':')).encode(),compresslevel=3,mtime=0))
 else:(H/f"{row['id']}.json").write_text(json.dumps(sig))
 return row['id'],sig
if __name__=='__main__':
 H.mkdir(exist_ok=True)
 rows=json.load(open('professional_selection.json'))
 # exact source subset: chronological first six eligible and two from distinct later matches if any;
 # not selected on score/outcomes.
 matches=sorted({r['match'] for r in rows});rows=[r for m in matches for r in [x for x in rows if x['match']==m][:2]]
 lab.lib()
 for row in rows:print(run(row),flush=True)
