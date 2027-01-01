"""Small parallel review of Exercise 1. Run from the repo root with PYTHONPATH=."""
import argparse
import csv
from pathlib import Path

from build_up import FULL_BACK, SECONDS, lab, run
from record import practice_clip, record

SEEDS = (89001, 89010, 89024)
STARTS = ((25,46), (15,43), (25,41))
WINGER_Y = (43,60)
REPRESENTATIVES = (
    ('Already available: holds a deeper outlet', (89024,25,46,43)),
    ('Starts behind CB: moves out before the pass', (89010,15,43,43)),
    ('Same deep start: winger already wide', (89010,15,43,60)),
    ('Meets the ball, carries and feeds the striker', (89001,25,41,43)),
)


def run_start(seed, x, y, winger_y):
    return run(winger_y, 2, y, positions={FULL_BACK:(x,y)}, seed=seed)


def observe(seed, x, y, winger_y):
    try:
        (frames, thoughts, events, _), distance = run_start(seed, x, y, winger_y)
    except AssertionError as exc:
        if not str(exc).startswith('Away player enters the exercise area:'):
            raise
        return [seed, x, y, winger_y, str(exc)]
    kick = next((e for e in events if e.what == 1 and e.who == 2), None)
    receive = next((e for e in events if e.what == 2 and e.who == FULL_BACK), None)
    next_pass = next((e for e in events if e.what == 1 and e.who == FULL_BACK), None)
    end = kick.t if kick is not None else SECONDS
    frame = next(f for f in reversed(frames) if f.t <= end)
    first = next(t for t in thoughts if t.who == FULL_BACK)
    return [seed, x, y, winger_y, 'complete', f'{distance:.1f}',
            f'{kick.t:.3f}' if kick else '', kick.to if kick else '',
            f'{frame.x[FULL_BACK]-x:.2f}', f'{frame.y[FULL_BACK]-y:.2f}',
            f'{first.chose.x:.2f}', f'{first.chose.y:.2f}',
            f'{first.chose.gain-first.stay.gain:.6f}',
            f'{first.chose.price-first.stay.price:.6f}',
            f'{receive.t:.3f}' if receive else '', f'{next_pass.t:.3f}' if next_pass else '',
            next_pass.to if next_pass else '']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    lab.lib()
    rows = lab.many([(observe, seed, x, y, winger)
                     for seed in SEEDS for x,y in STARTS for winger in WINGER_Y])
    with (args.output/'review-starts.csv').open('w', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(('seed x y winger_y result closest_opponent_m cb_release_s cb_target '
                         'lb_dx_before_release lb_dy_before_release first_target_x first_target_y '
                         'first_gain_vs_hold first_price_vs_hold lb_receives_s lb_kicks_s lb_target').split())
        writer.writerows(rows)
    record(args.output/'review.mp4',
           (practice_clip(title, run_start(*setup)[0], both=True) for title, setup in REPRESENTATIVES),
           setup_seconds=1)


if __name__ == '__main__':
    main()
