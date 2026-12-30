"""Replay identical visible preparation with different hidden pass aims."""
from itertools import product

import numpy as np

from practice import lab, replay
from practice.movement_intent import _lineup
from practice.movement_replay import TEAM


RELEASE = 72  # the ball first moves at .6 s
EVIDENCE = 24  # the carrier turns at .2 s
END = 144


def trial(seed, mirror, defender, private, outcome, *, marker=3):
    positions = _lineup()
    ball = positions[6].copy()
    carrier, observer = 6, 8
    sign = -1 if mirror else 1
    if mirror:
        positions[:, 1] = 68-positions[:, 1]
        ball[1] = 68-ball[1]
    if defender:
        positions = np.roll(np.array([105, 68])-positions, 11, axis=0)
        ball = np.array([105, 68])-ball
        carrier, observer = 17, marker
    direction = -1 if defender else 1
    history = np.tile(np.r_[positions[11:].ravel(), ball, .11, (carrier+11)%22, 0], (8, 1))
    if outcome:
        history[3:, 25] = -1
        history[3, 26] = 1
        history[3:, 22:24] += np.arange(5)[:, None]*np.array([1.8*direction, 1.2*sign*direction*outcome])
    track = np.ascontiguousarray(history, dtype=np.float32)
    mates = np.tile(positions[:11].ravel(), (len(track), 1)).astype(np.float32)
    velocity = np.zeros_like(positions)
    r = lab.Run(lab.side(**TEAM), lab.side(**TEAM), seed, lab.start(positions.tolist(), tuple(ball), carrier),
                keeps=False)
    r._lib()
    lib = replay.lib()
    lib.pitch_track(r.w, track.ctypes.data, len(track), velocity.ctypes.data, mates.ctypes.data, observer)
    lib.pitch_face.argtypes = [replay.P, replay.C.c_int, replay.D]
    lib.pitch_face.restype = None
    lib.pitch_private_pass.argtypes = [replay.P, replay.C.c_int, replay.D, replay.D]
    lib.pitch_private_pass.restype = None
    lib.pitch_ball_picture.argtypes = [replay.P, replay.C.c_int, replay.P]
    if not defender:
        lib.pitch_face(r.w, carrier, 0.)
    lib.pitch_ball_picture.restype = None
    out = (replay.F*2)()
    forecast = []
    for tick in range(1, END+1):
        r.go(tick/120)
        if tick == 6:
            # The target is local to the carrier. It does not drive this replay's tracks.
            x, y = (np.array([105, 68])-ball) if defender else ball
            lib.pitch_private_pass(r.w, carrier, x+12, y+private*sign*10)
        if tick == EVIDENCE:
            lib.pitch_face(r.w, carrier, np.arctan2(sign*direction, direction))
        lib.pitch_ball_picture(r.w, observer, out)
        forecast.append((out[0], out[1]*sign*direction))

    frames, thoughts, _, _ = r.told()
    actions = [(q.t, q.chose.kind, q.chose.who, q.chose.x, (q.chose.y-ball[1])*sign*direction, q.chose.pace)
               for q in thoughts if q.who == observer]
    path = [(f.t, f.x[observer], f.y[observer]) for f in frames]
    return forecast, actions, path


def main():
    for defender, outcome in product((False, True), (1, 0, -1)):
        pairs = [(trial(seed, mirror, defender, 1, outcome), trial(seed, mirror, defender, -1, outcome))
                 for seed, mirror in product(range(86401, 86409), (False, True))]
        different = sum(a != b for a, b in pairs)
        # A 3 km/h lateral component is a reporting cutoff, not a decision gate.
        early = [sum(any(v*outcome_value > 3/3.6 for _, v in a[0][:RELEASE])
                     for a, _ in pairs) for outcome_value in (1, -1)]
        commits = sum(any(t < RELEASE/120 and kind == 1 for t, kind, *_ in a[1]) for a, _ in pairs)
        movement = sum([q for q in a[2] if q[0] < RELEASE/120] != [q for q in b[2] if q[0] < RELEASE/120]
                       for a, b in pairs)
        reads = [next(((i+1-RELEASE)/120 for i, (_, v) in enumerate(a[0]) if i >= RELEASE and v*outcome > 3/3.6), None)
                 for a, _ in pairs] if outcome else []
        observed = [t for t in reads if t is not None]
        delay = f'{np.median(observed):.3f}s' if observed else '—'
        directed = sum(any(t >= RELEASE/120 and kind == 1 and dy*outcome > 0
                           for t, kind, _, _, dy, _ in a[1]) for a, _ in pairs) if outcome else 0
        print(f'defender={defender} outcome={outcome:+d} n={len(pairs)} hidden target changes={different} '
              f'early toward/away={early} early pursuit={commits} hidden target changes early movement={movement} '
              f'read actual direction={len(observed)} median delay={delay} later pursuit down actual lane={directed}')


if __name__ == '__main__':
    main()
