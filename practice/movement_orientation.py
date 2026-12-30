"""Compare body orientation with a fixed passing opportunity and starting gaze."""
from itertools import product

import numpy as np

from practice import lab, replay
from practice.movement_intent import _lineup, _opportunity
from practice.movement_replay import TEAM


def _replay(seed, depth, mirror, role, sees_all, towards, runner_speed=0.):
    defending = role == 'defender'
    positions = _lineup()
    positions[1:11, 0] += depth
    positions[12:, 0] += depth
    holder, runner, watcher = 6, 8, 14
    ball = positions[holder]
    _, _, pass_values = _opportunity(np.c_[positions, np.zeros_like(positions)], holder, ball)
    pass_value = pass_values[runner]
    if mirror:
        positions[:, 1] = 68-positions[:, 1]
    # The track replay lets a single observer on side 0 move. Rotate the
    # scene for the defender while keeping the runner in the same actual pose.
    if defending:
        positions = np.roll(np.array([105, 68])-positions, 11, axis=0)
        holder, runner, watcher = ((k+11)%22 for k in (holder, runner, watcher))
    observer = {'defender': watcher, 'passer': holder, 'runner': runner}[role]
    ball = positions[holder]

    other = np.r_[positions[11:].ravel(), ball, .11, (holder+11)%22, 0]
    track = np.tile(other, (6, 1)).astype(np.float32)
    mates = np.tile(positions[:11].ravel(), (len(track), 1)).astype(np.float32)
    velocity = np.zeros_like(positions)
    if defending and runner_speed:
        # Positive control for the defending observer. A visible change in
        # running velocity should alter the picture even without a facing cue.
        velocity[runner, 0] = -runner_speed
        track[:, 2*(runner-11)] -= np.arange(len(track))*runner_speed/5
    r = lab.Run(lab.side(**TEAM), lab.side(**TEAM), seed, lab.start(positions.tolist(), tuple(ball), holder),
                keeps=False, sees_all=sees_all)
    r._lib()
    lib = replay.lib()
    lib.pitch_track(r.w, track.ctypes.data, len(track), velocity.ctypes.data, mates.ctypes.data, observer)
    lib.pitch_face.argtypes = [replay.P, replay.C.c_int, replay.D]
    lib.pitch_face(r.w, runner, np.pi if towards == defending else 0.)
    frames, thoughts, _, _ = r.go(.81).told()
    reads = [q for q in thoughts if q.who == observer]
    if not reads or reads[0].holder != holder:
        raise RuntimeError('The first thought did not identify the expected carrier')

    def choices(q):
        o = q.chose
        return q.holder, o.kind, o.who, o.x, o.y, o.pace

    # Use the live thought log. The standard inspector reconstructs from a
    # saved state and does not retain the external replay track.
    decisions = [choices(q) for q in reads]
    locations = [tuple(q.sees) for q in reads]
    first = reads[0].chose
    start_x = positions[observer, 0]
    return pass_value, decisions, locations, first.worth, first.kind == 0 and first.x > start_x+2, (
        frames[2].x[observer]-start_x, frames[-1].x[observer]-start_x
    )


def main():
    print('Toward vs away. Counts are paired; decisions compare action, target and pace.')
    for depth, sees_all, role in product((-22, 0), (True, False), ('defender', 'passer', 'runner')):
        pairs = []
        for seed, mirror in product(range(86201, 86209), (False, True)):
            toward = _replay(seed, depth, mirror, role, sees_all, True)
            away = _replay(seed, depth, mirror, role, sees_all, False)
            if toward[0] != away[0]:
                raise RuntimeError('The starting pass opportunity changed')
            pairs.append((toward, away))
        first = sum(a[1][0] != b[1][0] for a, b in pairs)
        any_choice = sum(a[1] != b[1] for a, b in pairs)
        any_picture = sum(a[2] != b[2] for a, b in pairs)
        first_score = sum(a[3] != b[3] for a, b in pairs)
        forward = [sum(bool(pair[k][4]) for pair in pairs) for k in (0, 1)]
        progress = np.array([a[5] for a, _ in pairs])-np.array([b[5] for _, b in pairs])
        print(f'ball x={53+depth} clear={sees_all} observer={role} n={len(pairs)} '
              f'pass value={pairs[0][0][0]:.5f} first={first} any={any_choice} pictures={any_picture} '
              f'first score={first_score} first forward={forward} '
              f'0.2/0.8s forward difference={progress.mean(0).round(3)}')
    still = _replay(86201, 0, False, 'defender', True, True)
    moving = _replay(86201, 0, False, 'defender', True, True, runner_speed=3.5)
    if still[2] == moving[2]:
        raise RuntimeError('The defending observer did not register the movement control')
    print(f'Movement control changes defender picture, first score={still[3] != moving[3]}, '
          f'chosen action={still[1] != moving[1]}')


if __name__ == '__main__':
    main()
