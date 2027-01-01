# Recovering a gap and closing a carrier

[Incident replay and score breakdown](SUPPORT.md) motivated two separate changes. The continuous arm removes the artificial nearest teammate at one nominal gap. The approach arm compares a run and sprint to the same destination, offering the better raw result exactly once before doubt and commitment. Effort, tactical value and the chance of a lapse keep their existing formulas. The combined arm uses both. To reproduce from 81a2f37, apply continuous.patch and/or approach.patch.

| First 64 paired starts | Flags | Travel, m | Reversal, m | Ball gap, m | Threat gap, m |
|---|---:|---:|---:|---:|---:|
| Accepted 110742d | 22 | 13724 | 3222 | 6.94 | 3.91 |
| Support 81a2f37 | 47 | 12976 | 3062 | 7.22 | 3.69 |
| Continuous | 20 | 12925 | 3211 | 7.70 | 3.76 |
| Approach | 39 | 12514 | 2915 | 6.98 | 3.67 |
| Combined | 19 | 13189 | 2907 | 7.07 | 3.83 |

In the 14 full professional replays the case mean of ball distance was 5.40 m accepted, 6.57 continuous, 5.36 combined. The frame mean was 5.27, 5.74, 4.95 m. In 64 FA openings the combined build reduced shots from 44 to 35, all the net gain coming from the 20 m width. The carrier still crossed both defenders in 53 openings on each build. In 36 small games the runner exercise exposed both defenders for 150 of 233 carrier frames against 71 of 125. In moving, unmirrored, CB2 thought CB3 had it at 0.483 and 0.983 s on both builds. CB3 contested a loose ball at 1.475. In the control the attack had passed at 1.442. In combined the carrier beat CB3 at 1.483 and later shot. This divergence includes different attacker decisions.

Combined used 104.0% CPU but [failed one of 65 tests](regression-combined.txt). The nearest defender retained no sprint approach to the receiver at 0.8 s in 48 square passes. The test checks that the sprint remains in the decision menu. It does not require executing it. A time-limited arrival and a controlled dribble are different decisions. Keep receiver arrivals unchanged. Only compare gears before choice against an established carrier. This also limits the change to the condition where we observed the distorted comparison.

## Carrier correction

All [65 tests](regression-carrier.txt) pass. The only revised assertions in test_choice.cc are for our new shared coverage fixture introduced on this branch. It now verifies the observed 11 m vacancy and a positive return incentive beyond 10 m with no teammate available. The original accepted tests are unchanged. [Interleaved timing](cost-carrier.txt) measured 104.3% of 4859ec6. Ordinary matches and replay batches use practice.lab.many with one process pool at a time. Three active workers used 199.4% combined CPU in the 320 batch under a two-core quota. Timing ran separately.

The first 64 starts had 16 flags, 12424 m travel and 3033 m reversal. The 64 FA starts produced 21 regains or tackles, 35 shots and 53 carrier crossings. Over 152 transition shadows the mean path error fell from 7.26 to 6.76 m and reversal from 37.05 to 32.56 m. Over 44 settled shadows the corresponding changes were 7.89 to 7.73 and 32.65 to 30.67 m. In the 14 team replays, case-mean pressure distance deteriorated to 6.17 m and frame mean to 5.42 m. Within 35 m of goal the nearest gap increased from 4.06 to 4.37 m while proximity to the two deepest threats improved from 3.12 to 3.00 m. That trade remains a concern.

## Matched games at 3fa55a4

[Development](paired-carrier.csv) used the original 320 identical starts for each build. [Independent replication](fresh-paired.csv) used 320 new two-minute seed pairs after freezing the correction. In both, the same build plays on both sides. Rates for shots and goals describe the game, so fewer goals do not prove a competitive advantage. Intervals below resample seed pairs. The measurements share builds and are correlated.

| Independent comparison | Accepted | Carrier | Difference, 95% interval |
|---|---:|---:|---:|
| Longitudinal travel, m/CB/live min | 137.28 | 122.21 | −15.07 [−17.98, −12.27] |
| Reversal, m/CB/live min | 30.25 | 29.11 | −1.14 [−2.82, 0.53] |
| CB separation, m | 11.62 | 11.00 | −0.63 [−0.86, −0.39] |
| Gap to two goal-nearest threats, m | 3.99 | 3.73 | −0.26 [−0.31, −0.21] |
| Goal side after three seconds, % | 86.30 | 87.94 | +1.64 [−0.80, 4.07] |
| Pass completion, % | 76.27 | 78.43 | +2.16 [0.80, 3.53] |
| Beaten, per side per 90 live min | 32.72 | 21.32 | −11.41 [−15.64, −7.21] |
| Behind flags, same rate | 8.64 | 7.19 | −1.45 [−3.69, 0.81] |
| Shots, same rate | 53.84 | 49.91 | −3.93 [−9.35, 1.43] |
| Goals, same rate | 9.08 | 7.19 | −1.88 [−4.06, 0.31] |

[All development incidents](line-summary-carrier.csv) fell from 108 to 76. With body beyond and control or subsequent touch they fell from 49 to 36, change −13 [−31, 5]. Confirmed incidents followed by a shot fell from 28 to 18 and those followed by goals from eight to three. Neither stricter comparison establishes superiority. The original 115 confirmed incidents were a recurring failure.

### Where pressure changes

[Independent split](held-summary.csv) uses the existing real.carrier estimate at 5 Hz. The other frames include loose balls, passes, keepers and uncertain control. Together these reproduce all defending frames and total nearest-ball distance to floating point precision. For inferred outfield possession, proximity within 3 m fell from 27.41% to 23.94%. The defending third stayed at 2.84 m mean carrier gap, with 60.80% versus 61.21% within 3 m. Middle-third distance increased by 0.20 m, attacking-third distance by 1.14 m. The opponent spent more time in their own third and less in the other two. On uninterrupted one-second carries, nearest gap fell by 0.63 m versus 0.45 and carrier progress was 2.24 m versus 2.45. Those intervals exclude dispossessions and may involve different nearest defenders. A more distant initial press high up the pitch coexists with effective closing. These results cannot identify which challenges would have been worth attempting.

### The biggest miss

Case 1008 is the worst of 196 paired shadows for CB2, with mean path gap rising from 4.70 to 19.98 m. It is also the largest CB2 divergence when the whole defending team moves. At 0.083 s both builds perceive no holder. In the benchmark, coasting toward (40.75, 47.87) beats running centrally toward (30.66, 36.90) by 0.004603 raw. In the carrier build, the central option saves 0.007423 in positional debt, enough to offset 0.006731 extra effort and 0.000516 worse tactical gain. The central run wins by 0.000175 raw and 0.000225 felt. By 5.68 s the defender still sees no holder and aims for (18.0, 38.3) against a role at (18.3, 49.5). He finishes at y=39.31 while the professional is at 64.8. Restoring the continuous recovery incentive also restored remote credits. This is a reason to examine wide cover, even though 124 of 196 shadow gaps did not worsen. It cannot be fixed by adjusting carrier speed alone.

## Transfer checks

The [128 mixed games](crossover-carrier-summary.csv) swapped sides within each of 64 seeds. The candidate had 6395.0 versus 7032.2 possession-labelled seconds, or 47.6% of the total. The paired deficit was 637.2 s [187.6, 1082.0]. Attacking-third exposure was 1468.4 versus 1419.2 s, shots 117 versus 109, goals 14 versus 12 and attacking line breaks 18 versus 13. Those intervals all include parity. The possession cost recurs across builds. These repeats on the same mixed seeds do not establish its cause.

The [18 additional complete passages](forward.json) exclude the earlier manifests. They are unseen episodes from the same four learning matches. Independent CB shadows changed mean error from 7.65 to 7.53 m but travel from 44.56 to 45.45 m and reversal from 28.61 to 28.77 m. With the whole defending team autonomous the corresponding values improved from 8.01 to 7.61, 45.01 to 41.46 and 29.36 to 26.12 m. Frame-weighted nearest distance to the ball fell from 7.52 to 7.08 m and nearest coverage gap to the two threats from 5.06 to 4.46 m. These averages do not imply every passage improved.

As a post hoc sensitivity check, [wide.py](wide.py) takes all 5 Hz frames where the recorded CB occupies an outer pitch quarter. In 720 development full-team observations, mean path error rose from 10.65 to 12.32 m. Excluding 1008 it still rose from 10.55 to 11.30 m, though mean signed inward drift declined from 7.89 to 7.69. In 1115 additional full-team observations path error fell from 10.29 to 9.95 m and inward drift fell from 7.12 to 6.88. Both brains tend to sit well inside a wide professional. We have not established a recurring increase in inward bias. The individual failure remains material.

## Reproduction

Use the frozen source and paths from the [audit](README.md). Pass the carrier label to review_coaching.py after its directory argument to include both the combined and corrected results. For the additional panel run reserve.py --forward in a clean source job directory or use forward.json directly. Run transfer.py in forward and forward-team modes with each checkout. Run summary.py in shadow and team modes respectively, and wide.py with the two compressed outputs in control then candidate order. IDs above 3000 appear in the second summary group by numbering. These are mixed phases.

For each checkout, from this directory set PYTHONPATH to the selected checkout and run fresh.py fresh-NAME.csv held-NAME.csv. Use control and carrier as NAME. Run paired.py on both fresh tables and fresh_summary.py on both held tables. Run verify_line.py with each checkout on its own fresh table, writing line-fresh-NAME.csv. Pass those files in order to line_summary.py. Repeat on matches-NAME.csv with line-NAME.csv for the development seeds. Every replay checks its own original flag count.

## Independent review decision

[All 181 fresh flags](line-summary-fresh.csv) were replayed. Accepted and candidate totals were 99 and 82. The body was beyond in 53 and 55, respectively. Requiring control or a subsequent touch leaves 29 and 32, difference +3 [−12, 18]. Confirmed flags followed by shots were 16 and 20, followed by goals two and five. None of these differences resolves direction. The development improvement in confirmed breaks did not replicate. A large increase like the one seen in 81a2f37 did not recur either. This is not an equivalence test.

Keep 3fa55a4 as a functioning review candidate on shared-movement. It retains independent duel accounting, a common conditional forecast and support before loss. Lower travel, closer threat coverage and fewer beaten events replicated. Reversal and recovery gains are less certain. Pressure on the carrier in the defensive third held up in the fresh matches. High pressing, possession and the wide failure still need scrutiny. No change to the accepted benchmark, protected sources or release status.
