"""Summarize frozen decisions and actual launch/observation events; no runtime imports."""
import json
import math
import sys
from pathlib import Path

root = Path(sys.argv[1])
def rows(side, case):
    return list(map(json.loads, (root/f'{side}-captures/{case}.eval.jsonl').open()))
def events(side, case, kind):
    return [x.split() for x in (root/f'{side}-captures/{case}.events').read_text().splitlines() if x.startswith(kind+' ')]
def action_diff(a, b):
    return (a[:2] != b[:2] or math.dist(a[2:4], b[2:4]) >= .5
            or a[0] == b[0] == 0 and abs(a[4]-b[4]) > .01)
def reproduce(a, b):
    return a[:2]==b[:2] and all(abs(x-y)<=.001 for x,y in zip(a[2:5],b[2:5]))
for case in range(4):
    print(f'Case {case}')
    for side, natural in [('base',0),('candidate',1)]:
        data=rows(side,case)
        assert all(reproduce(r['recorded'],r['modes'][natural]['action'])
                   and reproduce(r['actual_first'],r['modes'][natural]['first'])
                   and abs(r['recorded'][5]-r['modes'][natural]['action'][5])<=1e-5 for r in data)
        different=[r for r in data if action_diff(r['modes'][0]['action'],r['modes'][1]['action'])]
        restores=[r for r in different if not action_diff(r['modes'][0]['action'],r['modes'][2]['action'])]
        sufficient=[r for r in restores if not action_diff(r['modes'][1]['action'],r['modes'][3]['action'])]
        common=0
        for r in data:
            for a in r['modes'][0]['choice']:
                b=next((c for c in r['modes'][1]['choice'] if c['purpose']==a['purpose']),None)
                if b is None: continue
                aa={o['slot']:o['draw'] for o in a['options']}
                bb={o['slot']:o['draw'] for o in b['options']}
                keys=aa.keys()&bb.keys()
                assert all(aa[k]==bb[k] for k in keys)
                common+=len(keys)
        print(side,len(data),'material changes',len(different),'restored by old spread',len(restores),
              'new spread alone sufficient',len(sufficient),'identical draws',common)
        for r in different:
            print(' change', r['player'], round(r['t'],6),
                  *[[round(x,6) for x in m['action'][:6]] for m in r['modes']])
        for kind in ['K','T']:
            for event in events(side,case,kind): print(' '.join(event))
    a,b=(events(side,case,'L') for side in ['base','candidate'])
    print('first differing sight history',next(((x,y) for x,y in zip(a,b) if x!=y),None))
    a,b=({(r['player'],round(r['t'],6)):r for r in rows(side,case)} for side in ['base','candidate'])
    k=next((k for k in sorted(a.keys()&b.keys(),key=lambda k:k[1]) if action_diff(a[k]['recorded'],b[k]['recorded'])),None)
    if k: print('first common-time material action difference',k,'world draw state equal',a[k]['pitch_rng']==b[k]['pitch_rng'])
