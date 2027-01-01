"""Generate additional learning-only validation episodes, without screening any outcomes.
Run in the same temporary job as reproduce.sh. Never access reserved or spare.
"""
import json,sys
from pathlib import Path
import numpy as np
from source_selection import read,G
root=Path(__file__).resolve().parents[1]
forward='--forward' in sys.argv
used=[]
if forward:
    for r in json.load(open(Path(__file__).with_name('validation.json'))):
        used.append((r['match'],r['half'],r['start'],r['end']))
for name in ('professional-counterattack-audit/selected_manifest.json','positional-discipline/settled-manifest.json','human-sourced-defense/german_selection.json'):
    for r in json.load(open(root/name)):
        used.append((r['match'],r['half'],r['start'],r.get('finish',r['end'])))
def overlaps(name,h,start,end):
    return any(name==m and h==half and start<=hi and end>=lo for m,half,lo,hi in used)
rows=[]
for name in G:
    found=set()
    for h in ((0,1) if forward else (1,0)):
        sides=[read('german',name,h,i) for i in range(2)]
        live,has=sides[0][2:4]
        edges=np.r_[0,np.flatnonzero((np.diff(has)!=0)|(np.diff(live)!=0))+1,len(has)]
        for j in (range(1,len(edges)-2) if forward else range(len(edges)-3,0,-1)):
            a,e=map(int,edges[j:j+2])
            if a<2 or not live[a] or e-a<41:continue
            start=int(edges[j-1]) if live[edges[j-1]] else a
            end=int(e if not live[e] else edges[j+2])
            if start<1 or end>=len(has) or overlaps(name,h,start,end):continue
            for side,(Q,b,_,phase,pos,ids,N,vis) in enumerate(sides):
                key=int(phase[a]),int(np.clip(np.median(b[a:e,0])//35,0,2))
                if key in found or not np.isfinite(b[start:end+1]).all():continue
                slots=[np.flatnonzero(np.isfinite(Q[start:end+1,k]).all((0,2))) for k in (0,1)]
                if any(len(x)!=11 or pos[k][x[0]]!='TW' for k,x in enumerate(slots)):continue
                cb=[int(i) for i in slots[0] if pos[0,i] in ('IVR','IVL','IVZ','IV','RCB','LCB','CB')]
                if len(cb)!=2:continue
                rows.append(dict(id=(3000 if forward else 2000)+len(rows),group='german',match=name,half=h,side=side,start=start,turn=a,end=end,
                                 phase_owner=key[0],depth=key[1],cb=cb,slots=[x.tolist() for x in slots],visible_cues=3))
                found.add(key)
                used.append((name,h,start,end))
                break
with open('forward.json' if forward else 'validation.json','x') as out:
    json.dump(rows,out,indent=2)
print(len(rows),'additional disjoint learning passages')
