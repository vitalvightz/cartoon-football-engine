"""Frozen normal practice games, existing lab.play and real.py sampling."""
from pathlib import Path
import sys,os
import numpy as np
from practice import lab
ROOT=Path(os.environ.get("GK_EVIDENCE_OUT",str(Path(__file__).resolve().parent))).resolve()
ROOT.mkdir(parents=True,exist_ok=True)
TEAM=dict(level=75,formation='4-3-3',keeping=75)
FIRST=8920001; COUNT=64
def run(seed):
    F,T,E,_=lab.play(lab.side(**TEAM),lab.side(**TEAM),120,seed,sees_all=False)
    f=np.frombuffer(F,dtype=lab.Frame).copy()
    e=np.frombuffer(E,dtype=lab.Event).copy()
    return seed,f,e
if __name__=='__main__':
    lab.lib()
    for seed,f,e in lab.many([(run,s) for s in range(FIRST,FIRST+COUNT)]):
        np.savez_compressed(ROOT/f'game-{seed}.npz',frames=f,events=e)
    print('Saved',COUNT,'normal matches',flush=True)
