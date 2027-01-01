# Phase 1A locomotion validation

For movement claims spanning a football passage use the [full-passage analysis and recording protocol](FULL_PASSAGE_ANALYSIS.md), with actual raw 240 Hz time/physical outcomes and visual-only rendering kept distinct. This does not resume paused work or replace independent physical tests.

**Paused pending Unreal/Chaos evaluation.** The detailed experimental branch compared the rated movement integrator with the connected-body path (off in ordinary matches); it does not certify continuous match physics. Follow the [master roadmap](MASTER_ROADMAP.md#current-development-state) before doing any work.

## Where Phase 1A stands

The last archived sandbox snapshot below is a **dated experimental comparison**, not a fresh measurement of current Mainn.
Sandbox benchmarks, one run each, `Mainn` before this branch against now:

| Benchmark | Before | Now | Wanted |
|---|---:|---:|---:|
| 5 m gate, professional (s) | 1.196 | 1.161 | .98-1.06, missed |
| 5 m gate, recreational (s) | 1.370 | 1.268 | 1.01-1.18, missed |
| 10 m gate (s) | 1.807 | 1.785 | 1.67-1.78, missed by 5 ms |
| 20 m gate (s) | 3.008 | 2.985 | 2.93-3.06 |
| 20 m from first movement (s) | 3.674 | 3.527 | 3.30-3.52, missed by 7 ms |
| Stopping distance (m) | 8.58 | 7.70 | 3.6-6.2, missed |
| Braking (m/s2) | 4.50 | 4.47 | 4.63-5.57, missed |
| 45 degree cut, lowest speed (km/h) | 22.23 | 22.74 | 13.5-22.5, now missed |
| 90 degree cut, lowest speed (km/h) | 16.23 | 16.72 | 8.5-16.5, now missed |
| 505 (s) | 4.176, wrong protocol | 2.736 | 2.16-2.48, missed |

The two cuts are not weaker. Over eight cut points the runner arrives .2 km/h faster
(23.7 against 23.5) and its lowest speed is .2 km/h higher.

The match tests, full and bounded, pass before and after in the same 14 s.

The gated 5 m split, sandbox braking and turning round remain open. The detailed body is not resumed here. See [current benchmarks](BENCHMARKS.md), [known failures](KNOWN_TEST_FAILURES.md) and [Phase 1 gate](MASTER_ROADMAP.md#phase-1--physical-foundations).

## Find the experiment

- [Initial controlled comparison, research limits, regression/visual checks and expanded native sweep](history/locomotion/INITIAL_SWEEP.md)
- [Propulsive landing, traction, braking and energy follow-ups](history/locomotion/TRACTION_AND_BRAKING.md)
- [Acceleration transitions, braking contact and first-step/video checks](history/locomotion/ACCELERATION_TRANSITIONS.md)
- [Pressure/swing and independent coordination; withdrawal of landing force cap](history/locomotion/COORDINATION_AND_FORCE_CAP.md)
- [Standing starts, braking foot, 505, heel recovery, turns and jockeying](history/locomotion/START_BRAKE_AND_TURN.md)
- [Falls, failing tests, gait spread and final measured checkpoint](history/locomotion/FALLS_REGRESSIONS_AND_FINAL_STATUS.md)

All original scene configurations, samples, limits, results, failed approaches and caveats remain in the [locomotion archive](history/locomotion/README.md). Only run the relevant existing benchmark after approval.

<details>
<summary>Previous section links (historical references)</summary>

- <a id="controlled-comparison"></a>[Controlled comparison](history/locomotion/INITIAL_SWEEP.md#controlled-comparison)
- <a id="findings-and-repair"></a>[Findings and repair](history/locomotion/INITIAL_SWEEP.md#findings-and-repair)
- <a id="research-checks-and-limits"></a>[Research checks and limits](history/locomotion/INITIAL_SWEEP.md#research-checks-and-limits)
- <a id="regression-and-visual-checks"></a>[Regression and visual checks](history/locomotion/INITIAL_SWEEP.md#regression-and-visual-checks)
- <a id="expanded-native-combination-sweep"></a>[Expanded native combination sweep](history/locomotion/INITIAL_SWEEP.md#expanded-native-combination-sweep)
- <a id="follow-up-from-2f3975f"></a>[Follow-up from `2f3975f`](history/locomotion/TRACTION_AND_BRAKING.md#follow-up-from-2f3975f)
- <a id="propulsive-landing-force"></a>[Propulsive landing force](history/locomotion/TRACTION_AND_BRAKING.md#propulsive-landing-force)
- <a id="traction-and-braking"></a>[Traction and braking](history/locomotion/TRACTION_AND_BRAKING.md#traction-and-braking)
- <a id="sprint-targets"></a>[Sprint targets](history/locomotion/TRACTION_AND_BRAKING.md#sprint-targets)
- <a id="accepted-revision-validation"></a>[Accepted revision validation](history/locomotion/TRACTION_AND_BRAKING.md#accepted-revision-validation)
- <a id="traction-braking-and-energy-follow-up-from-57c8b20"></a>[Traction, braking and energy follow-up from `57c8b20`](history/locomotion/TRACTION_AND_BRAKING.md#traction-braking-and-energy-follow-up-from-57c8b20)
- <a id="slip-and-braking"></a>[Slip and braking](history/locomotion/TRACTION_AND_BRAKING.md#slip-and-braking)
- <a id="sprint-starts-and-support"></a>[Sprint starts and support](history/locomotion/TRACTION_AND_BRAKING.md#sprint-starts-and-support)
- <a id="final-matrix-and-remaining-limits"></a>[Final matrix and remaining limits](history/locomotion/TRACTION_AND_BRAKING.md#final-matrix-and-remaining-limits)
- <a id="acceleration-transitions-and-braking-contact-from-1ca2b5c"></a>[Acceleration transitions and braking contact from `1ca2b5c`](history/locomotion/ACCELERATION_TRANSITIONS.md#acceleration-transitions-and-braking-contact-from-1ca2b5c)
- <a id="integration-of-the-braking-and-turning-audit"></a>[Integration of the braking and turning audit](history/locomotion/ACCELERATION_TRANSITIONS.md#integration-of-the-braking-and-turning-audit)
- <a id="first-step-force-and-flight-trace"></a>[First-step force and flight trace](history/locomotion/ACCELERATION_TRANSITIONS.md#first-step-force-and-flight-trace)
- <a id="visual-check-against-the-supplied-acceleration-references"></a>[Visual check against the supplied acceleration references](history/locomotion/ACCELERATION_TRANSITIONS.md#visual-check-against-the-supplied-acceleration-references)
- <a id="coupled-pressure-and-swing-experiments"></a>[Coupled pressure and swing experiments](history/locomotion/COORDINATION_AND_FORCE_CAP.md#coupled-pressure-and-swing-experiments)
- <a id="independent-coordination-audit-after-cdd86f3"></a>[Independent coordination audit after `cdd86f3`](history/locomotion/COORDINATION_AND_FORCE_CAP.md#independent-coordination-audit-after-cdd86f3)
- <a id="withdrawal-of-the-landing-force-cap"></a>[Withdrawal of the landing force cap](history/locomotion/COORDINATION_AND_FORCE_CAP.md#withdrawal-of-the-landing-force-cap)
- <a id="driving-off-from-standing"></a>[Driving off from standing](history/locomotion/START_BRAKE_AND_TURN.md#driving-off-from-standing)
- <a id="bringing-the-next-braking-foot-down"></a>[Bringing the next braking foot down](history/locomotion/START_BRAKE_AND_TURN.md#bringing-the-next-braking-foot-down)
- <a id="the-505-attacks-its-line"></a>[The 505 attacks its line](history/locomotion/START_BRAKE_AND_TURN.md#the-505-attacks-its-line)
- <a id="lifting-the-heel-for-the-step-being-made"></a>[Lifting the heel for the step being made](history/locomotion/START_BRAKE_AND_TURN.md#lifting-the-heel-for-the-step-being-made)
- <a id="falling-over-in-a-turn"></a>[Falling over in a turn](history/locomotion/START_BRAKE_AND_TURN.md#falling-over-in-a-turn)
- <a id="backing-off-and-jockeying"></a>[Backing off and jockeying](history/locomotion/START_BRAKE_AND_TURN.md#backing-off-and-jockeying)
- <a id="what-it-looks-like"></a>[What it looks like](history/locomotion/START_BRAKE_AND_TURN.md#what-it-looks-like)
- <a id="what-research-says-about-jockeying"></a>[What research says about jockeying](history/locomotion/START_BRAKE_AND_TURN.md#what-research-says-about-jockeying)
- <a id="limbs-that-jump-in-a-fall"></a>[Limbs that jump in a fall](history/locomotion/FALLS_REGRESSIONS_AND_FINAL_STATUS.md#limbs-that-jump-in-a-fall)
- <a id="failing-tests-against-mainn"></a>[Failing tests, against `Mainn`](history/locomotion/FALLS_REGRESSIONS_AND_FINAL_STATUS.md#failing-tests-against-mainn)
- <a id="where-the-gait-spread-comes-from"></a>[Where the gait spread comes from](history/locomotion/FALLS_REGRESSIONS_AND_FINAL_STATUS.md#where-the-gait-spread-comes-from)

</details>
