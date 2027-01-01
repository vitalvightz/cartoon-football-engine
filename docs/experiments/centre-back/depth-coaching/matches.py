"""Reuse lab's ordinary seeded match runner and retain actual frames/events."""
from pathlib import Path
import sys
import numpy as np
from practice import lab
ROOT=Path(__file__).resolve().parent
TEAM=dict(level=75,formation='4-3-3',keeping=75)
FIRST=8990001; N=320
def run(seed,folder):
    F,T,E,c=lab.play(lab.side(**TEAM),lab.side(**TEAM),120,seed,sees_all=False)
    f=np.frombuffer(F,dtype=lab.Frame).copy(); e=np.frombuffer(E,dtype=lab.Event).copy()
    np.savez_compressed(folder/f'game-{seed}.npz',frames=f,events=e,ran=list(c.ran),thinking=c.thinking)
    return seed
if __name__=='__main__':
    folder=ROOT/sys.argv[1]; folder.mkdir(exist_ok=True); lab.lib()
    for a in range(FIRST,FIRST+N,40):
        ids=[s for s in range(a,a+40) if not (folder/f'game-{s}.npz').exists()]
        lab.many([(run,s,folder) for s in ids]); print(sys.argv[1],a+39,'done',flush=True)
