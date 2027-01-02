"""Replay selected windows with or without the optional diagnostic patch."""
import sys
from math import hypot
from practice import lab


def check(seed, home, away, start, players, holder, baseline):
    frames, thoughts, _, _ = lab.play(lab.side(level=home), lab.side(level=away), 56, seed)
    for player in players:
        choices = [(round(t.t, 3), t.holder, lab.KINDS[t.chose.kind])
                   for t in thoughts if t.who == player and start-.7 < t.t < start+.5]
        distances = [(round(f.t, 2), f.holder, round(hypot(f.x[player]-f.bx, f.y[player]-f.by), 2))
                     for f in frames if start-.11 < f.t < start+.41]
        print(seed, player, choices, distances)
        active = [t for t in thoughts if t.who == player and t.t <= start][-1]
        if baseline:
            assert active.holder == -1 and lab.KINDS[active.chose.kind] == 'win'
            assert distances and all(h == holder for _, h, _ in distances)


if __name__ == '__main__':
    lab.lib()
    baseline = "--baseline" in sys.argv
    lab.many([(check, 502, 65, 85, 54.6, (17, 13), 0, baseline),
              (check, 503, 85, 65, 51.5, (8, 6), 17, baseline)])
