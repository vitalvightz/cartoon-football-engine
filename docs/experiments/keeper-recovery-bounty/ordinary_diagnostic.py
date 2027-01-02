import os,sys,json,ctypes as C
from pathlib import Path
import numpy as np
from practice import lab
sys.path.insert(0,str(Path('../whole-passage').resolve()))
from motion_diagnostic import Trace,decode,opt
sys.path.insert(0,str(Path('../bounty-tackle/docs/experiments/tackle-outcomes').resolve()))
from validate import events
from professional import digest
# earliest eligible affected seeds, one highest range, one actually exposed GK;
# selected from first40 published candidate outcome, no tuning.
seeds=[8600002,8600004,8600005,8600016,8600034,8600040]
base=json.load(open('../bounty-tackle-results/match-base.json'));trial=json.load(open('matches-candidate.json'))
L=lab.lib();L.pitch_mixed_size.restype=C.c_size_t;L.pitch_mixed_trace.argtypes=[C.c_uint,C.c_char_p,C.c_char_p]
L.pitch_mixed.argtypes=[C.c_uint,C.c_char_p,C.c_char_p];L.pitch_mixed.restype=C.c_bool
assert L.pitch_mixed_size()==C.sizeof(Trace)
assert L.pitch_mixed(0,b'/tmp/practice-1000-ae8c7ce5b805.so',b'/tmp/practice-1000-5f742569af01.so')
for seed in seeds:
 p=Path(f'ordinary-long-{seed}.bin').resolve()
 L.pitch_mixed_trace((1<<22)-1,str(p).encode(),None)
 a=lab.side(level=75,formation='4-3-3');F,T,E,_=lab.play(a,a,120,seed)
 L.pitch_mixed_trace(0,None,None);decode(p)
 x=events(F,T,E,120);x['seed']=seed
 expected=next(q for q in trial if q['seed']==seed)
 assert x=={k:v for k,v in expected.items()if k not in ('keeper_shots','catches','saves')},(seed,x,expected)
 # strongest parity: compare full native field digest to fresh uninstrumented standalone run
 # done by separate script, no alternative result applied.
 Path(f'ordinary-native-{seed}.json').write_text(json.dumps(dict(digest=digest(F,T,E),events=[[e.t,e.what,e.who,e.to,e.kind,e.x,e.y,e.tx,e.ty]for e in E])))
 print(seed,len(T),len(json.loads(p.with_suffix('.json').read_text())),flush=True);p.unlink()
