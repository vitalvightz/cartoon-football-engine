"""Check runner coverage using the existing live defensive replays."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys

import numpy as np

from practice import lab, real, replay
from practice.movement_replay import TEAM, _full_tracking
from practice.receiving_sample import learning


def sequences(stretches, broadcast=False):
    """Non-overlapping 1.6 s windows. Select the runner using the attack alone."""
    for half, (players, ball, has, live) in enumerate(stretches):
        for side in range(2):
            p, b = real.mine(players, ball, side)
            holder = real.carrier(players, ball, has, 1-side)
            for start in np.flatnonzero(real.steady(live & (holder > 0), 8)):
                if start < 2 or start % 9 or not (holder[start:start+9] == holder[start]).all():
                    continue
                stop = start+9
                defence, attack = p[start:stop].transpose(1, 0, 2, 3)
                centre = b[start:stop]
                if centre[:, 2].max() > 1 or not 12 < centre[0, 0] < 65:
                    continue
                move = attack[-1]-attack[0]
                ball_room = np.linalg.norm(attack[0]-centre[0, :2], axis=1)
                runners = ((abs(move[:, 1]) >= 4) & (abs(move[:, 1]) > abs(move[:, 0]))
                           & (attack[0, :, 0] <= centre[0, 0]+2) & (attack[0, :, 0] >= 6)
                           & (ball_room >= 6) & (ball_room <= 26)
                           & np.isfinite(attack).all(axis=(0, 2)))
                runners[[0, holder[start]]] = False
                if not runners.any():
                    continue
                for runner in np.flatnonzero(runners):
                    # For broadcast require both initially closest defenders to stay visible.
                    nearby = np.linalg.norm(defence[0, 1:]-attack[0, runner], axis=1)
                    pair = np.argsort(nearby)[:2]+1
                    if not (nearby[pair[1]-1] <= 10 and np.isfinite(defence[:, pair]).all()):
                        continue
                    at = np.flatnonzero(np.isfinite(defence).all(axis=(0, 2)))
                    bt = np.flatnonzero(np.isfinite(attack).all(axis=(0, 2)))
                    if not broadcast and (len(at) != 11 or len(bt) != 11):
                        continue
                    yield (half, side, start), defence[:, at], attack[:, bt], centre, (
                        list(at).index(pair[0]), list(at).index(pair[1])), list(bt).index(runner), (
                        list(bt).index(holder[start])), (p[start, 0, at]-p[start-2, 0, at])/.4
                    break


def coverage(defence, attack, ball, pair, runner, holder):
    men = defence[:, pair]
    man = attack[:, runner]
    goal = np.array([0, 34])
    gap = np.linalg.norm(men-man[:, None], axis=2)
    goal_side = ((men-man[:, None])*(goal-man)[:, None]).sum(2) > 0
    pocket = gap.min(1)
    owners = np.where(goal_side & (gap <= 4), gap, 99)
    # A change in the closest defender alone can be a geometric crossing.
    choice = owners.argmin(1)
    switch = owners[0].min() < 99 and owners[-1].min() < 99 and choice[0] != choice[-1]
    lane = real.open_way(ball[:, :2], man[:, None], defence)[0][:, 0]
    # Check the whole side and the offside line only when all positions are known.
    if len(defence[0]) == 11 and len(attack[0]) == 11:
        _, free = real.offers(attack, defence, ball[:, :2], np.full(len(ball), holder))
        line = np.sort(defence[..., 0], axis=1)[:, 1]
        onside = attack[..., 0] >= np.minimum(np.minimum(line, ball[:, 0]), 52.5)[:, None]
        delta = defence[:, 1:]-man[:, None]
        guarded = ((np.linalg.norm(delta, axis=2) <= 4) &
                   ((delta*(goal-man)[:, None]).sum(2) > 0)).any(1)
        danger = np.mean(lane & onside[:, runner] & ~guarded)
        free[:, runner] = False
        outlet = (free & onside).sum(1).mean()
    else:
        outlet = danger = np.nan
    distance = np.linalg.norm(np.diff(men, axis=0), axis=2).sum()
    return np.array([pocket.mean(), np.mean((owners < 99).all(1)),
                     np.mean((owners == 99).all(1)), switch,
                     np.mean(lane & (owners == 99).all(1)), outlet, distance, danger])


def play(row, seed, perfect=False, inspect=False):
    identity, defence, attack, ball, pair, runner, holder, velocity = row
    initial = np.r_[np.c_[defence[0], velocity], np.c_[attack[0], np.zeros((11, 2))]]
    shape, _, _ = replay.placed(np.c_[initial, np.arange(22)], 1, 1, first_with_ball=False)
    order = shape[:11, 4].astype(int)
    attack_order = shape[11:, 4].astype(int)-11
    attack_reverse = np.argsort(attack_order)
    has = np.full(len(ball), attack_reverse[holder])
    q = defence[:, order], attack[:, attack_order], ball, has, np.zeros(len(ball)), velocity[order]
    ours = replay.defend(q, seed=seed, sees_all=perfect, inspect=inspect)
    reverse = np.argsort(order)
    if inspect:
        return ours, reverse, attack_reverse
    return coverage(ours[:, reverse], attack, ball, pair, runner, holder)


def group(row):
    _, defence, attack, ball, pair, runner, _, _ = row
    press = np.linalg.norm(defence[0]-ball[0, :2], axis=1).min() < 3
    stable = np.linalg.norm(ball[-1, :2]-ball[0, :2]) < 4
    second = np.linalg.norm(attack[0]-attack[0, runner], axis=1)
    second = ((second > 2) & (second <= 8)).any()
    return tuple(map(bool, (ball[0, 0] < 35, press, stable, second)))


def match(german, skill):
    rows = list(sequences(real.real(_full_tracking(german))))
    tv = list(sequences(learning(skill), broadcast=True))
    print('German, SkillCorner:', len(rows), len(tv))
    teams = Counter(group(row) for row in rows)
    observed = Counter(group(row) for row in tv)
    print('German, SkillCorner situation counts', sorted(teams.items()), sorted(observed.items()))
    rng = np.random.default_rng(53033)
    rng.shuffle(rows)
    samples = rows[:96]
    replayed = lab.many([(play, r, 53034+i, sight) for i, r in enumerate(samples)
                        for sight in (False, True)])
    normal = np.asarray(replayed[::2])
    perfect = np.asarray(replayed[1::2])
    real_stats = np.array([coverage(*r[1:7]) for r in samples])
    print('Real, practice, all players with perfect sight')
    print('runner gap, overlap, uncovered, switch, uncovered open lane, other outlets, paired metres, eligible open lane with no goal-side defender')
    for label, select in [('all', np.ones(len(samples), bool)),
                          ('quiet ball', np.array([group(r)[2] for r in samples])),
                          ('ball moves', np.array([not group(r)[2] for r in samples]))]:
        print(label, select.sum(), np.array([a[select].mean(0) for a in (real_stats, normal, perfect)]).round(3))
    # Independent broadcast check where both initially nearby defenders stay in view.
    cells = {g: [coverage(*r[1:7]) for r in tv if group(r) == g] for g in observed}
    found = [(v, np.nanmean(cells[group(r)], axis=0)) for r, v in zip(samples, normal) if group(r) in cells]
    if found:
        print('Broadcast matched', len(found), np.nanmean(found, axis=0).round(3))
    # Inspect the first and middle ranked disagreements in a quiet possession,
    # and the first successful change of closest defender in both versions.
    quiet = np.array([group(r)[2] for r in samples])
    disagreements = np.flatnonzero(quiet & (normal[:, -1] > real_stats[:, -1]))
    ordered = disagreements[np.argsort(-(normal-real_stats)[disagreements, -1])]
    both = np.flatnonzero((normal[:, 3] == 1) & (real_stats[:, 3] == 1))
    inspect_rows = list(ordered[:1]) + list(ordered[len(ordered)//2:len(ordered)//2+1]) + list(both[:1])
    for i in dict.fromkeys(inspect_rows):
        inspect_clip(samples[i], 53034+i)
    return samples, real_stats, normal


def inspect_clip(row, seed):
    identity, defence, attack, ball, pair, runner, holder, _ = row
    run, reverse, attack_reverse = play(row, seed, inspect=True)
    seen_runner = 11 + attack_reverse[runner]
    f = np.frombuffer(run.told()[0], dtype=lab.Frame)[::2][:len(ball)]
    live = np.stack([f['x'][:, reverse], f['y'][:, reverse]], -1)
    print('clip half/side/frame', identity, 'seed', seed, 'pair', pair, 'runner', runner, 'carrier', holder)
    print('at 0, .8, 1.6 s; ball, runner, defensive pair real, defensive pair replay')
    sample = [0, 4, 8]
    for positions in (ball[:, :2], attack[:, runner], defence[:, pair], live[:, pair]):
        print(positions[sample].round(2).tolist())
    for who in reverse[list(pair)]:
        for t in (0, .8):
            view = run.inside(int(who), t)
            if view is not None and 0 <= view.notes.chosen < view.notes.n:
                n = view.notes
                q = n.options[n.chosen]
                print('defender', who, round(view.t, 2), 'aim', round(q.x, 2), round(q.y, 2),
                      'gain and price', round(q.gain, 4), round(q.price, 4),
                      'runner seen', round(n.x[seen_runner], 2), round(n.y[seen_runner], 2),
                      'runner forecast', round(n.next_x[seen_runner], 2), round(n.next_y[seen_runner], 2))


def controlled(mode, press, other, mirror, seed, mate_motion=None, height=.5, open_lane=False):
    """Use the #132 lineup with a lateral run between the centre backs."""
    defence = np.array([(3,34),(33,51),(33,40),(33,28),(33,17),(47,48),
                        (51 if press else 47,34),(47,21),(62,49),(60,34),(62,20)], float)
    attack = np.array([(102,34),(74,51),(75,40),(75,28),(74,17),(59,50),
                       (57,40),(60,19),(36,23) if other else (43,51),(35.5,43),(53,34)], float)
    if open_lane:
        attack[10, 1] = 40
        if press:
            defence[6, 1] = 40
    ticks = np.arange(13)/real.HZ
    paths = np.repeat(attack[None], len(ticks), axis=0)
    # Change the visible velocity over several observed frames.
    profiles = {
        'cross': ([0, .4, 2.4], [4, 6, 6]),
        'hold': ([0, 2.4], [0, 0]),
        'stop': ([0, .4, 1.0, 1.6, 2.4], [4, 6, 6, 0, 0]),
        'reverse': ([0, .4, 1.0, 2.2, 2.4], [4, 6, 6, -4, -4]),
    }
    speeds = np.interp(ticks, *profiles[mode])
    moving = np.r_[0, np.cumsum((speeds[1:]+speeds[:-1])/(2*real.HZ))]
    paths[:, 9, 1] -= moving
    velocity = np.zeros_like(defence)
    if mate_motion is not None:
        # Start the second defender close enough for his direction to matter.
        defence[3, 1] = 35
        velocity[3, 1] = mate_motion
    if mirror:
        defence[:, 1] = 68-defence[:, 1]
        paths[..., 1] = 68-paths[..., 1]
        velocity[:, 1] *= -1
    ball = np.c_[paths[:, 10], np.full(len(ticks), .11)]
    q = (np.repeat(defence[None], len(ticks), axis=0), paths, ball,
         np.full(len(ticks), 10), np.zeros(len(ticks)), velocity)
    run = replay.defend(q, seed=seed, inspect=True, sees_all=True, ratings={'height': height})
    frames = run.told()[0]
    frames = np.frombuffer(frames, dtype=lab.Frame)[::2][:len(ticks)]
    defenders = np.stack([frames['x'][:, :11], frames['y'][:, :11]], -1)
    record = []
    for who in (2, 3):
        for t in (0, .8, 1.4):
            view = run.inside(who, t)
            if not view or not 0 <= view.notes.chosen < view.notes.n:
                continue
            n = view.notes
            target = n.options[n.chosen]
            # Relative to our initial alignment. Record the danger and gain
            # of the chosen move as well as the place it leaves open.
            sign = -1 if mirror else 1
            record.append((who, t, target.x, sign*(target.y-defence[who, 1]),
                           n.risk[9], target.gain, target.price))
    stats = coverage(defenders, paths, ball, (2, 3), 9, 10)
    tail = coverage(defenders[6:], paths[6:], ball[6:], (2, 3), 9, 10)
    return stats, tail, record


def examples():
    for mode in ('cross', 'hold', 'stop', 'reverse'):
        data = [controlled(mode, press, other, mirror, seed) for
                press, other, mirror, seed in product((False, True), (False, True),
                                                     (False, True), (53034, 53035))]
        for i, press, other in product((0, 1), (False, True), (False, True)):
            a = [r[i] for k, r in enumerate(data) if bool(k//8) == press and bool(k//4%2) == other]
            print(mode, 'tail' if i else 'all', press, other, np.mean(a, axis=0).round(3))
    for mode in ('cross', 'hold', 'stop', 'reverse'):
        cases = [controlled(mode, press, True, mirror, 53034, open_lane=True)
                 for press, mirror in product((False, True), repeat=2)]
        print('shifted carrier', mode, np.mean([case[0] for case in cases[:2]], axis=0).round(3),
              np.mean([case[0] for case in cases[2:]], axis=0).round(3))
    for height in (.1, .5, .9):
        stats, _, _ = controlled('cross', True, False, False, 53034, height=height)
        print('line height', height, stats.round(3))
    for speed in (-4, 0, 4):
        _, _, notes = controlled('cross', False, True, False, 53034, mate_motion=speed, open_lane=True)
        print('second defender initial lateral speed', speed, 'first defender',
              np.round([n for n in notes if n[0] == 2], 4))


if __name__ == '__main__':
    match(*map(Path, sys.argv[1:]))
    examples()
