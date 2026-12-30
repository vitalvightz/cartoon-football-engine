"""Probe whether existing pass valuations distinguish the start of a forward run."""
from itertools import combinations, product

import numpy as np

from practice import lab, replay
from practice.movement_changes import AREAS, KINDS, _samples
from practice.movement_replay import TEAM, _full_tracking, _velocity


def _opportunity(men, holder, ball):
    # Each player's four pass choices start with ground near him and ground led ahead.
    ways = replay.ways(men, holder, ball).reshape(11, 4, 6)[:, :2]
    on = ways[:, :, 0].astype(bool).all(1)
    chance, good, harm = ways[:, :, 3:].transpose(2, 0, 1)
    worth = chance*good-(1-chance)*harm
    return on, worth[:, 1]-worth[:, 0], worth[:, 1]


def _run_pairs(positions, ball, holder):
    """Compare movers and non-movers in the same scene with similar starting cues."""
    current = positions[4]
    v = _velocity(positions, 4)
    vx = v[:11, 0]
    distance = np.linalg.norm(current[:11]-ball, axis=1)
    speed = np.linalg.norm(v[:11], axis=1)
    on, lead, absolute = _opportunity(np.c_[current, v], holder, ball)
    on[[0, holder]] = False
    # Exclude players already running forward fast. The outcome is tracked
    # forward movement, never an annotation of what the player meant to do.
    eligible = np.flatnonzero(on & (distance >= 5) & (distance <= 25) & (np.abs(vx) <= 2))
    progress = positions[12, :11, 0]-current[:11, 0]
    eligible = eligible[(progress[eligible] >= 4) | (progress[eligible] <= 2)]
    runs = progress >= 4
    pairs = []
    for a, b in combinations(eligible, 2):
        if runs[a] == runs[b]:
            continue
        if (abs(vx[a]-vx[b]) > .8 or abs(speed[a]-speed[b]) > 1.2
                or abs(distance[a]-distance[b]) > 6 or abs(current[a, 0]-current[b, 0]) > 8):
            continue
        runner, stayed = (a, b) if runs[a] else (b, a)
        pairs.append((np.sign(lead[runner]-lead[stayed]), np.sign(vx[runner]-vx[stayed])))
    features = np.c_[vx, speed, distance, current[:11, 0]-ball[0], np.full(11, ball[0])]
    snapshots = [(runs[k], features[k], (lead[k], absolute[k], vx[k])) for k in eligible]
    return pairs, lead[eligible[runs[eligible]]] > 0, lead[eligible[~runs[eligible]]] > 0, snapshots


def _tracking(folder):
    samples = []
    for kind, area, game, _, positions, ball, holder in _samples(folder):
        pairs, hits, alarms, snapshots = _run_pairs(positions, ball, holder)
        samples.append((kind, area, game, pairs, hits, alarms, snapshots))
    if not samples:
        raise SystemExit('No usable run observations in this folder.')

    def report(label, group):
        pairs = [r[3] for r in group if r[3]]
        if pairs:
            # Correlated comparisons in the same scene count once in the mean.
            wins = 50*(1+np.mean([np.mean(p, axis=0) for p in pairs], axis=0))
            print(f'{label:18} {len(pairs):4} {sum(map(len, pairs)):5} {wins[0]:10.1f} {wins[1]:9.1f}')
        else:
            print(f'{label:18} no matched pairs')

    print(f'{len(samples)} tracked starts')
    print('Matched within the scene. Ties count half. One weight per scene.')
    print('group              starts pairs  lead win%   vx win%')
    for kind in KINDS:
        for area in AREAS:
            report(f'{kind} {area}', [r for r in samples if r[:2] == (kind, area)])
    report('all', samples)
    for game in sorted({r[2] for r in samples}):
        report(f'match {game+1}', [r for r in samples if r[2] == game])
    for kind in KINDS:
        group = [r for r in samples if r[0] == kind]
        if not group:
            continue
        hits = np.concatenate([r[4] for r in group])
        alarms = np.concatenate([r[5] for r in group])
        print(f'{kind}: lead beats feet for {hits.sum()}/{len(hits)} runners and {alarms.sum()}/{len(alarms)} non-runners')

    print('Matched across scenes in the same match, event group and area.')
    print('group              pairs  lead win%   absolute win%   vx win%')
    for kind in KINDS:
        for area in AREAS:
            wins = []
            games = sorted({r[2] for r in samples if r[:2] == (kind, area)})
            for game in games:
                rows = [(scene, *item) for scene, r in enumerate(samples)
                        if r[:3] == (kind, area, game) for item in r[6]]
                wins.extend(_across_scenes(rows))
            if wins:
                scores = 50*(1+np.mean(wins, axis=0))
                print(f'{kind+" "+area:18} {len(wins):5}'+''.join(f'{score:13.1f}' for score in scores))
            else:
                print(f'{kind+" "+area:18} no matched pairs')


def _across_scenes(rows):
    limits = np.array([.8, 1.2, 6, 8, 8])
    runners = [(scene, x, value) for scene, run, x, value in rows if run]
    controls = [(scene, x, value) for scene, run, x, value in rows if not run]
    if not controls or not runners:
        return []
    controls_scene, controls_x, controls_value = map(np.asarray, zip(*controls))
    runners_scene, runners_x, runners_value = map(np.asarray, zip(*runners))
    distances = np.abs(runners_x[:, None, :]-controls_x[None, :, :])/limits
    different_scene = runners_scene[:, None] != controls_scene[None, :]
    possible = np.argwhere((distances <= 1).all(axis=-1) & different_scene)
    weights = distances[possible[:, 0], possible[:, 1]].sum(axis=1)
    used_runners, used_controls = set(), set()
    wins = []
    for a, b in possible[np.argsort(weights, kind='stable')]:
        if a not in used_runners and b not in used_controls:
            wins.append(np.sign(runners_value[a]-controls_value[b]))
            used_runners.add(a)
            used_controls.add(b)
    return wins


def _lineup():
    attack = [(3,34),(34,50),(33,40),(33,28),(34,17),(49,51),(53,34),(48,18),(57,42),(59,26),(62,13)]
    defend = [(102,34),(78,16),(76,28),(76,39),(78,53),(66,19),(65,30),(67,55),(49,16),(60,32),(50,57)]
    return np.array(attack+defend, dtype=float)


def _controlled(seed, mirror, blocked):
    # One opponent is across the passing lane. The carrier and the potential
    # runner start in the same places and at rest in both scenes.
    positions = _lineup()
    if blocked:
        positions[20, 1] = 38
    if mirror:
        positions[:, 1] = 68-positions[:, 1]
    holder, runner, watcher = 6, 8, 14
    ball = positions[holder]
    r = lab.Run(lab.side(**TEAM), lab.side(**TEAM), seed, lab.start(positions.tolist(), tuple(ball), holder), sees_all=True)
    r._lib()
    velocity = np.zeros_like(positions)
    replay.lib().pitch_moving(r.w, velocity.ctypes.data)
    r.go(.14)
    attack_view = r.inside(runner, 0)
    defend_view = r.inside(watcher, 0)
    if (attack_view is None or defend_view is None or attack_view.notes.holder != holder
            or defend_view.notes.holder != holder+11):
        return None
    _, lead, absolute = _opportunity(np.c_[positions, velocity], holder, ball)
    options = attack_view.notes
    chosen = options.options[options.chosen]
    return lead[runner], absolute[runner], options.comes, chosen.x-positions[runner, 0], defend_view.notes.risk[runner]


def _after_move(seed, mirror, blocked, defending, sees_all):
    positions = _lineup()
    holder, runner, watcher, blocker = 6, 8, 14, 20
    # The track driver can move a single observer on side 0. Turn the pitch
    # around for the defending observer so the two views use the same event.
    if mirror:
        positions[:, 1] = 68-positions[:, 1]
    if defending:
        positions = np.roll(np.array([105, 68])-positions, 11, axis=0)
        holder, runner, watcher, blocker = ((k+11)%22 for k in (holder, runner, watcher, blocker))
    observer = watcher if defending else runner
    history = np.repeat(positions[None, :, :], 15, axis=0)
    direction = 1 if blocked else -1
    if mirror != defending:
        direction = -direction
    history[:, blocker, 1] += direction*np.clip(np.arange(len(history))-2, 0, 6)
    ball = positions[holder]
    p = np.broadcast_to([*ball, .11, (holder+11)%22, 0], (len(history), 5))
    track = np.ascontiguousarray(np.c_[history[:, 11:].reshape(-1, 22), p], dtype=np.float32)
    mates = np.ascontiguousarray(history[:, :11].reshape(-1, 22), dtype=np.float32)
    r = lab.Run(lab.side(**TEAM), lab.side(**TEAM), seed, lab.start(positions.tolist(), tuple(ball), holder), sees_all=sees_all)
    r._lib()
    velocity = np.zeros_like(positions)
    replay.lib().pitch_track(r.w, track.ctypes.data, len(history), velocity.ctypes.data, mates.ctypes.data, observer)
    thought = r.go(2.75).inside(observer, 2.1)
    if thought is None or thought.notes.holder != holder:
        return None
    notes = thought.notes
    y_error = abs(notes.y[blocker]-history[-1, blocker, 1])
    return (notes.risk[runner%11] if defending else notes.comes), y_error, notes.age[blocker]


def show(folder):
    """Measure a cue using existing pass valuation, with tracking and controlled views."""
    folder = _full_tracking(folder)
    _tracking(folder)
    print('Static snapshot: lead minus feet, lead value, runner offer, chosen forward metres, defender threat')
    pairs = []
    for seed, mirror in product(range(86101, 86109), (False, True)):
        open_ = _controlled(seed, mirror, False)
        blocked = _controlled(seed, mirror, True)
        if open_ is not None and blocked is not None:
            pairs.append((open_, blocked))
    if pairs:
        means = np.mean(pairs, axis=0)
        print(f'n={len(pairs)}: open {means[0].round(5)}, blocked {means[1].round(5)}')
    else:
        print('No paired thoughts with the expected carrier.')
    print('After blocker moves: perceived opportunity/threat, blocker y error (m), age of last clear look (s)')
    for sees_all, defending in product((True, False), repeat=2):
        pairs = []
        for seed, mirror in product(range(86101, 86109), (False, True)):
            open_ = _after_move(seed, mirror, False, defending, sees_all)
            blocked = _after_move(seed, mirror, True, defending, sees_all)
            if open_ is not None and blocked is not None:
                pairs.append((open_, blocked))
        if pairs:
            means = np.mean(pairs, axis=0)
            wins = sum(pair[0][0] > pair[1][0] for pair in pairs)
            print(f'clear view={sees_all}, defender={defending}, n={len(pairs)}, opens ranked higher={wins}: '
                  f'open {means[0].round(5)}, blocked {means[1].round(5)}')
        else:
            print(f'clear view={sees_all}, defender={defending}: no paired thoughts')
