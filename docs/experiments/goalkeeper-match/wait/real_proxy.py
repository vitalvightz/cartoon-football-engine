"""Use the established real/ordinary distribution proxy, not inferred hand timing."""
import sys,csv,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent;OLD=ROOT.parent/'gk-match-validation'
sys.path.insert(0,str(OLD));import measure,summarize
real=[r for r in csv.DictReader((OLD/'DISTRIBUTION_320.csv').open()) if r['source']=='real']
fields=[('own',lambda r:float(r['outcome']=='own')),('dx',summarize.fn('dx')),('travel',summarize.fn('travel'))]
key=lambda r:(int(np.digitize(float(r['ballx']),[5,12,18])),int(np.digitize(float(r['pressure']),[4,8,15])))
out={}
for mode in ['base','candidate']:
    measure.ROOT=ROOT/mode;measure.FIRST=8940001;measure.COUNT=320
    _,d,_,_=measure.inspect_set('practice',measure.practice())
    out[mode]=summarize.matched(real+d,key,fields,eligible=lambda r:r['outcome'] in ('own','opponent'),boot=500)
    print(mode,out[mode],flush=True)
(ROOT/'REAL_PROXY.json').write_text(json.dumps(out,indent=1))
