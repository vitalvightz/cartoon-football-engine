# Bounty 5 validation

## Comparison

The independent reviewer found no blocking code issue in 2becc05 versus
Mainn 919d72b. The reviewer checked the equality condition, the separate
race path and the individual price adjustment, and flagged the unexplained
off-band score change in [the original diagnostics](VALUATION.md).
This review covered code and existing evidence. The measured CPU gate and
65 tests apply to exactly that runtime. Subsequent edits concern validation
only. The CPU measurement is cumulative against 4859ec6, not an estimate
of the marginal cost of this change.

The paired run uses 320 identical seed pairs (8655001–8655320) with
level-75 4-3-3 sides and ordinary kick-offs. Each run lasts two minutes.
The only runtime difference is in practice/mind/think.cpp. Each binary
runs separately in the same lab worker pool. Both teams use the version
under test. Counts include both teams, so shots and goals measure overall
match activity and cannot measure an advantage over the other version.

At 10 Hz take each player's latest recorded decision as of the frame.
Count overlap when at least two players on the side without possession
last thought the ball was loose, chose win, and remain at least 15 m
from the ball. Count a frame once regardless of how many players join.
Separate outfield holders from keeper possession. This screen includes
stale intentions and movement already underway before control. It cannot
tell whether two players pressing is a tactical error. The loose-time
control asks whether anyone still intends to pursue in frames without a
holder. Loose frames can include dead balls. See [paired.py](paired.py)
for the exact screen and the existing tackle study's event definitions.

We resample the 320 whole pairs together 10,000 times. Each interval
describes a change in the aggregate over the same match exposure.
Rates use pooled denominators on each draw. These are exploratory
intervals, with no adjustment for multiple comparisons. An interval
including zero is not proof of equivalence.

## Reproduce

From this branch, with an empty output directory, run

```sh
git worktree add --detach /tmp/b5-main 919d72b
D=docs/experiments/pursuit
PYTHONPATH=. python "$D/paired.py" /tmp/b5-main /tmp/b5-pairs
python "$D/analyse_pairs.py" /tmp/b5-pairs
python -m unittest practice.test_practice
python -m practice.compare 4859ec6 . --cost --all
```

## Results over 640 minutes per version

| Measure | Mainn | Candidate | Change | Paired 95% interval |
|---|---:|---:|---:|---:|
| double (s) | 14.50 | 11.50 | -3.00 | -7.10 to +1.00 |
| outfield double (s) | 10.80 | 10.50 | -0.30 | -3.70 to +3.10 |
| distant (s) | 149.10 | 135.70 | -13.40 | -30.30 to +3.50 |
| loose chase (s) | 14773.00 | 14867.40 | +94.40 | -66.80 to +260.70 |
| held (s) | 18275.20 | 18134.60 | -140.60 | -405.90 to +121.80 |
| Matches with overlap | 60.00 | 56.00 | -4.00 | -17.00 to +9.00 |
| Overlap as % of held time | 0.08 | 0.06 | -0.02 | -0.04 to +0.01 |
| Pursuit as % of loose time | 73.41 | 73.36 | -0.04 | -0.85 to +0.81 |
| shots | 615.00 | 589.00 | -26.00 | -63.00 to +11.00 |
| goals | 76.00 | 72.00 | -4.00 | -21.00 to +13.00 |
| passes | 8469.00 | 8469.00 | +0.00 | -86.00 to +85.00 |
| retained | 6806.00 | 6752.00 | -54.00 | -152.00 to +44.00 |
| won | 221.00 | 223.00 | +2.00 | -27.00 to +31.00 |
| beaten | 282.00 | 263.00 | -19.00 | -54.00 to +16.00 |
| beaten followed shot | 63.00 | 69.00 | +6.00 | -11.00 to +23.00 |
| Pass retention (%) | 80.36 | 79.73 | -0.64 | -1.41 to +0.14 |

Every interval includes zero. The overall overlap reduction is mostly
against keeper possession. Outfield overlap changed by only 0.3 seconds.
The adverse directions in pass retention and shots following a beaten
challenger warrant monitoring. No reliable improvement or regression is
established. This supports the narrow consistency correction only.
The [paired rows](pairs.json.gz) preserve the underlying per-match counts.

The unchanged 2becc05 practice runtime passed 65/65 practice tests and
102.1% cumulative CPU against 4859ec6 (110% limit, 96 interleaved starts
per version). The [separate coverage investigation](https://github.com/vitalvightz/cartoon-football-engine/blob/b065d46/docs/experiments/pursuit/COVERAGE.md)
introduces no changes here.

Independent final review verified 640 archived rows, paired exposure, overlap totals, test and CPU results. Passed for the narrow correction.
