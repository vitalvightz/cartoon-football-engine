"""Fresh native start reconstructed from existing actual full-roster recordings.
Original WASM histories are not asserted identical. All players are autonomous."""
import ctypes as C,json,sys,numpy as np
from pathlib import Path
from practice import lab,replay
from diagnostic import mixed,Trace,decode,H
sys.path.insert(0,str(H.parent/'cb-depth-coaching/evidence'))
from coaching import from_capture
def run_capture(src,t,k,mask,who,formation):
    q=from_capture(src,t,1,who,k,formation);L=lab.lib()
    # Reuse same exact dispatch selector via helper without running another fixture
    import hashlib,os
    def exact(side):
        name='integrated' if mask>>side&1 else 'base';p=H.parent/'shared-decision-architecture'/name/'practice';parts=sorted(p.glob('**/*.[ch]pp'));key=hashlib.sha1(b''.join(a.read_bytes() for a in [*parts,p/'lab.py'])).hexdigest()[:12];return f'/tmp/practice-{os.getuid()}-{key}.so'.encode()
    L.pitch_mixed.argtypes=[C.c_uint,C.c_char_p,C.c_char_p];L.pitch_mixed.restype=C.c_bool;L.pitch_mixed_size.restype=C.c_size_t;L.pitch_mixed_trace.argtypes=[C.c_uint,C.c_char_p,C.c_char_p]
    assert L.pitch_mixed(mask,exact(0),exact(1));assert L.pitch_mixed_size()==C.sizeof(Trace)
    label=f'extended-{src.replace(":","-")}-{t}-{k}-{mask}'
    path=H/(label+'.bin');L.pitch_mixed_trace((1<<22)-1,str(path).encode(),None)
    if src.startswith('wasm'):home=lab.side('Titans','counter');away=lab.side('Omnitrix','balanced')
    else:home=lab.side(level=75,formation=formation,keeping=75);away=lab.side(level=75,formation=formation,keeping=75)
    r=lab.Run(home,away,q['seed'],lab.start(q['p'],tuple(q['ball']),q['holder']),keeps=True,sees_all=False)
    r._lib();v=np.ascontiguousarray(q['v'],dtype=np.float64);replay.lib().pitch_moving(r.w,v.ctypes.data);r.go(12)
    F,T,E,_=r.told();L.pitch_mixed_trace(0,None,None);decode(path)
    frame=[dict(t=float(f.t),x=list(f.x),y=list(f.y),ball=[f.bx,f.by,f.bz],holder=int(f.holder)) for f in F]
    events=[[float(e.t),int(e.what),int(e.who),int(e.to),int(e.kind),float(e.x),float(e.y),float(e.tx),float(e.ty)] for e in E]
    return dict(source=src,at=t,k=k,mask=mask,player=q['player'],frames=frame,events=events)
if __name__=='__main__':
    src=sys.argv[1];t=float(sys.argv[2]);k=int(sys.argv[3]);who=int(sys.argv[4]);formation=sys.argv[5]
    R=[run_capture(src,t,k,mask,who,formation) for mask in range(4)]
    (H/f'extended-capture-{src.replace(":","-")}-{t}-{k}.json').write_text(json.dumps(R,separators=(',',':')))
