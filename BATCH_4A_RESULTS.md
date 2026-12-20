# Batch 4A — persistent physical frame handover

## Change

The bounded physical execution path now hands every completed physical action through one `commit_physical_frame` operation. It validates a nondecreasing shared clock and unchanged active roster, then commits the frame's ball, complete player map, holder, clock and shadow clock together. The next action and any possession change use the committed `PhysicalFrame` as their source. The physical match result now returns that same terminal frame, including its last touch and legal restart classification, rather than dropping frame identity at the boundary.

The change reuses `PhysicalFrame`, `PhysicalPlayer`, `advance_shadow` and the existing ball/contact solvers. It adds no action mechanics, outcome probabilities, pass filters or new movement rules. Legacy match authority is unchanged.

## Validation

- Focused continuity tests: three passed, including multi-action ownership/clock continuity, possession-phase handover and the touchline restart frame.
- Full suite: `python -m unittest -v test_ball_state` — **192 passed** in 50.198 s.
- Legacy regression: **30 matches; 24,435 passes; 21,264 completed; 87.02%**, unchanged from the recorded baseline.
- Fixed physical benchmark: `python benchmark_batch3a_possession.py` rerun with the same scenarios/seeds as the committed Batch 3A diagnostic. Completion, pressure bands, selected directions, pass distance and stop reasons exactly match the prior commit's raw summary. Runtime was 64.157 s baseline and 66.346 s phase in this run; these totals vary with host load and no performance improvement is claimed.
- `python -m py_compile benchmark_batch3a_possession.py engine.py test_ball_state.py` and `git diff --check` passed.

## Measured physical results

The fixed benchmark remained 45/48 completed for baseline and 39/47 for the possession-phase runs. The candidate phase remains a diagnostic feature and did not improve aggregate completion. That result is preserved without tuning.

## Scope and limitations

This change makes the bounded physical path's action-to-action frame handover atomic and returns a complete frame at a legal restart. The bounded validation still stops at the restart; it does not yet execute a subsequent restart from that frame or switch the standard 90-minute loop to physical authority. Those are still required before claiming complete continuous authority across legal restarts or live match play. The legacy loop remains authoritative, so Batch 4A's full live-authority gate is not yet passed.

The test and benchmark evidence validates state continuity at completed actions and preservation of the boundary frame. It does not establish a full-match physical mode. StatsBomb 360 remains contextual pass evidence only and does not validate clock/state handover or restart execution. No real-world parameter was tuned.
