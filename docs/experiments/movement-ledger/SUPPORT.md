# Current support before a possible turnover

The corrected build keeps the existing duty when the team last had possession and the projected opponent contact is later than the sample. During that interval the player can anticipate the danger in tactical value but cannot treat an opponent as already having taken possession when pricing his own position. This correction was motivated by the [slow-ball regression](RUNS.md#regression-and-correction). The native choice checks and all three existing loose-ball tests passed. The serial [CPU comparison](cost-support.txt) measured 102.5% of 4859ec6 across the fixed 96 starts.

| Independent shadow group | Mean path gap, m | Longitudinal travel, m | Reversal, m |
|---|---:|---:|---:|
| Transition accepted | 7.26 | 55.33 | 37.05 |
| Transition corrected | 6.50 | 49.16 | 31.26 |
| Settled accepted | 7.89 | 49.30 | 32.65 |
| Settled corrected | 7.34 | 45.85 | 27.79 |

All 98 development passages were replayed. The six named cases have [separate control, first candidate and corrected traces](results.csv) checked for exact agreement between the native and diagnostic runs. The 14 full-team cases show mixed transfer. Transition CB reversal decreased from 45.26 to 40.38 m. Settled reversal increased from 31.46 to 33.95 m. In #1008 the two individually substituted CBs have path gaps of 18.60 and 10.37 m against 15.88 and 4.70 m. In a full-team replay of the same passage the closest defender's mean distance to the carrier's ball increased from 3.36 to 4.28 m while distance to the two goal-nearest opponents decreased from 4.50 to 4.34 m. The problem of deciding when to move out to meet the ball remains.

## Matched results for 81a2f37

All 65 unchanged practice tests passed with the new native movement checks. All 320 seeds were rerun for the correction against the original saved benchmark. Each side used the same build within a match. These are 320 pairs, not a second independent sample. 514.16 control live minutes and 514.50 candidate live minutes, 1,184 and 1,182 qualifying losses. [Full paired estimates](paired-support.csv) follow [the same definitions](RUNS.md).

| Measure | Accepted | Corrected | Paired change, 95% bootstrap interval |
|---|---:|---:|---:|
| Longitudinal travel, m/CB/live minute | 136.93 | 124.25 | −12.69 [−15.59, −9.81] |
| Reversal, m/CB/live minute | 30.61 | 28.43 | −2.19 [−3.92, −0.45] |
| Defensive CB spacing, m | 11.63 | 10.97 | −0.65 [−0.88, −0.42] |
| Ball distance, nearest outfielder, m | 6.81 | 7.14 | +0.33 [+0.16, +0.50] |
| Two nearest threats' distance to cover, m | 3.94 | 3.69 | −0.25 [−0.30, −0.19] |
| Recovery, % | 83.70 | 85.58 | +1.88 pp [−0.72, +4.54] |
| Line-break detector per team per 90 live minutes | 9.45 | 19.59 | +10.14 [+7.20, +13.09] |
| Shots per team per 90 live minutes | 54.96 | 46.88 | −8.08 [−13.47, −2.78] |
| Goals per team per 90 live minutes | 10.33 | 8.66 | −1.67 [−4.06, +0.70] |

The correction reduces longitudinal travel and within-phase reversal in ordinary matches. Fewer goals are inconclusive. The detector rose from 108 to 224 across the sample. It was higher on 142 seeds and lower on 53. The stronger movement results cannot by themselves establish better defending.

## Independent checks and coaching

In 38 shadows on the 19 additional chronological windows, mean separation from the recorded path improved from 6.40 to 5.80 m. Travel was 34.78 → 35.05 m and reversal 19.36 → 21.35 m. The reversal improvement did not transfer here. This is a recheck of the first candidate's validation windows within familiar source matches. The protected store was never opened.

In full-side source replays, frame-weighted proximity within 35 m of goal improved from 4.055 to 3.964 m for the ball and 3.120 to 2.579 m for the two closest threats (267 source frames). The fixed source cannot react to a tackle. In the FA opening exercise 14/64 were stopped by a regain or tackle in both builds, with 44 → 46 shots, 11 → 10 goals and 53 → 58 attacks where the carrier passed both defenders. The fixed-path excerpt still shows late containment of moving and wide attackers.

[Side-swapped comparison](crossover-support-summary.csv) repeats the two legs on 64 seeds with the corrected brain. The accepted attack recorded 32 behind-line flags against the candidate defence, the candidate attack 18 against the accepted defence. The paired interval for the attacking difference is [−30, +2]. Candidate possession-labelled time fell from 7,135 to 6,292 seconds across the two legs of all seeds (−843 s, interval [−1,318, −366]). The candidate had 119 shots against 105 but scored 17 against 21. Neither shot nor goal difference is decisive. The control comparison in [RUNS](RUNS.md) concerns the first version.

## Why this build is rejected

The detector treats a newly inferred carrier with the ball beyond the deepest outfielder as a penetration. It does not require that player's body to have crossed the line. [Seed 9327254](breach.txt) illustrates both kinds. At 39.6 s the ball was at x=2.1, the forward x=3.7, and the line x=3.49. The ball went out. At 110.6 s the forward was at x=17.6 against a line at 18.05. Both CBs were recovering centrally. CB2 thought his teammate had it, while CB3 was chasing. The attacker took control at 112.32 and shot at 112.57. The keeper saved.

[Replay checks](line-summary.csv) reproduced all 108 accepted flags in 89 matches and 224 corrected flags in 174 matches. The player was physically beyond the last outfielder in 73 → 175 cases. Requiring that plus either actual control at detection or a subsequent touch in the same four-second window leaves 49 → 115, a paired increase of 66 [41, 91]. Even requiring immediate recorded control leaves 33 → 67. Confirmed flags followed by a shot rose from 28 to 57 [change +12 to +46], while confirmed flags followed by goals were 8 → 11 [change −5 to +12]. Windows end on opposition control, stoppage or goal. Counts are per flag, and overlapping flags can share an outcome. This sensitivity analysis was prompted by the adverse seed. It does not replace the original measure.

The possession and penetration costs rule out adoption. The gains in travel, reversal and central proximity are real but insufficient. Reading the defence at a hypothetical contact can change the price of occupying space before that contact, and does not guarantee continuity of coverage while two defenders close. Neither low shot totals nor raw agreement with a recorded player resolves this conflict.

## What actually lost to protection

[Live alternatives](before.csv) cover the five seconds preceding a confirmed break followed by a shot. Across the 54 affected matches, require the nearest actual outfield defender on that side, a perceived ball in his own half, and a perceived opposing holder matching the closest recorded frame. These requirements leave 104 distinct decisions in 27 seeds. They omit loose balls and mistaken beliefs. The study is conditional on failure. It does not estimate general passivity.

In 72 decisions the defender chose neither the offered screen nor direct approach. A different destination can still close the carrier. Of these 72, the better raw approach had a greater tactical gain in 50. Cancelling just the difference in effort would reverse 34 raw comparisons. Cancelling just the position price difference would reverse three. In 11 the approach was already ahead on raw value. These comparisons use the executed winner after gear selection, before adding any subjective choice adjustment to the scores. A live tackle is a different question. In 75 declines its median tactical gain difference was −0.00560 and additional positional cost +0.01390. Just nine had a better tactical gain.

For instance at 110.567 s in 9327338, defender 4 was 6.95 m from the ball. Approaching (26.16, 6.92) scored −0.00698 − 0.00233 − 0.01415 = −0.02346. Going to (21.38, 3.99) scored −0.01322 − 0.00208 − 0.00328 = −0.01858. The sprint cost outweighs the gain. A slower approach gets considered only if the destination already won. This is a reason to test the order of evaluation. It does not establish that the sprint was underpriced or overpriced.

To reproduce, use a separate checkout of 81a2f37 with cstdio and cstdlib included and [probe.inc](probe.inc) inserted immediately before the explanation after gear selection in without_it. Run probe.py with that checkout first on PYTHONPATH and a temporary log directory as its argument. Redirect stdout to a CSV and pass that path to pressure_audit.py for the [full counts](pressure-audit.txt). Each match checks goal, tackle, beaten and offside event totals against the uninstrumented build. The before subset is also directly readable by pressure_audit.py.

## Separating the changes

Use the first 64 paired starts from matches.py. Apply isolate.patch or bounded.patch separately to 110742d. Apply continuous.patch to 81a2f37. The same measurements appear in the respective duel, bounded and continuous 64-match tables.

| Build | Behind flags | Beaten | Shots | CB travel, m |
|---|---:|---:|---:|---:|
| Accepted | 22 | 73 | 123 | 13724 |
| Independent duel outcome | 14 | 40 | 122 | 14340 |
| Independent outcome plus generic vacancy limit | 61 | 61 | 122 | 14322 |
| Shared forecast with limit | 47 | 55 | 105 | 12976 |
| Shared forecast without limit | 20 | 46 | 93 | 12925 |

The same change increased penetration with and without the shared forecast. The limit removes the incentive to recover a formation gap while the closest player remains over 10 m away. Removing it restored sensitivity to recovery distance but also let remote vacancies pull players away from the ball. In the 14 autonomous defences the case-averaged nearest distance increased from 5.40 to 6.57 m. The evidence favours keeping the independent duel outcome and testing pressure jointly with continuous recovery costs. These are development comparisons.
