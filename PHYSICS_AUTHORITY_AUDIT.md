# 1.18b.7e — authority migration audit

Baseline: 7a47afbee47e7bae2c81e60dbe8aff5a7a2e3bf9. Scope: engine.py match state writers and physical execution entry points. Legacy mode remains default until both player and ball authority can switch together.

| Writer / entry point | Classification | Migration |
|---|---|---|
| Initial BallState (25) | Initialization | Retain |
| reset_ball_state / locate / ball_path (45–59) | Mixed restart and legacy teleport | Restrict resets to initialization/restarts; replace open-play displacements with physical actions |
| record_pass (172), aerial reception (703), runner reception (926) | Reception teleport | Resolve actual contact and control |
| read_pass, goal_line_deflection, intercept, clear_danger (315–339) | Preselected defensive contact | Resolve chronological contact before awarding outcome |
| Restart placement (502–506) | Legitimate restart | Retain under restart gate |
| movement_positions (529,535,549,809,819,901,974,981) | Legacy tactical/positional writes | Keep as intent inputs only, not physical coordinates |
| physical_players (273,292,546) | Physics advancement, intent update, initialization | Retain; ensure synchronized advancement and legal reset |
| Short pass launch and trace (686–687) | Physical flight, legacy origin/receiver | Connect shared clock and actual player contacts |
| Clearance and cross traces (360,1015,1024) | Physical flight, legacy outcomes | Same shared execution path |
| Shot block/contact (1002,1144) | Legacy contact placement | Actual chronological contact |
| shot_shadow (1131) | Independent physical prediction | Connect actual execution |
| Keeper catch/parry and woodwork (1178–1204) | Legacy contact placement/rebound | Physical contact response; provisional classification until later specialist models |

Line references refer to baseline, not future edits. This is an engine entry-point audit, not a proof that every downstream writer is covered.

## Acceptance

- One opt-in authority switch for both ball and player state, not independent half-switches.
- Tactics supply intent; physics supplies actual position, contact and boundary; match rules classify outcomes.
- Retain legitimate restart/substitution placement. No open-play teleportation.
- Preserve the legacy benchmark for comparison, not as a target for tuning physics.
- Integrate and test short passes, then other actions; do not enable partial authority in ordinary matches.
- Remove superseded outcome rolls only after their replacements are operational.
- Record unresolved contact/control limitations explicitly.

## 7e.3e — controlled reception milestone

- Timed foot sweeps execute on the shared clock; player intent cannot itself award possession.
- Deliberate contact uses a provisional rating-to-cushioning coefficient. Swing speed is bounded by the existing movement capability and approach speed; neither mapping is calibrated against first-touch data.
- Control is established only for a settled ground ball at the actual receiving foot, with the player stationary and no competing foot overlap. Moving and aerial control are not yet modelled.
- A settled loose ball can produce delayed pursuit, a subsequent physical touch and a control outcome. Shadow mode nominates the nearest player per team; the physical trace, not that nomination, determines the first touch.
- The live match remains on legacy authority. Shadow passes are still gated by legacy preselection; mass-bound disagreement and trace horizons remain unresolved rather than assigning a winner.

## 7e.3f–h — moving and aerial reception, contested recovery

- Moving control requires an executed foot touch, ground contact, compatible ball/player speed, actual leg reach and sustained retention on the shared clock. A competing legal body overlap prevents control. The ball remains free: ongoing dribbling is not implemented here.
- Chest/thigh cushioning and headers reuse the same swept body geometry, timing and collision impulse. Airborne foot contact uses an existing jump command. Aerial touches continue the physical trajectory; they do not automatically grant possession. Automatic jump selection, aerial follow-up intent and specialist heading remain later work.
- Uncontrolled moving or airborne balls now receive delayed pursuit cues from the existing ball forecast and movement integrator. A coarse forecast chooses a target, not an outcome; the shared physics clock still decides the first actual contact.
- Rating-to-cushioning, body excursion and retention speed/duration are provisional capability models. No new success probability or artificial interception radius. The shadow recovery still nominates one nearest candidate per team, with a bounded trace and one follow-up recovery; this is not yet full continuous match execution.
- Default match authority remains unchanged. The next action integrations must reuse this clock instead of introducing separate outcome solvers.

## 7e.3 — Batch 2: shared delivery and shot execution

- Short passes, selected long/chipped/switch passes, crosses, clearances and shots now call the same shadow execution function: one launch, chronological moving-body contact, impulse continuation, loose-ball pursuit, and terminal boundary/restart classification at both effective-mass bounds.
- Cross and clearance launch generation is shared with the existing legacy flight trace. The legacy trace remains only for comparison/default authority. Cross shadowing observes the intended delivery before the legacy block roll and does not consume the legacy strike RNG if that delivery is blocked.
- Long deliveries use the existing delivery aiming and strike-error mechanics (provisional chipped/switch elevation and long-passing capability). Receiver/marker pursuit supplies movement cues, not coordinates. Jump timing is chosen from the existing ball forecast and ballistic jump model, after reaction delay; the provisional rating-based jump height is 0.2–0.6 m and requires later validation.
- Shots use the existing strike and all live body zones, including goalkeeper body contact, ground impacts, woodwork and actual boundary crossing. Specialist keeper reach/catching/parrying, intentional heading direction, handball and restart legality are still incomplete; the legacy keeper trace is not authoritative in the new shadow path.
- Launch origins and some action selections still come from legacy state; the shadow does not trigger a new match outcome. Long-pass shadow applies to chipped/switch passes and deliveries over 30 m in the selected build-up/final-pass paths. Clearance initiation and interception/other pass gating remain legacy-dependent. Dribbling/tackles and continuous authority are later work.

## 7e.3 — Batch 3: ground contests and goalkeeper contact

- Repeated dribbling and tackle cues reuse existing timed limb sweeps, ball impulses and the common player/ball clock. Ball ownership follows sustained physical retention and can be lost and recovered between touches; the ball is never attached to a foot. Containment/shoulder cues use movement targets; swept foot-to-leg and torso contact evidence is recorded for rules review. No player-player contact impulse or complete sliding/shoulder biomechanics yet; tackle techniques share the provisional foot swing.
- Goalkeeper shot/cross reactions use the existing movement/jump model and timed bounded upper-body lean/crouch and paired hand sweeps. A catch requires actual hand contact, physical support by both hands and compatible residual speed/spin inside the permitted penalty area. One hand or failed grip remains a live rebound. The current stance/push-off and grip capability mappings are provisional; full lateral dive/landing biomechanics and sustained held-ball carrying/release are not yet modelled.
- Shadow possession transitions, tackle/dribble candidates, goalkeeper catch/deflection candidates, last touch, and boundary restart use actual simulated events, not legacy outcome rolls. Detected challenge contact is review evidence rather than an automatic foul; full referee judgement, handball/backpass/restart legality and disciplinary integration remain unresolved. Keeper hand planning is currently limited to opponent shots/crosses, so teammate passes cannot trigger this catch path.
- Both mass bounds remain diagnostic; no authority transfer. Ground contests sample legacy launch positions and selected duel intents, then reuse the shared loose-ball pursuit if control remains unresolved. The bounded traces are not yet a continuous full match; performance and technique calibration still need validation. Legacy success rolls and keeper-only traces remain for default comparison, not new physical outcome calculation.

## 7e.3k — whole-body goalkeeper dive

- The keeper planner now compares a normal reach/step/jump with a dive using the same forecast and limb geometry. Reaction precedes the normal ground movement push-off; take-off retains actual horizontal velocity and uses the same vertical gravity equation as Jump. Airborne steering is disabled.
- A Dive rotates all existing body zones around the hip rather than increasing a save radius. Ground contact is found from the rotated neutral sphere geometry; horizontal landing momentum is braked with the existing ground movement law, and a timed grounded recovery prevents immediate re-diving. The hand command is bounded in upright anatomical coordinates and rotated with the body; both catches and misses still use chronological swept contact. The body stays continuous from take-off through recovery.
- Ibrahim et al., *J Sports Sci* (2019), doi:10.1080/02640414.2018.1499413 (ten elite goalkeepers), found different horizontal/vertical momentum demands for low/high dives and greater contralateral-leg contribution. The current heights, angular rates, minimum push-off interval and recovery duration are provisional capability mappings inspired by the direction of those findings, not fitted force/torque values.
- This is a reduced rigid-body/kinematic dive, not articulated biomechanics. Leg-specific ground reaction forces, measured angular momentum, ground-contact dynamics when hands touch first, detailed landing/recovery times and goalkeeper-specific attributes require validation. Diagnostic traces remain isolated; no authority transfer. Full-match runtime and physical foul adjudication remain open.

## 7e.3 — Batch 4: tackle evidence, referee and collision cost

- Ground contests already use the shared foot sweeps, ball impulse and retention path. Challenge evidence now observes the active swing interval, closes on the victim's actual body zones, and records contact location, normal closing speed, approach angle and the ball position at contact. Later challenge contacts are not discarded merely because an earlier one occurred. Touch chronology is scoped to the same tackle cue, not an earlier challenge.
- IFAB Law 12 (https://www.theifab.com/laws/latest/fouls-and-misconduct/) separates careless, reckless and excessive-force challenges; getting the ball first does not excuse dangerous contact. The shadow rules path assigns a direct free kick or penalty at the incident location and no card/yellow/red respectively. Approach, speed bands and playing-distance estimates are provisional judgement proxies, not validated force or injury thresholds. Shoulder geometry is approximate; holding, off-ball offences, studs orientation, player-player impulse, sliding-specific biomechanics, DOGSO and full disciplinary/advantage administration remain unresolved. Advantage is a conservative candidate based on observed retained attacking possession and forward progress, never an automatic decision on a penalty or serious foul.
- The shadow trace may continue beyond the first offence for evidence; the proposed restart takes precedence over the hypothetical boundary/possession outcome unless an advantage candidate exists. Raw trace duration/end remain separately visible. No live cards, statistics, positions or possession are changed by this diagnosis.
- The shared ball step requests candidate sweeps for each actual movement segment (including post-bounce segments). A conservative body envelope rejects distant players before building their spheres, and per-tick sweeps are cached, without skipping player movement or lowering the physics clock. The existing narrow-phase collision test remains authoritative; uncullable reference mode is available for tests. A profiled 22-player one-second trace ran in 8.93 s before and 0.70 s after with exactly identical snapshots and events; this is a local scenario, not a full-match speed claim.

## 7e.3 — tackle-specific physical cues before migration

- Preserve existing tactical tackle selection and legacy outcomes. Standing, poke, recovery and block challenges now select different timed foot sweeps and bounded stance depths/speed budgets; the common ball collision and impulse decide contact. The same defensive skill and decision/reaction inputs remain in use. Strength and balance supply the provisional stance/contact resistance.
- Sliding uses the existing whole-body rotation, limb bounds, swept zones and shared movement clock, in a grounded mode: feet lead toward the ball, body lowers continuously, current momentum decays using kinetic friction, and steering/re-tackling is locked until recovery. The planner waits until the projected foot can actually contact the ball; live motion can still cause a miss. Grounded geometry is supported by the existing spheres. Contact during lowering, active slide and rising can be reviewed rather than only the swing peak.
- Shoulder contact uses a horizontal, inelastic two-body normal velocity response based on existing swept torso evidence and strength/balance-derived effective resistance. No ball possession is awarded by the collision itself. The response occurs at the end of the contact tick; full player-player collision solving, actual mass/force, rotational balance, foot planting and fall dynamics remain future refinements.
- Van den Eijnde et al., J Sports Med Phys Fitness (2017), PMID 27385545, DOI 10.23736/S0022-4707.16.06404-5, observed distinct sliding-in and horizontal-jump techniques and different player-surface impact loads. This implementation models only the grounded sliding-in approximation; friction (.5g), stance/sweep/recovery timings and effective resistance are provisional, not fitted to that study. No new outcome probabilities or change to legacy default authority.

## 7e.4a — atomic action-state handover

- The original shadow execution discarded player snapshots after loose recovery and contact continuation. Recovery now returns the actual final ball and full player roster together; both mass-bound delivery branches, and unfouled ground contests, build the same immutable PhysicalFrame from that endpoint.
- The handover validates the complete active roster, chronological elapsed time and matching physical terminal location/time. Control comes only from the physical control terminal (or sustained ground-contest retention); boundary restarts come only from the actual exit and last touching team. No position is written by the handover. Diagnostics now include final elapsed time, match clock, actual holder, last touch and restart rather than only the first contact.
- A subsequent strike can be initiated only by the physical holder from the actual ball location. A loose-ball continuation preserves motion, fractional ticks and time origin; a boundary blocks another strike until the match's restart machinery places the ball. The frame API is tested with sequential physical actions, loose-ball continuation and invalid/incomplete endpoints.
- This is an action-level handover, not yet full match authority. The legacy match still selects actions and records its own results. Both contact mass bounds are still compared; a single explicit mass model must be selected before live use. Handling review and foul-at-contact rewind/advantage, restart execution and exact match-clock/statistics integration must be finished before allowing a live switch. In particular a foul candidate has no committed physical frame yet: its trace may extend past the whistle. No partial authority is enabled in the standard match.

## 7e.4b — bounded physical short-pass authority

- Explicit opt-in `match(..., physical_pass_limit=N)` begins at a legal kickoff, copies the input league state and caller RNG, and never falls through to legacy play. Shared strike mechanics and tactical receiver selection are retained; targets are restricted to 30 m. Receiver and nearest opposing outfield player receive pursuit cues, while the entire active roster participates in physical collision detection.
- The shared execution path selects a single midpoint effective contact mass (provisional, not measured or calibrated). Existing shadow diagnostics still evaluate both mass bounds. Possession, ball, complete player roster and clock are committed from the same PhysicalFrame; recording a physical pass cannot relocate the ball or assign possession. Boundary classification uses the final terminal and actual last touch.
- Seed 8, Omnitrix vs Titans, executes three consecutive passes: opponent control, completed teammate reception, loose ball. Physical time advances 17.842 to 35.000 s, with exactly one kickoff reset. The controlled overhit scenario crosses the touchline and awards the opposing team a throw-in. Tests verify ownership, 3D ball position, clock, roster, displacement bounds, input/RNG isolation and invalid limits.
- Local verification on the files obtained from branch head 73d196236d4fcae7d746326d490c8b3989c0c1ee: 171 existing ball-state tests and 3 new bounded-match tests passed. Thirty seeded legacy matches before and after produced identical complete canonical JSON hashes (3d52d479cf349493842a62c22e055165e599fffb6d7d4376e1e23957969e677b). Compilation and diff whitespace checks passed.
- This is not a full authority switch. Pursuit planning remains limited, short-pass selection still uses legacy tactical heuristics, and the bounded run stops at loose ball, boundary, handling review or the pass limit. Many sampled kickoff deliveries ended loose after one action; reception/control calibration remains unresolved. Restart execution beyond the first kickoff, fouls and continuous tactical/match administration remain pending.
