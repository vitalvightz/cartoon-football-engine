# Paired evaluation

Frozen C++ candidate 1fc2d96 against 110742d. Baseline and candidate each played both sides of 320 full 120-second matches, seeds 9327101 through 9327420. Identical rosters and starting conditions. The existing practice.compare.one excludes the opening 15 seconds, and uses moving-ball and team possession for its live mask. Events exclude the opening but are not additionally masked. Live exposure was 514.16 versus 509.58 minutes. Recovery includes 1,184 versus 1,101 uninterrupted three-second opportunities. These are simulated matches on the practice pitch.

[Per-seed baseline](matches-control.csv) · [Per-seed candidate](matches-localgap.csv) · [Paired estimates](paired.csv)

| Measure | Benchmark | Candidate | Paired change and 95% interval |
|---|---:|---:|---:|
| Longitudinal metres per CB per live minute | 136.93 | 112.59 | −24.34 [−27.17, −21.59] |
| Within-possession reversal metres per CB per live minute | 30.61 | 29.48 | −1.13 [−2.97, +0.70] |
| CB spacing in defence, m | 11.63 | 10.96 | −0.67 [−0.91, −0.43] |
| Nearest outfielder to ball, m | 6.81 | 7.64 | +0.83 [+0.66, +1.00] |
| Nearest outfielder to two goal-nearest opponents, m | 3.94 | 3.61 | −0.33 [−0.39, −0.28] |
| CBs goal side three seconds after loss, % | 83.70 | 89.74 | +6.04 pp [+3.65, +8.42] |
| Behind the defence | 9.45 | 12.80 | +3.35 [+0.66, +6.03] |
| Shots | 54.96 | 42.74 | −12.22 [−17.50, −7.11] |
| Goals | 10.33 | 6.36 | −3.97 [−6.18, −1.69] |

The last three rows are events per team per 90 live minutes, using the repository's normalisation. The raw totals are 108 → 145 behind-line detector flags, 628 → 484 shots and 118 → 72 goals. The established behind measure uses a newly identified carrier behind the deepest outfielder, not a manual tactical verdict on every pass. Reversal only counts movement within live possession spells. Travel includes consecutive live frames across a change of owner. Recovery is the fraction of the two defenders goal side at the endpoint. A nearer player may still be facing the wrong way. Intervals are percentile resampling of 320 paired seeds with 10,000 common draws and no multiplicity correction.

The main movement reduction is clear. A reduction in within-spell reversals in ordinary play is uncertain. A tighter central line and more players goal side coincide with less pressure on the ball and more line breaks. Relative to practice.compare.REAL, both models produce excessive shots and goals. Neither lower scoring in symmetric play nor a shorter path alone establishes better defending.

## What the extra controls found

The [19 validation windows](validation.json) were selected by chronology, without examining model performance, after excluding overlapping discovery phases. In 38 independent shadows the professional travelled 28.65 m longitudinally with 16.64 m of reversal. The accepted model travelled 34.78 m with 19.36 m of reversal. The candidate travelled 31.35 m with 17.58 m of reversal. Mean Euclidean separation over each full passage fell from 6.40 to 5.02 m. This tests new windows in familiar matches. No protected data were opened.

[Adam Dunleavy’s FA exercise](https://www.thefa.com/bootroom/resources/coaching/2v2-attack-vs-defence) starts the attacking pair at halfway. We tested the opening 2v2 wave, without the waiting pair or subsequent rotations, on the normal 105 × 68 m pitch. Two widths and starting depths were selected for sensitivity, not specified by the coach. Six active players including both keepers, same eight seeds and both mirrors. Runs ended on the first handover or at 30 seconds. Of 64 opening attacks per build there were 14 → 15 defensive recoveries or successful tackle events (a tackle may knock the ball loose), 44 → 46 shots, and 53 → 58 attacks in which an opponent with possession got deeper than both outfield defenders. Some players simply lost the foot race. The exercise does not demonstrate better containment.

[Six fixed attacks](frozen.csv) use the repository's three-second causal excerpt from the complete eight-second autonomous control. With the identical ball and attackers and two autonomous CBs, support improved final ball distance in both mirrors, while the moving runner and wide entry deteriorated in both mirrors. The final nearest CB was 3.67 instead of 2.67 m away in runner 0, 3.79 instead of 2.29 m in runner 1. The broad autonomous coaching result includes changed attacking choices as well as defending. No tackle or shot outcome can be inferred from fixed paths.

## Regression and correction

The first candidate passed 64/65 practice tests. In GoesForTheBall.test_he_does_not_back_off_with_a_slow_ball the receiver failed to collect two of the 108 passes (offset 6, lateral 2, starting speed 0, seeds 11 and 14). Replaying seed 11 at .25 s, the receiver forecast first arrival at 3.786 s, next teammate 10.2 s and opposition 5.188 s. Without chasing he estimated .0010 probability of own possession, with chasing .9574. Standing cost 2.9916 units of current positional debt but only .0100 of conditional defensive debt. Projecting the opponent's acquisition across both earlier samples made it profitable to relinquish the ball. The original passer collected it at 4.48 s. The accepted receiver had taken it at 3.72 s.

The follow-up keeps the current support responsibility until the hypothetical loss could have happened. It preserves the tactical anticipation of the loss. This differs from the discarded timed trial, which withheld coverage changes even while already defending. The cause here is a predicted change of possession replacing an existing responsibility before the change could occur. The revised receiver took the pass at 3.73 s. No seed, role, pace or regression threshold was changed.

## Side-swapped diagnostic

In [128 additional two-minute games](crossover.csv) the accepted brain faced the first candidate on each side of 64 starts. The diagnostic uses the prior dual-world and preview-world patches and loads the two native decision functions separately. Same roster, simulation and kickoff, with the first 15 seconds excluded. [Paired totals](crossover-summary.csv) preserve both legs per bootstrap seed. Candidate defenders were beaten on 49 attempts compared with 91 for the accepted side, with 37 vs 42 tackles won. They attempted fewer challenges overall. In attack the candidate had 116 shots and 21 goals against 125 and 25. The shot difference interval was −41 to +23 and goal interval −17 to +8. This cannot distinguish an attacking penalty from ordinary variation. In particular it does not establish that the candidate wins more matches.
