"""Whole-seed paired bootstrap. All totals are counts except the named rates."""
import gzip
import json
from pathlib import Path
import sys

import numpy as np

folder = Path(sys.argv[1])
dest = Path(__file__).resolve().parent
seeds = range(8655001, 8655321)
rows = []
for seed in seeds:
    for version in ('base','candidate'):
        row = json.loads((folder/f'{version}-{seed}.json').read_text())
        assert (row['seed'],row['version'],row['frames']) == (seed,version,1200)
        rows.append(row)
(dest/'pairs.json.gz').write_bytes(gzip.compress(json.dumps(rows,sort_keys=True).encode(),mtime=0))
draws = np.random.default_rng(8655).integers(0,len(seeds),(10000,len(seeds)))
def data(key):
    return np.array([row.get(key,0) for row in rows]).reshape(-1,2)

def summarize(label, x, denom=None):
    totals = x.sum(axis=0)
    bootstrap = x[draws].sum(axis=1)
    if denom is not None:
        totals = totals*100/denom.sum(axis=0)
        bootstrap = bootstrap*100/denom[draws].sum(axis=1)
    lo, hi = np.percentile(bootstrap[:,1]-bootstrap[:,0],[2.5,97.5])
    print(f'| {label} | {totals[0]:.2f} | {totals[1]:.2f} | {totals[1]-totals[0]:+.2f} | {lo:+.2f} to {hi:+.2f} |')

print('| Measure | Mainn | Candidate | Change | Paired 95% interval |')
print('|---|---:|---:|---:|---:|')
for key in ['double_frames','outfield_double_frames','distant_frames','loose_chase_frames','held_frames']:
    summarize(key.replace('_frames','').replace('_',' ')+' (s)',data(key)/10)
summarize('Matches with overlap',data('double_frames')>0)
summarize('Overlap as % of held time',data('double_frames'),data('held_frames'))
summarize('Pursuit as % of loose time',data('loose_chase_frames'),data('frames')-data('held_frames'))
for key in ['shots','goals','passes','retained','won','beaten','beaten_followed_shot']:
    summarize(key.replace('_',' '),data(key))
summarize('Pass retention (%)',data('retained'),data('passes'))
