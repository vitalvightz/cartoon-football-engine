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

## 7e.4c — continuous bounded pursuit, reception and recovery

- Diagnosis on Omnitrix vs Titans, seeds 0, 1, 2, 3, 8, 10 (four-pass cap): the previous bounded mode executed 9 actions total, only one completed pass, and all six runs stopped with a loose ball. Traces contained numerous passive ricochets, with recovery ending after a single bounded follow-up.
- Reuse the shared pursuit planner and actual body-zone sweep. In bounded authority mode all opposing outfield players are considered, not just the nearest to the receiver. Defenders with projected reachable contact before the intended receiver can pursue; others return towards their tactical phase targets. For loose balls both teams nominate a pursuer using predicted movement/contact availability rather than a nearest-player-only rule. All 22 active bodies still participate in the chronological physical trace. This coarse planner is not a full tactical assignment/optimal interception solver.
- Short passes aim towards a real receiving foot, and pursuit prepares facing towards the incoming delivery. Stationary players can now retain a slowly moving ground ball after a deliberate foot touch using sustained anatomical reach, relative velocity and competing-body checks, just as moving receivers do. No probability or inflated interception radius; the existing provisional restitution, swing and mass mappings remain.
- Repeated loose-ball recovery retains the physical clock, fractional tick, full player states, momentum, last touch and actual boundary/control classification. Do not rediscover an already overlapping last toucher as a new collision before separation. Replan on the next bounded window, up to a 16-second search budget and 16 windows (a final contact response may extend beyond the search deadline). An unresolved safety horizon is reported explicitly, not awarded to a player.
- Final six-seed sample: 24 actions, all six reached the four-pass limit; 8 completed passes and actual opposing possession changes. This is a small diagnostic sample, not a representative completion-rate benchmark; 8/24 remains far below a credible full-match completion rate. Four-action runs took approximately 23–33 s locally, so planner/runtime optimisation is still needed.
- Verified existing and new tests (176), compilation, whitespace checks, and lane-defender, stationary retention, four-action receipt/turnover/clock/roster continuity and actual boundary/restart scenarios. The failed 7e.4b CI realism instrumentation referenced a pressure variable moved into short_launch; return that unchanged scalar to the original caller. The extracted CI realism script completed locally with the instrumentation restored.
- FIFA Training Centre, “Directing the ball with the first touch” (2023), https://www.fifatrainingcentre.com/en/practice/elite-sessions/in-possession/directing-the-ball-with-the-first-touch.php, supports preparing body orientation and a receiving foot, not any numeric calibration of the provisional physical models.
- Scope remains isolated to bounded physical execution. Full physical restart execution, handling/foul decisions, open-body directional first touches, calibrated reception reliability, individual movement limits, continuous tactics and full-match performance remain open. Do not enable partial authority in a standard match.
- Final 30-match seeded legacy regression: exact complete canonical JSON SHA-256 unchanged (`3d52d479cf349493842a62c22e055165e599fffb6d7d4376e1e23957969e677b`).

## 7e.4d — simplify ground-ball retention

- Remove exact stationary foot overlap and the unrelated foot-swing speed cap. A deliberate real ground-foot contact is still required. One shared reach check uses current and projected ball position relative to the player's leg geometry, with estimated relative drift while matching velocity using existing movement acceleration/top speed. This is a provisional kinematic estimate, not a measured human model, probability roll, guarantee of the next touch, or ball attachment. Another player's simultaneous contact blocks control. The criterion must hold over a real physics tick; the ball retains its integrated position, velocity and spin.
- Passive repeated contact with the same foot does not discard the preceding intentional cushion; a different player/zone or new deliberate action does. The shared ground duel uses the same reach check; keeper capture and actual contact impulse formulas are unchanged. The tested stationary-receiver pursuit alternative was rejected because it worsened contested passing. Tactical selection and pursuit are unchanged.
- Isolated accurate ground delivery sample (5/10/20/30 m, three qualities, stationary/pursuit): 2/24 before, 20/24 after (12/12 stationary, 8/12 pursuit). The remaining moving-reception failures and non-monotonic quality response still need investigation. Added deterministic stationary delivery coverage and retained fast-ball, contested, passive, late-contact and movement controls.
- Same six bounded Omnitrix/Titans seeds: 8/24 completed before, 9/23 after; completed without loose recovery 2 to 7, recovery required 22 to 16, median action duration 7.81 to 3.57 s. Five four-pass runs and one actual restart after three passes. Team retention 18/24 to 16/23; overall pass completion still insufficient and sample is not a full-match benchmark. Do not switch standard match authority.
- Local verification: 177 unit tests passed; compile and whitespace checks passed. Thirty seeded legacy matches across the first 30 fixtures before/after produced identical canonical JSON hash 1fcf534d70fa25ce6ad407bc1af0bd99da0eeb0f5243e524c8b5f96c8712c3c1.

## 7e.4e — physically consistent pass pace and foot cushioning

- Real-world evidence and provisional acceptance ranges are recorded in [PHYSICAL_PASS_TARGETS.md](PHYSICAL_PASS_TARGETS.md); these are validation targets, not success probabilities.
- The old strike pace inverted rolling resistance even though the shared contact solver models an initially unspun ball sliding before rolling. The bounded authority strike now inverts the existing two-phase ground-motion model for the original desired arrival speed. The legacy launch path and RNG order are unchanged. Actual struck ball pace still varies with existing execution skill/errors; the target speed is provisional and not fitted to the published drill data. The inverse is tested across distance, surface and target arrival speed.
- Faster deliveries alone reduced isolated controls from 20/24 to 5/24. A nominal-midpoint foot normal-impulse inverse now guides the timed swing, allowing a cushion or brace instead of increasing withdrawal speed with skill. It does not change the actual impulse solver, force a successful result or set the ball speed after collision. Nominal mass and restitution remain provisional. Keeping intentional reception evidence across passive own-body rebounds permits physically reachable, uncontested control after a shin ricochet; another player's touch clears that evidence. Faster deliveries plus the revised cue and evidence rule: 23/24 controls (12/12 stationary; 11/12 pursuit).
- Same six seeded bounded fixtures: 9/23 completed before, 15/24 after; direct completions without loose-ball recovery 7 to 14; recovery required 16 to 6; median action duration 3.57 to 3.29 s. Team retained 16/23 before and 16/24 after. All final runs reached the four-pass cap. Small sample only; 62.5% is still below the representative 80–90% target. Added measured intended distance, actual first-contact ball velocity and nearest passer-defender distance to bounded diagnostics, not legacy stats.
- Separate 36-case synthetic test of receivers already moving at 1/3/5/7 m/s towards, across or away from a 9 m/s launch, with three skill levels: 10/36 before versus 9/36 after (33 versus 31 deliberate foot contacts). This is not the stationary-start pursuit test and it exposes an unresolved moving-control issue; the receiver follows a fixed movement intent, so some deliveries are not physically reachable or playable. Do not claim the moving-reception target has been met. Next investigate post-contact movement intent and actual directional control, then physically informed pass selection. No full-match authority switch.
- Local verification: 178 tests passed, followed by 3 bounded-match diagnostic tests passed; compile and whitespace checks passed. The 30-match canonical legacy JSON hash was unchanged from 7e.4d (1fcf534d70fa25ce6ad407bc1af0bd99da0eeb0f5243e524c8b5f96c8712c3c1). GitHub CI is a separate gate.

## A1 — routine ground receiving (first validated increment; phase still open)

- Replace the moving triangular foot-swing cue for routine ground reception with a timed, neutral-foot technical intent. The existing shared body sweep must generate a real foot contact after reaction; the ball is neither attached nor repositioned. The same contact-response function drives both diagnostics and actual continuation.
- A deliberate ground touch can reduce relative ball velocity and spin, with a provisional maximum velocity change of 12 m/s multiplied by control quality, independent of sprint-speed capability and effective contact mass. It is an engineering approximation of active cushioning, not a measured biomechanical limit, calibrated reception probability, or guaranteed outcome. Existing sustained reach and competing-player checks still decide possession. Airborne, passive, tackle and keeper responses retain the existing impulse model.
- Identical 24-case stationary/start-pursuit lab: 23/24 to 24/24 (12/12 stationary, 12/12 pursuit). Identical already-running lab: 9/36 to 22/36 (33 actual deliberate receiving contacts, 3 contacts before reaction). By initial speed 1/3/5/7 m/s: 9/9, 6/9, 5/9, 2/9; by quality .50/.80/.95: 5/12, 8/12, 9/12. Same 9 m/s launch and predicted foot target; starting speeds are not necessarily contact speeds. Some high-closing-speed failures exceed the provisional touch capacity; do not remove them from the denominator or treat this synthetic sample as a representative match rate.
- The full 179-test suite passed, including deterministic moving control in three directions, an overhit low-quality miss, late/passive contact, actual opposing turnover, shared clock/roster and no teleport. The four-pass continuity test uses seed 1 rather than seed 2 because the latter no longer produces a turnover; the turnover assertion is retained. Compilation and whitespace checks passed. The 30-match legacy canonical JSON regression is unchanged (1fcf534d70fa25ce6ad407bc1af0bd99da0eeb0f5243e524c8b5f96c8712c3c1).
- A1 is **not complete**: ordinary reachable in-motion reception has not been validated against the 90–98% target; the unfiltered moving result is 61.1% (22/36). Next isolate actual contact speed and direction, turning/deceleration, wrong-foot/late intent and physically playable follow-up touches. Do not raise the capacity merely to meet a percentage, start A2, or activate full-match physical authority. The legacy default remains unchanged.

## A1 — prepare movement for a reachable first touch

- Diagnosis: some receivers starting at 3 m/s accelerated to roughly 7 m/s by contact; a player sprinting against or across a pass needs a much larger change of relative ball velocity than a player receiving at normal running pace. Quoted initial speeds must not be treated as measured speed at reception.
- Before the contact, if the existing predicted foot touch would fail the reach/retention check, the player can issue a reaction-delayed movement cue to brake at that predicted point, or aim at the next quarter-second of unimpeded ball travel. Test at most two alternative cues using the existing movement and swept-body trace, keep only a lower relative-speed reachable foot contact, and prefer a playable predicted touch. Neither the forecast nor the cue writes actual position, possession or a completion result. Actual opponents and ball contact still resolve chronologically. The 12 m/s provisional touch capacity, skill mapping, and legacy match path are unchanged.
- Matched moving lab: 22/36 to 30/36 (83.3% unfiltered). 30/33 deliberate contacts controlled (90.9%); three initial-overlap contacts occur before the specified reaction delay and remain passive. Three further failed controls are .50-quality players moving across the delivery at roughly 7–8 m/s at impact. By initial speed 1/3/5/7 m/s: 9/9, 8/9, 8/9, 5/9; by quality .50/.80/.95: 8/12, 11/12, 11/12. Matched stationary/start-pursuit lab remains 24/24. Do not force the remaining difficult cases to succeed.
- Tests now cover a real braking preparation changing the movement cue after reaction, reduced speed at physical contact, no repositioning, and a difficult crossing run that can still fail. Existing low-quality overhit, passive/late, opponent-first, continuity, aerial and other action tests remain. All 179 unit tests, compilation and whitespace checks passed locally.
- The matched deliberate-contact sample reaches the lower proposed in-motion acceptance range, but it is a small synthetic and uncontested scenario; not a professional first-touch rate or a representative match completion rate. Further A1 direction/turn/pressure and follow-up validation remains open before A2 or full-match authority.
- The complete 30-match canonical legacy JSON regression remains identical (SHA-256 1fcf534d70fa25ce6ad407bc1af0bd99da0eeb0f5243e524c8b5f96c8712c3c1).

## A1 — turning and contested reception benchmark (2026-12-20)

Reproduce with `python benchmark_reception.py`. Per-attempt results are committed in `RECEPTION_BENCHMARK_2026-12-20.jsonl` (92 rows). Tested against engine revision 192baa41a3b6db36e17ec54389578d01ca64a5f9; no production physics or legacy changes. All 179 unit tests passed (69.384 s), benchmark clock, finite state, initial ball/body clearance and player displacement assertions passed. Previous 30-match regression hash is retained above; no new legacy run claimed.

### External measurements (not hardcoded probabilities)

| Source and sample | Observed | How to use |
|---|---|---|
| Carling (2010), 30 Ligue 1 matches, 28 players | Reception speed 10.3 ± 0.9 km/h (2.86 ± 0.25 m/s); possession 1.1 ± 0.1 s, 2.0 ± 0.2 touches | Weight future drills around normal running speeds; distinct from contact-event count or time to control. |
| Dos'Santos et al. (2022), 18 EPL fixtures, LiDAR | About 90% of significant turns begin below 5.5 m/s; 63–70% have angles of 120–180° | Use 45/90/135/180° direction-change cues with low/moderate entry speeds and a rare high-speed stress case. Measured turns require deceleration and acceleration; our commanded angles are not measured match turns. |
| SkillCorner / SCOUTED (2024), senior World Cup | 82.9% pressured pass completion; 51.1% difficult passes under high pressure (xPass below 65%) | Context only. These are whole-pass outcomes, not reception success or predefined defender-distance categories. |

Source links: https://doi.org/10.1080/02640410903473851 ; https://doi.org/10.1080/02640414.2022.2109355 ; https://skillcorner.com/articles/making-the-leap-1 . See PHYSICAL_PASS_TARGETS.md for existing pass-length and pressure references. No directly comparable professional first-touch success rate was found; do not grade these equally weighted stress drills against match completion rates.

### Measured synthetic results

| Scenario | Intended receiver controls | Defender controls | Uncontrolled |
|---|---:|---:|---:|
| Moving, corrected initial placements | 33/36 (91.7%) | 0 | 3 |
| Turning cue (0/45/90/135/180°, 2.5/5/7.5 m/s entry) | 23/30 (76.7%) | 0 | 7 |
| Matched stationary pursuit, no opponent | 1/2 | 0 | 1 |
| Defender contest, lane/side/beyond, 1/2/4/6 m initial separation | 7/24 (29.2%) | 6 | 11 |

- Moving: previous 30/36 matched result remains recorded; three starts overlapped the launch ball before reaction. Replace only those three 7 m/s along-delivery launches (9 to 12 m/s): all three now control; all 36 starts clear. Actual contact speed below 4 m/s: 17/17; average 4.90 m/s (stress sample, higher than Carling's 2.86). Remaining three failures are .50-quality cross-running contacts at 6.90/8/8 m/s. Keep them as failures. Historical stationary/start-pursuit 24/24 remains unchanged in the prior benchmark, not rerun here.
- Turning: 0/45/90/135/180-degree cues control 3/6, 6/6, 6/6, 5/6, 3/6. By entry speed 2.5/5/7.5 m/s: 8/10, 8/10, 7/10; actual mean contact speed 3.85 m/s. All .95-quality cases control (15/15); .50 quality 8/15. Every trial uses a 12 m/s launch towards a predicted foot, not a representative distribution of passes or actual completed turn angles.
- Defender contest: receiver first contact in 14/24, defender first in 10/24. By initial separation 1/2/4/6 m, receiver control 1/6, 2/6, 2/6, 2/6; by lane/side/beyond 0/8, 3/8, 4/8. Quality .50: 0/12; .95: 7/12. The matched uncontested delivery itself defeats .50 quality at 12 m/s launch (10.07 m/s arrival). Therefore do not attribute every failed contest to pressure. Lane defenders can legitimately block a pass even when initially far from the receiver. Distances at first contact are logged independently from initial distances.

### Failures found — do not advance authority yet

1. Three nominally successful moving controls (1 m/s initial speed, along delivery, all qualities) register **115 player-contact events each**. One traced case confirms the 114 follow-up events are passive contacts on the same left foot between 0.968 and 1.438 s, not 114 intentional football touches. Initial contact was deliberate; end control at 1.446 s. Only 30/36 moving drills achieve control without this repeated-contact issue. A real two- or three-touch recovery is fine; repeated same-foot contacts nearly every tick are not. Investigate sustained contact/overlap exclusion before calibrating control further.
2. Eight of 24 contest drills have receiver/defender centre separation below 0.5 m at first ball contact, with two at 0.0025 m. This suggests overlapping player bodies, not realistic shielding; the drill deliberately exposes the missing/insufficient player-player separation constraint. Do not interpret the 29.2% control figure as a calibrated pressure outcome until addressed.
3. Test ordinary delivery speeds and matched no-defender baselines before changing the provisional cushioning capacity. Continue to keep contact, subsequent recovery, and pass completion distinct. Next isolate repeated same-foot collisions and player-player separation, then test a multi-touch follow-up and re-run this benchmark unchanged. A1 remains incomplete.

## A1 — contact release, pursuit spacing and length-aware pace (2026-12-20)

Baseline: 246e4abaabd57c8bdf52663a82900a4d5d3d3280. Raw baseline reception data retained. Changes:
- Same-foot chatter was caused by roughly 14–16 micrometre gaps between the swept contact and actual advanced body. Use a 0.1 mm numerical release tolerance only for an already-excluded player, not an expanded collision radius. The three affected cases now have one actual contact event each rather than 115, with successful retention preserved.
- In competitive pursuit, a defender whose planned body target would occupy the receiver's projected body centre approaches from its own side instead. Nominal chest width is derived from the existing body spheres (2 × 1.8 × (.045 + .09) = .486 m); this changes an intent, not a live position or outcome. It is NOT a full player-player collision solver. The original 24 contest cases have zero first-contact separations below .485 m, versus eight before. In the expanded pace drill three side contests at 10 m still have a .4552 m separation, and the full match can still contain unrealistically close teammates. These are open issues, not removed from the data.
- The opt-in physical routine pass aims for 5 + .06 × distance m/s at the target, inverted through the current sliding and rolling law; legacy short launch remains unchanged. The prior pace was 4 + .08 × distance. Preserve execution errors, quality, reaction times, contact geometry and actual outcome. This is a provisional ordinary pace, not a fitted match rate.

See PHYSICAL_PASS_TARGETS.md for real sources/limitations. Published short-pass drills report 11.7–13.3 m/s at 4.2–7.9 m and 20.5–20.6 m/s initial speed at 14 m; the standardized reception drill used 5.28 m/s. These are different tasks, not interchangeable launch/arrival figures. No distance-stratified representative match ground-pass speed distribution has been verified.

| Intended length (m) | Previous launch (m/s) | Routine launch (m/s) | New intended arrival (m/s) |
|---:|---:|---:|---:|
| 5 | 6.24 | 6.91 | 5.30 |
| 10 | 7.89 | 8.40 | 5.60 |
| 14 | 8.85 | 9.44 | 5.84 |
| 20 | 10.10 | 10.65 | 6.20 |
| 30 | 11.97 | 12.32 | 6.80 |

### Reproducible drill checks

Run `python benchmark_reception.py` (92 cases; unchanged coordinates) and `python benchmark_pass_pace.py` (96 cases; paired old/new pace using revised shared contact/pursuit code, 5/10/20/30 m × three receive qualities × four defender layouts). Raw results: RECEPTION_BENCHMARK_AFTER_2026-12-20.jsonl and PASS_PACE_BENCHMARK_2026-12-20.jsonl.

| Scenario | Before control | After control |
|---|---:|---:|
| Corrected moving reception | 33/36 (three had chatter) | 33/36 (no chatter; maximum one contact) |
| Turning | 23/30 | 23/30 |
| Original defender contest | 7/24 | 8/24 (four defender controls, 12 loose) |
| Matched uncontested fast delivery | 1/2 | 1/2 |
| Pace comparison: open | 12/12 | 12/12 |
| Pace comparison: defender 2 m beside receiver | 12/12 | 12/12 |
| Pace comparison: defender in lane | 3/12 | 3/12 |
| Pace comparison: defender 1.5 m beside launch | 12/12 | 12/12 |

Pace comparison alone changes no completion counts (39/48 each). The pass-side drill starts after a known successful strike, so it does not model the kick execution error under direct pressure; do not count it as FIFA pressured pass completion. Intentional contact, interception and subsequent recovery can differ. All original benchmark assertion checks passed.

### Bounded engine comparison

Run `python benchmark_engine_pressure.py 0 1 2 3 8 10` on baseline and candidate; first fixture (Omnitrix vs Titans), four-pass cap, independently seeded RNG. All twelve runs reach cap. Raw records including distance, launch, passer-nearest-defender distance, first contact and outcome: ENGINE_PRESSURE_BENCHMARK_2026-12-20.jsonl. These are six kickoff chains, not representative full matches or independently identical pass attempts after the first action.

| Measure | Before | After | Real-world context |
|---|---:|---:|---|
| All bounded ground passes | 12/24 (50.0%) | 17/24 (70.8%) | Short/medium match completion ~85–86% all heights |
| Passer nearest defender <=4 m (distance proxy) | 6/16 (37.5%) | 9/15 (60.0%) | Senior WC pressured passes 82.9%; different definition |
| Passer nearest defender <=2 m | 6/13 (46.2%) | 8/13 (61.5%) | No direct comparable reference |
| Passer nearest defender >4 m | 6/8 (75.0%) | 8/9 (88.9%) | No direct comparable reference |
| In-lane defended drill, paired pace | 3/12 (25%) | 3/12 (25%) | Difficult high-pressure senior WC passes 51.1%; NOT the same category |

One 0.195 m pass before and two after (0.230 m unsuccessful, 0.181 m completed) are retained in headline denominators. Excluding sub-1 m targets in a sensitivity view gives 12/23 before and 16/22 after. Their presence indicates a remaining close-player/selection issue; do not silently discard them. Passer proximity is a proxy only, not an active contest label; difficulty requires validated xPass or matched situational data. No honest one-to-one SkillCorner rate comparison yet. Need longer representative sample, actual pressure intent and contact geometry, and realistic teammate/defender spacing before authority. The legacy 30-match JSON hash remains identical (1fcf534d70fa25ce6ad407bc1af0bd99da0eeb0f5243e524c8b5f96c8712c3c1).

Verification: all 182 unit tests passed (90.617 s); three added regressions cover grazing contact, close pursuit cues and length/arrival inversion. Continuity test now uses seed 0 rather than 1 to retain the actual opponent turnover assertion (seed 1 no longer turns over). Compilation and diff whitespace checks passed. Bounded opt-in only; no full-match switch.

## A1 — real proximity baseline and pressure-aware decisions (2026-12-20)

The next production change is decision-only: use existing nearest-opponent pressure cue to reduce the weight of forward ambition and increase weight of blocked lanes, while retaining every feasible risky option and the existing skill/decision-based selection. Physical pass options also exclude overlapping teammate body centres / targets immediately occupying the ball vicinity (nominal .486 m chest width); this is target selection, not a player-player collision response. In the previous probe, the 0.181 m pass went to a teammate whose centre was only 0.0081 m from the carrier. Actual player collision/avoidance during continuous play remains open. Legacy decision weights use pressure zero, and outcomes are still resolved by real swept contacts.

Real data: StatsBomb Open Data 360, three Euro 2020 fixtures. Exact attribution, methodology, source SHA and 1,684 derived per-event rows are in PHYSICAL_PASS_TARGETS.md, STATS_BOMB_360_PASS_SOURCE.json and STATS_BOMB_360_PASS_BASELINE.csv. The geometric nearest-outfield-opponent bands now match the engine's launch proximity measurement; real lengths are recorded endpoints, engine lengths are intended targets. Visible-area filtering excludes 523 of 2,207 eligible passes. This is more directly useful than comparing receiver stress cases to SkillCorner's pressured pass completion. It is not an exact mapping to their xPass difficult-pressure category.

Expanded bounded engine comparison: 12 runs per version, 48 attempts per main version, first three fixtures, first fixture seeds 0/1/2/3/8/10; holdout fixtures 1/2 seeds 0/1/2. Before baseline revision 246e4ab; after the 749c6ee contact/pace and the new selection change. All main runs hit four-pass cap. Reproduce engine with benchmark_engine_pressure.py --fixture N SEEDS. Full raw baseline, candidate and rejected experiments are in ENGINE_PRESSURE_EXPANDED_2026-12-20.jsonl.

| Common distance proxy | Original engine | Revised engine | StatsBomb Euro 2020 |
|---|---:|---:|---:|
| All ground attempts | 24/48 (50.0%) | 38/48 (79.2%) | 1602/1684 (95.1%) |
| Opponent <=4 m at launch | 11/27 (40.7%) | 14/20 (70.0%) | 799/866 (92.3%) |
| Opponent <=2 m | 11/24 (45.8%) | 14/19 (73.7%) | 279/315 (88.6%) |
| Opponent 2–4 m | 0/3 | 0/1 | 520/551 (94.4%) |
| Opponent >4 m | 13/21 (61.9%) | 24/28 (85.7%) | 803/818 (98.2%) |
| Length 5–20 m | 13/21 (61.9%) | 16/17 (94.1%) | 1292/1342 (96.3%) |
| Length 5–20 m, opponent <=4 m | — | 4/5 (80.0%) | 665/703 (94.6%) |
| Length 20–30 m, opponent <=4 m | — | 10/15 (66.7%) | 110/115 (95.7%) |
| Length 20–30 m, opponent <=2 m | 6/12 (50.0%) | 10/15 (66.7%) | 36/38 (94.7%) |

The last row is a measurable length/proximity scenario, NOT a model of difficult pass xPass <65%. It cannot be equated to SkillCorner's 51.1%. StatsBomb additionally tags 214/238 (89.9%) passes under pressure; the engine does not yet classify an equivalent active contest. Sample selection and differing recorded/intended endpoints matter. These small bounded chains must not be claimed as fully calibrated match rates. Revised main sample has zero sub-1 m targets (two in original), but too many long ground passes: average 21.77 m vs original 19.48 m and real 13.84 m. Holdout alone improved 12/24 to 20/24; proximity <=4 m improved 5/11 to 6/8.

### Experiments deliberately not activated

- Added a soft 15 m distance penalty to option weight (based on real mean distance); 37/48 completed, 13/21 <=4 m, mean 19.90 m. It did not convincingly improve the pressure benchmark, and kickoff-chain length mix is not representative. Rejected rather than tune the rate.
- Tested a firmer length-dependent curve adding .10 × max(0,distance−10) to routine arrival speed; launches at 20/30 m became 11.42/13.97 m/s, intended arrivals 7.2/8.8 m/s. 37/46 completed, 14/19 <=4 m; one run stopped at restart after two passes. The matched pace lab (FIRM_PASS_PACE_EXPERIMENT_2026-12-20.jsonl, 'routine' label denotes the experimental firm curve) controlled 36/48 vs 39/48 on previous pace; three added loose outcomes at 30 m. Rejected for ordinary passes, so production retains the prior 6.91–12.32 m/s 5–30 m routine curve. A distinct driven-pass intent may be useful later; do not globally increase power to chase a completion rate.

Verification: 182-test full suite passed (105.322 s), additional pressure-choice regression and strengthened bounded turnover/spacing assertion passed in focused run; 183 distinct tests verified across the two runs. Legacy 30-match canonical JSON hash identical (1fcf534d70fa25ce6ad407bc1af0bd99da0eeb0f5243e524c8b5f96c8712c3c1), compile and whitespace checks passed. Legacy unchanged. The geometric comparison gap has been resolved; matching real-world rate and full player-player collision authority remain open. Next isolate long-pass interception/reception and continuous body spacing, rather than applying success rolls or raising strike speed blindly.

## A2 — legal kickoff, collective spacing and pass selection (2026-12-20)

Baseline remote commit e3b813d29b1b785e64b8ec859512656304263e03. Sources and exact measured contexts in PHYSICAL_PASS_TARGETS.md (A2). Under the old code, formation depth was clipped at .49 for every advanced row, producing identical centres and opponents only 1.05 m from the ball. That violates the 9.15 m kickoff rule. In the bounded physical mode only, distribute formation rows across provisional 40 m in-possession / 35 m out-of-possession blocks, with widths 48 / 40 m; enforce legal kickoff placement and retain player movement instead of teleporting them during play. Subsequent targets follow the ball at the action boundary; the current action uses the same physical clock and all actual contacts. The centre offsets of 4 and 8 m and shape dimensions are provisional tactical choices, not measured constants. Legacy play and ball contact physics are unchanged.

Reproduce `python benchmark_spacing_pressure.py` (12 four-pass chains, first three fixtures, seeds 0/1/2/3/8/10 and 0/1/2 on each holdout). All 36 runs across three versions reached four-pass cap. Raw launch snapshots of 22 players, velocities and nominal positions, pass endpoints, intended lengths, outcomes, first contacts, pressure geometry and team metrics are committed in SPACING_PRESSURE_BASELINE_2026-12-20.jsonl, SPACING_PRESSURE_KICKOFF_2026-12-20.jsonl and SPACING_PRESSURE_CANDIDATE_2026-12-20.jsonl. The candidate is the retained bounded implementation. For the isolation experiment, apply SPACING_KICKOFF_EXPERIMENT.patch to the baseline (not to the candidate). No raw rows removed. Team shapes are measured at launch, excluding goalkeepers, not time-weighted. Stretch is mean Euclidean distance from the outfield centroid; area is convex hull. Line groups use nominal player roles, not live tactical roles; nearest player metrics are centre distances and lane clearance is static perpendicular distance to the interior of the intended segment. Close pairs (<.486 m) are a nominal chest-width proxy, not proved collisions.

| Measure | Old baseline | Legal kickoff only | Legal kickoff + compact targets (retained) | Real-world context |
|---|---:|---:|---:|---|
| Kickoff minimum opponent gap (m) | 1.05 | 9.15 | 9.15 | IFAB >=9.15 |
| IP length / width (m) | 44.35 / 57.63 | 50.64 / 51.91 | 39.09 / 45.57 | 31–46 / 35–48 |
| OOP length / width (m) | 43.39 / 52.34 | 46.98 / 50.43 | 35.29 / 43.73 | same heterogeneous review |
| IP / OOP stretch (m) | 25.52 / 24.77 | 25.39 / 23.39 | 20.81 / 19.60 | 7–16; differing definitions |
| IP / OOP hull area (m²) | 2319 / 2051 | 2239 / 2109 | 1557 / 1397 | ~900 review |
| OOP nominal line gaps (m) | 24.00 / 14.84 | 20.93 / 21.86 | 15.22 / 16.99 | 10.22 / 13.30 (not nominal roles) |
| OOP GK nearest (m) | 13.72 | 10.97 | 17.59 | 9–30 context |
| Close teammate pair samples | 35 | 0 | 0 | Not measured in source |
| Cross-team close pair samples | 11 | 9 | 4 | Not measured in source |
| Mean intended pass length (m) | 21.77 | 16.56 | 18.20 | WC all-height 20.5; Euro 2020 selected ground recorded 13.84 |
| All bounded completion | 38/48 | 28/48 | 27/48 | WC 81.3% all-height; not comparable samples |
| Passer gap <=2 m | 14/19 | 4/4 | 6/9 | Euro 2020 selected ground 279/315 |
| Passer gap 2–4 m | 0/1 | 1/4 | 1/5 | Euro 2020 selected ground 520/551 |
| Passer gap >4 m | 24/28 | 23/40 | 20/34 | Euro 2020 selected ground 803/818 |
| After kickoff, mean passer gap (m) | 9.19 | 11.45 | 8.70 | No universal pressure-distance target |
| After kickoff, mean nearest-defender closing speed (m/s) | 1.42 | 2.95 | 2.53 | No verified match distribution |
| Pass length bins <10 / 10–<30 / >=30 m | 4/44/0 | 9/39/0 | 6/42/0 | WC 19.4/62.9/17.7%; bounded ground candidates capped near 30 m |

The more realistic shape reduced width, stretch and overlap but did NOT improve completion vs the old illegal start. Legal kickoff alone explains most of the change (28 vs 27 completions with compact shape); one pass difference does not establish equivalence. Keep the legal shape and compact target experiment in opt-in mode because the measured geometry is better, not because a match rate has been solved. All 12 corrected kickoff snapshots per revised version satisfied own-half, centre-circle and nominal body-separation checks. Live cross-team overlap and excessive stretch remain open; not a full player collision solver.

Critical failure: by pass stage, completions were 10/10/8/10 of 12 per stage before, 9/0/11/8 after legal kickoff only, 9/1/8/9 with compact targets. Intended receivers at the second launch averaged 1.73 m/s originally, 7.51 m/s with legal kickoff, and 7.73 m/s with compact targets. An example (fixture 0, seed 1, second pass) targets the nearer foot at (34.68,26.17) while the intended receiver is moving at 8 m/s; the first contact is an opponent at (36.48,19.87), 3.21 s after launch. This is evidence of a moving-target problem, not proof all misses share one cause. Next isolate passer lead and receiver braking/intent versus lane interception using identical launch frames. Do not increase pass power or add completion rolls. Do not interpret pressure bands, all-height World Cup mix, or these kickoff samples as full-match calibration; PPDA and representative multi-phase 11v11 tracking remain pending.

Verification: 183 unit tests passed with compact targets (77.305 s); 183 passed with the kickoff-only isolation (84.301 s). Focused bounded tests passed with the final compact version (3 tests, 15.590 s), including actual turnover, chronological possession and ball continuity, kickoff geometry and touchline restart. Compile and whitespace checks passed.

Legacy regression: isolated kickoff implementation compared 30 fresh seeded matches (first 30 league fixtures, seeds 0–29) byte-for-byte against the remote baseline: 30/30 identical; concatenated canonical JSON SHA-256 76c4a08e3c433075b3fa64a667be3e4d0035f2ac2269ee6d78725f123400690d (new serialization protocol, not the prior historical hash). Final compact implementation separately compared the first three fixtures with seeds 0–2: 3/3 identical. The changed functions are only involved in the bounded physical path; full 30-match repeat for the final compact variant was not run locally.

## A3 — moving receivers and time-aware ground-pass decisions (2026-12-20)

Baseline remote revision fd0e074e1c895802aa24749141631de0af40fc48. The poor 27/48 bounded completion was not evidence for raising pass power or adjusting the contact impulse. The second-pass receivers travelled ~7.73 m/s, while the aim was their old static foot location. Eight first contacts were the passer's own body (seven failed deliveries within ~0.03 s); numerous other misses came from opponents reaching the lane before the receiver. Some failures were genuine possession contests. These causes overlap; counts are not independent.

Changes, restricted to the opt-in bounded ground build-up mode:
- `passing.lead_target` forecasts the receiving foot using the existing movement integrator and nominal distance-dependent delivery speed (three iterations of approximate mean-speed travel time); no live position is moved. Cap the target at 30 m to keep this bounded ground-pass experiment in scope.
- `physical_pass_options` checks the nominal release against the passer's actual swept body for 36 ticks (0.15 s), with the same post-strike movement target as the live solver. Prefer physically clear options, while retaining a fallback when none is clear. The actual noisy strike and all interactions still run through the original shared solver.
- `lane_margin` estimates projected defender reach at four points along the nominal ground delivery using current velocity, existing reaction cue, acceleration and top speed. The .5 m planning allowance, four flight samples, 3 iterations and 1 m fallback shortlist are provisional decision heuristics, not collision tolerances or measured human response distributions. First prefer positive-margin options; if none exists, rank the least exposed options and retain existing tactical selection within the shortlist. The shortlist is deliberately cautious for routine build-up and does not represent progressive or risky passing policy. It does not predict/assign a completed pass or an actual interception.
- Receiver reaction, turning, braking, contact preparation, cushioning, shared clock and actual outcomes are still supplied by the existing `plan_pursuit` and `plan_receiving_control` pathways. No change to launch-power law, ball physics, movement limits, attributes or legacy selection/outcome math.

### Experiments and independent sample

Reproduce the original 12 chains with `python benchmark_spacing_pressure.py`. Each experiment patch with its matching name applies to the baseline revision independently. Original A2 baseline raw data retained in SPACING_PRESSURE_CANDIDATE_2026-12-20.jsonl. Four variants logged in MOVING_PASS_*_EXPERIMENT_2026-12-20.jsonl; the final refactored build reproduced the lane experiment byte-for-byte in MOVING_PASS_FINAL_2026-12-20.jsonl. Source patches establish the precise experimental variants.

| Measure | A2 baseline | Lead only | Lead + release | Lead + release + lane shortlist (retained) | Continuous lane risk weighting |
|---|---:|---:|---:|---:|---:|
| Complete / launched | 27/48 | 30/47 | 26/47 | 43/47 | 31/47 |
| Completion | 56.3% | 63.8% | 55.3% | 91.5% | 66.0% |
| Second pass completed (of 12) | 1 | 4 | 4 | 10 | 5 |
| First contact with passer | 8 | 3 | 0 | 0 | 0 |
| Completed with intended player | 26 | 29 | 25 | 43 | 31 |
| Mean intended length (m) | 18.20 | 17.51 | 19.01 | 17.17 | 16.68 |
| Mean launch speed (m/s) | 10.02 | 9.76 | 10.11 | 9.71 | 9.58 |
| Forward >2 m (counts) | 12 | 16 | 16 | 13 | 11 |

Each revised variant had one chain stop after its third attempt on a restart; retain that boundary event and the missing scheduled slot. Relative to 48 scheduled pass slots, the retained version was 43/48 (89.6%). The softer continuous risk variant used original tactical weights with forecast geometry and a logistic margin risk (3 m scale); it was rejected because it still chose many physically contested routes in routine build-up. Lead and release in isolation were insufficient; no changes to physical success rules were made to force a rate.

Independent holdout, not used to choose the initial lane shortlist: fixtures/seeds (0,17), (1,19), (2,23), (3,5), (3,17), (4,11), four-pass cap. Replay via `benchmark_spacing_pressure.run(fixture,seed,4)` on the baseline and retained lane patch. Raw labelled output MOVING_PASS_HOLDOUT_2026-12-20.jsonl. Baseline 13/24 (54.2%); revised 21/23 (91.3%, or 21/24 scheduled slots). Second pass 1/6 to 5/6. Own-body first contact 6 to 0. Mean intended length 21.33 to 16.14 m; forward >2 m 10/24 to 5/23. Combined original + holdout: 40/72 (55.6%) to 64/70 (91.4%), or 64/72 scheduled slots (88.9%). No independent evidence yet that the more cautious choice policy is calibrated across every tactical phase.

### Limitations and next gate

- The 81.3% all-height World Cup reference is not interchangeable with this repeated short ground build-up sample. The filtered Euro 2020 ground-pass sample was 95.1%; its selection and recorded-versus-intended endpoint caveats are in PHYSICAL_PASS_TARGETS.md. Do not lower the new success rate artificially to match an all-pass mean.
- Pressure distribution changed substantially: original A2 7/14 completed with opponent <=4 m; revised 0/1. More completed actions reduce turnovers and close contests. Holdout <=4 m: 0/2 before, 0/1 revised. These tiny pressured subsets cannot establish pressured completion, pressing quality or 81–83% representative match calibration. Matched pressure/release/receiving scenarios and broader phase/long-pass mix remain the next gate.
- Mean actual shape at launch, primary sample: IP 40.30 m length / 48.26 m width, OOP 32.41 / 40.93 m (A2 39.09/45.57 and 35.29/43.73). Same shape parameters, different action history. Two nominal close teammate pairs and one cross-team close pair remain; no full body-separation solver. One projected sub-.486 m target was chosen in the no-clear-option fallback and resulted in a failed pass and restart; the holdout encountered a similar failure. Do not relabel or discard these failures. Live overlap and what to do when no feasible immediate pass exists require preparation/dribble/hold-up actions rather than a forced short pass.
- 43/47 completions went to the intended player; 44/47 first contacts were intended receiver. New mean launch speed declined rather than rising. The second-pass intended runners still averaged ~7.99 m/s, so success does not come from silently slowing players.
- 186/186 unit tests passed (89.095 s), including new tests for stationary vs moving target, closing defender margin and own-body release rejection. Final bounded turnover fixture changed to fixture 1 seed 2 because old fixture 0 seed 1 no longer turns over; preserves original turnover, continuity, legal kickoff and no-teleport assertions. Final benchmark exactly equals lane experiment bytes; compile and whitespace checks pass.

Legacy regression: three fresh seeded legacy matches (first three fixtures, seeds 0–2) compared against fd0e074 byte-for-byte using sorted JSON: 3/3 identical. The final compact variant's full 30-match replay was not repeated here.

## Take-off model (jumps and dives)

- Height and distance are not separate formulas. The legs give one push at take-off (`movement.plan_takeoff`, `push_speed`): its vertical capacity comes from the rating (jumping reach, or goalkeeper diving), and a flatter push is faster, V·(1+0.3·cos elevation). From then on the centre of mass is a projectile: height, flight time and distance all follow from the take-off velocity.
- Jumps now keep horizontal momentum in the air, as dives already did; a new cue cannot steer a player who is airborne. Take-off velocity = the run-up kept by the take-off style + the push.
- One-foot and two-foot take-offs: standing, one foot gives about .77 of the two-foot vertical speed; with a run-up both reach about as high, and one foot keeps more of the run-up (.8 against .5). Header planning tries both and keeps whichever makes the earlier real contact. Keepers' catching jumps use two feet.
- Direction: forward and sideways pushes are equal; backward pushes are half as strong. Air speed never exceeds the player's top running speed.
- Keeper dives: the far leg pushes at 27° (low balls) to 49° (high balls) above horizontal, adding sideways speed at take-off; recovery lasts until ground braking stops the slide.
- Sources: Ibrahim et al. 2019 (keeper push 2.7 m/s sideways, 3.1 m/s up; low dives more horizontal); Wakai & Linthorne 2005 (take-off speed falls as the angle rises); J Appl Biomech 1996 and Tai et al. (one-foot versus two-foot jumps); unipodal against CMJ heights (20–21 cm against 34 cm). The constant 0.3 and the 27–49° range are fitted to those figures; the run-up gain (.08/.18 of V at 3 m/s), the kept shares and the backward share (.5) are estimates.
- Not yet modelled: a takeoff-foot preference per player, the free leg raising the take-off height on one-foot jumps, rotation for acrobatic actions (bicycle and scissor kicks), and arm swing adding to the jump.

## Curve running (body module, experimental)

- Inside-foot contact is longer than the outside foot's without any added rule: the turn places both feet outside the body, so the outside leg reaches its limit sooner. Measured in the model: +13% on a 12 m curve at 6 m/s and +4 to +8% on a 20 m curve at 7.7 m/s. Published values are +6 to +12% (Churchill et al. 2015; Chang & Kram 2007; Filter et al. 2020).
- A planted foot's "too far behind" check now measures along the direction of travel. Before, the sideways offset of a curve's wide-planted foot counted as contact used up, so feet lifted early.
- The trunk turns into a curve ahead of the hips, by the heading change of about 0.2 s (`TRUNK_LEAD`, an estimate), capped at 30°. That is about 5° on a 12 m curve at 6 m/s. The arms swing in the turned trunk's plane.
- Not changed: at full sprint the leg's reach caps the touchdown distance (ankle about 0.29 m ahead against 0.37 m measured), so steady sprint contact ends at hip extension, not on the stride rhythm.

## Direction speed caps and movement orientation

- Backward speed is capped at 70% of forward (`BACK_SPEED_SHARE`; Arata: 5.1 against 7.3 m/s; footballers 29% slower backward). Backward acceleration is half of forward (`BACK_ACCEL_SHARE`): handball players take 1.41-1.65 s for 5 m backward against 1.07-1.17 s forward. Simulated backward/forward time ratio: 1.41 over 5 m and 10 m. Sideways stays at `.5*top` (college basketball 5-5 shuffle times).
- An intent can name a point to watch (`PlayerIntent.watch`), such as the ball. The body then picks its heading each tick (`movement.travel_facing`). It keeps watching (backpedal or shuffle) unless turning the hips and running is faster by more than `MONITOR_MARGIN` (0.3 s, an estimate). With 8 m/s top speed and 4 m/s² acceleration, drops up to about 7 m are backpedalled and longer recoveries turn and run. The player faces the point again on arrival. The shadow match and off-ball players in ground duels use it; players no longer face the ball whatever direction they move.
- The pursuit planner also tries the moment the ball passes closest to a player, so a defender standing in the lane meets the ball there instead of relying on a coarse 0.25 s time grid.
- Turnover coverage in the bounded match scenarios (seeds 1-14): 5 of 14 with the old limits, 0 of 14 with only the 70% cap, 7 of 14 with the cap, the lower backward acceleration and the watch-based facing.

## Speed-dependent push-off (body module, experimental)

- Toe-off thigh extension rises with speed, 29°·(1-e^(-v/2.9 m/s)): 15.5-24.7° at 2.8-4.4 m/s (ISBS 2008), 28.7 ± 3.6° sprinting (Frontiers 2019). It bounds single support only. Walking's push-off ends at the other foot's heel strike, and the rhythm then ends contact, so walking is unchanged.
- A running foot alone on the turf also lifts once the stance leg, rolled onto the ball, can no longer reach as far behind it from the height the body's flight and bounce carry. The body no longer sinks to keep a foot down. A trailing swing foot is bounded by the full leg length (folding knee).
- Sprint touchdown: toe .24 ± .03 of stature ahead (Garden et al., ISBS 2022 footballers), ankle .123. The model gives .236-.245 at 8-9 m/s. Pelvis travel 5.0-5.9 cm at 8-9 m/s, 6-7 cm jogging. Slip 0 mm.
- Running contact is longer than before but 10-18% below published contact times. The toe-off positions agree with the segment-angle studies, which imply shorter contacts than the timing studies; not tuned to either.
- Known kink (kept for validation): starting from standing towards 8 m/s, the pelvis rises at up to 1.22 m/s in the first flight phases (about 5.7 m/s), against the 1.2 m/s bound of `test_starting_from_standing_has_no_pelvis_jolt`, and its vertical speed then halves in one tick. While both feet are in the air, a just-lifted foot's need fades over the first 30% of its swing and holds the pelvis down, until the running level takes over at a hard corner. The 30% release is kept; a shorter release (15%) passes the test but has no better justification, so it is not used. To revisit in final validation with a physically justified correction.

## Stopping without overshoot (movement model)

- `step_player_si` picked its desired speed from the continuous profile sqrt(arrival² + 2·brake·distance) at the start of a tick, but moves on the tick's average velocity, so the profile lagged a tick behind and a stopping player crossed the target at 0.4-0.6 m/s. It overshot by about 25 mm, reversed and settled about 0.3 s later. A full player flickered between rest and up to 0.28 m/s after first stopping.
- The desired end-of-tick speed v1 now solves the discrete balance: (v0 + v1)/2·dt + (v1² − arrival²)/(2·brake) = distance, with v0 the current closing speed. Overshoot is 0 mm at 3, 6 and 8 m/s, and the player stops once and stays at rest. No limit changed.

## Shuffle smoothness and trunk inertia (body module, experimental)

- Steady shuffles and backpedals have a smooth vertical path: at most 0.09 m/s change of pelvis vertical speed per tick, 2.7-3.3 cm travel.
- The trunk lean followed its target through a first-order lag, so a step in the push (the movement model brakes at full rate from one tick to the next) set the lean turning at full rate at once. The head's velocity jumped by about 2.1 m/s in one tick as a shuffle began braking. The lean now turns critically damped (`LEAN_STIFFNESS`, 63% of a change after `LEAN_TIME` as before), carried in `Gait.lean_rate`. The jump is gone and gait metrics are unchanged.
- Remaining: the arms are rate-limited without an acceleration limit, so an elbow that starts to straighten as a shuffle stops moves the hand by about 1.8 m/s in one tick. Not changed, since it would alter the validated arm swing.

## Crossover steps: investigated, deferred to Stage 3

Footballers use crossover steps in diagonal movement, defensive recovery, acceleration and shallow cuts (Premier League movement analysis). The body module never lets a foot cross the midline: `own_side` keeps each foot at least `STANCE_NARROWEST` (.04 of stature) on its own side when it lands, during its swing, in the steady gait and in the running level, and a planted foot lifts before the body's midline would pass it.

Not a low-risk change, because that rule is currently the only thing keeping the legs apart:
- No limb-against-limb contact is resolved. Leg separation is only asserted by a test (`test_shuffle_backpedal_and_diagonal_keep_the_feet_apart_and_smooth`).
- The swing is a placeholder straight blend from lift point to landing point (`foot_point`, "until the swing is driven by knee flexion (A4)"). A crossover swing would sweep straight through the stance shin, so it needs a swing path routed in front of or behind the planted leg.
- Choosing a crossover over a shuffle is a movement decision (readiness to reverse against ground covered). The existing turn-and-run choice (`travel_facing`) already covers longer recoveries by turning the hips.

The anatomy allows it: hip adduction to 30° (`HIP_ABDUCTION`) and hip rotation to 45° (`HIP_ROTATION`) are already in the joint solver. Stage 3 plan: leg-to-leg contact between the swing and stance leg zones (preventing penetration, not midline crossing), a knee-driven swing that routes around the stance leg, then lifting the midline rule for crossover steps while shuffles keep their stance. The balance cost should come from the resulting base of support, not a penalty.

## Ball control with locomotion enabled (retest, 2026-12-21)

The ball-control classes (TouchMechanics, SoleControl, StationaryRetention, JointContactSolver, PhysicalControl, ContinuousExecution; 48 tests) were run with `CONNECTED_LEG_GEOMETRY` off and on. The flag is off by default.

- Off: 46 pass. The 2 failures are the documented TouchMechanics carrier issues (standing-start carry, skill 55, and turn, skill 90).
- On, before the fix below: 41 errors. A moving carrier's pelvis drop exceeds the 12 mm boot sole, so the standing layout's foot sphere sat fractionally below the turf, and every limb sweep starting from it was rejected ("Limb outside reach or below pitch"). Fixed in `standing_contact_zones`: a body lowered below standing bends its knees, so its feet stay on the turf. This has no effect with the flag off.
- On, after the fix: 13 pass, 22 fail and 13 error. One cause underlies them: touch, carry, sole and receiving actions are still planned and swept from the standing leg layout, while with locomotion on the legs are posed by the gait. Receivers never reach a controlled state (10 passes), carries do not reach their target with the ball, touches are not planned, and limb probes penetrate the ball by more than 1 cm. Several tests also place the ball from the standing layout's foot, so their setup assumes flag-off geometry.

This is the football-action integration that Batch 4B resumes with, now that locomotion is in place: actions need to start from, and be bounded by, the gait-posed leg (hip, knee, planted foot). Not patched here, per the rule that football actions are not adjusted to compensate for the body.

## Stage 2 locomotion: final targeted validation (2026-12-21)

Body tests: 69 of 70 pass. Movement and match tests (player movement, arrival, rest, orientation, interception, pursuit, shared clock, frames, body contact, bounded match): 63 of 64 pass. The 30-match benchmark was not run.

| v (m/s) | contact (s) | rhythm (s) | pelvis travel (m) | knee (°) | slip |
|---|---|---|---|---|---|
| 1.0 | .840 | .841 | .048 | 10-35 | 0 mm |
| 1.4 | .613 | .613 | .046 | 10-24 | 0 mm |
| 2.0 | .429 | .429 | .050 | 10-16 | 0 mm |
| 2.5 | .286 | .343 | .026 | 19-32 | 0 mm |
| 3.0 | .222 | .286 | .068 | 25-42 | 0 mm |
| 3.5 | .192 | .245 | .067 | 25-41 | 0 mm |
| 4.5 | .150 | .191 | .064 | 25-39 | 0 mm |
| 6.0 | .123 | .143 | .057 | 25-45 | 0 mm |
| 8.0 | .098 | .107 | .050 | 25-50 | 0 mm |
| 9.0 | .090 | .095 | .059 | 25-52 | 0 mm |

Also validated: sprint toe touchdown .236-.245 of stature (measured .24 ± .03); stopping with 0 mm overshoot and no rest flicker; shuffles and backpedals with no per-tick jumps of the trunk or head; inside-foot contact in a curve 9% longer than outside (measured 6-12%); swing feet below 2.5 times top speed, with no one-tick jumps.

### Pelvis start-up kink: root cause (deferred to Stage 4)

`test_starting_from_standing_has_no_pelvis_jolt` still fails at 1.22 m/s against 1.2. Investigation: after an anatomical toe-off at 1.387 s (+0.65 m/s upward, realistic), the pelvis's upward speed falls to +0.04 m/s and then rises to +1.23 m/s within five ticks with both feet in the air: about 60 m/s² of upward acceleration with nothing pushing. A ballistic body loses 0.04 m/s per tick. The swing-foot release is not the cause; the running level is. Its spring-mass bounce (Morin et al. 2005) is timed by the stride rhythm (`duty*period`), but since toe-off became anatomical, running contact ends 8-22% before the rhythm's contact (table above). The bounce keeps applying the stance push while the body is airborne, then switches to its flight arc late and from the wrong state.

Physically justified correction: time the spring-mass bounce from the feet, stance while a foot is actually planted and a ballistic arc from the actual toe-off height and vertical speed. That needs vertical centre-of-mass state on the body and changes vertical motion at every running speed, so it belongs with Stage 4 (momentum and energy validation). The 30% swing release is unchanged, and the test bound is not loosened.

### Default-config regression: restart test fixture

`BoundedPhysicalMatchTests.test_corner_goal_kick_and_kickoff_resume_on_persistent_clock` fails since the stopping fix (519b731). Its seed-8 scenario forces every launch to 35 m/s. With players no longer overshooting their targets, a teammate now controls each overhit ball 4-9 s after launch, once it has rolled and deflected, so no corner or throw-in occurs and the test has no restart to check. The braking fix is verified on its own (0 mm overshoot), so this is a scenario fixture outdated by the movement change. The seed and assertion are left unchanged pending a decision.

### Ball control with locomotion enabled: 35 outstanding integration issues

These run with `CONNECTED_LEG_GEOMETRY` on, which stays experimental and off by default. With it off, all but the 2 documented carrier tests pass.

**Confirmed locomotion-side issues (2):**
- `ContinuousExecutionTests.test_leg_contact_tackle_exists_over_a_range_of_gaps_not_one_distance`: ground contest exceeded its event budget. The attacker's and defender's gait feet pinch the ball between them, 137 passive contacts in 0.44 s. Gait foot placement takes no account of the ball (no step adjustment), and the two-foot pinch is a sustained contact. Stage 3 (sustained contact), then ball-aware foot placement in Batch 4B.
- `PhysicalControlTests.test_loose_ball_can_be_controlled_after_physical_recovery`: contact continuation exceeded its event budget. The ball comes to rest against a planted gait foot, and the resting contact is re-resolved in zero time. Stage 3 sustained contact.

**Outdated action planning, still built on the standing leg layout rather than the gait-posed legs (29):**
- Ground receiving: `StationaryRetentionTests.test_accurate_ground_passes_are_playable_from_stationary_receivers` (6, never controlled) and `PhysicalControlTests.test_ground_receiving_in_motion_and_overhit_limit` (7: 3 never controlled, 4 wrong controlled result).
- Carrying and dribbling: `test_straight_carry_is_repeated_deliberate_touches_with_retained_control` (2, carrier loses control), `test_standing_start_carry_and_turn_reach_the_target_with_the_ball` (2, target not reached), `test_a_carrying_touch_is_a_brief_collision_not_a_sustained_push` (1, 8 contact episodes against at most 3), `ContinuousExecutionTests.test_dribble_is_repeated_touches_not_ball_attachment` (1, no touches).
- `test_turning_carrier_never_sweeps_a_limb_through_the_ball` (3): a limb sinks 2.8-3.3 cm into the ball against a 1 cm bound. The sweep paths are planned from the standing layout; whether the gait leg or the sweep penetrates is to be confirmed when actions start from the body state.
- Retention and control decisions: `test_stationary_receiver_can_retain_a_slow_moving_ball_after_touch`, `test_moving_control_requires_sustained_reach_and_compatible_speed` (retention not ended by an opponent's contact), `test_loose_ball_pursuit_starts_after_cue_and_resolves_earliest_contact` (no control), `test_near_defender_can_make_actual_tackle_and_leg_contact` (no tackle contact).
- Sole control: `test_sole_braking_from_above_leaves_only_a_friction_limited_residual` (2) and `test_sole_drags_a_resting_ball_backwards` (1, no control).

**Test fixtures that assume flag-off geometry (4):**
- `test_closing_limb_after_resolved_contact_is_released_not_passed_through`, `test_grazing_closing_below_release_tolerance_is_not_released` and `test_unstarted_touch_is_revalidated_after_a_contact` place the ball at a 5 mm overlap with the standing layout's foot of a gait-less runner. With the flag on, the boots raise the body 12 mm, so the planned overlap no longer exists.
- `test_foot_sweep_activates_inside_shared_tick`: its sweep timing (more than 1 ms in) assumes the standing-layout limb position.

None of these is fixed by changing locomotion or anatomy. They are to be resolved in Batch 4B by starting every action from the actual body state, after Stage 3 (physical resistance, including sustained contact) and Stage 4 (physical validation).

## Stage 3 physical resistance: audit so far (2026-12-22, still open)

Runs only with `CONNECTED_LEG_GEOMETRY` on (off by default). Outcomes come from impulses, footing and balance; no attribute is compared with another.

### Contact and balance

| Mechanic | Now | Research | Status |
| --- | --- | --- | --- |
| Trunk contact | spring and damper, equal and opposite, at its own point and height | Seminati et al. 2016: 2.4-3.4 kN, about .1 s | validated against a tackle bag; no football shoulder-charge forces were found |
| Turning | off-centre hits turn a body until its boots stop it | boots 27-59 N m at 580 N | approximate |
| Grip | horizontal push at most .97 of load | .97 ± .19 | measured value |
| Hardest push | 1.8 + 11 x strength N/kg | footballers 10.1, recreational 6.2 (PMC9331346) | fitted to two points; the ratings put on them are estimates |
| Recovery | feet push only from where they stand; steps cover the rest; falls past the measured recovery lean | Cyr & Smeesters 2009, Hof 2010 | approximate |
| Preparation | a collision seen coming has a standing player set a foot | Santos et al. 2010 | direction right, size below the measured 1.6 times |

### Arms

Before: arms only swung or balanced. Shoulder-to-shoulder contact, sustained trunk pressure and balance recovery existed; holding off, pushing, pulling, holding and letting go did not, so heads and chests met first.

Now one mechanism, `Reach(player, push, grip)` per arm (`PhysicalPlayer.arms`), is an intention only. The arm solver poses the arm within its joint limits, and the hand's force acts equally and oppositely on both bodies through the same balance and fall model as any contact.

- Hold off: a small push. Shove: a large push. Hold: grip only. Shirt pull: negative push with grip. Let go: no reach.
- Limits: 250 N push and 400 N pull for average men (Das & Wang 2004), scaled by strength, mass and tiredness; the force builds over about .1 s, falls as the arm shortens faster, and stops at full extension. Nobody means to push harder than their feet and closing momentum hold. A stretched hold pulls until the grip tears. Grip strength, hand friction and the stiffness of a stretched arm and shirt are estimates.

| Scenario | Result |
| --- | --- |
| Shove, both standing | up to 94 N a hand; behind: no ground lost; front: .12 m |
| Shove from 2.5 m/s | up to 430 N a hand; the standing opponent falls. Strength 95: 2.03 m; 40: .74 m and stays up. 95 kg opponent: .68 m and stays up |
| Arm held out against a 1 m/s walk | no less ground lost: .62 m without, .61-.63 m with (72 runs). An earlier single-run figure of .38 m against .74 m was not representative |
| Hold on a player setting off | 289 N a hand; stopped at arm's length; free once let go |
| Shirt pull while sprinting | about 400 N, 1.2 m/s taken |
| Heads | 12-28 cm apart in shoves; 10 cm overlap in chest-to-chest pushing without arms, none with them |

### Sliding tackle

- Was: the whole body tipped flat back with its legs still in mid-stride, so it rested on one bent leg with the hips up and a boot at chest height.
- Now (body module only): it slides on seat and outer thigh, one leg folded under, the other leading. The planner tries both legs, each from the stride that has it in the air, and every moment until the slide stops, and takes the first that puts a foot on the ball. The trunk lies back 30 degrees with the ball close and up to 75 at full stretch, where it also rolls 30 degrees onto the folded leg's side with that forearm or hand to the turf. Angles are read off photos, not measured.
- Rasher slides are the player's choice (`trail`, `drive`): both legs straight ('along', two-footed), a leg either side closing in .35 s ('apart', scissors), and a push off the standing leg for one ground contact. That push adds about .9 m/s from 3 m/s and .4 from 6. Straight locked legs meet a leg with the body's stiffness, not a bending limb's.
- The hips fall freely from the speed the stride gave them (about .4 s), and only then does the turf slow it: it was braked in the air before. Up in .7 s (estimate).
- Getting up (28 December 2026). Was: he stopped dead, then swung up straight as a plank in .7 s, and no shove could fell him meanwhile. Now, from photos of players doing it: he sits up over the hand on his folded side, sets down the foot he led with, comes up off the other shin, bowed over his feet, and steps that foot under. He begins while he still slides his last .2 of stature, which carries him over his feet, so he is up .4 s sooner after the same slide (6.9 m at 23 km/h). Hip height follows from where his legs and seat meet the turf. The order of the limbs and the .7 s are still set, not forces. In the second half of getting up, after a slide or a fall, his feet answer for his balance again: shoved at 10.8 km/h then, he goes down within .1 s from the side or behind, as one standing does; before, he never did.
- What it does to the other: a swept foot now goes along with the body sweeping it and cannot land until that is clear (it was put straight back through the slider). With both legs taken, the hips drop, and a step that lands with them dropping faster than Yang et al. (2011) found recoverable does not hold: speed / sqrt(g stature) over hip height / stature, .25 when balanced, less when not.
- Checked against a standing player at 6 m/s, five lines .1 m apart: ordinary 3 falls, two-footed with a full push 1, scissors with a full push 4; at 3.5 m/s ordinary 2. In each fall both legs were taken. Which line falls depends on where the feet are, so five lines do not rank the kinds.
- Keeping the ball (`keep`): with the ball running the same way, the foot goes round it on the player's own side, turns up to 85 degrees across its path and stays in front. Turf slows the slider (.5 g) more than the ball (.8 m/s2), so the ball settles against the foot and stops with them; nothing holds it there but contact. The outer foot does it toe first, the near one heel first. The plan is played through before it is chosen, and taken only if the ball ends within a body length. In 8 same-way cases at 5 and 6 m/s it kept the ball in 6, .9 to 1.5 m from the hips; the others were played as an ordinary slide.
- Feet and height: the toes point by default, as coaches teach, or come up square to the shin, studs first (`studs`). `leap` sends some of the push upward: 1.5 m/s keeps the whole body off the floor for about .5 s in an ordinary slide, .1 to .3 s in two-footed ones and scissors. The folded leg goes under the seat or out to the side from where the stride left it, the free arm goes out for balance, and the other only props when the body lies far enough back.
- Fixed with it: planning moved the player in steps longer than a tick, so the landing came at the wrong height and the body jumped (up to 160 m/s in one frame). A tick left with only rounding error (1e-17 s) divided by zero in the gait.
- Open: nobody chooses the rash kinds yet, and the referee judges them like any other slide; the slider is not hurt or thrown by its own lunge; the propping arm bears no weight; it keeps most of its speed through the other's legs. A hook takes 3 to 7 s to plan, too slow for matches. The true hurdler's fold, thigh out flat to the side, needs hip rotation the leg does not have. A leg hit gives its whole push in one tick, so its peak force means nothing; compare its impulse.

### Shove

- Was: 161 N after 1.6 s, the pusher upright, the opponent unmoved. The feet went back only for a push already felt, and the push was held to what the feet could give, so each waited for the other.
- Now the feet go where the meant push can come from as the hands reach out, for .5 of the player's hardest push (`ARM_EFFORT`, estimate; Halim et al. 2022 measured 233 N in young men). A hand the body meets on its way counts as on it; before, it had to come within 2 cm of one spot, so the chest arrived first.
- Standing: 380 N by .6 s, 454 N peak, 24 degrees of lean, a foot .4 to .5 m back; the opponent goes .46 m. Real pushers set one foot back and lean about it (Chaffin et al. 1981). Stepping in, single runs of 1.6 s: average pusher moves an equal .81 m, strength 95 1.23 m, strength 35 .20 m; a 95 kg opponent goes .27 m, a 62 kg one 1.11 m.
- From a run at 1 to 2.5 m/s the opponent falls, and the pusher then trips over them if still running on.
- Open: an arm held out still does not keep a side-on shielder up, and a marker holding a runner still falls.

### Friction between bodies

- Was: touching bodies pushed straight apart only, so a player slid round another as if both were oiled.
- Now each pressed contact also resists sliding, by a share of the force pressing it and never by more than stops the slide. It acts at the point of contact, so it turns a body as well as slowing it, and it is equal and opposite. Swinging legs and hands are left out: hands have their own grip.
- Single runs, grip 0 against .5: walking round a shielder's back at 1 m/s, .2 m off centre, the walker got past at 1.38 s, now not within 1.4 s; brushing past at 4 m/s, .45 m off centre, slowest speed 3.34, now 3.16 m/s. Wider or faster runs still get round, a little later.
- `test_a_shoulder_bump_staggers_the_lighter_player_more` now averages ten starts: one bump turns on where in the stride it lands. Over 30 starts the lighter player swayed more on average both without friction (.46 against .35) and with it (.51 against .34).

### Leaning into contact

- Reported at first as making falls worse. That was a mistake in the comparison: the foot had been set towards the defender, not away from them. No code was changed.
- Side-on against a defender who keeps driving, 9 starts each, foot set away: leaning away (.2 rad) gave .65 m of ground in 1 s and 8 of 9 fell in that time; leaning in (.4 rad) gave .18 m and 2 of 9 fell. With the foot towards the defender leaning in also gave less ground (.50 against .79 m) but fell more (6 against 2 of 9 by 1.8 s).
- Those falls came from the fault below, now fixed.

### Giving ground side-on

- Was: a player the push was too much for could only topple. The part of the push its feet could not answer built up as falling speed, and its feet never followed it, so being overpowered and falling were the same thing. It also lifted the propping foot in its turn, or to tidy its stance, with nothing else holding it up.
- Now (`PhysicalPlayer._braced`, `body.step_gait`): what its legs and grip have left over drives it the way it is toppling, so it moves off its spot and topples that much less; and while a body presses on it, it keeps the propping foot down until the other foot holds as well or the body has come over it. No new outcome: ground given, sidesteps and falls all come from the same balance state.
- Research: people pushed for longer than about 1.5 s step at a force of only about a tenth of their weight (Journal of Biomechanics 2018, S0021929018303580), young adults with one sidestep (PMC6501204); lower and wider bodies hold more in a scrum, and players reposition their feet in it (review, PMC7249338).
- A 76 kg defender driving non-stop for 1.8 s, 6 starts each. "Beaten" is the defender getting past to the side:

| Shielder, or defender where named | Held (<.3 m) | Gave ground | Beaten | Fell | Mean ground, m |
| --- | --- | --- | --- | --- | --- |
| Level, low, far foot out, lean .25 | 1 | 3 | 2 | 0 | .62 |
| 65 kg | 0 | 4 | 0 | 2 | 1.13 |
| 90 kg | 5 | 0 | 1 | 0 | .08 |
| Strength 45 | 2 | 2 | 2 | 0 | .40 |
| Strength 95 | 0 | 4 | 2 | 0 | .62 |
| Balance 45 | 1 | 4 | 1 | 0 | .61 |
| Balance 95 | 1 | 3 | 2 | 0 | .59 |
| Tired | 2 | 1 | 1 | 2 | .40 |
| Defender 95 kg, strength 95 | 0 | 5 | 0 | 1 | 1.20 |
| Defender 62 kg, strength 45 | 6 | 0 | 0 | 0 | .02 |
| Leaning in .4 | 4 | 1 | 1 | 0 | .12 |
| Leaning away .2 | 0 | 6 | 0 | 0 | 1.46 |
| Upright, feet level | 0 | 6 | 0 | 0 | 1.87 |

- Run into instead, 6 starts each: at 2 m/s none fell, at 3.5 and 5 m/s all did.
- Mass and posture decide it. The shielder's own strength and balance hardly do: over 10 more starts strength 45, 75 and 95 gave .21, .23 and .23 m. Where the feet are limits the push before the legs do, so extra strength has nothing to push from. Whether that is too little is open.
- Joint resistance is only the leg-force and bracing limits; knees and ankles do not buckle sideways. Samples are small and nearly level starts can go either way.
- The Hazard step and fall counts elsewhere in this file were measured before this change.

### Lateral balance and recovery

- Was: every tested hit above 3.5 m/s put the shielder down; strength was never checked against the joints; the feet answered a knock the moment it came, for everyone; a rescue step swung .2 s in any direction and could land .16 s after the hit; agility and reactions had no part in it.
- Now:
  - `body.leg_gives` (was `leg_bears`): a planted leg pushes only as hard as its hip, knee and ankle can hold, fore-aft and sideways, from published joint strengths (hip 2.3, knee .5 by muscle and 1.3 by its ligaments, ankle .4 N m/kg sideways). Strength and tiredness scale the muscle part.
  - The body topples as a body with its own inertia, a pendulum 1.24 leg lengths long, not as a point (Massen & Kodde 1979, in Hof 2005).
  - `PhysicalPlayer.latency`: a knock not seen coming goes unanswered for .13 s, longer or shorter with the player's reactions (130 +- 20 ms, PMC7815571). One seen coming is answered at once.
  - Rescue steps swing .16 s forwards or back and .27 s sideways (McIlroy & Maki 1996), a tenth more or less for 25 points of agility (estimate). The balance attribute's own range is narrower for it, so nothing is counted twice.
- Two old faults found on the way: a foot jumped as a falling body landed (its hips now ease out), and a limb's speed over a rounding error of time could reach 1e14 m/s (such slivers are now skipped).
- Hardest sideways knock survived (over .1 s, at the centre of mass, 4 stride phases, 24 profiles):

| Player | Standing, m/s | Running 4 m/s | Against the norm |
| --- | --- | --- | --- |
| Norm (75s, 1.80 m, 76 kg) | 1.79 | 1.70 | |
| Balance 45 / 95 | 1.70 / 1.88 | 1.60 / 1.79 | -5% / +5% |
| Strength 45 / 95 | 1.74 / 1.84 | 1.65 / 1.74 | -3% / +3% |
| Agility 45 / 95 | 1.70 / 1.88 | 1.60 / 1.79 | -5% / +5% |
| Reactions .34 / .20 s | 1.70 / 2.02 | 1.55 / 1.88 | -5% / +13% |
| Tired (.85 fresh) | 1.55 | 1.46 | -13% |
| 1.68 m, 66 kg / 1.95 m, 89 kg | 1.74 / 1.88 | 1.74 / 1.79 | -3% / +5% |
| All 45 / all 95 | 1.46 / 2.21 | 1.37 / 2.16 | -18% / +24% |
| Hit at the shoulder / thigh | 1.23 / 2.49 | 1.18 / 2.54 | -31% / +39% |
| Pushed from behind / in front | 2.63 / 1.27 | 2.49 / 3.48 | +47% / -29% standing |

- Mass changes the blow needed, not the speed: 68, 76 and 88 kg go at 122, 136 and 157 N s.
- Steps: standing, always a sidestep with the near foot (what young adults mostly do, Mille et al. 2005). Running, half are sidesteps; when the free foot is on the wrong side it lands narrow or across the other. A crossover does not yet swing round the standing leg.
- Shielder set low, run into (4 starts each, before the reaction and step-time changes): falls at 2, 2.75, 3.5, 4.25 and 5 m/s were 0, 1, 1, 3, 4; at 90 kg 0, 0, 0, 1, 4; at 65 kg 1, 1, 3, 4, 4.
- Drawn from the engine's shapes: the sidestep, shielding, Hazard and late-tackle scenes read right. Falls do not: the body goes over straight, arms at its sides. Bodies also overlap, up to 17 cm (thigh in thigh) while both are up and 22 cm (shin in hip, hip in head) once one is down. Both belong to the falling and non-penetration work.
- Not done: how far results depend on the friction estimates (body on body about .5, boots .97), and the wider Hazard, shielding and tackling counts after these changes.

### Falls, rolling and holding what was hit

- Rolls go along the body, over shoulder and back. A body goes end over end only if a hit lifts it over the end of its own length. No spin is added for show: it comes from the hit, turf friction and momentum. Only one who makes the most of a fall (`theatre`) helps the roll on. A rolling body is no round log: each side it lands on takes a share of its spin (.4 a radian, a hexagonal prism's), so the faster it rolls the more it loses, and the steady hold of the turf is less (.012 of stature for .02) (28 December 2026). Of 18 falls at each speed, 20 km/h went from 1.4 turns on average to 1.2, 25 km/h from 2.1 to 1.4 and 31 km/h from 2.6 to 1.4 (at most 1.9); making the most of it at 29 km/h, 3.8 to 2.4. A higher steady hold alone (.03) stopped a sprinter who falls straight ahead short of the three quarters of a turn the test asks.
- With no foot down, a knock below the middle turns the body over its legs at once. The trunk and head move passively before the muscles answer: about 60-80 ms in rear impacts (O'Driscoll Olive et al. 2019).
- A contact above 3 m/s is felt at the part it struck (9 m/s is the most). Getting up waits, and after a hard one (from 25 km/h, about the hardest third; sooner for one who makes the most of it) both hands go to that part and a hurt leg is drawn up, once it no longer rolls fast. `theatre` lengthens this but nothing sets it yet: it belongs with hidden attributes.
- Slides that brought a sprinter down: from the side at 8 m/s about .6 of a turn, front side at 7.5 m/s about .8, from behind at 7 m/s 1.8 to 5.3 turns over 5 to 9.5 m. He is falling .06-.24 s after the hit (about .6 s before). These were measured before the hop below; a runner who sees the slide may now hop it.
- Reference: 34 match clips downloaded, 25 studied as stills (none is in the project). None clearly shows a mistimed slide at full sprint, so the roll counts at that speed rest on the physics and on written accounts of single falls.

### Hopping a slide seen coming

- A runner who has seen a slide or a fallen body for his reaction time, and is not already off balance, pushes harder off the foot he stands on and draws his feet up. It is the running stride with a higher take-off, limited by how much push that foot has left and how well he jumps. He can still be clipped in the air.
- 27 slides, one runner at 6.5-7 m/s:

| Runner | Hopped | Clear | Clipped, stayed up | Fell |
| --- | --- | --- | --- | --- |
| Reaction .2 s, from the side or front (6) | 6 | 2 | 1 | 3 |
| Reaction .35 s, from the side or front (6) | 2 | 0 | 1 | 5 |
| From behind, either reaction (6) | 0 | 0 | 2 | 4 |
| No hop allowed, all nine | 0 | 0 | 4 | 5 |

- So a hop is no guarantee, and against a slide that would only have clipped him it can cost more than it saves. Young adults stepped over a sudden obstacle about 20% of the time with .2 s of warning and 97% with .45 s (Chen et al. 1994).
- A leg fully taken up with stopping a collapse still drove the body back under its trunk, so a clipped runner sped up from 7.7 to 8.8 m/s while falling. That push now has only what the leg has left, as the running push already did.
- Small knocks at 5 m/s: hits of .5-1 m/s sideways cost 9-26% of the balance limit, 2 m/s about half (a 2 m stumble, stays up), 3 m/s a fall. A player standing still and quite unaware is on the edge at 1.8 m/s (4 of 6 fall; 3 of 6 before the falls were reworked) and never falls at 1.2 m/s.
- Open: it is a reflex, not a choice. A runner clipped at 8 m/s can go on for most of a second with his hips 30-40 cm low, hardly slowing. Letting a bent leg push less (it does: peak squat force falls from 150 to 90 degrees of knee angle, Palmer et al. 2017) ended that but put players down after a 1 m/s knock, so it was taken out. Reference: Pexels photo 37980266, a player striding over an opponent on the turf, arms out.

### Keeping clear of a slide

- One reaction, `PhysicalPlayer.avoids`: once he has seen it for his reaction time, he weighs up small changes of velocity in eight directions (sideways, back, on, and between) and a hop, and takes the smallest that clears where the slide will be. So the same rule steps aside, holds back with shorter steps, speeds past or hops.
- Time and feet decide. A runner steers as a foot lands, to the left off the right foot and to the right off the left one: steering has to be planned a step ahead, stepping over does not (Patla et al. 1991). His own acceleration, braking, turning and jump limit all of it. Arms come from the lean and, in a hop, go out.
- From standing or walking he dips, then drives up off the feet he has down, at 2.3 body weights off two and 1.8 off one (estimates). A 2.2 m/s hop takes .47 s to leave the turf.
- 60 slides, reaction .25 s, crossing his path .65 or .8 s on, 12 at each speed:

| Speed, m/s | Changed course (clear) | Hopped (clear) | Did neither (clear) | Fell |
| --- | --- | --- | --- | --- |
| 0 | 12 (11) | 0 | 0 | 0 |
| 1.5 | 12 (10) | 0 | 0 | 1 |
| 3.5 | 6 (4) | 5 (5) | 1 (0) | 0 |
| 5 | 6 (6) | 5 (4) | 1 (1) | 0 |
| 7 | 6 (5) | 6 (1) | 0 | 1 |

- With .55 s, a standing player rarely gets away. He almost never hops: a step aside costs less. With steps switched off the hop works, but he often comes down on a tackler who has stopped under him.
- Fixed on the way: with both feet down after a hop the foot that had just landed lifted again, and the runner fell with nobody touching him; an arm told to hold itself when it was the part hurt crashed.
- Open: he sees only bodies on the ground, not a standing tackle.

### Avoiding the tackle or taking it

- Three ratings of the mind steer `avoids`; none touches what the body can do, and there is no dice roll.
- Anticipation (`reading`): how much of the slide's slowing down and laying out he allows for. Read badly, it goes on as it is now. It also shortens his reaction, as before.
- Decisions (`judgement`): how many ways out he thinks of, from two (on, back) and a hop to all eight.
- Bravery: the most he changes his velocity by to be spared a hit, from 1.1 of the hit's speed for the most timid to .3 for the bravest (estimates). If the least way out costs more, he takes it. Injury fear and risk-taking do shape contact behaviour (Dane et al. 2023; Patenteu et al. 2023), but no study gives these numbers.
- Bravery already existed but nothing read it, and it was strength plus decisions: a strong player was brave by definition, and decisions counted twice. It is now ambition plus how he takes big matches, with a little for the traits aggressive, blocker and leader. Range 18-99, middle 70.
- Getting set for a hit he sees coming, his arms now come up towards it. That showed that arms changed length by up to 5 mm when thrown out with the trunk leaning; fixed in `connected_arms`.
- 20 slides, .7 s off, reaction .25 s, one rating changed at a time, the others average:

| | Moved | Hopped | Took it | Clear | Clipped | Fell |
| --- | --- | --- | --- | --- | --- | --- |
| Average | 8 | 12 | 0 | 13 | 4 | 3 |
| Anticipation low / high | 5 / 10 | 12 / 10 | 3 / 0 | 11 / 13 | 4 / 4 | 5 / 3 |
| Decisions low / high | 6 / 8 | 12 / 12 | 2 / 0 | 12 / 13 | 3 / 4 | 5 / 3 |
| Bravery low / high | 8 / 3 | 12 / 12 | 0 / 5 | 13 / 6 | 4 / 6 | 3 / 8 |

- Open: bravery only costs him here. What it buys, staying on the ball, needs him to weigh the ball as well. Low and average bravery act alike at this distance; they part only when time is short.

### Limbs that moved too fast

- Measured over 25 scenes of slides, falls, trips and a pile at 240 frames a second, any body part above 20 m/s relative to the body: 292 frames before, the fastest 112 m/s; 72 now, the fastest 49. The earlier figure of 29 m/s here was too low: it came from too few scenes. Plain running at 7 m/s peaks at 16.
- Causes, each fixed where it arose: a hop still held the foot up when it landed; a hurried swing had no limit once both feet were off the turf; a falling body went on following its stride's plan as it slowed and turned, which moved the feet about; the knee and elbow flipped over when a foot or hand passed close to its own hip or shoulder; a shoulder at the edge of its range jumped to another pose.
- Now a falling player's feet stay where they were, or swing on for about .05 s and drop. His hands go round the front of the shoulder, and an arm he lies on tucks in. Hips sinking past the knees are a fall even with a foot down, since the knee is then on the turf.
- Side effect: clipped runners fall more often (table above), because their legs no longer come through faster than legs can to save them. No target was set for that.
- The 49 m/s frame was one of many: the same pile from 20 slightly different starts gave 38 frames above 20 m/s, the fastest 100. Now 11, the fastest 35; the 25 scenes give 65, the fastest 28. Causes: a swinging boot caught again snapped back to the way it pointed when it left the turf; a planted foot the body had left out of reach lifted from its old place instead of where the leg had it; a boot turned the long way round as the body turned past it; a rolling man's hands jumped to each new place they were wanted, and his elbow flipped when that was up behind his back. Hands now travel there at 6 m/s at most, round the front (an estimate), and no further back than straight up (AAOS shoulder range).
- Left: swings of 20-28 m/s after a clip or in a slide, and one 35 m/s foot as a fall starts.

### Running on in a crouch after a clip

- Was: of 24 sprints clipped at 7-9 m/s, 14 caught a leg and stayed up but for one. Six of those ran with the hips over 15 cm low for more than .3 s, the longest .78 s. At 9 m/s a foot is down for about .08 s, so holding the body up already takes about 4.1 of the 4.5 body weights a leg can push.
- Now a runner whose hips are too low keeps each foot down for as long as the leg reaches, pushes off both when both land together, and slows to a speed at which its legs can raise it (`body.rising_speed`). No leg is stronger. After a trip people push up off the support leg and rise over the next steps (Pijnappels et al. 2004; Debelle et al. 2020).
- Two swept legs used to restart their swings together, so the runner drew both knees up like a hop. Now a caught leg comes down on its own beat of the stride, and the other goes ahead of it.
- A leg taken from it brings a runner's arms out .15 s later at .6 of a fall's throw however little it tips, the arm away from a single caught leg furthest: shoulder muscles answer a trip within .1 s, most on the untripped side (Pijnappels et al. 2010), and young adults' arms raise the centre of mass and take up 13% of the rotation (Roos et al. 2007). How far they come out is an estimate from film.
- Same 24: four over .3 s, the longest .40, no falls. Plain running at 3-9 m/s is never slowed. Knocks at .5-2 m/s still fell nobody, and at 3 m/s still do. The pile above now gives 19 frames over 20 m/s rather than 11, the fastest still 34.

### Knowing who is behind

- Was: a player got ready only for what was within 100 degrees of where it faced, and any touch, however light, stopped it getting ready at all.
- Now it keeps in mind whoever it last saw or touched, less and less surely over 2.3 s, the time footballers go between looks round (.44 a second, Jordet et al. 2020; the even fade is an estimate). Neither sight kept in mind nor touch tells it anything sooner than its reaction time. `PhysicalPlayer.notices` lets decisions add a look over the shoulder; nobody chooses one yet.
- Run into from behind at 2.5 m/s, 15 starts each: moved 1.05 m unaware, .81 m having looked just before; falls 5 against 4. At 1.8 m/s no difference: the memory had faded by the hit.
- A hand on the back from a slow marker doubles how braced it is when the body arrives (.6 to 1.2 m/s2) but hardly changes the result. A hand that lands .16 s before a fast barge is too late to help.

### Wetness

- One number a player, `wet`, 0 dry to 1 soaked, moved on once a match minute (`movement.wetness`). It gains from the workload that already tires the player, less as it tires, more with recent sprints and heat; it dries with air and wind. Players come on damp from the warm-up and dry a little at half-time. Rain adds by its rate and the time spent in it.
- Sources: 1.0 l/h in a cool match (BJSM 2011;45:A13); 1.6 times as much at 43 as at 21 C (Mohr et al. 2012); trained players sweat sooner and more (Baker 2017), so stamina adds up to a tenth. What kit holds, drying and the area rain falls on are estimates.
- At 15 C in a match: .32 after the first minute, .70 at 45, .56 after the break, .64 at 90 with substitutes. At 35 C it is soaked by half-time. Rain at 3 mm/h soaks in about 25 minutes, at 10 mm/h in under 10. Matches have no weather set yet, so they use 15 C, still and dry.

| Surface | Dry | Soaked | Basis |
|---|---|---|---|
| Skin on cloth | .42 | .70 | dry measured (Gerhardt et al. 2008); soaked was .91 at light pressure, and wet skin grips less when pressed harder, so .70 is an estimate |
| Cloth on cloth, skin on skin | .45 | .55 | estimates; knits grip more when damp, up to a limit (Oglakcioglu & Marmarali 2008) |
| Hand gripping a shirt | unchanged | unchanged | a closed fist; no measurement found either way |

- Identical scenes, dry, half wet and soaked: standing chest to chest and shoves identical; shoulder to shoulder -.11, -.13, -.13 m; walking round a back .68, .57, .47 m ahead. Brushing past at 4 m/s (12 starts) slowest 3.54, 3.47, 3.38 m/s, with the same 8 of 12 falls.
- "Soaked costs as much as 25 strength points", said here before, was misleading and is withdrawn. Change in the runner's (or shielder's) lead from dry, 9 paired starts, +- standard error, m:

| Scene | Wet .3 | Wet .7 | Soaked | Own strength 50 for 75 |
| --- | --- | --- | --- | --- |
| Brushing past | -.12 +- .04 | -.22 +- .09 | -.33 +- .11 | -.13 +- .04 |
| Round the back | -.01 +- .00 | -.01 +- .02 | +.01 +- .03 | +.02 +- .02 |
| Side-on shielding | -.02 +- .01 | -.02 +- .02 | -.04 +- .03 | -.00 +- .03 |
| Shoulder to shoulder | +.01 +- .00 | +.01 +- .01 | +.02 +- .01 | -.17 +- .04 |

- So no one exchange rate exists. Wetness matters only where bodies slide past each other, strength mostly where they push. Wetness is also shared by both players, while strength is one player's edge. Matches run from about .3 to .7, worth about .1 m in a brush, against .64 m between one start and another. The effect itself stays as it was: proportionate, only wrongly described.
- Rain does not yet wet the ball or the pitch.

### Hazard step and staying on the feet

- Fixed: a step taken for a hit seen coming, or under another body's push, now has a rescue step's speed; before, a ready player was caught with the supporting foot in the air. A foot already planted wide on the side of the push raises the fall limit by what it holds over the .3 s a step takes (Hof et al. 2010). Rescue steps keep their speed from tick to tick, and curves no longer count as falls. The largest single-frame foot jump seen is about 7 cm (.57 m before).
- 24 defenders at 1-4 m/s, the same each time (small samples):

| Shielder | Shielder fell | Defender fell | Shielder still in front |
| --- | --- | --- | --- |
| Waiting, unaware | 18 | 0 | 24 |
| Waiting, not set | 17 | 0 | 24 |
| Waiting, set wide and low | 15 | 0 | 24 |
| Bursting across at 1.5 m/s and into the defender at 1 m/s | 1 | 1 | 3 |
| Bursting across at 3 m/s and into the defender at 1 m/s | 0 | 2 | 3 |

- In the burst (20 runs each), mean peak imbalance: balance 95 .39, 35 .46; strength 95 .41, 35 .44; 90 kg .36, 62 kg .48; tired .55, fresh .42; low hips .44, upright .40.
- Open: a waiting shielder still falls often; the bursting one usually lets the defender past; low hips show no benefit; anticipation has not been tested since the fix; opponents behind are not sensed; the running version is little tested.

### Referee

`physics_clock.arm_contacts` reports what hands gave and took, without judging. `discipline.arm_challenge` judges separately: holding once it has impeded (.3 m/s taken), pushing careless, reckless or excessive at .5, 3 and 5 m/s given. These bands are model assumptions; Law 12 gives none. Neither is called by the engine yet.

### Attributes

| Attribute | Physical path |
| --- | --- |
| Weight, height | momentum, inertia, reach, centre of mass |
| Strength | hardest push, arm push, pull and grip, part of recovery |
| Balance | recovery limit, arm balance |
| Stamina, fitness | freshness scales strength and balance; movement limits |
| Pace, acceleration, agility | movement limits only |
| Anticipation, decisions | reaction time, so how early a player gets ready |
| Bravery | none on the body: whether he takes a hit (above) |
| Aggression, composure, temperament, dirtiness | none, on purpose: they set intentions (below), and are to choose `arms` when football intelligence resumes |

Trunk-only results (24-32 runs a row): mass, momentum, contact height, angle and direction matter most. In an upright shove leg geometry limits the push to about .4 of body weight, so strength 99 gained only .13 m on 30 in 1.6 s; with arms its effect is clear. A taller player of equal mass is steadier, because he topples more slowly.

### Hidden attributes and dirtiness

What was there, read from the live engine:

| Attribute | What it did | Now |
| --- | --- | --- |
| Dirtiness (0-20) | will to foul on purpose, dive and waste time, and also made the referee's cards harsher | will only |
| Professionalism | less will; fewer fouls and milder cards when booked | the same, but no milder card for a foul he meant |
| Temperament | less will; part of composure | sets temper in the will |
| Aggression | nothing read it; the trait `aggressive` was used instead | sets temper in the will |
| Composure | vision, passing, carrying and shooting under pressure | also keeps the risk in mind late in a close match |
| Bravery | nothing read it | whether he takes a hit |
| Leadership, pressure, determination | nothing reads them | unchanged |
| Consistency, important matches, adaptability, ambition, injury proneness | form, big games, substitutions, injuries | unchanged |

So no new attribute was added. `discipline.temptation` replaces the old factor in the detailed engine (the frozen legacy engine keeps it):

- Three separate steps: is he tempted, does he do it, does the referee see it. `discipline.sees` is given only the kind of act and how strict the referee is.
- Acts: tactical trip, shirt pull, holding, obstruction, deliberate handball, simulation, holding off the ball, retaliation, time wasting. `BREACHES` holds what each gains, how visible it is and how much is temper; all estimates.
- Dirtiness and professionalism are the appetite, temperament and aggression the temper. Decisions weigh gain against being caught, dearer on a yellow card or in his own box. Late in a close match the gain grows (fouls and cards rise as matches go on and are most common a goal apart: Zhao et al. 2022), and without composure the risk is forgotten.
- A dive was always caught. Now it may be seen, waved on or, rarely, believed.
- `PhysicalPlayer.theatre`, how much he makes of a fall, now comes from the same will to simulate, so rolling out of pain or momentum stays separate from rolling for effect.
- 8 matches a row, whole teams set alike (small samples):

| | Fouls given | Meant | Of those unseen | Yellow |
| --- | --- | --- | --- | --- |
| Before | 21.8 | not recorded | - | 5.8 |
| Now | 21.4 | 1.25 | .75 | 4.0 |
| Dirtiness 1 | 21.1 | .6 | .4 | 4.3 |
| Dirtiness 20 | 21.8 | 1.25 | .9 | 4.0 |
| Dirtiness 20, hot-headed | 22.8 | 1.75 | .9 | 4.9 |

- Eight other matches gave 5.3 yellows now against 5.8 before. The rate of deliberate fouls given per chance is as before (.08).
- Open: this is the statistical match engine. A foul the referee misses changes nothing yet, because shirt pulls and holds are not carried out by the bodies' own hands, which can already do both. Accidental fouls are still a dice roll there. How often each act happens has no source; deliberate fouls look rare.

### Open

- Arms are used only when told to. Reflex guarding, and choosing when to use arms within the Laws, belong with intentions.
- One and two planted feet gave the same result in the matrix; strength v balance and agility rows differ little.
- Two players driving into each other fall in about a quarter of 2 s shoves.
- In duels, hands reach only trunks, not arms; no vertical contact force or crossover steps. Limbs in a pile: see "Bodies pressed into each other".
- A long light push adds up in the referee's evidence as a short hard one does.
- `test_inside_foot_stays_down_longer_in_a_curve` still fails (.140 against .145), as before this work.

### Feet that slip

- Before: the feet's push was cut to the turf's grip, so a player turned or stopped a little wider and no boot ever moved.
- Now a foot asked for more than the turf under it holds slides away the way it pushes. The body gets only what is left of that push, topples over the foot that went and tips its trunk; the next step, the arms and any fall come from the balance model already there. There is no chance of slipping anywhere: it depends on the spot, the move and the player.
- Grip varies over a pitch in patches a few metres across and tufts the size of a boot (`turf_grip`, fixed for each pitch). Worn, wet or diseased patches grip less (Straw et al. 2020; Veith 2026). The 10% spread is an estimate.
- Studs let go at their hardest hold (Koerber et al. 2026) and leave the friction and shear under the sole (Forrester et al. 2019), here .6 of it (estimate).
- `trusts`: a player keeps in hand what his decisions tell him to, eases off once he has felt the slip (his reaction), and leaves the foot alone until it lands again.
- Flat-out stops, cuts and turns by an average player, 24 of each: at .97 grip one slip (26 cm) and no fall; at .7 (wet) eight slips of 7-39 cm at up to 2.2 m/s and two falls. Slipping feet in walking falls move at least 10 cm at .8 m/s (Cham and Redfern 2002).
- One attribute at a time over five wet slips: good reading and decisions (95 rather than 40) cut the slides from 31 to 20 cm on average and the falls from three to none. Balance and strength change how far he tips, agility when the next foot is there. No attribute rules a slip out.
- He pushes harder than he runs only while a body pushes him, as the comment there always said; it used to go for any loss of balance.
- Left: kicks do not load the standing foot yet, so it cannot slip under a shot. After a clip, four of 14 crouches last over .3 s, the longest .46. A 2 m/s knock takes about 2 s to shake off rather than 1, and a 4 m/s one now fells a player of poor balance (35), who used to save it.

### Bodies pressed into each other

- Before: the contact force (fitted to instrumented tackles) lets two trunks come 10 cm closer at 4 m/s and 20 cm at 6.5 m/s, and the rigid pose showed all of it as one chest inside the other.
- Now flesh takes the first 7 cm between them (a thigh sat on flattens by 36 +- 8 mm, Mischo et al. 2026) and past that each trunk bends back at the waist, the chest at most 10 cm (estimate). The force between them is unchanged: it is worked out from how far the two are pressed together, bent or not.
- Arms give way during a kick or a slide too; before, any foot action froze them in place.
- A leg pushed aside in a pile is no longer snapped back when its player is up. That was the 43 m/s foot.
- Twelve run-ins at 3.5-6.5 m/s and six slides: chest in chest at most 11 cm (20 before); time with anything over 8 cm deep 1.25 s (1.53 before). Over 25 scenes 33 frames above 20 m/s (41 before), the fastest 28 (43 before). Twenty pile starts are no better: 20 frames, the fastest 34 (19 and 34 before).
- Tried and dropped: limbs moved aside faster (9 m/s), and a slider's straight legs giving. Neither lowered the overlaps for sure, and feet jumped at up to 50 m/s.
- Left: limbs. A slider's shin still passes up to 16 cm into the other's thigh for under .2 s, a trapped arm up to 14 cm into a trunk and a shin 13 cm into a body lying down. A limb pressed from both sides, or hit faster than it moves aside, has nowhere to go.


### No body goes through another

Measured with `tools/checks/solid.py` (45 collisions on the connected body, 240 Hz), the same script on both versions. The connected body stays off by default, so matches do not use this: `same.py` finds all matches, shadowed matches and short physical runs exactly as before.

Why bodies crossed (found by tracing the solver, not guessed):

- The force between trunks was fitted to 4 m/s tackles. Above that it could not absorb the energy in the room there was, and nothing else stopped the hips.
- Once two trunks were deep, the averaged direction between them cancelled out or turned round, and pushed them on through.
- A limb gave way to its single worst contact only. What it could not give was dropped, not passed to its body.
- Poses are worked out afresh every tick, so a stride or a fall put limbs back into what had stopped them.
- Nothing looked for parts that had passed through since the last tick, and there was no contact with goalposts or a player's own limbs.

What it does now (`physics/solid.py`): the force stays as it was. After it, every contact of the tick is settled together by projected Gauss-Seidel on positions, as in implicit time stepping (Stewart and Trinkle; Anitescu and Tasora) and position based dynamics (Mueller et al. 2020). Limbs move first, then backs bend, then hips are held, each by its mass. The side a part was on a tick ago decides which way is out. Bodies only lose the speed they close at, both in full, by equal and opposite impulses.

| 45 collisions | Before | Now |
| --- | --- | --- |
| Deepest trunk in trunk | 22.4 cm | 8.2 cm (flesh allows 7) |
| Deepest of any two parts | 22.4 cm | 15.5 cm |
| Time with anything over 8 cm deep | 5.5 s | 1.8 s |
| Bones that passed through one another | 133 | 10, all arms and legs |
| A player's own limbs in itself | 16.1 cm | 14.7 cm |
| In a goalpost | 17.5 cm | 9.9 cm |
| In the turf (studs go in 1.2) | 2.3 cm | 3.8 cm |
| In the ball | .1 cm | 0 cm |
| Most energy the pushes add in a tick | 78 J | 14 J |
| Fastest part | 162 m/s | 90 m/s |
| Highest one-tick force between players | 14 kN | 68 kN |
| Time per tick, same machine and load | 20 ms | 28-44 ms |

- Two who jump into each other at 6 m/s: hips came within 11 cm and crossed, now 19 cm and they rebound. At 8 m/s 0 cm, now 19.
- Head-on runs at 480 Hz: trunks 7.0 cm deep (22.7 before). At 120 Hz 10.0 (23.0).
- No body is moved, turned or lifted further in a tick than the two came together in it. Without that a trapped arm once slid a body 41 cm sideways in one tick.
- A second knock no longer replaces the hurt a fallen player is holding: that snapped a drawn-up leg straight at 64 m/s.
- Sources for how far flesh gives: thigh 36 +- 8 mm (Mischo et al. 2026), hip 15 +- 6 mm (S0021929021000348), chest 67 +- 20 mm at 200-500 J (IRCOBI 2003). Estimates: arms, shins, feet, hands, neck and head; the share of the body that bends with the back; the arm's mass.

Left:

- Limbs. Legs tangled between legs on the ground, and arms caught between two bodies, still go 8-15 cm deep for a few hundredths of a second, and 10 passed through.
- Peak force is not to be trusted. Bone on bone stops in one tick, so the force depends on the tick (8 m/s head-on: 26, 44 and 150 kN at 120, 240 and 480 Hz) and is above the 7-10 kN measured in back impacts. The impulse is what counts.
- An arm that can fold no further is a stiff prop, so a hit through it is one jolt. Leaning into a push saves 3 cm of ground over 12 starts, where it saved 13; under a steady push nothing changed.
- Most of the fast limbs left are strides and falls that jump on their own, before any contact.
- The turf is not part of this solver: poses keep above it as before. The 3.8 cm is one stumbling player's tipped boot, for a few ticks; `fit_boot` was left alone.
- These contacts have no friction of their own; only the older force has.
- Tried and dropped: holding limbs to the same limit as hips. Twice the bones passed through and the jolts doubled.

### Set for a push from the side

Unfinished, connected body only (off by default). A player pushed from its side, or seeing that coming, sets itself lower with its feet apart along the push, no further than its leg reaches. Knees bend up to 57 degrees, as measured in defenders' cuts (PMC4519200); how far apart the feet go is an estimate. From in front or behind it keeps the stance its steps give: with planted feet limiting every push, the set stance held less there.

Measured on one standing player, against `Mainn` (65c885a):

- Steady push from the side: holds 525 N, fell. From behind: holds 375 N, fell. From in front: falls at 450 N, the same.
- Sudden 2.2 m/s knock from the side: 0 of 4 fall, was 4 of 4.

### One collision response

The contact spring (`push_apart`) and the solver (`physics/solid.py`) both slowed bodies that met. The solver now only holds them apart; what slows them is the spring, fitted to instrumented tackles, and the least steady force that stops them in the room flesh and backs have left (the brakes in `resolve`). Dropped: stopping what closing speed was left in one tick, charging a body with what it took to move a hand aside, and counting a swinging arm's speed as the body's.

32 player-runs shoulder to shoulder at 6 m/s, each closing at 1.3 m/s (90 v 65 kg), medians over .5 s:

| | `Mainn` | solver before | now | now, 480 Hz |
|---|---|---|---|---|
| Impulse, N s | 104 | 122 | 115 | 107 |
| Middle 80% of it takes, ms | 154 | 88 | 229 | 125 |
| Peak in one tick, kN (worst) | 2.1 (3.2) | 6.1 (30.1) | 2.4 (7.1) | 2.4 (13.6) |
| Falls | 1 | 12 | 1 | 0 |

Over `tools/checks/solid.py`, `Mainn`, before and now: deepest trunk in trunk 21.5, 14.2, 11.8 cm (now in a heap of three); bones passed through 168, 19, 16. The impulse follows from the momentum; how fast it comes is what knocks a player over.

Legs: `solve_leg` stopped turning the knee aside once the hip could not reach the foot's target, and could drop the leg straight for a tick. It turns it all the way back now: a lone cut's fastest foot goes from 213 to 18 m/s, a collision at 60 degrees from 156 to 47.

Open:

- Falling out of a jump, a leg can still swap from behind to in front in a tick (250 m/s, one scene of 42): `folded_leg` wraps round once the foot is above and behind the hip.
- The worst single tick still depends on the tick rate, the median no longer does. Contact lasts longer than the .1 s measured in tackles.
- A shoulder has an arm's stiffness in `push_apart` and is part of the trunk in the solver. Giving it the trunk's in both raised falls to 4 of 32, so it is left.

### Friction and turning

- Friction (`rub`) came from the spring's press alone. It now comes from all that presses two bodies together, the solver's share too, and never more than stops them sliding.
- An arm that holds somebody off was moved aside as a loose one is, so it kept losing its hold. It has its chest behind it now (`BENDS`), as a shield's arm does.
- A foot stuck on a foot turned the whole body as if the leg were welded on. What comes through a leg now reaches the body at the hip, and is no more than the hip's muscles hold (`HIP_HOLDS`, an estimate).

Of 138 contact, arm, shape and jump tests 5 fail, 9 before. Bumps at 1.3 m/s: 2 falls of 32 (1 before the friction). A square 1.6 m/s hit turns the one hit .13 rad/s on average over 8 strides (`Mainn` .24), one 20 cm to a side .70 and -.92 (.75 and -.63); single strides still vary far more than on `Mainn` (-1.1 to .7 for the square one).

Still failing: a fall's fastest part (24 m/s, limit 20), a slide seen early (also on `Mainn`) and an overpowered shielder's ground.

The sliding and off-centre tests now average over 8 starts, with the limits they had. Each start (m ahead 1.4 s on; peak turn, rad/s):

- Sliding past, frictionless then real, from (x, y): (19.2, -.25) .52 .17; (19.3, -.25) 1.15 .56; (19.2, -.2) -.08 -.28; (19.3, -.2) .63 -.34; (19.2, .2) .50 -.08; (19.3, .2) -.11 -.18; (19.2, .25) 1.12 .81; (19.3, .25) 1.16 -.09. Mean .61 and .07. Real friction holds it back in all 8, but from two starts it is stuck without any.
- Hit 20 cm to one side: .27 -.95 2.85 -1.27 1.93 1.11 .40 1.23, mean .70: two of 8 turn the wrong way. Square: -1.13 .70 -.29 -.16 -.98 -.18 .66 .33, mean -.13. To the other side: -.92 -.89 -.96 -1.10 -.16 -1.76 -.99 -.59, mean -.92.

`HIP_HOLDS` is 3 N m a kg: 394 professional footballers held 3.0 +- .6 inwards and 2.6 +- .4 outwards (Mosler et al. 2017, doi 10.1016/j.jsams.2016.05.010). Forwards and back it is taken as the same (estimate).

### Feet that are passed over

A planted foot was lifted before the body's midline passed it. That rule (`crosses`) is gone: it stays while its leg reaches. Over 16 movements each way (shuffles, diagonals, backpedalling, cuts, starts, stops, runs) nobody fell and ground covered changed by up to .25 m. Two tests miss: a shuffle's foot goes 20.08 m/s (limit 20), and seeing a hit from behind saves 3.6 cm of ground (5 asked).

Feet still land on their own side. With that dropped too, a shuffle covers 24% more ground, but the legs go up to 9 cm into each other, feet reach 113 m/s and a 45 degree cut fell: a crossover step needs a swing that goes round the standing leg first.

### Arms and obstacles, measured

Both with the bracing below switched in.

- Arms: in none of the 16 movements were both flared alike. Knocked from its side, one arm goes out about 40 degrees and the other 20.
- Going round someone (`yields`) did not work forwards; see "Going round people" below.

### Bracing in every direction, not in yet

Commit 49ec206 (reverted) sets a player for a push from any side: `side` is gone, its own step no longer counts against its stance, the foot the push will be held on goes first, feet that already hold a push are not set again, and one that is holding is not lifted. Holds 450 N from in front and behind (375 before) and 525 from the side; 6 of 60 knocks it sees coming fell it (14 before). Knocks it does not see fell it as often as on `Mainn`.

Not in because players leaning on each other come out worse: the stronger no longer wins a long push, a running shove moves nobody further than a standing one, and one who sees a hit from behind is moved further than one who does not. None of its edits does that alone.

### Stopping and cutting

Measured with the connected body on, the ball far off, 8 starting moments each.

| Stop from 25 km/h | Before | Now |
|---|---|---|
| Rating 50 | 2.25 m/s², 3.07 s, 15.3 m | 3.69 m/s², 1.91 s, 9.0 m |
| Rating 90 | not measured | 4.74 m/s², 1.64 s, 8.6 m |

- What a planted leg gives comes from one solved pose (`leg_gives`): its joints' strength, the grip and the line from foot to body. A runner may tip past its feet as it pushes, a walker or one who stands may not.
- Gentle bends of 10 and 30 degrees at 18 to 30 km/h: no fall in 48. `Mainn` fell in 2 of 24 at 27 to 30 km/h.
- A braking walker took itself to be standing while its back foot was past the end of its stride, so its legs slid apart until it fell. It lifts that foot now.
- Time: 1.45 ms a player a tick for stops and cuts, 1.54 before.

### Getting up

One who sat up from its back had its legs held as the stride has them up to three times over (`held` in `physics/zones.py`), and its knees went through each other: 61 m/s. Now 18 m/s, no faster than the fall itself. Two of three speeds tried still reach 21 to 22 m/s for a tick, during the fall.

### Going round people

Those sent to a place (`yields`: support, shape, cover) keep clear of everyone they have seen. Each picks the velocity nearest the one it wants that takes it past them all, and looks again .3 s later (after Moussaid et al. 2011). One sent at the ball or a man does not. While it steers out of a crash it does not brace for it: set for both, it put its feet behind it and fell.

Falls in 18 runs each (walk, jog, run, 25 km/h, sideways, backwards; 3 offsets):

| | Meaning to go round | Not |
|---|---|---|
| Both, at each other | 0 | 16 |
| Someone standing | 0 | 11 |
| Someone walking across | 1 (sideways) | 4 |
| Two standing side by side | 2 (25 km/h) | 11 |

Moving backwards it still touches whoever stands there: it does not see them. With 22 players on the turf it costs up to 3% (5.09 against 4.96 ms a player a tick; 5.18 against 5.17 in a second run). Matches do not change while the connected body is off.

### Open after this work

- One who is hit while its back foot is in the air gives up about a metre: two of 8 starts for a braced shielder, .27 m on average (`Mainn` .13).
- Strength hardly affects a standing shove.
- Starts are slow (5 m in about 1.6 s at 65) and cuts stand taller than real ones.
- With two bodies in contact a tick costs about half as much again as on `Mainn`, with 22 spread over the turf a quarter more (5.2 against 4.1 ms a player). That is the solver that keeps bodies out of each other, and only runs with the connected body on.
