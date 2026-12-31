# Integration audit (PR #9)

Branch `claude/cool-wozniak-rrv1h0` consolidates the physics/locomotion line
(`claude/exciting-feynman-arw1jw`) and the tactical line
(`claude/inspiring-dijkstra-awft8f`) into one foundation for `Mainn`.

After this integration, tactical intelligence development is paused. The order
of work is: 1. anatomy, 2. locomotion, 3. physical resistance, 4. physical
validation. Tactical work resumes afterwards, on the authoritative physical
mechanics rather than provisional estimates.

## Branches

All 20 remote branches besides `Mainn` share `Mainn` (b86433f) as merge-base.
`pre-rollback-mainn` is identical to `Mainn`.

| Branch | Status in this integration |
|---|---|
| `universal-ball-physics`, `batch-4b-touch-mechanics`, `batch-4b-continuity`, `batch-4b-human-body`, `claude/exciting-feynman-arw1jw` | Contained (physics stack) |
| `legacy-support-1b`, `legacy-receiver-2a`, `legacy-long-pass-execution`, `fix-aerial-pass-preference`, `batch-4c-research-audit`, `claude/inspiring-dijkstra-awft8f` | Contained (tactical stack) |
| `baseline-z14.22`, `development-z14.22`, `development-z14.31` | Contained |
| `claude/eager-franklin-4ih5hj` | Excluded: earlier V2 attribute contract (`Capability`), duplicate of the V2 contract in the tactical line |
| `batch-4b-carrier-timed-arrival-scratch` | Excluded: scratch, timed arrival already in `batch-4b-continuity` |
| `benchmark-pr6-v-pr7` | Preserved, not merged: see below |
| `physics-foundation` = `spatial-engine-archive` | Preserved, not merged: see below |

### benchmark-pr6-v-pr7

Four commits: two workflows that replay fixed historical SHAs on every push,
and `test_engine_separation.py`. The workflows are one-off comparisons. The
test's legacy half asserts that the legacy engine uses coordinated support,
which the frozen legacy reference (commit 46bac37, `test_legacy_frozen.py`)
deliberately does not; its receiver-selection half is already covered in
`test_ball_state.py` and passes. Nothing is ported; the branch keeps the
replay evidence.

### physics-foundation / spatial-engine-archive

The first physics attempt (2026-12-19 09:19-15:15, 59 commits). `Mainn` was
rolled back before it, and the integrated line was rebuilt from 16:53 by
selectively restoring and recovering its pieces. No commit is patch-equivalent
to the integrated line; the audit is therefore by mechanism.

Superseded (newer, physically resolved equivalent in the integration):

- Simulation clock, metre positions, acceleration-limited movement: `physics_clock` shared 240 Hz clock and `movement.step_player_si` with V2 limits.
- 3D ball integrator, wake instability, swept contact, goal crossing: `ball.py`.
- Pass trajectories, pace, bobbles, interception reach, loose-ball recovery (`underhit`, `loose_pass_*`): physical pass release, `earliest_reach`, `pursue_loose_ball`.
- Crosses by first physical contact: shared contact sweep and physical deliveries.
- Tackle gating by a 0.25 s relative-velocity gap (`tackle_gap`): tackles resolve by actual leg contact in `trace_ground_duel`.
- Aggression/bravery `challenge_commitment`, between-lines runs, block shape, shooting evaluation: tactical; superseded by the tactical line's decisions and, in any case, paused.

Unique and not superseded:

- **Movement-workload fatigue and physical match statistics** (dbcff47, 6504c06, ae3c608, c4d8d07). Fitness falls with the load of actual movement (distance, speed, acceleration) and partly recovers at low speed; per-player distance covered, top speed and sprint distance are reported. The integration's V2 fatigue models transient sprint load (45 s recovery) but long-term depletion still uses the per-minute fitness decrement, and no per-player distance or speed statistics exist. The original code runs on the pre-rollback movement model with hand-set coefficients, so it is not merged; the mechanism is carried forward for stage 3/4 (energy and physical validation), to be rebuilt on the shared integrator with researched values.

Recommendation: keep the branch until that mechanism is rebuilt, then retire.

## Code changes made during integration

- `movement.step_player_si`: V2 limits and the arrival-velocity model share one integrator; the tapered braking profile generalises to a non-zero arrival speed.
- `physics_clock.earliest_reach`: single reach search, with the one-/two-foot take-off physics folded in. A V2 jump ceiling already includes the approach speed, so the take-off model's run-up gain is not applied again (`runup=False`); before, a two-foot jump exceeded the ceiling by 8% from 3 m/s.
- Carrier: Batch 4B `plan_carry_touch`; the tactical line's `exit_speed` touch sizing it replaces is removed.
- Restart coverage: corner -> goal kick (seed 2) and goal -> corner (seed 37). The earlier corner -> goal kick -> goal sequence no longer occurs for any seed below 48.

## Known issues (documented, to be fixed during physical validation)

- `TouchMechanicsTests.test_standing_start_carry_and_turn_reach_the_target_with_the_ball`: skill-55 carry does not reach the target.
- `TouchMechanicsTests.test_running_carrier_stops_at_the_target_with_the_ball_at_his_feet`: marked expected failure, now passes.

Both behave identically on `claude/exciting-feynman-arw1jw`.

## Benchmark evidence

About 247,500 of the 267,122 added lines are JSON/JSONL benchmark output cited
by the audit documents; about 25 files are cited nowhere. All are kept for now
and can be archived separately.

## Regression comparison

`test_ball_state` and `test_body` run verbose on the integration and on both
original tips, compared test by test. The 30-match benchmark and
[the historical parallel test runner](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/tools/batch4b/par_tests.py) are not run. The latter was retired in favour of the strict test-report tooling.

| | Integration | exciting-feynman | inspiring-dijkstra |
|---|---|---|---|
| `test_ball_state` tests | 244 | 231 | 207 |
| failures / unexpected successes | 1 / 1 (the two known carrier issues) | 1 / 1 (same two) | 0 / 0 |
| `test_body` | 70 OK | 70 OK (identical) | n/a (no body module) |

- No test shared with either branch changes outcome in the integration.
- Tests present on a branch but not in the integration, all accounted for:
  - `test_corner_goal_kick_and_kickoff_resume_on_persistent_clock` (both): split into `test_corner_and_goal_kick_resume_on_persistent_clock` and `test_goal_kickoff_and_corner_resume_on_persistent_clock`.
  - `test_ground_choice_responds_to_pressure_and_directness` (feynman): renamed by the tactical line to `test_carry_routes_classify_take_on_by_route_not_distance`.
  - `test_harder_pass_can_escape_same_control_action` (dijkstra): replaced in Batch 4B by `test_harder_pass_overloads_cushion_and_rebounds_without_passing_through`; the old "escape" was the ball passing through the foot (`BATCH_4B_TOUCH_MECHANICS.md`).
- New in the integration: the two restart tests above and `test_v2_jump_ceiling_gets_no_second_runup_gain`.
