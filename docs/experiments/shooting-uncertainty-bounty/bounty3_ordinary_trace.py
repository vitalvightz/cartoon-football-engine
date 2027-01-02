"""Full actual match traces with independently evaluated alternate brain at exact same pre-thought state.
Both versions are native libraries, no live opponent or perception substitution.
All defined actual frames, thoughts and events retained; full candidate and alternate menus compressed.
"""
import os,sys,json,gzip,ctypes as C,hashlib
from pathlib import Path
import numpy as np
from practice import lab
sys.path.insert(0,str(Path('../whole-passage').resolve()))
from motion_diagnostic import Trace,opt,decode
sys.path.insert(0,str(Path('../bounty-tackle/docs/experiments/tackle-outcomes').resolve()))
from validate import events as match_events
def frame(f):return [float(f.t),float(f.bx),float(f.by),float(f.bz),int(f.holder),list(f.x),list(f.y)]
def event(e):return [float(e.t),int(e.what),int(e.who),int(e.to),int(e.kind),float(e.x),float(e.y),float(e.tx),float(e.ty)]
def run(seed,kind):
    OUT=Path('bounty3-ordinary-traces').resolve();OUT.mkdir(exist_ok=True)
    paths=[os.environ['ALT_SO'].encode(),os.environ['LIVE_SO'].encode()]
    L=lab.lib();L.pitch_mixed_size.restype=C.c_size_t;L.pitch_mixed_trace.argtypes=[C.c_uint,C.c_char_p,C.c_char_p];L.pitch_mixed.argtypes=[C.c_uint,C.c_char_p,C.c_char_p];L.pitch_mixed.restype=C.c_bool
    assert L.pitch_mixed_size()==C.sizeof(Trace);assert L.pitch_mixed(0,*paths)
    p=OUT/f'{seed}-{kind}.bin';L.pitch_mixed_trace((1<<22)-1,str(p).encode(),None)
    a=lab.side(level=75,formation='4-3-3');F,T,E,_=lab.play(a,a,120,seed);L.pitch_mixed_trace(0,None,None)
    # Stream decode to avoid materializing all menus simultaneously; the existing
    # native ctypes Trace layout is verified against the instrumented DSO.
    sz=C.sizeof(Trace);h=hashlib.sha256()
    for arr,typ in ((F,lab.Frame),(T,lab.Thought),(E,lab.Event)):
        z=np.frombuffer(arr,dtype=typ)
        for k in z.dtype.names:h.update(z[k].tobytes())
    native=[dict(t=float(t.t),who=int(t.who),holder=int(t.holder),chosen=opt(t.chose),nearly=opt(t.nearly),place=[t.place_x,t.place_y])for t in T]
    counts=match_events(F,T,E,120);counts['seed']=seed
    expected=next(q for q in json.load(open(f'bounty3-match-{kind}.json')) if q['seed']==seed)
    assert counts=={k:v for k,v in expected.items()if k not in ('keeper_shots','saves','catches')},(seed,kind,counts,expected)
    def record(r):
        n=r.notes
        return dict(t=r.t,who=r.who,brain=r.brain,holder=r.holder,chosen=opt(r.chosen),previous=opt(r.previous),actual_ball=list(r.actual_ball),actual=list(zip(r.x,r.y,r.vx,r.vy)),perceived_holder=n.holder,seen=list(zip(n.x,n.y)),age=list(n.age),unsure=list(n.unsure),sight=list(n.sight),ball=[n.ball_x,n.ball_y],forecast=list(zip(n.next_x,n.next_y)),memory=[list(v) for v in r.memory],when=list(n.when),options=[opt(o)for o in n.options[:n.n]],felt=list(n.felt[:n.n]),choice=n.chosen,place=[r.place_x,r.place_y],prior_doubt=r.last_doubt,prior_at=r.last_chosen_at,kept=bool(n.kept),risk=list(n.risk),press=list(n.press))
    # every actual thought paired with alternate; actual trace values must match
    # live thought, even when alternate cadence differs (record available pairs).
    zipped=OUT/f'{seed}-{kind}-menus.jsonl.gz'
    count=0
    with open(p,'rb') as src,gzip.open(zipped,'wt',compresslevel=3) as dst:
        while raw:=src.read(sz):
            r=Trace.from_buffer_copy(raw);entry=record(r)
            if r.brain==1:
                while count<len(native) and (native[count]['t'],native[count]['who'])!=(r.t,r.who):count+=1
                assert count<len(native) and entry['chosen']==native[count]['chosen'],(seed,kind,r.t,r.who)
                count+=1
            dst.write(json.dumps(entry,separators=(',',':'))+'\n')
    assert count==len(native),(count,len(native))
    # Save exact actual underlying passage frames and events to extend as needed.
    j=dict(seed=seed,kind=kind,digest=h.hexdigest(),events=[event(e) for e in E],frames=[frame(f)for f in F],thoughts=native)
    payload=json.dumps(j,separators=(',',':')).encode();(OUT/f'{seed}-{kind}.json.gz').write_bytes(gzip.compress(payload,compresslevel=3,mtime=0))
    assert zipped.stat().st_size>0;p.unlink()
    print(seed,kind,len(T),len(E),h.hexdigest(),flush=True)
if __name__=='__main__':
 for seed in map(int,sys.argv[2:]):run(seed,sys.argv[1])
