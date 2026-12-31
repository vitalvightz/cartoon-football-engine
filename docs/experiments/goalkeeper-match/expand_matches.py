"""Extend frozen baseline, reusing first 64 identical runtime/seed records."""
from matches import ROOT,FIRST,run
from practice import lab
import numpy as np
COUNT=320
if __name__=='__main__':
    lab.lib()
    jobs=[(run,s) for s in range(FIRST,FIRST+COUNT) if not (ROOT/f'game-{s}.npz').exists()]
    for seed,f,e in lab.many(jobs):
        np.savez_compressed(ROOT/f'game-{seed}.npz',frames=f,events=e)
        if (seed-FIRST+1)%32==0:print('Saved',seed-FIRST+1,flush=True)
    print('Total',sum((ROOT/f'game-{s}.npz').exists() for s in range(FIRST,FIRST+COUNT)),flush=True)
