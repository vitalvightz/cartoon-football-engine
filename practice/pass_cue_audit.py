"""Observe the existing carrier cue before a pass in paired practice scenes."""
from itertools import product

import numpy as np

from practice import lab, replay
from practice.movement_intent import _lineup
from practice.movement_replay import TEAM


def _trial(seed, mirror, facing_forward, interrupted, pressed):
    positions = _lineup()
    if pressed:
        positions[20] = (54.5, 35.5)
    if mirror:
        positions[:, 1] = 68-positions[:, 1]
    carrier, runner, defender, rival = 6, 8, 14, 20
    ball = positions[carrier]
    changes = [lab.change(.18, 'give', rival)] if interrupted else []
    r = lab.Run(lab.side(**TEAM), lab.side(**TEAM), seed, lab.start(positions.tolist(), tuple(ball), carrier),
                changes=changes, keeps=False)
    lib = replay.lib()
    lib.pitch_face.argtypes = [replay.P, replay.C.c_int, replay.D]
    lib.pitch_pass_cue.argtypes = [replay.P, replay.C.c_int, replay.P]
    lib.pitch_pass_cue.restype = replay.C.c_int
    lib.pitch_pass_read.argtypes = [replay.P, replay.C.c_int, replay.P]
    lib.pitch_pass_read.restype = replay.D
    lib.pitch_face(r.w, carrier, 0 if facing_forward else np.pi)
    cue = None
    read = [None, None]
    ends = 1.0
    spell = True
    sample = (replay.D*3)()
    speeds = (replay.D*2)()
    for tick in range(1, 121):
        r.go(tick/120)
        if spell:
            state = lib.pitch_pass_cue(r.w, carrier, sample)
            if state < 0:
                ends = tick/120
                spell = False
            elif state and cue is None:
                cue = tuple(sample)
        if cue is not None:
            for index, who in enumerate((runner, defender)):
                if read[index] is None and lib.pitch_pass_read(r.w, who, speeds) == cue[1]:
                    read[index] = (tick/120, *speeds)
    _, thoughts, events, _ = r.told()
    # Limit release to the original spell, excluding any later regain.
    limit = min(ends, .18) if interrupted else ends
    kicks = [e for e in events if e.who == carrier and e.what == lab.EVENTS.index('kicked') and e.t < limit]
    kick = kicks[0] if kicks else None
    plan = next((q for q in thoughts if q.who == carrier and q.t == np.float32(cue[1])), None) if cue else None
    same_target = bool(plan and kick and kick.kind == 2 and plan.chose.who == kick.to)
    return cue, read, kick, same_target


def main():
    for pressed, facing_forward, interrupted in product((False, True), (True, False), (True, False)):
        rows = [_trial(seed, mirror, facing_forward, interrupted, pressed)
                for seed, mirror in product(range(86301, 86309), (False, True))]
        cues = [r for r in rows if r[0] is not None]
        if not cues:
            print(f'pressed={pressed} forward={facing_forward} interrupted={interrupted}: no initial pass cue in {len(rows)} trials')
            continue
        angles = [r[0][2] for r in cues]
        release_delays = [r[2].t-r[0][0] for r in cues if r[3]]
        before_kick = [
            sum(r[1][k] is not None and (r[2] is None or r[1][k][0] < r[2].t) for r in cues)
            for k in (0, 1)
        ]
        print(f'pressed={pressed} forward={facing_forward} interrupted={interrupted}: cues={len(cues)}/{len(rows)}, '
              f'outside kick angle={sum(a > 1.3 for a in angles)}, '
              f'angle degrees={np.degrees(np.median(angles)):.1f}, same receiver released={len(release_delays)}, '
              f'reads before release or without release={before_kick}, '
              f'cue-to-release s={np.median(release_delays) if release_delays else "—"}')
        if interrupted:
            for k, name in enumerate(('runner', 'defender')):
                recorded = [r[1][k] for r in cues if r[1][k] is not None and r[2] is None]
                if recorded:
                    t, guessed, physical = np.median(recorded, axis=0)
                    print(f'  {name}: read at {t:.3f}s, guessed {3.6*guessed:.1f} km/h, ball {3.6*physical:.1f} km/h')


if __name__ == '__main__':
    main()
