"""Audit live pass decisions in mirrored middle and deep possessions."""
from collections import Counter
from itertools import product

import numpy as np

from practice import lab, replay
from practice.movement_intent import _lineup
from practice.movement_replay import TEAM
from practice.option_cover import contest


CARRIER = 6
SEEDS = range(74101, 74103)


def setup(motion, wide, pressure, deep, mirror, focus):
    positions = _lineup()
    receiver = 9 if wide else 8
    positions[receiver] = (59, 19) if wide else (60, 43)
    positions[19] = (62, 37) if pressure else (66, 46)
    positions[20] = (64, 23) if wide else (63, 48)
    positions[21] = (53, 38) if pressure else (48, 52)
    if focus:
        receiver = 9
        positions[receiver] = (59, 26)
    if deep:
        positions[1:11, 0] -= 25
        positions[12:, 0] -= 25
    velocity = np.zeros_like(positions)
    velocity[receiver] = motion
    if mirror:
        positions[:, 1] = 68 - positions[:, 1]
        velocity[:, 1] *= -1
    return positions, velocity


def points(frame):
    return np.column_stack((frame.x, frame.y))


def motion_kind(before, after):
    a, b = np.linalg.norm(before), np.linalg.norm(after)
    if min(a, b) >= 1 and before @ after < .707 * a * b:
        return 'turn'
    if b - a >= 1:
        return 'accelerate'
    if a - b >= 1:
        return 'decelerate'
    return 'steady'


def live(seed, motion, wide, pressure, deep, mirror, focus=False, *, sees_all=False):
    side = lab.side(**TEAM)
    positions, velocity = setup(motion, wide, pressure, deep, mirror, focus)
    run = lab.Run(side, side, seed, lab.start(positions.tolist(), tuple(positions[CARRIER]), CARRIER), sees_all=sees_all)
    run._lib()
    replay.lib().pitch_moving(run.w, velocity.ctypes.data)
    frames, thoughts, events, _ = run.go(3.5).told()
    event = next((e for e in events if e.who == CARRIER and e.what in (1, 3)), None)
    if event is None:
        return 'held', None
    if event.what == 3:
        return 'lost', None
    if event.kind != 2 or not 0 <= event.to < 11:
        return 'other kick', None
    first = next((e for e in events if e.t > event.t and e.what in (2, 7, 8, 9, 10, 11)), None)
    outcome = ('loose' if first is None else 'dead' if first.what not in (2, 7) else
               'receiver' if first.who == event.to else 'mate' if first.who < 11 else 'opponent')
    index = max(i for i, f in enumerate(frames) if f.t <= event.t + 1e-6)
    current = points(frames[index])
    recent = (current - points(frames[index - 1])) * 10 if index else velocity
    earlier = (points(frames[index - 2]) - points(frames[index - 3])) * 10 if index >= 3 else velocity
    change = motion_kind(earlier[event.to], recent[event.to])
    thought = next(t for t in reversed(thoughts) if t.who == CARRIER and t.t <= event.t)
    # Score the change just after release separately. It may be a response to the pass.
    later = min(index + 5, len(frames) - 1)
    future = (points(frames[later]) - points(frames[later - 2])) * 5
    response = motion_kind(recent[event.to], future[event.to])
    return (change, response, outcome), (current, recent, event, run, frames, thought)


def cases():
    for case in product(SEEDS, ((0, 0), (5, 0), (0, -5)), (False, True),
                        (False, True), (False, True), (False, True)):
        yield (*case, False)
    for seed, motion, deep, mirror in product(SEEDS, ((-7, 0), (0, -7)), (False, True), (False, True)):
        yield seed, motion, False, True, deep, mirror, True


def compare_destinations(case, detail):
    """Replay three aims from one release approximation with a matched kick seed."""
    positions, velocity, event, run, frames, thought = detail
    inside = run.inside(CARRIER, max(0, thought.t - 1e-5))
    if inside is None or not 0 <= inside.notes.chosen < inside.notes.n:
        return
    chosen = inside.notes.options[inside.notes.chosen]
    if (chosen.kind != event.kind or chosen.who != event.to or
            not np.allclose([chosen.x, chosen.y], [event.tx, event.ty])):
        return
    side = lab.side(**TEAM)
    ways = replay.ways(np.c_[positions, velocity], CARRIER, positions[CARRIER])
    near, lead = ways[4 * event.to:4 * event.to + 2]
    aims = [('live aim', (event.tx, event.ty))]
    aims.extend((name, row[1:3]) for name, row in (('near', near), ('lead', lead)) if row[0])
    outcomes = {name: Counter(contest(side, seed, positions, velocity, event.to, aim)
                              for seed in range(74201, 74205)) for name, aim in aims}
    note = inside.notes
    seen = np.array([note.next_x[event.to], note.next_y[event.to]])
    frame = min(frames, key=lambda f: abs(f.t - (inside.t + note.when[0])))
    error = np.linalg.norm(seen - points(frame)[event.to])
    _, thoughts, events, _ = run.told()
    other = max((option.worth for i, option in enumerate(note.options[:note.n])
                 if i != note.chosen), default=chosen.worth)
    first = next((e for e in events if e.t > event.t and e.what in (2, 7, 8, 9, 10, 11)), None)
    response = next((t for t in thoughts if t.t > event.t and t.who == event.to), None)
    contact = (lab.EVENTS[first.what], first.who) if first else None
    receiver_choice = (lab.KINDS[response.chose.kind], round(response.t - event.t, 2)) if response else None
    print(case, 'receiver', event.to, 'choice chance/value', round(chosen.pace, 2),
          round(chosen.worth, 5), 'margin over other options', round(chosen.worth - other, 5),
          'receiver position error around first forecast', round(error, 2),
          'first live contact', contact, 'receiver next choice', receiver_choice,
          'ground route chances near/lead', np.round([near[3], lead[3]], 2), outcomes)


def main():
    counts = Counter()
    examples = {(74101, (0, 0), False, True, False, False, False),
                (74101, (0, -5), False, False, True, False, False)}
    for case in cases():
        result, detail = live(*case)
        counts[case[4], result] += 1
        if detail and case in examples:
            compare_destinations(case, detail)
            print('All players with perfect sight', live(*case, sees_all=True)[0])
    for result, count in sorted(counts.items(), key=lambda item: str(item[0])):
        print(result, count)


if __name__ == '__main__':
    main()
