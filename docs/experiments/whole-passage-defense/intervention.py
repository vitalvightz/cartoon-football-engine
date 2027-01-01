"""Single existing first movement option causal diagnostic, all later decisions native."""
from diagnostic import *
def run_one(case,k,full,roles,label,over):
    L=lab.lib();L.pitch_override_first.argtypes=[C.c_void_p]
    arr=(C.c_int*22)(*([over.get(i,-1) for i in range(22)]));L.pitch_override_first(C.byref(arr))
    r=mixed(case,k,full,1,roles,True)
    L.pitch_override_first(None)
    tag=f'{case}-{k}-{int(full)}-1-{roles}'
    # preserve trace separately: mixed() original filename would otherwise overwrite primary data
    for ext in ('bin','json','csv'):
        p=H/(tag+'.'+ext)
        if p.exists():p.rename(H/(tag+'-'+label+'.'+ext))
    (H/(tag+'-'+label+'-passage.json')).write_text(json.dumps(r,separators=(',',':')))
    print(label,case,k,full,roles,[(round(e[0],3),e[1],e[2],e[3]) for e in r['events']],flush=True)
if __name__=='__main__':
    lab.lib()
    jobs=[('runner_moves',0,False,0,'none',{}),('runner_moves',0,False,0,'near-press',{3:18}),('runner_moves',0,False,0,'near-fast-cover',{3:1}),('runner_moves',0,False,0,'far-central',{2:1}),('runner_moves',0,False,0,'both-cover',{3:1,2:1}),('runner_moves',0,False,0,'near-press-far-central',{3:18,2:1}),('runner_moves',1,False,3,'none',{}),('runner_moves',1,False,3,'near-press',{2:18}),('wide',0,False,0,'none',{}),('wide',0,False,0,'near-press',{2:18})]
    for a in jobs:run_one(*a)
