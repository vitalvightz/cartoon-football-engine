"""Run with PYTHONPATH pointing at the selected checkout."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from practice import lab
team = dict(level=75, formation='4-3-3', keeping=75)
folder = Path(sys.argv[1])
folder.mkdir(exist_ok=True)

def play(seed):
    frames, _, events, counts = lab.play(lab.side(**team), lab.side(**team), 120, seed, sees_all=False)
    np.savez(folder / str(seed), frames=np.frombuffer(frames, lab.Frame),
             events=np.frombuffer(events, lab.Event), ran=list(counts.ran))
    return seed

if __name__ == '__main__':
    print(lab.__file__, flush=True)
    lab.lib()
    with ProcessPoolExecutor(2) as pool:
        for seed in pool.map(play, range(8960001,8960321)):
            if seed % 20 == 0:
                print(seed, flush=True)
