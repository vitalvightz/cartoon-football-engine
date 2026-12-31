"""Existing shot value at matched real vs replacement keeper positions.
Conditional diagnostic only (not actual shots or a private next-holder input).
"""
import sys,json,numpy as np
from pathlib import Path
from practice import lab
from matches import ROOT
sys.path.insert(0,str(Path(lab.__file__).resolve().parent.parent/'docs/experiments/goalkeeper'))
from keeper_followup import shot
R=json.loads((ROOT/'TRACKED_NOTES.json').read_text());out=[]
for r in R:
    if r['mode']!='off':continue
    for n in r['notes']:
        who=n['actual_holder']
        if who<11:continue
        a=np.array(n['actual']);b=a.copy();b[0]=n['real_keeper'];x=shot(a,who);y=shot(b,who)
        # If a credible successor was actually considered, use its current location only.
        q=n['future_holder'];next_=None
        if q>=11:next_=[float(shot(a,q)),float(shot(b,q))]
        out.append(dict(spell=r['spell'],label=r['label'],t=n['t'],holder=who,actual_shot=float(x),real_keeper_shot=float(y),next_holder=q,conditional_next=next_))
(ROOT/'SHOT_CHECK.json').write_text(json.dumps(out,indent=1))
print('current',len(out),'nonzero',sum(max(x['actual_shot'],x['real_keeper_shot'])>0 for x in out))
for x in out:print(x)
