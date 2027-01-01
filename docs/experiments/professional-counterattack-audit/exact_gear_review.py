"""Existing offered gear refinements only, diagnostic print and strict replay parity."""
from batch_replay import *
for id,k in [(197,2),(198,2),(179,2)]:
 r=json.load(open('manifest.json'))[id];q,meta,d=preparation(r)
 L=lab.lib();L.pitch_mixed_size.restype=C.c_size_t;L.pitch_mixed_trace.argtypes=[C.c_uint,C.c_char_p,C.c_char_p];assert L.pitch_mixed_size()==C.sizeof(Trace)
 p=H/f'gear-{id}-{k}.bin'
 L.pitch_mixed_trace(1<<k,str(p).encode(),None)
 print('PASSAGE',id,k,flush=True,file=sys.stderr)
 rr=replay.defend(q,seed=meta['seed'],only=k,inspect=True);L.pitch_mixed_trace(0,None,None);decode(p)
 F,T,E,_=rr.told();prior=json.loads((H/'native'/f'{id:04}.json').read_text());expected=next(x for x in prior if x['who']==k)
 assert expected['sha']==digest(F,T,E)
 a=json.loads(gzip.decompress((H/'traces'/f'{id:04}.json.gz').read_bytes()));orig=next(x['notes']for x in a['shadows']if x['who']==k)
 new=json.loads(p.with_suffix('.json').read_text());assert orig==new
 print(id,k,'exact native/full Notes parity',len(T),len(F),flush=True)
 p.unlink();p.with_suffix('.json').unlink()
