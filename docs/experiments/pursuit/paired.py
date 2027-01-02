"""Run from the candidate root with PYTHONPATH=. and a clean baseline checkout."""
import collections
import importlib.util
import json
import math
from pathlib import Path
import sys
from practice import lab

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'tackle-outcomes'))
from validate import events

def match(version, seed):
    engine = engines[version]
    team = engine.side(level=75, formation='4-3-3')
    frames, thoughts, actions, _ = engine.play(team, team, 120, seed)
    counts = collections.Counter(events(frames, thoughts, actions, 120))
    # At each 10 Hz sample, use only decisions already made. Count time
    # with simultaneous intentions, not the number of adjacent thoughts.
    active = {}
    index = 0
    for frame in frames:
        while index < len(thoughts) and thoughts[index].t <= frame.t:
            t = thoughts[index]
            if t.holder < 0 and t.chose.kind == 1:
                active[t.who] = t.t
            else:
                active.pop(t.who, None)
            index += 1
        if frame.holder < 0:
            counts['loose_chase_frames'] += bool(active)
            continue
        side = frame.holder // 11
        distant = [i for i in active if i // 11 != side and
                   math.hypot(frame.x[i]-frame.bx, frame.y[i]-frame.by) >= 15]
        counts['distant_frames'] += bool(distant)
        if len(distant) >= 2:
            counts['double_frames'] += 1
            counts['outfield_double_frames'] += frame.holder % 11 != 0
    row = dict(seed=seed, version=version, **counts)
    (folder/f'{version}-{seed}.json').write_text(json.dumps(row))
    return row

if __name__ == '__main__':
    base = Path(sys.argv[1]).resolve()
    folder = Path(sys.argv[2])
    folder.mkdir(exist_ok=True)
    spec = importlib.util.spec_from_file_location('baseline', base/'practice/lab.py')
    baseline = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(baseline)
    engines = {'base':baseline, 'candidate':lab}
    assert baseline.lib()._name != lab.lib()._name
    jobs = [(match, version, seed) for seed in range(8655001,8655321)
            for version in engines if not (folder/f'{version}-{seed}.json').exists()]
    if jobs:
        lab.many(jobs)
