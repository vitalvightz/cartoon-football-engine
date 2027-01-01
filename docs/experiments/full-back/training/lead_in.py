"""Record build-up from before the centre-back receives."""
import argparse
from pathlib import Path

from build_up import run
from record import german_spells, practice_clip, record

STARTS = (
    ('Practice | Keeper to midfield, then CB carries', 60, 89024, 6.9,
     {2:(29,43), 6:(26,33)}),
    ('Practice | Keeper to midfield, then CB returns it', 43, 89001, 6.5,
     {2:(30,47), 6:(34,33), 5:(38,49)}),
)
REFERENCES = (
    ('Professional | Moves up as CB advances', 67, 0, 12, 1),
    ('Professional | Starts deeper and follows play', 1176, 10, 24, 1),
    ('Professional | Passes to CB, then holds wide', 1039, 15, 29, 1),
)


def clips(folder):
    for title, winger, seed, seconds, positions in STARTS:
        result, nearest = run(winger, 0, 49, seed=seed, seconds=seconds, positions=positions)
        frames, _, events, _ = result
        assert frames[0].holder == 0
        receipt = next(e.t for e in events if e.who == 2 and e.what == 2)
        print(f'{title} | CB receives at {receipt:.2f}s | closest opponent {nearest:.1f}m')
        yield practice_clip(title, result, both=True)
    spells = german_spells(folder)
    for title, index, start, receipt, fb in REFERENCES:
        ours, theirs, ball, holders, _ = spells[index]
        assert 0 <= holders[start] != 2 and holders[receipt] == 2
        segment = slice(start, min(receipt+24, len(ball)))
        assert len(ball[segment]) >= 20
        yield title, ours[segment], theirs[segment], ball[segment], fb, (), (), 5


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('german', type=Path)
    args = parser.parse_args()
    record(args.output, clips(args.german))
