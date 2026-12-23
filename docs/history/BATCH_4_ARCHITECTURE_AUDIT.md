# Batch 4 — continuous physical football integration architecture audit

## Scope and conclusion

This is a read-only architecture batch. It identifies the current authority boundary and orders the work needed to make continuous physical open play control the match. It proposes no pass-rate changes and no production behaviour changes.

**The main blocker is split authority.** The ordinary 90-minute loop in `engine.match` owns the clock, ball state, holder, possession team, action choice, turnovers, restarts, events and statistics. Physical movement and contact are currently optional shadow calculations or the separate `physical_pass_limit` validation branch. The latter starts from a bounded setup, runs only a few physical passes, and returns; it is not the live match loop. A physical contact can therefore be measured without becoming the match's continuing possession state.

The desired authority boundary is: tactics produce intent; decisions select actions from current observations; existing attributes constrain capability and execution; one physical clock and current player/ball state determine movement and contact; rules classify possession, fouls, boundaries and restarts; events and statistics record that result. There must be one authoritative holder/outcome path.

## Current architecture and blockers

| Requested capability | Existing implementation to reuse | What currently prevents continuous authority |
|---|---|---|
| Continuous possession and player movement | `movement.PhysicalPlayer`, target/intent scheduling and `advance`; `physics_clock.PhysicalFrame`, `BallState`, contact and recovery traces; `engine.advance_shadow` | `advance_shadow` is gated by `shadow_movement` and primarily records discrepancies against legacy positions. Its player map is separate from the regular loop's `movement_positions` and `holder`. The bounded physical branch creates action-local frames and exits after its pass cap, restart or unresolved outcome. It does not own the 90-minute loop's persistent state. |
| Dynamic pass/carry/dribble/shot decisions | `engine.select_receiver`, `passing.select_receiver`, `short_launch`, existing dribble/tackle and shot selection, `tactics.py` | In the ordinary loop, a timed phase selects actions using legacy tactical/statistical state, then uses legacy rolls and placement to resolve them. Physical predictions are optional shadows after selection. There is no decision/replan boundary driven by every authoritative physical transition, nor a unified legal action interface for pass, carry, dribble and shot. |
| Defensive pressing, covering and tackling | `defending.pressure_order`, `read_pass`, `pass_contact_intent`, `classify_pass_contact`; `duels.py`; `physics_clock.trace_ground_duel`, pursuit and contact response | Legacy pass reads/interceptions and duel outcomes can be selected before physical resolution. Physical tackle/recovery traces are opt-in diagnostics. A continuous assignment lifecycle that moves pressers, retains cover, reacts to carrier changes and resolves legal tackles is not authoritative. |
| Possession changes and tactical transitions | `PhysicalFrame.holder`, `last_touch`, restart classification; existing `possession_team`, `transition`, `pending`, `clearance_chance`, restart and event bookkeeping | These are parallel state variables. The bounded frame's new holder is reflected in its own pass chain; standard play continues to use legacy state. There is no single commit point that atomically updates ball, all players, holder/team, clock, last touch, transition, rules and event records after every physical contact. |
| Individual physical capabilities and decisions | `eff`, player ratings/traits, reaction cue, `movement.player_arrival_time`, `movement.step_player` formulas, contact quality and jump mappings | Normal shadow advancement uses one global `shadow_limits` map. Batch 3A applies per-player movement limits only during its pre-pass hold; `shadow_execution` still uses shared limits. Legacy action success remains influenced by attributes, but not as a capability-constrained action executed on the persistent physical state. Several physical mappings are provisional and should not be copied more widely without invariants and evidence. |
| Rules, clock and restarts | `physics_clock` tick clock, boundary/restart detection, `discipline.py`, existing legal restart placement | Physical boundary/contact information is not yet the sole source for all ordinary match restarts and foul/advantage handling. The bounded path can stop at restart or handling review; it does not run the next legal restart on the same physical authority. Foul traces can extend past a whistle and require a committed chronology policy. |

## Existing pieces and ownership recommendation

- Keep `ball.py` as the ball-motion, strike, boundary and contact-geometry implementation. Do not build a parallel ball solver.
- Keep `movement.py` as the player integrator and intent/reaction implementation. Make the existing persistent player state authoritative; do not mirror it with a second live coordinate system.
- Extend/reuse `PhysicalFrame` and the existing shared clock/contact helpers as the physical handover between actions. The ordinary match must retain that state instead of creating a diagnostic frame and discarding its ownership.
- Keep formation, role, manager instructions and tactical preferences in `engine.py`/`tactics.py` as intent and decision inputs. Feed decisions current physical positions, velocities, ball state and active pressure.
- Reuse existing contact classification, duels and discipline. Remove/disable a legacy outcome writer only when its physical replacement is in the same authoritative path and tests prove event/stat equivalence where required.
- Preserve `legacy` execution as the comparison path until a deliberate authority switch is ready. The switch must transfer ball and all player state together; no half-physical live mode.

## Ordered implementation batches

### Batch 4A — persistent continuous authority kernel

Make one physical state persist through live action boundaries and between decisions. Advance players and ball on one monotonic clock, commit frames atomically, and derive holder/last touch from physical control. Retain the current decision policy initially. No new action types or outcome tuning in this batch.

Gate: deterministic pause/resume and multi-action clock continuity; unchanged legacy 30-match reference; physical continuous scenarios with legal boundaries/restarts; no position teleporting, duplicate holder, unresolved clock, or lost player; compare the same fixed scenario/seed list and report runtime. Avoid switching standard matches until the opt-in authority path passes.

### Batch 4B — decision loop over current physical state

At controlled possession and after each actual transition, choose among legal pass, carry, dribble and shot actions using existing decision/trait/tactical inputs and observed pressure. Keep action availability separate from execution. First integrate pass/carry choice without changing contact solver or calibrating aggregate pass rates.

Gate: action eligibility, legal-area and restart cases; same-state deterministic decision replay; tests that chosen targets and execution use the same physical snapshot; no outcome roll overriding contacts.

### Batch 4C — defensive assignment and physical duels

Promote existing pressing/cover intent and tackle/contact helpers into continuous movement. Reassign defenders after possession and tactical transitions. Let chronological collision, not preselection, determine interceptions, tackles and rebounds.

Gate: cover/press role invariants, reachable/impossible approach tests, ball/player/player ordering tests, foul and boundary restart tests, and explicit active versus formation behaviour telemetry.

### Batch 4D — transitions, rules and full match loop

Unify possession changes, offside moment, advantage/foul decisions, keeper handling, restart placement and substitutions around the same clock/state. Integrate one restart at a time. Make physical state the standard match authority only after all required match rules have an authoritative continuation.

Gate: full 90-minute matches finish without a diagnostic safety stop, duplicate events, missing players or illegal state reset; run canonical legacy comparisons and report changed outcomes rather than tuning toward equality.

### Batch 4E — attribute coverage and calibration

Audit each physical capability and action decision against existing player attributes. Replace remaining global movement limits with consistent player-derived limits when unit and match evidence supports it. Calibrate only physical parameters with identified defects and relevant real-world evidence; do not use completion targets as direct probabilities.

## Evidence, validation and limits

- Batch 3A measured 45/48 baseline and 39/47 phase-pass completion in four controlled zones and three seeds; these are bounded chains, not full-match rates. The phase increased close-pressure attempts but did not improve aggregate completion.
- Batch 3B's eight replays resulted in six direct opponent controls, one opponent touch before teammate control, and one touchline exit. The investigation is closed with **no confirmed physical defect**. Candidate-forward counterfactuals and expanded seeds/holdout remain preserved validation tasks; they are not blockers to the architecture audit and are not represented as completed.
- Batch 3A's latest local verification was 192 unit tests and a 30-match legacy pass completion of 21,264/24,435 (87.02%). These validate bounded/legacy behavior, not continuous authority.
- Committed StatsBomb 360 evidence contains 1,602/1,684 completed eligible passes (95.13%) across three Euro 2020 fixtures. It supplies pass distance and nearest visible opponent buckets, not a complete set of trajectories, player tracking through time, action-choice labels or team-wide continuous tactical states. It cannot establish movement integrator coefficients or full-match possession-transition calibration.
- `ENGINE_ARCHITECTURE_PLAN.md`, `PHYSICS_AUTHORITY_AUDIT.md`, `PHYSICAL_PASS_TARGETS.md`, `BATCH_3A_RESULTS.md`, `BATCH_3B_FAILURE_AUDIT.md` and `BATCH_3B_REPLAY_RESULTS.md` are supporting evidence. The older architecture proposal contains stale baseline/status notes; this audit reflects the checkout at commit `484a7ef` and supersedes its unexecuted sequencing where they conflict.

No production code changed for this audit. The first implementation should be Batch 4A only; later batches depend on its state and clock invariants.
