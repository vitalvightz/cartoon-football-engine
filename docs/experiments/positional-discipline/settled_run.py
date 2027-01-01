"""Source-derived individual CB replay; no synthetic starts or runtime modification."""
from pathlib import Path
import json,numpy as np,sys,ctypes as C,hashlib,gzip,os
from scipy.optimize import linear_sum_assignment as match
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
from practice import lab,real,replay
from source_selection import read,source_holder
# Existing motion-audit direct diagnostic hook from #172 (actual facing/body limits, not production).
sys.path.insert(0,str(Path('../whole-passage').resolve()))
from motion_diagnostic import Trace,decode,opt
H=Path(os.environ['OUTDIR']).resolve()
@lru_cache(maxsize=8)
def source(*args):
 q=read(*args);Q,b,live,has,*_=q
 return q+source_holder(Q,b,has)
def preparation(r):
 Q,b,live,has,pos,ids,N,vis,own,opp=source(r['group'],r['match'],r['half'],r['side'])
 a,start,end=r['turn'],r['start'],r['end'];slots=[np.array(k) for k in r['slots']]
 # Same offline formation slot mapping as existing replay.attacks, not a guessed real instruction.
 shape=lab.side(level=75,formation='4-3-3').plan.without
 places=np.c_[np.array(shape.dx)[1:],np.array(shape.dy)[1:]]
 mid=np.nanmean(Q[max(0,a-3000):a+3000,0][:,slots[0][1:]],0);mid-=mid.mean(0)
 i,j=match(((mid[:,None]-places[None])**2).sum(-1));o=np.empty(10,int);o[j]=i
 ours=np.r_[0,slots[0][1:][o]];theirs=slots[1];cb=[int(np.where(ours==k)[0][0]) for k in r['cb']]
 sl=slice(start,end+1)
 u=Q[sl,0][:,ours];v=Q[sl,1][:,theirs];ball=b[sl]
 holders=np.array([11+int(np.where(ours==x)[0][0]) if x in ours else int(np.where(theirs==y)[0][0]) if y in theirs else -1 for x,y in zip(own[sl],opp[sl])])
 vb=np.gradient(b[:,:2],.2,axis=0);hit=np.r_[0,np.linalg.norm(np.diff(vb[sl],axis=0),axis=1)]>3;hit|=np.r_[False,np.diff(holders)!=0]
 V=np.nan_to_num((Q[start+1,0,ours]-Q[start-1,0,ours])*2.5)
 q=(u,v,ball,holders,hit,V)
 meta={**r,'ours_order':ours.tolist(),'theirs_order':theirs.tolist(),'cb_slots':cb,'our_pos':pos[0,ours].tolist(),'their_pos':pos[1,theirs].tolist(),'our_id':ids[0,ours].tolist(),'their_id':ids[1,theirs].tolist(),'turn_t':(a-start)/5,'seconds':(end-start)/5,'seed':7800001+r['id'],'initial_velocity':V.tolist()}
 d=dict(us=u.tolist(),them=v.tolist(),ball=ball.tolist(),holders=holders.tolist(),observed_home=vis[sl,0][:,ours].tolist(),observed_away=vis[sl,1][:,theirs].tolist(),phase=has[sl].tolist(),live=live[sl].tolist(),source_frames=N[sl].tolist())
 return q,meta,d
def digest(F,T,E):
 # ctypes padding not evidence; hashes all defined struct fields, exact raw numeric values encoded.
 h=hashlib.sha256()
 for data,typ in ((F,lab.Frame),(T,lab.Thought),(E,lab.Event)):
  a=np.frombuffer(data,dtype=typ)
  for k in a.dtype.names:h.update(a[k].tobytes())
 return h.hexdigest()
def run(r):
 name=f"{r['id']:04d}";direct=hasattr(lab.lib(),'pitch_mixed_trace');q,meta,d=preparation(r)
 out=dict(meta=meta,real=d,shadows=[])
 sig=[]
 for k in meta['cb_slots']:
  if direct:
   L=lab.lib();L.pitch_mixed_size.restype=C.c_size_t;L.pitch_mixed_trace.argtypes=[C.c_uint,C.c_char_p,C.c_char_p];assert L.pitch_mixed_size()==C.sizeof(Trace)
   path=H/'raw'/f'{name}-{k}.bin';L.pitch_mixed_trace(1<<k,str(path).encode(),None)
  rr=replay.defend(q,seed=meta['seed'],only=k,inspect=True)
  if direct:L.pitch_mixed_trace(0,None,None);decode(path)
  F,T,E,_=rr.told();sig.append(dict(who=k,sha=digest(F,T,E),frames=len(F),thoughts=len(T),events=len(E)))
  if not direct:continue
  f=np.frombuffer(F,dtype=lab.Frame).copy()
  notes=json.loads(path.with_suffix('.json').read_text())
  assert len(notes)==len(T) and [n['t'] for n in notes]==[float(t.t) for t in T], (name,k,len(notes),len(T))
  assert all(n['chosen']==opt(t.chose) for n,t in zip(notes,T)), (name,k,'thought choice trace mismatch')
  trace=dict(who=k,t=f['t'].tolist(),x=f['x'].tolist(),y=f['y'].tolist(),ball=np.c_[f['bx'],f['by'],f['bz']].tolist(),notes=notes)
  out['shadows'].append(trace);path.unlink();path.with_suffix('.json').unlink()
 out['sig']=sig
 if direct:
  prior=json.loads((H/'native'/f'{name}.json').read_text())
  assert prior==sig,(name,'native/direct parity',prior,sig)
  (H/'traces'/f'{name}.json.gz').write_bytes(gzip.compress(json.dumps(out,separators=(',',':')).encode(),compresslevel=3,mtime=0))
 else:(H/'native'/f'{name}.json').write_text(json.dumps(sig,separators=(',',':')))
 return name,sig
if __name__=='__main__':
 for p in ('raw','native','traces'): (H/p).mkdir(exist_ok=True)
 lab.lib();rows=json.load(open('settled-manifest.json'))
 rows=[r for r in rows if r['group']==sys.argv[1] and r['visible_cues']>=3]
 if os.environ.get('IDS'): rows=[r for r in rows if r['id'] in set(map(int,os.environ['IDS'].split(',')))]
 if len(sys.argv)>2:rows=rows[:int(sys.argv[2])]
 direct=hasattr(lab.lib(),'pitch_mixed_trace');done=(H/'traces' if direct else H/'native')
 rows=[r for r in rows if not (done/(f"{r['id']:04d}.json.gz" if direct else f"{r['id']:04d}.json")).exists()]
 with ProcessPoolExecutor(max_workers=4) as ex:
  for n,r in enumerate(ex.map(run,rows),1):
   print(n,len(rows),r,flush=True)
