"""Check the brain's forecast of nearby movement on full-pitch German tracking."""
from pathlib import Path

import numpy as np

from practice import lab, real, replay


HORIZONS = (.9, 1.6)
TEAM = dict(level=75, formation='4-3-3')


def _samples(folder):
    for game, players, ball, own, opposing, live, _ in replay.matches(folder):
        for side, carriers in enumerate((own, opposing)):
            candidates = []
            for i in np.flatnonzero(real.steady(live & (carriers > 0), 9))[::3]:
                if i < 4 or not 35 <= ball[i, 0] < 70:
                    continue
                if not (live[i-4:i+10].all() and (carriers[i-2:i+10] == carriers[i]).all()):
                    continue
                slots = [replay.eleven(players[:, t], i) for t in (0, 1)]
                if any(k is None for k in slots):
                    continue
                positions = np.concatenate([players[i-4:i+10, t, k] for t, k in enumerate(slots)], axis=1)
                holder = list(slots[side]).index(carriers[i]) + 11*side
                if not np.isfinite(positions).all() or np.linalg.norm(positions[4, holder]-ball[i, :2]) > 1.1:
                    continue
                velocity = _velocity(positions, 4)
                if np.linalg.norm(velocity, axis=1).max() <= 10:
                    candidates.append((game, i, positions, ball[i, :2], holder))
            if candidates:
                for j in np.linspace(0, len(candidates)-1, min(12, len(candidates)), dtype=int):
                    yield candidates[j]


def _velocity(positions, i):
    # Only samples at or before i. A centred difference can see a turn before it happens.
    return (3*positions[i]-4*positions[i-1]+positions[i-2])*(real.HZ/2)


def _picture(i, positions, ball, holder):
    velocity = _velocity(positions, 4)
    labelled = np.c_[positions[4], velocity, np.arange(22)]
    placed, new_holder, _ = replay.placed(labelled, holder, holder)
    order = placed[:, 4].astype(int)
    current = placed[:, :2]
    v = np.ascontiguousarray(placed[:, 2:4], dtype=np.float64)
    observer = 5 if new_holder != 5 else 6

    # Keep the first thought on the same carrier and causal starting velocities.
    # The second row extends the start, never reveals a future tracking frame.
    following = current+v/real.HZ
    carrier = (new_holder+11)%22
    tracks = np.ascontiguousarray([
        [*current[11:].ravel(), *ball, .11, carrier, 0],
        [*following[11:].ravel(), *(ball+v[new_holder]/real.HZ), .11, carrier, 0],
    ], dtype=np.float32)
    mates = np.ascontiguousarray([current[:11].ravel(), following[:11].ravel()], dtype=np.float32)
    r = lab.Run(lab.side(**TEAM), lab.side(**TEAM), 8500001+i, lab.start(current.tolist(), tuple(ball), new_holder), sees_all=True)
    r._lib()
    replay.lib().pitch_track(r.w, tracks.ctypes.data, len(tracks), v.ctypes.data, mates.ctypes.data, observer)
    thought = r.go(.1).inside(observer, 0)
    if thought is None or thought.notes.holder != new_holder:
        return None

    notes = thought.notes
    near = np.linalg.norm(current-ball, axis=1) <= 20
    near[[0, 11, observer, new_holder]] = False
    seen = np.c_[notes.x, notes.y]
    predicted = np.stack([np.asarray(notes.next_x), np.asarray(notes.next_y)], axis=-1).reshape(2, 22, 2)
    accel = (velocity-_velocity(positions, 2))[order]*(real.HZ/2)
    if not np.allclose(tuple(notes.when), HORIZONS, atol=1e-3):
        return None
    return thought.t, positions[:, order], near, seen, predicted, v, accel


def _forecast(game, i, positions, ball, holder):
    picture = _picture(i, positions, ball, holder)
    if picture is None:
        return []
    t, positions, near, seen, predicted, v, accel = picture
    result = []
    for h, dt in enumerate(HORIZONS):
        frame = 4+(dt+t)*real.HZ
        j = int(frame)
        actual = positions[j]+(positions[j+1]-positions[j])*(frame-j)
        # Same four-second slowdown as carries() in sight.hpp.
        damped = seen+v*(4*(-np.expm1(-dt/4)))
        # Short, bounded acceleration is a comparison only, not a fitted model.
        recent = damped+np.clip(accel, -3, 3)*.5*min(dt, .4)**2
        forecasts = (predicted[h], damped, seen+v*dt, seen, recent)
        errors = np.array([np.linalg.norm(f-actual, axis=1) for f in forecasts]).T
        for k in np.flatnonzero(near):
            result.append((game, holder < 11, k < 11, dt, *errors[k]))
    return result


def _full_tracking(folder):
    """Check the learning data source before opening any tracking arrays."""
    folder = Path(folder).resolve()
    paths = sorted(folder.glob('*.npz'))
    if folder.name in {'learn', 'reserved', 'spare'} or not paths:
        raise SystemExit('Use the converted German full-pitch tracking folder.')
    for path in paths:
        with np.load(path) as match:
            if any(name.startswith('seen') for name in match.files):
                raise SystemExit('Broadcast tracking is unsuitable for this forecast check.')
    return folder


def show(folder):
    """Report distance errors for the same observations."""
    folder = _full_tracking(folder)
    jobs = [(_forecast, *sample) for sample in _samples(folder)]
    results = lab.many(jobs)
    rows = np.asarray([row for result in results for row in result])
    if not len(rows):
        raise SystemExit('No usable forecasts in this folder.')
    print(f'{sum(bool(result) for result in results)} of {len(jobs)} starts with usable near-ball forecasts')
    print('observer    target      ahead    n     brain  damped   linear   still  recent')
    for own_ball in (True, False):
        for mate in (True, False):
            for dt in HORIZONS:
                q = rows[(rows[:, 1] == own_ball) & (rows[:, 2] == mate) & (rows[:, 3] == dt)]
                if len(q):
                    observer = 'attacking' if own_ball else 'defending'
                    target = 'teammate' if mate else 'opponent'
                    print(f'{observer:11} {target:11} {dt:4.1f} {len(q):6}'+''.join(f'{v:8.3f}' for v in q[:, 4:].mean(0)))
    print('1.6 s, per-match brain minus linear (m)')
    for game in np.unique(rows[:, 0]):
        q = rows[(rows[:, 0] == game) & (rows[:, 3] == 1.6)]
        attacking = q[q[:, 1] == q[:, 2]]
        defending = q[q[:, 1] != q[:, 2]]
        print(f'match {int(game)+1}: '+', '.join(
            f'{(r[:, 4]-r[:, 6]).mean():+.3f} ({len(r)})' if len(r) else 'no sample'
            for r in (attacking, defending)
        ))
