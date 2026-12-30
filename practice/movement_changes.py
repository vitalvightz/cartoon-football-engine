"""Compare movement cues before inferred passes and turnovers on full-pitch tracking."""
import numpy as np

from practice import lab, real, replay
from practice.movement_replay import HORIZONS, _full_tracking, _picture, _velocity


KINDS = ('held', 'pass', 'turnover')
AREAS = ('deep', 'middle')
MODELS = ('brain', 'linear attack', 'recent change', 'brain + recent')


def _starts(own, opposing, ball, live, theirs):
    """The observation precedes the old carrier's last controlled frame by .4 s."""
    carrier = np.where(own >= 0, own, np.where(opposing >= 0, opposing+20, -1))
    touches = np.flatnonzero(carrier >= 0)
    for last, following in zip(touches, touches[1:]):
        if not (0 < own[last] and carrier[following] != own[last] and following-last <= 7):
            continue
        i = last-2
        if i < 4 or last+1 >= len(theirs) or not (own[i-2:last+1] == own[last]).all():
            continue
        end = max(following, i+9)
        if end >= len(live) or not live[i-4:end+1].all():
            continue
        if 0 < own[following] and not theirs[i:following+1].any():
            if np.linalg.norm(ball[following, :2]-ball[last, :2]) >= 4:
                yield i, 'pass'
        elif opposing[following] > 0 and theirs[following] and not theirs[i:last+1].any():
            yield i, 'turnover'
    held = real.steady(live & (own > 0), 9)
    for i in np.flatnonzero(held)[::5]:
        if i >= 4 and live[i-4:i].all() and (own[i-2:i+10] == own[i]).all():
            yield i, 'held'


def _samples(folder):
    for game, players, ball, own, opposing, live, theirs in replay.matches(folder):
        groups = {(kind, area): [] for kind in KINDS for area in AREAS}
        for i, kind in _starts(own, opposing, ball, live, theirs):
            x, y = ball[i, :2]
            if not (15 <= x < 70 and 7 <= y <= 61):
                continue
            slots = [replay.eleven(players[:, t], i) for t in (0, 1)]
            if any(k is None for k in slots):
                continue
            positions = np.concatenate([players[i-4:i+10, t, k] for t, k in enumerate(slots)], axis=1)
            holder = list(slots[0]).index(own[i])
            if (not np.isfinite(positions).all() or np.linalg.norm(positions[4, holder]-ball[i, :2]) > 1.1
                    or np.linalg.norm(_velocity(positions, 4), axis=1).max() > 10):
                continue
            area = 'deep' if x < 35 else 'middle'
            groups[kind, area].append((game, i, positions, ball[i, :2], holder))
        for (kind, area), group in groups.items():
            if group:
                for j in np.linspace(0, len(group)-1, min(16, len(group)), dtype=int):
                    yield kind, area, *group[j]


def _nearest(positions, probes, nearby):
    """Player identity and side for each space, among candidates known at the start."""
    distances = np.linalg.norm(positions[nearby, None, :]-probes[None, :, :], axis=-1)
    return nearby[distances.argmin(axis=0)]


def _compare(kind, area, game, i, positions, ball, holder):
    picture = _picture(i, positions, ball, holder)
    if picture is None:
        return []
    t, positions, near, seen, predicted, velocity, accel = picture
    nearby = np.flatnonzero(near)
    if not ((nearby < 11).any() and (nearby >= 11).any()):
        return []
    probes = ball+np.array([[8, -7], [8, 0], [8, 7]])
    initially_nearest = _nearest(seen, probes, nearby)
    result = []
    for h, dt in enumerate(HORIZONS):
        frame = 4+(t+dt)*real.HZ
        j = int(frame)
        actual = positions[j]+(positions[j+1]-positions[j])*(frame-j)
        linear = predicted[h].copy()
        linear[:11] = seen[:11]+velocity[:11]*dt
        damped = seen+velocity*(4*(-np.expm1(-dt/4)))
        correction = np.clip(accel, -3, 3)*.5*min(dt, .4)**2
        recent = damped+correction
        observed = _nearest(actual, probes, nearby)
        changed = (initially_nearest < 11) != (observed < 11)
        scores = []
        for guess in (predicted[h], linear, recent, predicted[h]+correction):
            expected = _nearest(guess, probes, nearby)
            expects_change = (initially_nearest < 11) != (expected < 11)
            scores.append((
                np.linalg.norm((guess-actual)[nearby], axis=1).mean(),
                np.count_nonzero(expected == observed),
                np.count_nonzero(~expects_change & changed),
                np.count_nonzero(expects_change & ~changed),
            ))
        result.append((kind, area, game, dt, changed.sum(), scores))
    return result


def show(folder):
    folder = _full_tracking(folder)
    jobs = [(_compare, *sample) for sample in _samples(folder)]
    results = lab.many(jobs)
    rows = [row for result in results for row in result]
    if not rows:
        raise SystemExit('No usable before-change forecasts in this folder.')
    print(f'{sum(bool(result) for result in results)} of {len(jobs)} starts usable')
    print('Each model: position error (m) / nearest player correct (%) / side changes missed / false alarms')
    for dt in HORIZONS:
        for kind in KINDS:
            for area in AREAS:
                group = [r for r in rows if (r[0], r[1], r[3]) == (kind, area, dt)]
                if not group:
                    continue
                m = np.array([r[5] for r in group])
                totals = m.sum(0)
                info = []
                for k, name in enumerate(MODELS):
                    error = m[:, k, 0].mean()
                    correct = 100*totals[k, 1]/(3*len(group))
                    missed, false = totals[k, 2:].astype(int)
                    info.append(f'{name} {error:.3f}/{correct:.1f}/{missed}/{false}')
                print(f'{dt:.1f}s {kind:8} {area:6} n={len(group):3} changes={sum(r[4] for r in group):3}  '+ '  '.join(info))
    print('Per-match position error differences from brain (linear attack, recent change, brain + recent)')
    for dt in HORIZONS:
        for kind in KINDS:
            matches = []
            for game in sorted({r[2] for r in rows}):
                m = np.array([r[5] for r in rows if (r[0], r[2], r[3]) == (kind, game, dt)])
                if len(m):
                    d = (m[:, 1:, 0]-m[:, :1, 0]).mean(0)
                    matches.append(f'{game+1}({len(m)}): '+ '/'.join(f'{v:+.3f}' for v in d))
            print(f'{dt:.1f}s {kind:8} '+ '  '.join(matches))
