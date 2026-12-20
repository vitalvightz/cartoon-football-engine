import json,random,time,passing,engine,sys,passing_original
from pathlib import Path
saved=passing.physical_pass_options
for mode in sys.argv[2:] or ('original','36','120'):
    passing.physical_pass_options=passing_original.physical_pass_options if mode=='original' else saved
    passing.RELEASE_CLEARANCE_TICKS=36 if mode=='original' else int(mode)
    rows=[]; start=time.perf_counter()
    for fixture,seed in [(0,0),(1,1),(2,2),(3,3),(4,8),(0,10)][:int(sys.argv[1])]:
        h,a=engine.fixtures()[0][fixture]
        result=engine.match(engine.new(),h,a,random.Random(seed),physical_pass_limit=4)
        for e in result['actions']: rows.append(dict(fixture=fixture,seed=seed,home=h,**e))
    result=dict(mode=mode,runtime=time.perf_counter()-start,rows=rows)
    Path('release_'+mode+'.json').write_text(json.dumps(result,indent=2))
    print(mode,len(rows),result['runtime'],flush=True)
