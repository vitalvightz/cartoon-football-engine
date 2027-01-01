import ctypes as C,json,sys,hashlib,os
from pathlib import Path
from practice import lab
from clean import run
H=Path(__file__).resolve().parent
class Trace(C.Structure):
    _fields_=[(k,C.c_int) for k in ('who','brain','holder','in_hands')]+[(k,C.c_float) for k in ('t','gaze','reaction','place_x','place_y','last_doubt','last_chosen_at')]+[(k,lab.Option) for k in ('previous','chosen')]+[('actual_ball',C.c_float*6)]+[(k,C.c_float*22) for k in ('x','y','vx','vy')]+[('notes',lab.Notes),('memory',(C.c_float*8)*22),('perceived_ball_v',C.c_float*3),('facing',C.c_double),('physical',lab.Limits)]
def opt(o):return [int(o.kind),int(o.who),float(o.x),float(o.y),float(o.pace),float(o.worth),float(o.gain),float(o.price),float(o.effort)]
def decode(p):
    z=p.read_bytes(); sz=C.sizeof(Trace);assert len(z)%sz==0
    out=[]
    for start in range(0,len(z),sz):
        r=Trace.from_buffer_copy(z,start);n=r.notes
        out.append(dict(who=r.who,brain=r.brain,holder=r.holder,in_hands=r.in_hands,t=r.t,gaze=r.gaze,reaction=r.reaction,place=[r.place_x,r.place_y],prior_doubt=r.last_doubt,prior_at=r.last_chosen_at,previous=opt(r.previous),chosen=opt(r.chosen),actual_ball=list(r.actual_ball),actual=[list(v) for v in zip(r.x,r.y,r.vx,r.vy)],memory=[list(v) for v in r.memory],perceived_ball_v=list(r.perceived_ball_v),facing=r.facing,physical=[getattr(r.physical,n) for n,_ in lab.Limits._fields_],perceived_holder=n.holder,playing=list(n.playing),seen=list(zip(n.x,n.y)),age=list(n.age),unsure=list(n.unsure),sight=list(n.sight),ball=[n.ball_x,n.ball_y],ball_age=n.ball_age,look=[n.look_x,n.look_y,n.looks_at],forecast=list(zip(n.next_x,n.next_y)),when=list(n.when),next_holder=list(n.next_holder),press=list(n.press),risk=list(n.risk),risk_x=list(n.risk_x),risk_y=list(n.risk_y),future=[n.future_holder,n.future_weight],options=[opt(o) for o in n.options[:n.n]],choice=n.chosen,felt=list(n.felt[:n.n]),doubt=n.doubt,sure=n.sure,kept=bool(n.kept)))
    p.with_suffix('.json').write_text(json.dumps(out,separators=(',',':')))
def mixed(case,k,full,mask,roles,trace=False):
    L=lab.lib(); L.pitch_mixed.argtypes=[C.c_uint,C.c_char_p,C.c_char_p];L.pitch_mixed.restype=C.c_bool;L.pitch_mixed_size.restype=C.c_size_t;L.pitch_mixed_trace.argtypes=[C.c_uint,C.c_char_p,C.c_char_p]
    assert L.pitch_mixed_size()==C.sizeof(Trace),(L.pitch_mixed_size(),C.sizeof(Trace))
    def exact(side):
        name=('integrated' if (mask>>side)&1 else 'base')
        if (roles>>side)&1:name='integrated-two' if name=='integrated' else 'coach-two'
        p=H.parent/'shared-decision-architecture'/name/'practice';parts=sorted(p.glob('**/*.[ch]pp'));key=hashlib.sha1(b''.join(q.read_bytes() for q in [*parts,p/'lab.py'])).hexdigest()[:12]
        so=Path(f'/tmp/practice-{os.getuid()}-{key}.so');assert so.exists(),so
        return str(so).encode()
    assert L.pitch_mixed(mask,exact(0),exact(1))
    if trace:
        tag=f'motion-{case}-{k}-{int(full)}-{mask}-{roles}';p=H/(tag+'.bin');detail=H/(tag+'.csv')
        L.pitch_mixed_trace(sum(1<<i for i in (0,2,3,5,6,7,11,19,20,21)),str(p).encode(),str(detail).encode())
    else:L.pitch_mixed_trace(0,None,None)
    row=run(case,k,.5,full,'ordinary')
    L.pitch_mixed_trace(0,None,None)
    if trace:decode(p)
    return dict(row,mask=mask,roles=roles,traced=trace)
def equivalent(a,b):
    def same(k):return json.dumps(a[k],sort_keys=True)==json.dumps(b[k],sort_keys=True)
    return dict(frames=same('frames'),thoughts=same('thoughts'),events=same('events'),notes=same('notes'))
if __name__=='__main__':
    lab.lib()
    if sys.argv[1]=='parity':
        rows=[]
        for n,mask,roles in [('base',0,0),('integrated',3,0),('coach-two',0,3),('integrated-two',3,3)]:
            R=json.load(open(H/(n+'.json')))
            for a in R:
                b=mixed(a['case'],a['mirror'],a['full'],mask,roles,False)
                rows.append(dict(case=a['case'],mirror=a['mirror'],full=a['full'],mask=mask,roles=roles,**equivalent(a,b)))
            print(n,[sum(r[k] for r in rows[-len(R):]) for k in ('frames','thoughts','events','notes')],len(R),flush=True)
        (H/'parity.json').write_text(json.dumps(rows,indent=2))
    elif sys.argv[1]=='trace-parity':
        R=json.load(open(H/'base.json'))
        a=next(r for r in R if r['case']=='runner_moves' and r['mirror']==0 and not r['full'])
        b=mixed('runner_moves',0,False,0,0,True)
        print(equivalent(a,b))
        (H/'trace-parity.json').write_text(json.dumps(equivalent(a,b)))
    elif sys.argv[1]=='run':
        case,k,full,roles=sys.argv[2],int(sys.argv[3]),bool(int(sys.argv[4])),int(sys.argv[5])
        R=[mixed(case,k,full,mask,roles,True) for mask in range(4)]
        (H/f'mixed-{case}-{k}-{int(full)}-{roles}.json').write_text(json.dumps(R,separators=(',',':')))
        print(case,k,full,roles,len(R))
