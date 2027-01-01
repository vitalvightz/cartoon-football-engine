"""Exercise 1. Run from the repo root with PYTHONPATH=. and an output directory."""
import argparse
import csv
import ctypes as C
import math
from pathlib import Path

from practice import lab

TEAM = dict(formation='4-3-3', level=75, keeping=75)
HOME = [(6,34), (25,48), (19,43), (19,25), (25,14), (33,49),
        (35,33), (33,19), (46,43), (47,34), (46,12)]
FULL_BACK = 1
SEED = 89001
SECONDS = 5.3
CASES = (
    ('Open flank', 43, 2, 48),
    ('Winger starts wide', 60, 2, 48),
    ('Ball starts across the back line', 43, 3, 48),
    ('Full-back starts narrow', 43, 2, 40),
)


def open_pitch(winger_y, holder, back_y, *, positions=None, seed=SEED, facing=None):
    home = HOME.copy()
    home[FULL_BACK] = (home[FULL_BACK][0], back_y)
    home[8] = (home[8][0], winger_y)
    home = [positions.get(i, entry) for i, entry in enumerate(home)] if positions else home
    # Keep slot 12 well outside the working area. Off commands are setup only.
    away = [(102,34)] + [(104,2)] + [(104,4+6*j) for j in range(9)]
    changes = [lab.change(0, 'off', j) for j in range(lab.SIDE, lab.ALL) if j != 12]
    side = lab.side(**TEAM)
    pitch = lab.Run(side, lab.side(plan='counter', **TEAM), seed, lab.start(home+away, home[holder], holder),
                    changes=changes, sees_all=False)
    if facing is not None:
        # Existing replay entry point. Initial orientation only.
        lib = lab.lib()
        lib.pitch_face.argtypes = [C.c_void_p, C.c_int, C.c_double]
        lib.pitch_face.restype = None
        lib.pitch_face(pitch.w, holder, math.radians(facing))
    return pitch


def run(winger_y, holder, back_y, *, seconds=SECONDS, **setup):
    recording = open_pitch(winger_y, holder, back_y, **setup).go(seconds).told()
    frames, thoughts, events, _ = recording
    assert all(sum(frame.x[j] >= 0 for j in range(lab.SIDE, lab.ALL)) == 1 for frame in frames)
    assert not any(event.who >= lab.SIDE for event in events)
    nearest = min(min(math.hypot(f.x[12]-f.bx, f.y[12]-f.by),
                      math.hypot(f.x[12]-f.x[FULL_BACK], f.y[12]-f.y[FULL_BACK])) for f in frames)
    assert nearest > 20, f'Away player enters the exercise area: {nearest:.1f} m'
    return recording, nearest


def report(writer, event_writer, title, recording):
    frames, thoughts, events, _ = recording
    for thought in thoughts:
        if thought.who != FULL_BACK:
            continue
        frame = frames[min(round(thought.t*10), len(frames)-1)]
        for label, option in [('chosen', thought.chose), ('alternative', thought.nearly),
                              ('hold', thought.stay)]:
            if thought.holder == FULL_BACK and label == 'hold':
                continue
            writer.writerow([title, f'{thought.t:.3f}', frame.holder, thought.holder,
                             f'{frame.x[FULL_BACK]:.2f}', f'{frame.y[FULL_BACK]:.2f}',
                             label, lab.KINDS[option.kind], option.who,
                             f'{option.x:.2f}', f'{option.y:.2f}', f'{option.pace:.3f}',
                             *(f'{v:.6f}' for v in (option.gain, option.price, option.effort, option.worth))])
    for e in events:
        event_writer.writerow([title, f'{e.t:.3f}', lab.EVENTS[e.what], e.who, e.to,
                               lab.KINDS[e.kind] if e.what == 1 else '',
                               f'{e.x:.2f}', f'{e.y:.2f}', f'{e.tx:.2f}', f'{e.ty:.2f}'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    names = lab.names(formation=TEAM['formation'])
    runs = []
    with (args.output/'decisions.csv').open('w', newline='') as choices,          (args.output/'events.csv').open('w', newline='') as events:
        writer, event_writer = csv.writer(choices), csv.writer(events)
        writer.writerow('scenario seconds actual_holder perceived_holder lb_x lb_y option action target_slot target_x target_y pace gain price effort worth'.split())
        event_writer.writerow('scenario seconds event player target_slot action ball_x ball_y target_x target_y'.split())
        for title, winger_y, holder, back_y in CASES:
            recording, nearest = run(winger_y, holder, back_y)
            words = (f'Watch LB (1). Starts with CB ({holder}) in possession. '
                     f'Closest away-player distance to the ball or LB in this clip: {nearest:.1f} m. '
                     'Click the LB to inspect recorded thoughts.')
            report(writer, event_writer, title, recording)
            runs.append((title, words, names, names, recording))
            print(title, f'{nearest:.1f} m')
    lab.page(args.output/'exercise-1.html', runs)


if __name__ == '__main__':
    main()
