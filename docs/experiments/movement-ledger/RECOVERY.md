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
