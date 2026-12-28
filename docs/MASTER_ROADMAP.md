# Master development roadmap

The user-approved ten-phase development order and persistent project state. Last reviewed: 26 December 2026, `Mainn` at `82bc58b` (after [#60](https://github.com/vitalvightz/cartoon-football-engine/pull/60)). This is a dated evidence snapshot, not a live CI dashboard.

## Current development state

**Current: Phase 2 — continuous physical match execution.** Phase 1 defects that block reliable execution take priority; Phase 3 follows the first complete authoritative match. Do not start a parallel competing roadmap.

| Work | State at review | Evidence / next action |
|---|---|---|
| C++ migration | Complete for the scoped migration | [#33](https://github.com/vitalvightz/cartoon-football-engine/pull/33); [migration report](superpowers/plans/2026-12-23-cpp-migration.md#phase-8-whole-engine-validation-26-december-2026). Not proof of a 90-minute physical match. |
| Performance optimisation | Initial work complete | [#51](https://github.com/vitalvightz/cartoon-football-engine/pull/51); [bounded passage audit](POST_MIGRATION_PERFORMANCE_AUDIT.md). Matched replay hashes; about 2.08× speedup for the measured workloads, not a full-match runtime. |
| Legacy outcome replacement | Partial, merged | [#58](https://github.com/vitalvightz/cartoon-football-engine/pull/58): actual physical shot/pass/clearance outcomes in converted paths. [#52](https://github.com/vitalvightz/cartoon-football-engine/pull/52): restart lifecycle fixes. Other statistical paths remain. |
| Physical tackles/crosses/aerial recovery/shot blocks | Draft, not merged | [#59](https://github.com/vitalvightz/cartoon-football-engine/pull/59) at `2dcf571`; [CI 51999856338](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/51999856338) failed unit tests, detailed smoke and 10 benchmark jobs passed. Check against the current base, validate seeded matches and clock, restart, foul and attribution invariants before merge. |
| Player intelligence | Prototype and partial implementation | [#32](https://github.com/vitalvightz/cartoon-football-engine/pull/32) is practice-pitch work, not full-engine integration; [design map](PLAYER_INTELLIGENCE_MAP.md) distinguishes agreed designs from implementation. |
| Player attributes | Partial | [#37](https://github.com/vitalvightz/cartoon-football-engine/pull/37), [#38](https://github.com/vitalvightz/cartoon-football-engine/pull/38) merged; character-specific profiles are estimates; downstream calibration remains. |
| Analytics and ratings | Partial | [#49](https://github.com/vitalvightz/cartoon-football-engine/pull/49), [#55](https://github.com/vitalvightz/cartoon-football-engine/pull/55), [#57](https://github.com/vitalvightz/cartoon-football-engine/pull/57) merged; V8 opt-in and still needs calibration. Drafts [#48](https://github.com/vitalvightz/cartoon-football-engine/pull/48) (analytics/ratings) and [#56](https://github.com/vitalvightz/cartoon-football-engine/pull/56) (DTP proposal, deferred until V8 validation) are not merged functionality. |
| Testing infrastructure | Complete for scoped tooling | [#60](https://github.com/vitalvightz/cartoon-football-engine/pull/60) merged; [commands and artifact format](../tools/checks/README.md#test-and-benchmark-efficiency). |

### Validation snapshot

- PR #60: [CI 52021936215](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52021936215), 574 tests, 9 failures, 8 expected failures, 0 errors; 11 new tooling tests passed, all 10 bounded benchmark jobs and detailed smoke passed. The exact pre-PR base `ae49dc1` had the same nine test names and assertion values ([CI 52015088994](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52015088994), 563 tests). The full suite remains red; the nine failures are not an allowlist.
- After merge at `82bc58b`: [CI 52023750257](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52023750257) engine tests were still in progress at review. [CI 52023750263](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52023750263) ground kinematics and [CI 52023750331](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52023750331) sandbox succeeded. Follow the links for live status and artifacts; do not assume the previous result still holds.
- 28 December 2026, branch `claude/bold-dijkstra-qe0hkz` at `4f8b2ed` (not merged): [CI 52240890398](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52240890398) ran 607 tests with 5 failures, 1 error and 7 expected failures, and no `Invalid moving contact zone` or `Invalid stride`. Fixed: a 0/0 touchdown time when a jump's stride waits for the turf, and the sandbox tests switching connected geometry on for the whole suite (the latter also by [#81](https://github.com/vitalvightz/cartoon-football-engine/pull/81), whose version was kept; `Mainn` had 39 failures and 17 errors, [CI 52205647785](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52205647785)). Remaining, none accepted: shove force, overpowered shielder, side-step foot gap, standing carry (skill 55), all four also failing on the untouched code; awareness of a player behind (fails on the CI runner only; identical locally before and after the fix, margin 1.3 cm); video export (CI has no `ffmpeg`).
- Outstanding failures by topic in the verified PR run: stature (1), holding/shoving/shielding (4), foot motion (1), rating card and striking power (2), standing carry/turn (1). See the actual CI logs and [testing standard](TESTING_STANDARD.md); fix or explicitly document rather than weaken tests.
- The migration's long bounded kickoff attempt stopped at a recovery horizon after 29.24 s, not 90 minutes. See the migration report above. Later merges made parts of the legacy match physically authoritative; current `match/__init__.py` still separates bounded execution from the full match flow, and `match/passes.py` retains legacy interception/ownership paths. Full authority and full-match speed remain unverified.

## Permanent architecture

Team tactics (formation, roles, pressing, strategy) → player intelligence (perception, anticipation, decision) → player capabilities (attributes, technique, fatigue, limitations) → physical execution (movement, ball, contacts, control) → match rules/outcomes (goals, fouls, possession, restarts) → presentation (statistics, ratings, commentary, visuals). The committed match state feeds the next decision.

**Intelligence decides what a player attempts. Physics determines what actually happens.** The rules classify physical events; legitimate legal restart placement is not a live-play shortcut. Statistics describe outcomes, never independently select them. Decision uncertainty and execution error are permitted, not a second authority over the same outcome. Keep native/Python boundaries and package ordering in [README](../README.md).

## Development order

Status key: **Complete** = scoped implementation and evidence verified; **Partial** = code/evidence exists but gate not met; **In progress** = active work with an identified branch/PR; **Verify** = reported defect or claim needs reproduction on current code; **Later** = not yet validated/scheduled. A merged PR or agreed design is not by itself proof of realism.

| Phase | Focus | Status / priority |
|---|---|---|
| 1 | Physical foundations | Partial; resolve execution blockers |
| 2 | Continuous physical match execution | In progress; current |
| 3 | Possession and ground football | Partial; next |
| 4 | Attacking and defending | Partial; next |
| 5 | Aerial football and set pieces | Partial; later |
| 6 | Individual player capabilities / attribute calibration | Partial; integrate as needed in earlier phases |
| 7 | Player and tactical intelligence | Partial; design/prototype first, full-engine integration later. A new [order of work](PLAYER_INTELLIGENCE_ORDER.md) is agreed; step 1 (test tools and legs) is done; step 2 (expecting, with the part of 8.1 it needs) is built and waits for the user's yes |
| 8 | Human behaviour and match realism | Partial; later |
| 9 | Full-match calibration and optimisation | Partial tooling; final validation |
| 10 | Game presentation | Partial analytics; later |

## Phase 1 — Physical foundations

| Task | Status | Evidence / next step |
|---|---|---|
| Running gait disproportionately affecting speed | Partial | [Phase 1A audit](PHASE_1A_LOCOMOTION.md) on `0b99d7b`: 1,980 native setups measure a worst matched gait spread of 0.073 s at 5 m, 0.118 s at 20 m and 0.199 s at 40 m, still open (a landing force cap was withdrawn: it broke contact checks). Standing starts set the first foot back at once and spend their lean: B2 passes, B1 is 1.131 s against 1.06. Restored static grip when a slide arrests and removed the repeated tipping impulse from accumulated boot travel. Braking legs are no longer held to the running rhythm: B3 averages 4.71 m/s² natively, 4.57 in the sandbox (4.63 wanted). The 505 now attacks its line (15 m approach verified) and is still slow: 2.73-2.79 s against 2.16-2.48 (2.94-3.00 until the foot after the turn stopped landing in the way). Turning back at 135-165° threw players over (458 of 7,920 turns); now 18. So did [backing off at an angle](PHASE_1A_LOCOMOTION.md#backing-off-and-jockeying) while facing play: 519 of 13,860 runs, now 39, with the trunk up and the hips back; when to jockey is left to Phase 4. The heel lifts for the step being made in early strides. Sandbox braking, the gated 5 m split and turning round remain open; [where it stands](PHASE_1A_LOCOMOTION.md#where-phase-1a-stands). |
| Height, weight, limb length, strength effects | Partial | [#38](https://github.com/vitalvightz/cartoon-football-engine/pull/38) profiles; stature/contact CI failures. Isolate each variable and its interactions. |
| Persistent ball-to-limb recoil and connected-limb momentum sharing | Verify | [Physics authority audit](PHYSICS_AUTHORITY_AUDIT.md); test on current native solver before redevelopment. |
| Energy conservation, convergence and non-penetration | Partial | Existing collision checks and native tests; [diagnostic tools](../tools/checks/README.md). Reproduce repeated-contact defects; distinguish genuine energy injection from external work. |
| Balance, lateral movement, stumbling, falling and recovery | Partial | [Testing standard](TESTING_STANDARD.md#open-failures) and current contact/gait failures. |
| Physical clothing, boot grip and environmental effects | Verify | Existing grip/holding checks; audit missing effects before adding mechanics. |

Gate: physical defects preventing reliable continuous play resolved or explicitly accepted with evidence; no artificial caps, cosmetic fixes or rebuilding functioning physics.

## Phase 2 — Continuous physical match execution

| Task | Status | Evidence / next step |
|---|---|---|
| C++ migration and initial performance changes | Complete (scoped) | [#33](https://github.com/vitalvightz/cartoon-football-engine/pull/33), [#51](https://github.com/vitalvightz/cartoon-football-engine/pull/51); migration and performance reports above. |
| Replace independent shot, pass and clearance outcome rolls | Partial | [#58](https://github.com/vitalvightz/cartoon-football-engine/pull/58) merged, [#57](https://github.com/vitalvightz/cartoon-football-engine/pull/57) records location-based xG; inspect remaining outcome shortcuts, including progression/final passes and stopped-ball recovery. |
| Physical tackles, crosses, aerial recovery and shot blocks | In progress | [#59](https://github.com/vitalvightz/cartoon-football-engine/pull/59) draft; validation outstanding. |
| Consistent possession, loose-ball recovery and restart lifecycle | Partial | [#52](https://github.com/vitalvightz/cartoon-football-engine/pull/52), [#58](https://github.com/vitalvightz/cartoon-football-engine/pull/58); validate across action transitions and legal restarts; remove duplicate state writers only when replacement is proven. |
| Validate all three execution paths | Verify | Legacy/full-match orchestration, diagnostic shadow and bounded physical paths; do not confuse passage results with whole-match realism. See [architecture recovery plan](ENGINE_ARCHITECTURE_PLAN.md). |
| Continuous full-match milestone | Later | One complete physical 90-minute match, continuous state/clock, legal restarts with no artificial outcome overrides or unresolved horizon. |

## Phase 3 — Possession and ground football

Resume unfinished Batch 4B after Phase 2's gate. Use [continuity](history/BATCH_4B_CONTINUITY.md), [touch mechanics](history/BATCH_4B_TOUCH_MECHANICS.md) and [validation](history/BATCH_4B_VALIDATION.md) as historical evidence, not current benchmark results.

| Task | Status | Evidence / next step |
|---|---|---|
| First touches and cushioned control | Partial | Existing receiving/touch model; verify moving and stationary cases. |
| Dribbling, braking and turning; backward carrying defect | Partial / Verify | Standing carry/turn fails at skill 55 in CI; reproduce backward carrying on native code. |
| Retention and shielding | Partial | Contact tests still fail; measure carry/turn/retention together. |
| Context-aware options, technique under pressure | Partial | Existing action selection and pressure traces; verify actual physical feasibility and skill trends. |
| Supporting movement and interceptions | Partial | [Batch 4C](BATCH_4C_IMPLEMENTATION_PLAN.md); validate support and chronological interception rather than assigning winners. |

## Phase 4 — Attacking and defending

Develop opposing actions together, reusing existing solvers and Phase 3 mechanics.

| Attacking / defending pair | Status | Evidence / work |
|---|---|---|
| Shooting / shot blocking | Partial | [#58](https://github.com/vitalvightz/cartoon-football-engine/pull/58) merged; [#59](https://github.com/vitalvightz/cartoon-football-engine/pull/59)'s block credit taken on its own: the first outfield defender a shot meets is credited (`tests.test_match.ShotBlockTests`). |
| Dribbling / jockeying and tackling | Partial | [Batch 4C](BATCH_4C_IMPLEMENTATION_PLAN.md); [#59](https://github.com/vitalvightz/cartoon-football-engine/pull/59) draft. |
| Runs behind / tracking runners | Partial | Practice-pitch design and tactical work; verify full engine. |
| Chance creation / closing passing lanes | Partial | Legacy and physical choice paths coexist; replace shortcuts. |
| Finishing / goalkeeping | Partial | Existing mechanics, known keeper calibration issues in testing standard. |
| Rebounds / defensive recovery | Partial | Remaining stopped-ball/second-ball authority. |

## Phase 5 — Aerial football and set pieces

- **Partial:** jumping and aerial contact, heading technique, crosses and long passes. Existing physical mechanics and [#59](https://github.com/vitalvightz/cartoon-football-engine/pull/59) draft; validate contact, timing and skill.
- **Partial:** corners, free kicks, penalties and throw-ins; restart fixes [#52](https://github.com/vitalvightz/cartoon-football-engine/pull/52) are not complete set-piece validation.
- **Verify:** offside enforcement at the actual pass; current `match/passes.py` still has legacy probability logic. Validate all laws and restarts.

## Phase 6 — Individual player capabilities / attribute calibration

Basic integration belongs in earlier phases too. [Attribute definitions](../ATTRIBUTES.md) and the [testing standard](TESTING_STANDARD.md) own detailed scales and evidence.

| Group | Status | Intended influence / remaining gate |
|---|---|---|
| Physical | Partial | Movement and physical contests; isolate conflicting body/attribute effects. |
| Technical | Partial | Quality of actual execution, not outcome rolls. |
| Mental | Partial | Perception and choice, including concentration. |
| Hidden | Partial | Behaviour/tendencies, not guaranteed ability. |
| Fatigue | Partial | Declining capabilities; integrated calibration across a match. |

Verify each meaningful attribute in controlled tests with evidence and monitor unintended interactions. Character-specific changes [#37](https://github.com/vitalvightz/cartoon-football-engine/pull/37) and [#38](https://github.com/vitalvightz/cartoon-football-engine/pull/38) are not evidence of universal calibration.

## Phase 7 — Player and tactical intelligence

Read the [intelligence map](PLAYER_INTELLIGENCE_MAP.md), [design](PLAYER_INTELLIGENCE_DESIGN.md), [perception](PLAYER_INTELLIGENCE_PERCEPTION.md), [practice results](../practice/RESULTS.md), [human players plan](HUMAN_PLAYERS_PLAN.md) and [paused tactical work](TACTICAL_INTELLIGENCE_PAUSE_2026-12-21.md) only for the relevant layer. Agreed design is not implemented behaviour, and practice pitch is not the game.

| Task | Status | Evidence / next step |
|---|---|---|
| Scanning, awareness, memory | Partial | [#32](https://github.com/vitalvightz/cartoon-football-engine/pull/32) practice prototype; scanning by role/pressure and concentration need validation. |
| Anticipation and imperfect prediction | Partial | Design/prototype; distinguish observation from real physical state. |
| Composure and pressure decisions; pass/shot/dribble selection | Partial | Existing decision weights and bounded options; calibrate without hardcoded behaviour. |
| Situational pitch value and turnover danger | Partial | [Possession value](POSSESSION_VALUE.md); verify application and physical feasibility. |
| Defensive positioning, rest defence, pressing, marking, roles | Partial | [Tactical audit](TACTICAL_INTELLIGENCE_AUDIT.md), [#32](https://github.com/vitalvightz/cartoon-football-engine/pull/32) practice; layer 2 of the brain is part done (tenth version: defenders get back; none of the 8 pieces is fully right yet, branch only until merged, [team](PLAYER_INTELLIGENCE_2_TEAM.md)); full-engine tactical integration outstanding. |
| Body orientation, momentum and balance awareness | Verify | Decisions must account for perceived state/capability, never write physical outcomes. |

Use peer-reviewed research and the testing standard before changing behaviour. Establish what exists in the full engine before porting prototype logic.

## Phase 8 — Human behaviour and match realism

- **Partial:** fouls, misconduct and referee decisions; diving, dissent, time-wasting; physical battles, shirt pulling and aggression. Existing rules and contacts need real incident attribution.
- **Partial / Verify:** personality, playing style, injuries, mistakes and fatigue-related errors; audit existing effects before implementation.
- **Later / Verify:** celebrations and emotional responses; check existing event logic, integrate emergent behaviour where applicable rather than independent event rolls.

## Phase 9 — Full-match calibration and optimisation

- **Partial:** goals, shots, xG, pass completion, possession, turnovers, defensive actions, tactical spacing, movement and player/attribute differences. Reported statistics exist; full-authority distributions are not yet validated.
- **Partial:** simulation speed, consistency and reproducibility. Native migration and bounded benchmarks are evidence, not 90-minute performance.
- **Complete (tooling scope):** [#60](https://github.com/vitalvightz/cartoon-football-engine/pull/60) strict test reports, exact-base artifact comparison, paired benchmarks and conservative affected-test suggestions. Use [existing tools](../tools/checks/README.md) rather than new tools for the same purpose.
- **Later:** representative continuous 90-minute matches; calibrate against real data using [testing standard](TESTING_STANDARD.md) and [physical pass targets](PHYSICAL_PASS_TARGETS.md). Never run obsolete `tools/batch4b/bench30.py` or tune thresholds to pass.

## Phase 10 — Game presentation

- **Partial:** PlayerRank and match ratings; [#50](https://github.com/vitalvightz/cartoon-football-engine/pull/50), [#53](https://github.com/vitalvightz/cartoon-football-engine/pull/53), [#55](https://github.com/vitalvightz/cartoon-football-engine/pull/55), [#57](https://github.com/vitalvightz/cartoon-football-engine/pull/57); [V7c documentation](PLAYERANK_V7C.md). V8 requires calibration; draft [#48](https://github.com/vitalvightz/cartoon-football-engine/pull/48) and [#56](https://github.com/vitalvightz/cartoon-football-engine/pull/56) are proposals/experiments, not merged features.
- **Partial:** statistics and analytics; reported xG and xT ([#49](https://github.com/vitalvightz/cartoon-football-engine/pull/49), [#57](https://github.com/vitalvightz/cartoon-football-engine/pull/57)) must describe the match, not decide it.
- **Later / Verify:** commentary, highlights, visuals, kits, animations, league and game experience; league already expanded ([#35](https://github.com/vitalvightz/cartoon-football-engine/pull/35)), presentation completeness unverified.

## Maintain this state

- Before work, read the current snapshot and relevant phase only. Confirm branch/base and overlapping work (open PRs, concurrent edits); a dated snapshot is not the current branch state.
- At the end of a material roadmap task, update only its row or bullet and, if changed, the current priority or evidence snapshot. Record status, tested commit/PR, evidence link and remaining limitation. Mark branch-only work explicitly until merged; do not mark a gate complete merely because tests pass.
- CI already produces test/benchmark artifacts. Link the exact run or artifact and commit rather than copying long output or creating another status file. Use the existing test-report comparison for equivalent baselines; if absent or incompatible, record that.
- Keep technical research, benchmark values/tolerances and detailed designs in their existing authoritative docs. This roadmap governs **overall sequencing and status**; the older plans remain evidence and technical references. It does not waive the testing standard, user approvals, design gates or branch-specific validation. Do not repeat completed investigations without new evidence, uncertainty or regression risk.
- No automatic phase completion or full-roadmap rewrite on every PR. If a separate branch is editing the same status, use a small follow-up documentation change to reconcile after merge. Keep findings factual and dated.
