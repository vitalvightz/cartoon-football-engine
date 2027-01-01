"""Exercise 1 follow-up. From repo root use PYTHONPATH=. python3 follow_up.py OUTPUT."""
import argparse
import csv
from pathlib import Path

from build_up import FULL_BACK, TEAM, lab, open_pitch, run
from record import practice_clip, record

CENTRE_BACK = 2
# The full-back starts ahead of a compact midfield, with space to support from the left.
RECEIVING_SHAPE = dict(enumerate([
    (6,34), (55,50), (20,42), (19,25), (24,14), (29,40),
    (31,31), (29,19), (36,49), (37,31), (37,18),
]))
LONG_HOLD = dict(seed=89024, seconds=6.1)
MINIMUM_SECONDS = 4
STARTS = (
    ('Longer possession', 46, LONG_HOLD),
    ('Same start, CB opens toward flank', 46, dict(**LONG_HOLD, facing=45)),
    ('Full-back receives in open space', 48, dict(positions=RECEIVING_SHAPE, facing=95, seconds=7.1)),
    ('Centre-back carries forward', 60, dict(positions={1:(29,60), 2:(17,36)}, seconds=5.4)),
)


def write_decisions(writer, name, result):
    frames, thoughts, events, _ = result
    for thought in thoughts:
        if thought.who not in (FULL_BACK, CENTRE_BACK):
            continue
        frame = frames[min(round(thought.t*10), len(frames)-1)]
        for label, option in [('chosen', thought.chose), ('alternative', thought.nearly)]:
            writer.writerow([name, f'{thought.t:.3f}', thought.who, frame.holder, thought.holder,
                             f'{frame.x[thought.who]:.2f}', f'{frame.y[thought.who]:.2f}',
                             label, lab.KINDS[option.kind], option.who, f'{option.x:.2f}',
                             f'{option.y:.2f}', f'{option.worth:.6f}'])


def reception_options(output, result):
    received = next(e for e in result[2] if e.what == 2 and e.who == FULL_BACK)
    pitch = open_pitch(43, CENTRE_BACK, 48, positions=RECEIVING_SHAPE, facing=95).go(6)
    thought = pitch.inside(FULL_BACK, received.t)
    assert thought and thought.notes.holder == FULL_BACK
    with (output/'reception-options.csv').open('w', newline='') as file:
        rows = csv.writer(file, lineterminator='\n')
        rows.writerow('seconds selected action target_slot x y raw_worth'.split())
        for i in range(thought.notes.n):
            q = thought.notes.options[i]
            rows.writerow([f'{thought.t:.3f}', int(i == thought.notes.chosen), lab.KINDS[q.kind],
                           q.who, f'{q.x:.2f}', f'{q.y:.2f}', f'{q.worth:.6f}'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    names = lab.names(formation=TEAM['formation'])
    clips = []
    with (args.output/'follow-up-decisions.csv').open('w', newline='') as decisions, \
         (args.output/'follow-up-events.csv').open('w', newline='') as events:
        rows, ball = csv.writer(decisions, lineterminator='\n'), csv.writer(events, lineterminator='\n')
        rows.writerow('scenario seconds player actual_holder perceived_holder x y option action target_slot target_x target_y worth'.split())
        ball.writerow('scenario seconds event player target_slot action ball_x ball_y target_x target_y'.split())
        for name, back_y, setup in STARTS:
            result, nearest = run(43, CENTRE_BACK, back_y, **setup)
            assert len(result[0]) >= MINIMUM_SECONDS*10
            if setup.get('seed') == LONG_HOLD['seed']:
                release = next(e for e in result[2] if e.what == 1 and e.who == CENTRE_BACK)
                assert release.t >= MINIMUM_SECONDS
            write_decisions(rows, name, result)
            if setup.get('positions') is RECEIVING_SHAPE:
                reception_options(args.output, result)
            for e in result[2]:
                ball.writerow([name, f'{e.t:.3f}', lab.EVENTS[e.what], e.who, e.to,
                               lab.KINDS[e.kind] if e.what == 1 else '', f'{e.x:.2f}', f'{e.y:.2f}',
                               f'{e.tx:.2f}', f'{e.ty:.2f}'])
            words = f'Inspect LB #1 and CB #2. Nearest opponent to LB or ball: {nearest:.1f} m.'
            clips.append((name, words, names, names, result))
    lab.page(args.output/'follow-up.html', clips)
    record(args.output/'follow-up.mp4', (practice_clip(name, result, both=True)
                                         for name, _, _, _, result in clips), setup_seconds=1)


if __name__ == '__main__':
    main()
