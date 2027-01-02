# Bounty #3 — Shooting under goalkeeper-position uncertainty

**Accepted judgement correction, not proven match-performance improvement.** PR [#185](https://github.com/vitalvightz/cartoon-football-engine/pull/185); exact baseline `cf9de37` includes #183/#184. Owner approved retention and merge. No physical, perception, tactical preference, attribute or protected-data changes.

## Fault and correction

`shot_at` previously ignored `Scene.unsure`: changing only goalkeeper variance left every shot value and aim unchanged. Time since last clear observation is not uncertainty: peripheral updates can improve positional confidence. Reuse the existing per-axis variance and shot protection kernel; compute expected protection for each of the four existing aim lanes before selecting an aim. Numerical integration uses normal interval mass and two-point quadrature, not a new football weight. Zero variance and absent keeper preserve the original path.

A scoped `Moment` memo reuses four keeper-only lane factors only for identical ball x/y, keeper x/y and variance. Other defenders, pressure and finishing are recalculated normally. No global cache or stale perception. Native tests verify changed ball/keeper/variance, outfield moves and Undo.

## Acceptance evidence

| Gate | Result |
|---|---|
| Numerical approximation | 1,260 native cases: coverage MAE 0.001353, max 0.013546 against two-axis integration; no nonfinite values. At 4m SD central keeper shot value .03939→.06178, displaced .09427→.08185. |
| Professional learning | 32 full shadow passages (21 players and ball recorded) + 32 live reception starts. In 207 same-state shadow thoughts, 113 common shot offers: 46 gain increases, 67 decreases. |
| Protection forecast | 107 fixed-aim thoughts across 26 passages: MAE .26021→.23191, RMSE .36053→.31019 versus kernel at actual recorded keeper release position; 69 improved, 38 worsened. This is a hindsight diagnostic, not calibrated scoring probability. |
| Ordinary paired matches | 320 fresh identical-seed 120s games (8621001–8621320, rating75/4-3-3): shots 696→635, goals 67→60, retention 80.30→80.25%, tackles won 195→209, missed 228→258. No proven match improvement. |
| Cache exactness | All 20 full match defined-field digests, 64 professional trajectories, 1,249 complete menus and all 320 per-seed summaries identical before/after memoization. |
| Regression | Both candidate variants 65/65. [Sandbox CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/53253883532): 65/65 and browser/WASM. [Engine CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/53253883446): 13 other jobs passed; detailed 697-test suite eight failures/eight errors/seven expected failures match exact baseline, zero new/changed. |
| Cumulative CPU | Same session 96×25s/version, fixed `4859ec6` reference 66.193214s; Mainn 69.823472s (105.4843%); uncached 72.895922s (110.1260%, fails); cached 70.575878s (106.6210%, passes). 3.182% **whole thinking CPU** saving vs uncached, not 90%; 3.379 percentage points headroom. |

## Limitations and follow-up

Missed-tackle→opposition-shot associations increased 54→76; bootstrap interval for difference [-1,45]. Six selected adverse associations comprised four shots, no goals; all six actual missed challengers also chose tackle in the identical baseline states. Not proof every added association is harmless. Seed 8621270 shows two distant defenders falsely believing a controlled ball is loose and pursuing rather than covering; investigate separately if recurrent true exposure is attributable to that belief. Do not tune tackle/shot counts. High uncertainty near pitch boundaries and keeper-specific distribution remain uncalibrated; unbounded Gaussian is a numerical reference, not a claim about human beliefs.

## Reproduce or inspect detailed evidence

The original complete evidence is preserved in immutable [validated checkpoint `b215fe2`](https://github.com/vitalvightz/cartoon-football-engine/tree/b215fe2481bbb7f6dcbbc2000c21ee227390fdb4/docs/experiments/shooting-uncertainty-bounty/). Read only the relevant historical section when needed: [initial fault, rejected approximations and acceptance criteria](https://github.com/vitalvightz/cartoon-football-engine/blob/b215fe2481bbb7f6dcbbc2000c21ee227390fdb4/docs/experiments/shooting-uncertainty-bounty/README.md), [candidate derivation](https://github.com/vitalvightz/cartoon-football-engine/blob/b215fe2481bbb7f6dcbbc2000c21ee227390fdb4/docs/experiments/shooting-uncertainty-bounty/CANDIDATE.md), [full professional/ordinary passage analysis, examples and limitations](https://github.com/vitalvightz/cartoon-football-engine/blob/b215fe2481bbb7f6dcbbc2000c21ee227390fdb4/docs/experiments/shooting-uncertainty-bounty/FOOTBALL.md), [profiling and exact reuse](https://github.com/vitalvightz/cartoon-football-engine/blob/b215fe2481bbb7f6dcbbc2000c21ee227390fdb4/docs/experiments/shooting-uncertainty-bounty/CACHE.md). Raw console logs are archived there; structured results, inputs and reproduction scripts remain here. Start with `bounty3_expectation.py`, `bounty3_two_axis.py`, native probes, and the paired match/replay/parity scripts as relevant. Twelve complete ordinary replay recordings and twelve direct/alternate trace streams are retained in the owner's Library by seed/variant. No protected learning data included.
