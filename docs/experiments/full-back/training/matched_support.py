"""Compare the professional and our full-back in the same recorded passages."""
import argparse
from pathlib import Path

from practice import replay
from record import german_spells, record

# Start before reception in every case. In 1039 our player enters just after
# the professional has made his pass, leaving the kicking action out of the test.
CASES = (
    (67,0,12,7,'67 | Keeper plays out, full-back moves up with CB'),
    (75,19,33,7,'75 | Midfielder plays back, full-back opens the flank'),
    (1176,10,24,7,'1176 | Full-back follows from deeper'),
    (1039,21,29,6,'1039 | Wide outlet largely holds'),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('german', type=Path)
    args = parser.parse_args()
    spells = german_spells(args.german)
    clips, references = [], {}
    for index, start, receipt, seconds, title in CASES:
        spell = spells[index]
        slot = 1
        path, thoughts = replay.offer(spell, start, slot, seed=8200001+index, seconds=seconds,
                                      sees_all=False, inspect=lambda run:list(run.told()[1]))
        us, them, ball, holders, _ = (q[start:start+len(path)] for q in spell)
        assert holders[0] != 2 and holders[receipt-start] == 2 and slot not in holders
        start_carry = receipt-start
        end_carry = next((i-1 for i in range(start_carry+1,len(holders)) if holders[i]!=2),
                         len(holders)-1)
        duration = (end_carry-start_carry)/5
        pro = us[:,slot].copy()
        for label, data in [('professional',pro), ('ours',path)]:
            before = data[start_carry]-data[0]
            during = data[end_carry]-data[start_carry]
            depth = data[end_carry,0]-us[end_carry,2,0]
            print(index,label,f'before receipt {before.round(2)} m, during carry {during.round(2)} m '
                              f'in {duration:.1f}s, ends {depth:+.2f} m ahead of CB')
        references[title] = pro
        shown = us.copy()
        shown[:,slot] = path
        clips.append((title,shown,them,ball,slot,thoughts,(),5))
    record(args.output, clips, references=references)


if __name__ == '__main__':
    main()
