"""Measure the same preparatory movement against both outlets and a hold."""
from collections import Counter
from itertools import product

import numpy as np

from practice import lab, replay
from practice.movement_intent import _lineup
from practice.movement_replay import TEAM
from practice.pass_intention import trial


def prepared(seed, mirror, defender):
    # Sample the fork. No future action supplies the observer's position.
    _, actions, path = trial(seed, mirror, defender, 1, 0, marker=9)
    position = np.array(path[6][1:])
    velocity = (position - path[5][1:]) / .1
    if defender:
        position = [105, 68] - position
        velocity = -velocity
    return position, velocity, any(t < .6 and kind == 1 for t, kind, *_ in actions)


def contest(side, seed, positions, velocity, target, destination):
    """Restart live play and classify first control separately from unresolved balls."""
    velocity = np.ascontiguousarray(velocity, dtype=np.float64)
    start = lab.start(positions.tolist(), tuple(positions[6]), 6)
    run = lab.Run(side, side, seed, start, keeps=False)
    run._lib()
    replay.lib().pitch_strike(run.w, 6, target, *destination, False, velocity.ctypes.data)
    events = run.go(4).told()[2]
    assert events and lab.EVENTS[events[0].what] == 'kicked'
    for event in events:
        kind = lab.EVENTS[event.what]
        if kind in ('got', 'caught'):
            return 'ours' if event.who < 11 else 'theirs'
        if kind in ('goal', 'out', 'offside'):
            return kind
    return 'loose'


def main():
    side = lab.side(**TEAM)
    for defender in (False, True):
        observer = 20 if defender else 8
        changes, pursuit = [], 0
        counts = Counter()
        for seed, mirror in product(range(87101, 87109), (False, True)):
            positions = _lineup()
            if mirror:
                positions[:, 1] = 68 - positions[:, 1]
            point, speed, early = prepared(seed, mirror, defender)
            pursuit += early
            targets = positions[[8, 9, 6]].copy()
            before = np.linalg.norm(targets - positions[observer], axis=1)
            changes.append(np.linalg.norm(targets - point, axis=1) - before)
            for moving in (False, True):
                start = positions.copy()
                velocity = np.zeros_like(start)
                if moving:
                    start[observer], velocity[observer] = point, speed
                destinations = [('with turn', 8, positions[8]), ('opposite', 9, positions[9])]
                if moving and not defender:
                    near, lead = replay.ways(np.c_[start, velocity], 6, start[6])[32:34]
                    assert near[0] and lead[0]
                    destinations.extend([('feet', 8, point), ('near', 8, near[1:3]),
                                         ('ahead', 8, lead[1:3])])
                for name, target, destination in destinations:
                    result = contest(side, seed, start, velocity, target, destination)
                    counts[moving, name, result] += 1
        print('defender', defender, 'early pursuit', pursuit, 'distance changes', np.mean(changes, axis=0))
        print(counts)


if __name__ == '__main__':
    main()
