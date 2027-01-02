# Phase 1A locomotion validation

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

- [Initial controlled comparison, research limits, regression/visual checks and expanded native sweep](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/locomotion/INITIAL_SWEEP.md)
- [Propulsive landing, traction, braking and energy follow-ups](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/locomotion/TRACTION_AND_BRAKING.md)
- [Acceleration transitions, braking contact and first-step/video checks](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/locomotion/ACCELERATION_TRANSITIONS.md)
- [Pressure/swing and independent coordination; withdrawal of landing force cap](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/locomotion/COORDINATION_AND_FORCE_CAP.md)
- [Standing starts, braking foot, 505, heel recovery, turns and jockeying](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/locomotion/START_BRAKE_AND_TURN.md)
- [Falls, failing tests, gait spread and final measured checkpoint](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/locomotion/FALLS_REGRESSIONS_AND_FINAL_STATUS.md)

All original scene configurations, samples, limits, results, failed approaches and caveats remain in the [locomotion archive](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/locomotion/README.md). Only run the relevant existing benchmark after approval.

[Historical section-link directory](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/PHASE_1A_LOCOMOTION.md) (exact pre-cleanup snapshot).
