"""Compare low exchanges at 5 Hz. Supply the German and SkillCorner learning folders."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import numpy as np

from practice import lab, real, replay
from practice.movement_replay import TEAM, _full_tracking, _velocity
from practice.moving_receiver import motion_kind


def learning(folder):
    allowed = json.loads(Path(real.HERE / 'matches.json').read_text())['learn']
    for game in allowed:
        with np.load(Path(folder) / (game + '.npz')) as data:
            for h in (0, 1):
                players = data[f'P{h}']
                players[~data[f'seen{h}']] = np.nan
                for side, roles in enumerate(data[f'pos{h}']):
                    keeper = list(roles).index('TW')
                    players[:, side, [0, keeper]] = players[:, side, [keeper, 0]]
                yield players, data[f'B{h}'], data[f'has{h}'], data[f'live{h}'] == 1


def exchanges(stretches, starts=None, profile=None):
    for game, (players, ball, has, live) in enumerate(stretches):
        controls = [real.carrier(players, ball, has, side) for side in range(2)]
        at = np.flatnonzero(np.maximum(*controls) >= 0)
        for i, j in zip(at, at[1:]):
            if i < 4 or not 2 <= j-i <= 10 or not live[i-4:j+1].all():
                continue
            side = has[i]
            passer, receiver = controls[side][[i, j]]
            if min(passer, receiver) <= 0 or passer == receiver or ball[i:j+1, 2].max() > 1.5:
                continue
            start = ball[i, :2]
            path = players[i-4:j+1, side, receiver]
            rivals = players[i, 1-side]
            rivals = rivals[np.isfinite(rivals).all(1)]
            if not np.isfinite(path).all() or not len(rivals):
                continue
            if not 5 <= np.linalg.norm(ball[j, :2] - start) <= 25:
                continue
            clear, distance = real.open_way(start[None], path[None, 4:5], rivals[None])
            if not 4 <= distance.item() <= 20:
                continue
            before, now = np.diff(path[[0, 2, 4]], axis=0) / .4
            speed = np.linalg.norm(now)
            key = (motion_kind(before, now), np.linalg.norm(rivals-start, axis=1).min() < 3,
                   np.linalg.norm(rivals-path[4], axis=1).min() <= 2.5, clear.item(),
                   distance.item() > 12, speed >= 2)
            change = path[-1] - path[4]
            if starts is not None and key[1]:
                starts[key[0]].append((game, i, side, passer, receiver))
            # Is the receiver moving towards the passer, across him or away?
            cosine = now @ (path[4]-start) / (max(speed, .01)*distance.item())
            if profile is not None and speed >= 2:
                profile(game, key, i, j, 11*int(side)+int(passer), 11*int(side)+int(receiver),
                        path, ball[i:j+1, :2], now, cosine, distance.item())
            yield game, key, (speed, (j-i)/real.HZ, np.linalg.norm(change),
                              change @ now / speed if speed >= 2 else np.nan,
                              np.sign(cosine) if abs(cosine) > .5 else 0)


def compare(reference, pitch):
    cells = defaultdict(list)
    for _, key, values in reference:
        cells[key].append(values)
    matched = [(g, k, v, np.mean(cells[k], axis=0)) for g, k, v in pitch if k in cells]
    print('exchanges', len(reference), 'matched sim', len(matched), '/', len(pitch))
    for direction in (False, True):
        close = []
        for g, k, v, _ in matched:
            if not k[-1]:
                continue
            like = [r[3] for r in cells[k] if abs(v[0]-r[0]) <= .5
                    and round(abs(v[1]-r[1]), 2) <= 1/real.HZ and (not direction or v[4] == r[4])]
            if like:
                close.append((g, k[1], v[3], np.mean(like)))
        for pressure in (False, True):
            subset = [(g, a, b) for g, p, a, b in close if p or not pressure]
            if not subset:
                continue
            gaps = defaultdict(list)
            for g, a, b in subset:
                gaps[g].append(a-b)
            print('similar speed and duration, direction matched', direction, 'pressure only', pressure,
                  len(subset), np.mean(subset, axis=0)[1:].round(2), 'shorter in',
                  sum(np.mean(v) < 0 for v in gaps.values()), '/', len(gaps))
    for kind in ['all', 'accelerate', 'decelerate', 'turn', 'steady', 'pressured']:
        rows = [(g, np.array([v, r])) for g, k, v, r in matched
                if kind in ('all', k[0]) or (kind == 'pressured' and k[1])]
        if not rows:
            continue
        pairs = np.array([v for g, v in rows])
        differences = defaultdict(list)
        for g, v in rows:
            if np.isfinite(v[0, 3]):
                differences[g].append(v[0, 3] - v[1, 3])
        print(kind, len(rows), 'sim, real: speed, seconds, metres, along run',
              np.nanmean(pairs[:, :, :4], axis=0).round(2).tolist(),
              'running', sum(map(len, differences.values())), 'sim ahead in',
              sum(np.mean(v) > 0 for v in differences.values()), '/', len(differences))


def restart(stretch, i, side, passer, receiver):
    players, ball = real.mine(*stretch[:2], side)
    teams = [replay.eleven(team, i) for team in players.transpose(1, 0, 2, 3)]
    if any(t is None for t in teams):
        return
    history = np.concatenate([players[i-4:i+1, s][:, t] for s, t in enumerate(teams)], axis=1)
    if not np.isfinite(history).all():
        return
    men = np.c_[history[-1], _velocity(history, 4)]
    return (*replay.placed(men, list(teams[0]).index(passer), list(teams[0]).index(receiver)),
            ball[i, :2])


def decisions(scene, seed, perfect, audit):
    men, me, to, ball = scene
    team = lab.side(**TEAM)
    start = lab.start(men[:, :2].tolist(), tuple(ball), me)
    run = lab.Run(team, team, seed, start, sees_all=perfect)
    run._lib()
    velocity = np.ascontiguousarray(men[:, 2:], dtype=np.float64)
    replay.lib().pitch_moving(run.w, velocity.ctypes.data)
    frames, thoughts, events, _ = run.go(4).told()
    kick = next((e for e in events if e.who == me and e.what in (1, 3)), None)
    if not kick or kick.what != 1 or kick.kind != 2:
        return 'no ground pass'
    if not perfect:
        # Match the executed option to its actual thought, never a later revaluation.
        last = next(t for t in reversed(thoughts) if t.who == me and t.t <= kick.t)
        inside = run.inside(me, max(0, last.t - 1e-5))
        if inside and 0 <= inside.notes.chosen < inside.notes.n:
            notes = inside.notes
            choice = notes.options[notes.chosen]
            aim = np.array([kick.tx, kick.ty])
            if (choice.kind == kick.kind and choice.who == kick.to and
                    np.allclose(aim, [choice.x, choice.y])):
                frame = min(frames, key=lambda f: abs(f.t - kick.t))
                feet = np.array([frame.x[kick.to], frame.y[kick.to]])
                forecast = np.array([notes.next_x[kick.to], notes.next_y[kick.to]])
                future = min(frames, key=lambda f: abs(f.t - inside.t - notes.when[0]))
                actual = np.array([future.x[kick.to], future.y[kick.to]])
                best = max(o.worth for o in notes.options[:notes.n])
                audit.append((choice.pace, best - choice.worth, np.linalg.norm(forecast-actual),
                              np.linalg.norm(aim-feet), kick.to == to))
    if kick.to != to:
        return 'other target'
    first = next((e for e in events if e.t > kick.t and e.what in (2, 7, 8, 9, 10, 11)), None)
    if first is None:
        return 'unresolved'
    if first.what not in (2, 7):
        return 'dead'
    return 'receiver' if first.who == to else 'mate' if first.who < 11 else 'opponent'


def trials(stretches, starts):
    audit = []
    rng = np.random.default_rng(74200)
    for kind, pool in sorted(starts.items()):
        rng.shuffle(pool)
        pairs = Counter()
        for game, *args in pool:
            scene = restart(stretches[game], *args)
            if scene is None:
                continue
            seed = 74300 + sum(pairs.values())
            pairs[tuple(decisions(scene, seed, perfect, audit) for perfect in (False, True))] += 1
            if sum(pairs.values()) == 32:
                break
        print(kind, len(pool), pairs)
    print('chance, shortfall from best value, forecast miss, aim from feet')
    for group in (audit, [row for row in audit if row[-1]]):
        if group:
            values = np.array(group)
            print(len(group), np.median(values[:, :4], axis=0), 'top value', sum(values[:, 1] == 0))


if __name__ == '__main__':
    german, skill = sys.argv[1:]
    stretches = real.real(_full_tracking(german))
    starts = defaultdict(list)
    sample = list(exchanges(stretches, starts))
    sim = list(exchanges(lab.many([(real._run, seed, 180, TEAM, TEAM, {})
                                   for seed in range(5001, 5025)])))
    compare(sample, sim)
    compare(list(exchanges(learning(skill))), sim)
    trials(stretches, starts)
