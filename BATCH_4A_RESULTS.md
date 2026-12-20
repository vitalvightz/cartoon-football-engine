# Batch 4A — physical frame continuity and restart resumption

## Implementation

The bounded physical loop commits each completed action through one `commit_physical_frame` handover. It validates a monotonic shared clock and unchanged roster, then synchronizes the frame's ball, complete player map, holder and clock. Possession changes are taken from the committed frame.

After a boundary, the loop classifies the legal restart from the physical frame, places the ball at the existing restart location, chooses a taker, and moves the complete roster with the existing `PhysicalPlayer` integrator through the restart delay. Players retain velocity and facing; only their intent changes for setup. Kickoffs wait for the taker and circle/half constraints; corners and throw-ins wait for opponent distance; goal kicks use the existing goal-kick spot. The ready frame carries the advanced clock and roster into the next pass decision. If the taker and restart constraints do not become legal within 20 s beyond the existing delay, the run stops as `restart_unresolved` with the boundary frame preserved rather than forcing play.

No pass filters, contact models, probabilities, action types or legacy match behavior were changed.

## Validation

- Focused tests passed for repeated throw-in restarts and for corner → goal kick → kickoff, resumed launch timing, complete roster, opponent distance and identical seeded replay.
- Full suite: `python -m unittest -v test_ball_state` — **193 passed** in 57.207 s.
- Legacy regression: **30 matches; 24,435 passes; 21,264 completed; 87.02%**, unchanged from baseline.
- Fixed Batch 3A scenario/seed benchmark: baseline **45/48** completed; phase **40/48**. All twelve phase runs reached the four-attempt cap after restart continuation; one throw-in setup resumed a phase run. Directions F/B/S were 16/27/5 baseline and 16/27/5 phase. Total measured runtime was 64.198 s baseline and 68.657 s phase; timings vary with host load. Per-run positions, intents, restart setups, outcomes and timings are in `benchmark_batch3a_possession.json`.
- `python -m py_compile benchmark_batch3a_possession.py engine.py test_ball_state.py` and `git diff --check` passed.

## Interpretation and limitations

The phase sample has one additional attempt relative to Batch 3A because play resumed after a restart. It completed 40/48 versus 45/48 baseline. No outcomes were tuned; the restart continuation naturally changes subsequent state and attempts.

This is continuous state and restart execution inside the bounded physical pass loop. The ordinary 90-minute loop remains legacy-authoritative. This path handles boundary-generated throw-ins, corners, goal kicks and kickoffs. It does not yet integrate foul, advantage, penalty or direct/indirect free-kick continuations into physical authority. StatsBomb 360 is contextual pass evidence and does not validate restart setup or clock continuity. No real-world parameter was calibrated.
