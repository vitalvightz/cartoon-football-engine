# Football engine — architecture decision and recovery plan

> Historical recovery plan: [MASTER_ROADMAP.md](MASTER_ROADMAP.md) now governs overall sequencing and current status. The original next-step instruction and baseline below are retained as historical context, not a competing current development order; the technical evidence, acceptance gates and user approval requirements still apply.

Status: architecture proposal, pending approval before execution-code changes.
Baseline: universal-ball-physics, 5e9affb770ee8b958cf196f391d02f1e7298288b (7e.4e).
This document supersedes the incremental 7e migration sequence, not the evidence or invariant tests in PHYSICS_AUTHORITY_AUDIT.md. The real-world validation reference is PHYSICAL_PASS_TARGETS.md.

## 1. Findings

The problem is not ball flight or locomotion in isolation. It is that the engine is mid-migration between three execution modes: legacy match, diagnostic shadow, and bounded physical passes. Physical execution also tries to infer ordinary technical skill from an elaborate approximate limb-motion model before the simpler control model and tactical decisions are proven.

| Area | Evidence in current code | Decision |
|---|---|---|
| Match orchestration | engine.py: 1,597 lines; legacy outcomes, shadow_execution/shadow_ground/shadow_recovery, physical_pass_limit branch. AST finds 15 locate calls, 68 random calls, 28 choices calls (not all are outcome rolls). | Preserve legacy as a temporary reference; replace action outcomes one at a time, not the whole match. |
| Ball physics | ball.py: 1,276 lines; BallState, ground_motion, swept contacts, flight, spin, boundaries. Legacy locate/ball_path helpers coexist with physical traces. | Keep physics and strike mechanics; retire legacy relocation from open play when each physical action is authoritative. |
| Movement | movement.py: SI movement, reaction/facing, acceleration, braking, jumps; engine.py maintains movement_positions and physical_players. Legacy movement is interpolated/repositioned, whereas physical state advances through movement.py. shadow_limits currently uses shared top/accel/brake/side/back values for all players. | Keep movement integrator and tactical target generation. Use one physical state in authority mode; derive individual limits from existing attributes before full authority, with appropriate units and tests. |
| Reception | physics_clock.py: plan_receiving_control, moving_retention, trace_contact_response; prescribed triangular sweeps, nominal mass and restitution, repeated contacts and recovery. Seven-e.4e improved ordinary deliveries but already-running independent test remained 9/36. | Simplify ordinary technical touch intent and control. Preserve actual contact eligibility, flight and possession continuity. Do not keep adding limb choreography for every receiving situation. |
| Passing intelligence | passing.py select_receiver uses pass_probability and geometric obstruction estimate; bounded passes still call the same selector. Legacy engine has interception rolls then independent pass outcomes, short target tolerance, and locate on completion. | Keep decision weights and tactical tendencies as reference; use actual physical time-to-lane/receiver availability rather than rolls selecting the interception winner. Physical outcome only after actual execution. |
| Tackles and dribbling | engine.py legacy duel contact/winner rolls; physics_clock.py plan_ground_touch, trace_ground_duel model foot sweeps and challenge/recovery. | Defer changes until receiving is proven. Reuse shared touch/contact mechanism; retain technique distinctions and legal contacts without forcing elaborate anatomy. |
| Shooting and keepers | ball.py launch_shot, shot_shadow, keeper_contact; engine.py separately computes goal probability, saves and rebounds; shared shadow_execution can also trace contact. | Keep shot intent and strike variation; physical goal crossing, legal keeper contact and real deflections eventually replace preselected goal/save/rebound. xG remains an expectation/diagnostic, not a second outcome resolver. |
| Fouls, restarts and match administration | discipline.py, engine.py challenge_foul/award/clock, physical_path and PhysicalFrame.restart. Bounded mode ends on restart or handling review; no full legal restart loop yet. | Retain rule/stat bookkeeping; evaluate incidents from real contact and location; legal placements only, shared clock, explicit foul/advantage policy. |
| League, squads, roles, ratings | players.py, squads.py, tactics.py, league.py, ratings.py. | Retain; recalibrate only evidence-supported outcomes after physical execution is stable. |

Evidence: 178 local tests and 30-match legacy regression passed on baseline; GitHub workflow run 50621374327 succeeded. These verify current invariants and legacy isolation, not full physical match realism. Six-seed physical sample 15/24 completed (62.5%); stationary/start-pursuit lab 23/24; separately already-running lab 9/36. No representative 1,000-pass or full physical match validation yet.

## 2. Final architecture (hybrid, one authority)

Tactics -> intended movement and roles
Intelligence -> intended action and target, using current observations
Attributes -> capability, reaction, technique and execution error
Physical clock -> actual movement, contact, ball trajectory and control state
Rules -> legal outcome, restart, event and statistics

**This is not a return to preselected statistical outcomes.** We allow realistic skill/error variation in an attempted action (e.g. strike angle/pace, touch direction/damping, reaction delay) rather than an independent roll that forces a completed pass, interception, goal, or possession. Decision randomness and referee judgement are allowed; two independent authorities for the same outcome are not.

- A player must be physically able to make the contact, using the persistent position, velocity, facing, reaction and existing reachable body geometry. Simplified contact envelopes are physically bounded, not arbitrary catch radii.
- A technical touch can specify a desired outgoing direction/pace (relative to the moving player) and incomplete execution, limited by existing contact capability and incoming ball state. Use a single contact response and actual subsequent trajectory. Exact foot animation, detailed limb timing, repeated mass sensitivity calculations and statistical outcome selection are not prerequisites for every routine touch.
- Retain all current ball flight/collision code, shared tick, movement integrator and PhysicalFrame handover. Reuse existing contact geometry and solver; do not introduce a competing physics engine, attach the ball or snap either player or ball into place during live play.
- Control means the player has made a valid touch and has a physically playable next action, accounting for current momentum, relative ball motion and reachable contact. A ball can be controlled while moving. Control is distinct from incidental contact and later recovery; another player's actual challenge can end it.
- Player intelligence can replan from what actually happened, not know future random execution errors. All eligible bodies remain in chronological collision resolution. Do not select a guaranteed interception winner using distance/ratings.
- Match events and statistics read committed authoritative state, never move the ball or assign a conflicting holder.
- Attribute and surface coefficients that have not been measured remain provisional. Preserve expected football trends, calibrate through test evidence, not by artificially setting success rates.

Freeze 7e.4e as the reference. Detailed limb/dive/pose models are retained for useful specialized actions and diagnostics until a simpler equivalent is tested. Do not remove tested physics or legacy paths merely to reduce line count.

## 3. Ordered migration, with stop/go gates

| Phase | Scope | Required acceptance before moving on |
|---|---|---|
| A0 — architecture | Approve this plan; freeze baseline and targets. | Explicit approval of hybrid boundary. Document-only change. |
| A1 — simplify routine ground receiving | Replace the ordinary short-pass reception sweep/cushion decision with a bounded technical contact intent; keep chronological trace and actual response. Use **one** ordinary receiving path; compare against frozen 7e.4e, remove replaced branches only once equivalent invariants pass. No unrelated tackle, shot or goalkeeper redesign. | Fixed matched scenarios: stationary, already moving towards/across/away, changing speed, turn, fast/slow deliveries, wrong-foot/late attempt, opponent arriving first, passive deflections. Separate physically reachable vs impossible deliveries at control. No teleport/possession fabrication; stationary 95–100%, reachable moving 90–98% proposed goals; poor technique and overhit cases must still fail. Test quality & difficulty trends, not perfection. If not met, diagnose specific failure before adding code. |
| A2 — passing execution and decision | Physically meaningful lane choice and lead target, appropriate strike speed; receiver and opponent use actual movement. Record launch, first contact, control, recovery, pressure and turnover separately. Do not change receiving again without a measured failure. | Progress from matched 24-pass diagnostic to varied 100/250 attempts, then at least 1,000 representative attempts. Stratify by distance, pressure, player skill, pitch zone, moving/stationary and pass direction. Match PHYSICAL_PASS_TARGETS.md bands (representative short/medium 80–90%, pressured 75–85%, difficult 45–60% only after mapping difficulty definition). Record denominators; don't pass by avoiding difficult deliveries or counting eventual recoveries as completed passes. |
| A3 — reuse validated action execution | Extend one action at a time: long/aerial passes, crosses/headers, shots/keeper saves, dribbles/tackles, clearances/rebounds. Keep tactics, strike types and skill distinctions. Integrate real fouls/handling with contact chronology and actual boundary/restart. | Each action must pass uncontested, contested, missed/rebound and boundary/restart scenarios against actual physical state; no shadow-selected result. Relevant action reference ranges researched before calibration. Use one authoritative resolver. |
| A4 — complete match authority | Integrate legal restart placement, fouls, offside at the time of pass, advantage, goalkeeper handling, substitutions/cards, injury/stamina and tactical decisions on one shared clock. Full 90 minutes, not a bounded validation run. | 90-minute matches complete without unresolved horizon, invalid clocks, illegal resets, missing players or duplicate events; all rule and state invariants pass. Profile runtime first, then establish a measured performance budget. |
| A5 — calibrate and retire | Compare full physical matches against real-world and frozen legacy benchmarks; re-evaluate goals, xG, shots, passes, duels, possession, transitions, restart mix and player/role differences. | CI + full-match repeatability, distributions and football realism accepted; remove replaced legacy/shadow action branches and obsolete helpers only after validated usage audit. No permanent duplicate resolver. |

## 4. Acceptance and implementation discipline

- Legacy default stays unchanged through A1–A3; run unit suite and canonical 30-match regression for changes. After A4 authority adoption the legacy baseline is a comparison, not a demand for identical physics outcomes.
- Make one small attributable code change and run a targeted test before the next. Benchmark the same scenarios before/after; reject changes that trade a primary failure for worse performance elsewhere without explicit approval.
- Exact hard gates: no illegal contact or impossible movement, no mid-play ball/player placement, no clock rollback/discontinuity, no independent ownership or outcome assignment, no unhandled numerical state. A safety horizon is reported, never converted to invented control.
- Outcome targets are calibration ranges, not input probabilities. Case lab results are distinct from representative full-match results.
- Keep runtime practical: the current six-seed baseline runs about 97 cumulative seconds for 24 actions, so 1,000 attempts would take roughly an hour sequentially at that rate. Stage quick checks first; run larger batches separately and profile bottlenecks rather than increasing model detail.
- Prefer deleting or replacing obsolete conditions to adding flags, wrappers, cascades or new dependencies. Do not create an alternative action engine as a shortcut.
- Stop immediately on a failed gate, document the failure, identify the smallest causal fix, and recheck the same test. No automatic advancement to the next phase and no arbitrary threshold relaxation.

Next approved implementation is A1 only. No changes to other actions or full-match authority until A1 and A2 pass.
