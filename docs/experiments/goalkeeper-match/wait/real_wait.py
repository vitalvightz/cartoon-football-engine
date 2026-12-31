"""Previously authorised German learning snapshots, no real hand labels.
Same 21-player track test and same real-start hypothetical hands tests."""
import sys,csv,json,numpy as np
from pathlib import Path
from practice import lab,replay,real
ROOT=Path(__file__).resolve().parent;OLD=ROOT.parent/'gk-match-validation'
sys.path.insert(0,str(OLD));import measure,replays
def starts():
 lookup={m:(P,B,h,l) for m,P,B,h,l,*_ in measure.reference()}
 rows=[r for r in csv.DictReader((OLD/'DISTRIBUTION_320.csv').open()) if r['source']=='real' and r['outcome'] in ('own','opponent')]
 a=[]
 for r in rows:
    P,B,h,l=lookup[r['match']];side=int(r['side']);i=int(r['release'])-1
    if i<1:continue
    Q,b=real.mine(P,B,side)
    ids=[np.flatnonzero(np.isfinite(Q[i-1:i+1,j]).all((0,2))) for j in (0,1)]
    if any(len(k)!=11 or k[0]!=0 for k in ids):continue
    pos=np.concatenate([Q[i,j,k] for j,k in enumerate(ids)]);vel=np.concatenate([(Q[i,j,k]-Q[i-1,j,k])*5 for j,k in enumerate(ids)])
    if np.linalg.norm(b[i,:2]-pos[0])>2:continue
    a.append((r,np.c_[pos,vel],b[i,:2]))
 return [a[j] for j in np.linspace(0,len(a)-1,min(32,len(a)),dtype=int)]
def one(task):
 idx,(r,men,ball)=task;men,_,_=replay.placed(men,0,0);a=lab.side(level=75,formation='4-3-3',keeping=75)
 start=lab.start(men[:,:2].clip([0,0],[105,68]).tolist(),tuple(ball),0)
 w=lab.Run(a,a,8950001+idx,start,sees_all=False);w._lib();v=np.ascontiguousarray(men[:,2:],np.float64);replay.lib().pitch_moving(w.w,v.ctypes.data);F,T,E,_=w.go(13).told()
 ev=list(E);thoughts=[(t.t,int(t.chose.kind),t.chose.who,t.chose.worth) for t in T if t.who==0 and t.holder==0]
 k=next(((j,e) for j,e in enumerate(ev) if e.what==1 and e.who==0),None);release=None;control='unresolved'
 if k:
    i,e=k;release=[e.t,int(e.kind),e.to,e.x,e.y,e.tx,e.ty]
    for x in ev[i+1:]:
        if x.t>e.t+5 or x.what in (1,8,9,10,11):break
        if x.what in (2,7):control='own' if x.who<11 else 'opponent';break
 return dict(i=idx,match=r['match'],side=r['side'],frame=r['release'],thoughts=thoughts,release=release,outcome=control,expiry=any(e.what==10 and e.kind==1 for e in ev))
if __name__=='__main__':
 mode=sys.argv[1];lab.lib();jobs=starts();assert len(jobs)==32,len(jobs);rows=lab.many([(one,(i,q)) for i,q in enumerate(jobs)])
 (ROOT/f'LEARNING_{mode.upper()}.json').write_text(json.dumps(rows,separators=(',',':'),allow_nan=False));print(mode,'hypothetical real snapshot hands',len(rows),flush=True)
 if mode=="candidate" and not (ROOT/"TRACKED_PARITY.json").exists():
    jobs=replays.select();rows=lab.many([(replays.one,*j) for j in jobs]);old=json.loads((OLD/'REPLAYS.json').read_text());assert len(rows)==len(old)
    pairs=[np.array_equal(x['ours'],y['ours']) for x,y in zip(rows,old)];assert all(x['seed']==y['seed'] for x,y in zip(rows,old));print('same 21 real players/ball keeper paths identical',sum(pairs),'/',len(pairs),flush=True)
    (ROOT/'TRACKED_PARITY.json').write_text(json.dumps(dict(total=len(pairs),identical=sum(pairs),different=[x['seed'] for x,p in zip(rows,pairs) if not p])))
