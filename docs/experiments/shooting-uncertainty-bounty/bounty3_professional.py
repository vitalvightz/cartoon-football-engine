"""Existing professional learning replays, selecting annotated open-play non-header shots before inspecting candidate results."""
import json,sys,math,os,ctypes as C
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
from practice import lab,replay,real
from collections import defaultdict,Counter
from concurrent.futures import ProcessPoolExecutor
D=Path('../transition-data/german').resolve()
ALLOWED={'DFL-MAT-J03WMX','DFL-MAT-J03WN1','DFL-MAT-J03WOH','DFL-MAT-J03WOY'}
def select():
    shots=json.load(open('professional-shots.json'));out=[];skipped=Counter()
    for m in sorted(ALLOWED):
        z=np.load(D/f'{m}.npz')
        for h in (0,1):
            p=z[f'P{h}']; b=z[f'B{h}']; has=z[f'has{h}'];live=z[f'live{h}'].astype(bool);n=z[f'N{h}']; names=z[f'names{h}'];pos=z[f'pos{h}']
            for row in shots:
                if row['match']!=m or row.get('half')!=h or not row['open'] or row['type']=='head':continue
                if not row.get('tracked_valid'):skipped['event/tracking geometry mismatch']+=1;continue
                side=0 if row['team']==str(z['home']) else 1;target=np.flatnonzero(names[side]==row['shooter'])
                if len(target)!=1:skipped['shooter missing']+=1;continue
                target=int(target[0]);i=int(np.argmin(abs(n-row['frame'])))
                # Complete attacking possession, beginning immediately before the turnover.
                # Include the previous live phase if the attack starts with an immediate shot.
                prior=np.flatnonzero((has[:i]==1-side)|(~live[:i]))
                a=int(prior[-1]) if len(prior) else 0
                if i-a<20:
                    prev=np.flatnonzero((has[:a]==side)|(~live[:a]))
                    a=int(prev[-1]) if len(prev) else 0
                # Finish at next opposition control or dead ball; include resolver sample.
                after=np.flatnonzero((has[i+1:]==1-side)|(~live[i+1:]))
                end=i+2+int(after[0]) if len(after) else len(b)
                end=min(end,len(b))
                if end-a<21 or i-a<1:skipped['insufficient lead or phase']+=1;continue
                K=[np.flatnonzero(np.isfinite(p[a:end,j]).all((0,2))) for j in (0,1)]
                g=[int(np.flatnonzero(pos[j]=='TW')[0]) for j in (0,1)]
                if any(len(K[j])!=11 or g[j] not in K[j] for j in (0,1)) or target not in K[side]:
                    skipped['unstable roster']+=1;continue
                P,B=real.mine(p,b,side)
                q=lab.side(level=75,formation='4-3-3').plan
                assignments=[]
                for j,shape in ((0,q.with_ball),(1,q.without)):
                    jj=(side+j)%2;keeper=g[jj];ks=[k for k in K[jj] if k!=keeper]
                    X=np.nanmean(P[max(0,a-3000):a+1,j][:,ks],0)
                    if j:X=np.array([105,68])-X
                    X-=X.mean(0);shape=np.c_[np.array(shape.dx)[1:],np.array(shape.dy)[1:]]
                    ri,ci=linear_sum_assignment(((X[:,None]-shape[None])**2).sum(-1));order=np.empty(10,int);order[ci]=ri
                    assignments.append([keeper,*[int(ks[q]) for q in order]])
                own=real.carrier(p,b,has,side)
                held=np.flatnonzero(own[a:i+1]==target)
                if not len(held):skipped['no observed controlled possession by shooter']+=1;continue
                cut=a+int(held[-1]);cut0=cut
                while cut0>a and own[cut0-1]==target:cut0-=1
                # Live start at start of actual final controlled reception, shadow starts at complete phase.
                if cut0>=i:skipped['no pre-shot control']+=1;continue
                out.append(dict(match=m,half=h,id=row['id'],event=i,frame=int(n[i]),side=side,target=target,k=assignments[0].index(target),a=a,end=end,cut=cut0,order=assignments,seed=8742000+len(out),distance=row['distance'],xg=row['xg'],outcome=row['outcome'],real_keeper=row.get('keeper_xy'),real_shooter=row.get('shooter_xy')))
    print('selected',len(out),'skips',dict(skipped),'phase lengths',np.quantile([(r['end']-r['a'])/5 for r in out],[0,.5,1]).tolist(),flush=True)
    Path('bounty3-pro-cases.json').write_text(json.dumps(out,indent=1))
def opt(o):return [int(o.kind),int(o.who),float(o.x),float(o.y),float(o.pace),float(o.worth),float(o.gain),float(o.price),float(o.effort)]
def frame(f):return [float(f.t),float(f.bx),float(f.by),float(f.bz),int(f.holder),list(f.x),list(f.y)]
def event(e):return [float(e.t),int(e.what),int(e.who),int(e.to),int(e.kind),float(e.x),float(e.y),float(e.tx),float(e.ty)]
def inspect(r,k):
    F,T,E,_=r.told();thoughts=[dict(t=float(t.t),holder=int(t.holder),chosen=opt(t.chose),nearly=opt(t.nearly)) for t in T if t.who==k]
    return dict(frames=[frame(f)for f in F],thoughts=thoughts,events=[event(e)for e in E])
def start_trace(row,k,phase):
    if not os.environ.get('BRAIN_SO'):return None
    sys.path.insert(0,str(Path('../whole-passage').resolve()))
    from motion_diagnostic import Trace
    L=lab.lib();L.pitch_mixed_size.restype=C.c_size_t;L.pitch_mixed_trace.argtypes=[C.c_uint,C.c_char_p,C.c_char_p]
    L.pitch_mixed.argtypes=[C.c_uint,C.c_char_p,C.c_char_p];L.pitch_mixed.restype=C.c_bool
    assert L.pitch_mixed_size()==C.sizeof(Trace)
    lib=os.environ['BRAIN_SO'].encode();assert L.pitch_mixed(0,lib,lib)
    path=Path(sys.argv[1]).resolve()/f"{row['id']}-{phase}.bin"
    L.pitch_mixed_trace(1<<k,str(path).encode(),None);return path
def finish_trace(path,entry):
    if path is None:return
    from motion_diagnostic import decode
    L=lab.lib();L.pitch_mixed_trace(0,None,None);decode(path)
    notes=json.loads(path.with_suffix('.json').read_text())
    if os.environ.get('DUAL'):
        live={t['t']:t for t in entry['thoughts']}
        assert len(notes)%2==0
        assert all(n['brain']==1 and alt['brain']==0 and n['t']==alt['t'] and n['chosen']==live[n['t']]['chosen'] for n,alt in zip(notes[::2],notes[1::2]))
        entry['dual_notes']=notes
    else:
        assert len(notes)==len(entry['thoughts'])
        assert all(n['t']==t['t'] and n['chosen']==t['chosen'] for n,t in zip(notes,entry['thoughts']))
        entry['notes']=notes
    path.unlink();path.with_suffix('.json').unlink()
def run(row):
    z=np.load(D/f"{row['match']}.npz");h=row['half'];s=row['side'];a=row['a'];e=row['end'];k=row['k'];cut=row['cut'];p=z[f'P{h}'];b=z[f'B{h}'];has=z[f'has{h}'];P,B=real.mine(p,b,s)
    order=row['order'];us=P[a:e,0][:,order[0]];them=P[a:e,1][:,order[1]];ball=B[a:e]
    own=real.carrier(p,b,has,s)[a:e];oph=real.carrier(p,b,has,1-s)[a:e]
    ownmap={v:i for i,v in enumerate(order[0])};oppmap={v:i for i,v in enumerate(order[1])}
    # Existing offer only replays own-side holders. Prior opponent possession and
    # a changed phase use the general existing pitch_track interface below.
    code=np.array([11+ownmap[x] if x in ownmap else oppmap[y] if y in oppmap else -1 for x,y in zip(own,oph)])
    vb=np.gradient(ball[:,:2],.2,axis=0);hit=np.r_[0,np.linalg.norm(np.diff(vb,axis=0),axis=1)]>3;hit|=np.r_[False,np.diff(code)!=0]
    n=len(ball);v=np.concatenate([(P[min(a+1,len(P)-1),j,order[j]]-P[max(a-1,0),j,order[j]])*5/(1+(a>0)) for j in (0,1)])
    t=np.c_[them.reshape(n,22),ball,code,hit].astype(np.float32).copy(order='C');v=np.ascontiguousarray(np.nan_to_num(v),np.float64);mates=us.reshape(n,22).astype(np.float32).copy(order='C');rating=lab.side(level=75,formation='4-3-3')
    p0=start_trace(row,k,'shadow')
    r=lab.Run(rating,rating,row['seed'],lab.start(np.r_[us[0],them[0]].clip([0,0],[105,68]).tolist(),ball[0,:2]),keeps=True)
    replay.lib().pitch_track(r.w,t.ctypes.data,n,v.ctypes.data,mates.ctypes.data,k);r.go((n-1)/5+.05);shadow=inspect(r,k);finish_trace(p0,shadow)
    # All players autonomous with identical actual reception start and momentum; at
    # least four seconds, longer if the real phase itself continues.
    c=cut-a;positions=np.r_[us[c],them[c]];v=np.concatenate([(P[min(cut+1,len(P)-1),j,order[j]]-P[max(cut-1,0),j,order[j]])*2.5 for j in (0,1)])
    p0=start_trace(row,k,'live')
    r=lab.Run(rating,rating,row['seed'],lab.start(positions.clip([0,0],[105,68]).tolist(),ball[c,:2],k),keeps=True)
    replay.lib().pitch_moving(r.w,np.ascontiguousarray(np.nan_to_num(v),np.float64).ctypes.data)
    r.go(max(4,(e-cut)/5));live=inspect(r,k);finish_trace(p0,live)
    return dict(case=row,real=dict(us=us.tolist(),them=them.tolist(),ball=ball.tolist(),holder=code.tolist()),shadow=shadow,live=live)
if __name__=='__main__':
    if sys.argv[1]=='select':select()
    else:
        import gzip
        cases=json.load(open('bounty3-pro-cases.json'));lab.lib()
        out=Path(sys.argv[1]);out.mkdir(exist_ok=True)
        with ProcessPoolExecutor(max_workers=2) as pool:
            for r in pool.map(run,cases):
                (out/f"{r['case']['id']}.json.gz").write_bytes(gzip.compress(json.dumps(r,separators=(',',':')).encode(),compresslevel=3,mtime=0))
                print(r['case']['id'],len(r['shadow']['thoughts']),len(r['live']['thoughts']),flush=True)
