# Master development roadmap

The user-approved ten-phase development order and sole record of progress. **Last updated: 29 December 2026.** Start with the current state, then the relevant phase. Use checkpoint history only when needed; detailed designs, evidence and results remain in their linked documents.

## Current development state

| In hand | Where | State |
|---|---|---|
| Phase 1A, locomotion | `Mainn`, last [#83](https://github.com/vitalvightz/cartoon-football-engine/pull/83) | Merged in parts; still open: sandbox braking, the 5 m split, turning round ([where it stands](PHASE_1A_LOCOMOTION.md#where-phase-1a-stands)) |
| Phase 7, step 3 of 9 (choosing) | branch `claude/step3-choosing` | Merged: [#86](https://github.com/vitalvightz/cartoon-football-engine/pull/86). Picks the real passer's mate .40 of the time (step 2: .22) on 9 unseen matches; the whole game got slower, because nobody closes the ball down ([results](PLAYER_INTELLIGENCE_ORDER.md#step-3-choosing-for-himself)). Steps 1 ([#79](https://github.com/vitalvightz/cartoon-football-engine/pull/79)) and 2 ([#84](https://github.com/vitalvightz/cartoon-football-engine/pull/84)) are merged and approved |
| Phase 7, steps 4–5 (practice pitch) | [Order and evidence](PLAYER_INTELLIGENCE_ORDER.md#step-4-defending-in-twos-to-fours), [handoff](PLAYER_INTELLIGENCE_HANDOFF.md) | Step 4 checkpoint #89 and follow-ups #90/#91/#93/#96/#97/#98 merged; #95 addressed deep progression; **D2–D4, F3 and D13 remain open**. D13 (.05 vs provisional .10) waits for Step 8/full-body tackling. Step 5: only approved work on recovery after losing it (#101), first seconds after turnover (#104), moving through midfield (#105) and patience/meeting a pass (#106) completed. Winning it back in the other half (2.7): two wrong beliefs mended and merged in [#112](https://github.com/vitalvightz/cartoon-football-engine/pull/112), approved by the user with L7 failing (goals, running; [results](PLAYER_INTELLIGENCE_ORDER.md#winning-it-back-high-up-step-5-27)). Why a cut-out ball is under control at once on the practice pitch: Merged in [#115](https://github.com/vitalvightz/cartoon-football-engine/pull/115): balls above the knee now come off a body, brain unchanged; most of the gap is playing it first time (8.2) and heading (step 7), not built ([results](PLAYER_INTELLIGENCE_ORDER.md#why-a-cut-out-ball-is-under-control-at-once-the-practice-pitch-not-the-brain)). **Now (user, 29 December):** computing cost back under the limit without changing play (built, 99.5%, not merged; [results](TESTING_STANDARD.md#computing-cost-cut-with-play-unchanged)), then playing a ball first time (8.2). No other Step 5 work approved. Goal-side gap remains. See the [checkpoint evidence](#phase-7-checkpoint-evidence) for details. |
| Phases 2/5/8, factual rules | [#92](https://github.com/vitalvightz/cartoon-football-engine/pull/92) (`3567001`), [#94](https://github.com/vitalvightz/cartoon-football-engine/pull/94) (`ac71c72`) | Merged; **paused**. Foundation CI same eight failures and seven expected failures as base; #94: 56 local targeted/regression tests pass, physical smoke/properties and all ten benchmark jobs plus summary pass; unit CI completed: 641 tests, identical eight baseline failures and seven expected failures, plus one new test-double signature error, subsequently fixed and targeted test passed (`7ffcdf4`; subsequent Mainn CI confirms 641 tests, identical eight baseline failures, seven expected, no new errors). Bounded legal restart positions, first-touch offside/IFK and direct scoring active in evidenced paths. No full physical match authority or new subjective judgement. Resume only at the gates below. |
| Phase 2, physical tackles, crosses, high balls and blocks | [#59](https://github.com/vitalvightz/cartoon-football-engine/pull/59), `fc9cbcc` | Open, not merged; [CI 52286789036](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52286789036) fails |
| Phase 1, falls, slides and getting up | `Mainn`, [#87](https://github.com/vitalvightz/cartoon-football-engine/pull/87) (`80ca476`) | Merged ([what changed](PHYSICS_AUTHORITY_AUDIT.md)) |
| Phase 8, instincts and protective responses | branch `claude/magical-einstein-87c4tq` | **All four steps approved and consolidated; paused by the user, 29 December 2026. Not merged.** Bracing waits until he has noticed; he flinches from a ball at his head; his hands go up if there is time (provisional, off); the same for a rival's arms, head and boots, also when he is on the ground (provisional, off). None of it shows in matches yet, because connected bodies are off there. [Where it stands, limits and duplicates checked](superpowers/specs/2026-12-29-neurological-foundations-design.md#all-four-steps-together-where-it-stands). **Waits for:** Unreal and Chaos assessment (hands, shoulders and neck that give); refereeing (handball, raised arm, high boot); player intelligence (where he looks, ducking or turning in good time, keeping arms in); Layer 10 (every mental attribute effect). No body physics and no change to the practice brain |
| Phases 9/10, match recording accuracy | `Mainn`, [#107](https://github.com/vitalvightz/cartoon-football-engine/pull/107) (`b372fd3`) | Merged; three paired fixtures/seeds preserved checked pass/shot diagnostics, ball paths, event records, score, xG and legacy ratings. Corrected 86 completion labels among 1,577 physical passes and eight wide/over labels. Possession is attack-start share; full physical possession/distance/duels/deflection/clock remain deferred. |
| Phases 9/10, independent recording follow-up | `Mainn`, [#108](https://github.com/vitalvightz/cartoon-football-engine/pull/108) (`ea10e38`) | Merged; [100 additional unseen matches](MATCH_STATISTICS_AUDIT.md#results-from-100-additional-matches), 20 clubs, eight formations, 56,066 pass rows, 50,033 committed physical passes and 955 shots. Zero physical pass/shot classification mismatches; corrected penalty-offender attribution and first-booking omission. Both PRs' CI had the same eight existing failures and seven expected failures, no errors; all benchmark jobs passed. Incomplete event evidence remains deferred. |
| Phases 9/10, own-net reporting follow-up | `Mainn`, [#109](https://github.com/vitalvightz/cartoon-football-engine/pull/109) (`63a80f1`) | Merged; report distinguishes own-net goals from mishits and removes false off-target and missed-chance counters without changing legacy ratings, xG, shot attempts or physical outcomes. [CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52560575972): 693 tests, identical eight failures, nine errors and seven expected failures as Mainn; all ten benchmarks, summary, properties and smoke passed. Both review points resolved. |
| Phase 10, PlayerRank | `Mainn`, [#100](https://github.com/vitalvightz/cartoon-football-engine/pull/100) | Merged; **paused** (user, 29 December 2026). V8.1 is an opt-in model: better than V7c, V8 and legacy for outfield players on an unseen season; not proven for keepers, not fair between positions, and about 40% style ([results](PLAYER_RATING_VALIDATION.md)). The live rating is unchanged. Resumes once the match statistics are right; any new model needs fresh unseen matches |
| Phase 10, Unreal visual integration | [Movement data contract](SANDBOX_GUIDE.md#unreal-visual-layer--movement-data-contract-29-december-2026), audited at `7b91a8b` | Pre-install preparation complete (documentation and test-only checks). Six independent coordinate tests and test-isolation pass; Unreal quaternion/rig behaviour is untested. Five sandbox clips checked: named body/hand geometry and shoe transforms derivable; two terminal repeats and large source wrist jumps limit interpolation. Keep 240 Hz recorded source for initial replay; rig/MetaHuman mapping and 22-player rendering cost remain untested. No engine/API or brain change. |
| Phase 1, balance in collisions and the sandbox's contests | [#114](https://github.com/vitalvightz/cartoon-football-engine/pull/114) | Built and tested; the user approved merging it once CI shows nothing else new ([results](TESTING_STANDARD.md#collisions-between-players)); one test newly fails by .2% ([why](KNOWN_TEST_FAILURES.md)) |
| Phase 1, swinging arms | branch `physics/arm-spring-trial` | Trial, not merged; kept as it is during the pause below |

**Body physics waits for the Unreal test only where the user has not asked for it (user, 28 December 2026).** What the user asks for goes ahead: falls, slides, rolling and getting up are on `physics/looser-falls`.

**Priority (user, 28 December 2026): in the physical engine, Phase 1 comes before Phase 2.** Brain development (Phase 7, on the practice pitch) carries on independently and waits for neither. Phase 3 follows the first complete authoritative match. Do not start a parallel competing roadmap.

### Known drift: match statistics

**Found 29 December 2026; recorded only. It waits for Phase 2, when continuous physical match development resumes (user); don't investigate it before then.** The full statistical match has moved away from real football since before [#58](https://github.com/vitalvightz/cartoon-football-engine/pull/58). The same ten fixtures and seeds, per team per match; real is Wyscout 2017/18, five leagues.

| | Before #58 (`d419608`) | `Mainn` (`abff89e`) | Real |
|---|---|---|---|
| Shots | 13.1 | 4.05 | 11.8 |
| Goals | 1.30 | 1.05 | 1.31 |
| xG | 1.63 | .18 | 1.21 |
| Passes completed | 86% of 409 | 53% of 259 | about 85% |
| Interceptions | 8.3 | 76.7 | 45 (counted more widely) |
| Shots wide or over | 4.85 | 0 | not compared |
| Aerial duels, corners, fouls | 14.4, 4.75, 11.3 | 1.8, 1.7, 6.1 | not compared |
| Computing time a match | 2.8 s | 22.5 s | |

- Goals look right only because far more of the few shots go in: 1.05 goals from .18 xG.
- **Recording audit (separate from distribution drift):** [match statistics evidence](MATCH_STATISTICS_AUDIT.md). PR #107 corrects eight physically wide/over shot labels across three matched fixtures, and reconciles physical pass completion without changing those matches. The historical table above is not recomputed; underlying low-shot/possession/contact issues still wait for Phase 2.
- **Cause not isolated.** #57, #58 and #69 all fall in between. The low pass completion fits the known 9 m gap between carrier and ball, which is a guess until tested. The old xG was a gameplay value, not one from the shot's position, so the two xG figures aren't alike.
- Ten matches, so small differences mean little; these are not small. To repeat: `engine.fixtures()[1][i]` for i from 0 to 9, each on a new season `s` with `random.Random(s['seed']+100+i)`; counts from the report's `team_stats` and `shot_events`.
- **It blocks** season simulation, rating scales, and anything else read from match statistics. A full season would also take about 2.4 hours on one core.

### Checkpoints, newest first

One line for each merge or approved step. Details stay in the pull request or the document it changed.

| Date | Phase | What | Where |
|---|---|---|---|
| 29 Dec | 7 | Winning it back in the other half: near support no longer overvalued, and a place is kept with the ball. Won back there .19 to .28, real .44; goals and running stay open | [#112](https://github.com/vitalvightz/cartoon-football-engine/pull/112) |
| 29 Dec | 8 | Instincts plan: step 1 built, checked and approved (branch only, `9cb1131`) | [Results](superpowers/specs/2026-12-29-neurological-foundations-design.md#step-1-results-29-december-2026) |
| 29 Dec | 8 | Instincts plan: step 2 approved (branch only, `9d41448`); step 3 approved as provisional, off in matches (`ac6e8c4`); step 4 approved as provisional, off in matches (`9755c85`); all four consolidated and paused | [Together](superpowers/specs/2026-12-29-neurological-foundations-design.md#all-four-steps-together-where-it-stands), [step 2](superpowers/specs/2026-12-29-neurological-foundations-design.md#step-2-results-29-december-2026), [step 3](superpowers/specs/2026-12-29-neurological-foundations-design.md#step-3-results-29-december-2026), [step 4](superpowers/specs/2026-12-29-neurological-foundations-design.md#step-4-results-29-december-2026) |
| 29 Dec | 9/10 | Match recording corrections merged; independent 100-match audit and two further attribution fixes merged | [#107](https://github.com/vitalvightz/cartoon-football-engine/pull/107), [#108](https://github.com/vitalvightz/cartoon-football-engine/pull/108) |
| 29 Dec | 10 | Unreal visual-layer preparation: existing sandbox data contract and motion/collision evidence; no engine change, installation and rig testing still ahead | [Sandbox guide](SANDBOX_GUIDE.md#unreal-visual-layer--movement-data-contract-29-december-2026), audited `7b91a8b` |
| 29 Dec | 10 | `main.py season` saves after every round and carries on from there if stopped; before, it saved only at the end | [#102](https://github.com/vitalvightz/cartoon-football-engine/pull/102) |
| 29 Dec | 10 | Player ratings checked on real football; V8.1 added as an opt-in model, live rating unchanged; PlayerRank paused | [#100](https://github.com/vitalvightz/cartoon-football-engine/pull/100) |
| 29 Dec | 7 | Moving the ball up through midfield: far from goal only men back in good time count as in the way, and a ball just won may go back. 7 s after winning it deep 18 m up, before 8, real 17.5 | [#105](https://github.com/vitalvightz/cartoon-football-engine/pull/105) |
| 29 Dec | 7 | Going to meet a pass: he runs to where he is surest to have it, not the first spot he can just reach. Passes that only just reach a mate come off .68, before .62, real .83; passes in all unchanged | [#106](https://github.com/vitalvightz/cartoon-football-engine/pull/106) |
| 29 Dec | 7 | The first seconds after the ball changes sides: cause found, two beliefs tried and left out, brain unchanged; waits for the ball going up through midfield | [#104](https://github.com/vitalvightz/cartoon-football-engine/pull/104), findings only |
| 29 Dec | 7 | Getting back after losing it, counted; a man who turns no longer kicks the ball away from himself (the pitch, not the brain): caught short 4.7 to 2.5 of 100 deep moments, real 2.8 | [#101](https://github.com/vitalvightz/cartoon-football-engine/pull/101) |
| 29 Dec | 7 | Teamwork sets how well a man uses what he knows of his mates' jobs; the pieces planned for step 4 are built, D2 to D4, F3 and D13 stay open | [#98](https://github.com/vitalvightz/cartoon-football-engine/pull/98) |
| 29 Dec | 7 | Knowing who is onside, and whether he may play it: offsides about 11 to 3.3 a side, real 1.7 | [#96](https://github.com/vitalvightz/cartoon-football-engine/pull/96) |
| 29 Dec | 7 | Going forward after winning it deep; F3 (men behind the ball) stays open | [#95](https://github.com/vitalvightz/cartoon-football-engine/pull/95), `fcd3ffd` |
| 28 Dec | 7 | The back line (3.4) and staying back (3.7) checked against real matches; no change to the brain | [#93](https://github.com/vitalvightz/cartoon-football-engine/pull/93) |
| 28 Dec | 2/5/8 | Factual match integration merged; final review pauses rules work pending reliable evidence and event authority | [#94](https://github.com/vitalvightz/cartoon-football-engine/pull/94), `ac71c72` |
| 28 Dec | 2/5/8 | Factual IFAB 2026/27 restart, timing, offside and sanctions foundation consolidated; 37 targeted tests pass, wider CI same eight failures as base | [#92](https://github.com/vitalvightz/cartoon-football-engine/pull/92), `3567001` |
| 28 Dec | 7 | Marking (3.2) from judgement; nobody stands on the ball any more | [#91](https://github.com/vitalvightz/cartoon-football-engine/pull/91) |
| 28 Dec | 1 | A player getting up no longer lifts the one on top of him: he waits | merged from `physics/lifted-too-high` |
| 28 Dec | 1 | A falling player's legs no longer flip over, and a fall under way no longer starts over | merged from `physics/lying-leg-pose` |
| 28 Dec | 7 | Short options for the man on the ball (3.5): mates move and the ball goes forward; too few men get back, handed to marking, the back line and staying back | [#90](https://github.com/vitalvightz/cartoon-football-engine/pull/90) |
| 28 Dec | 7 | Step 4 scoped checkpoint approved: D13 accepted as provisional, not passed; revalidate at Step 8/full-body tackling integration | [#89](https://github.com/vitalvightz/cartoon-football-engine/pull/89) |
| 28 Dec | 7 | Step 3 merged; first choice on nine unseen matches .40, top three .75 | [#86](https://github.com/vitalvightz/cartoon-football-engine/pull/86) |
| 28 Dec | 7, all | 20 more real matches, 9 of them [kept unseen](../practice/README.md#the-real-matches) until the Step 3 checkpoint; this page made the one record of progress | [#85](https://github.com/vitalvightz/cartoon-football-engine/pull/85) |
| 28 Dec | 1 | Safer backing off and turning, quicker starts and stops | [#83](https://github.com/vitalvightz/cartoon-football-engine/pull/83) |
| 28 Dec | 7 | Step 2: what a player expects and what he risks. Attacks better, defends worse; the defending is handed to step 4 | [#84](https://github.com/vitalvightz/cartoon-football-engine/pull/84) |
| 28 Dec | 1, tooling | Broken stride when a jumper lands; connected bodies leaking into other tests; `ffmpeg` in CI | [#80](https://github.com/vitalvightz/cartoon-football-engine/pull/80), [#81](https://github.com/vitalvightz/cartoon-football-engine/pull/81), [#82](https://github.com/vitalvightz/cartoon-football-engine/pull/82) |
| 28 Dec | 7 | Step 1: legs like real players, real football played back; defenders get back | [#79](https://github.com/vitalvightz/cartoon-football-engine/pull/79), [#77](https://github.com/vitalvightz/cartoon-football-engine/pull/77) |
| 28 Dec | 1 | Physics library investigation (sets no benchmark); Phase 1A locomotion and its sandbox measurements | [#78](https://github.com/vitalvightz/cartoon-football-engine/pull/78), [#75](https://github.com/vitalvightz/cartoon-football-engine/pull/75), [#76](https://github.com/vitalvightz/cartoon-football-engine/pull/76) |
| 28 Dec | 7 | Layer 2: realistic passing, ratings check | [#74](https://github.com/vitalvightz/cartoon-football-engine/pull/74) |
| 27-28 Dec | tooling | Shared sandbox, its benchmarks, faster tools and match reports | [#70](https://github.com/vitalvightz/cartoon-football-engine/pull/70), [#71](https://github.com/vitalvightz/cartoon-football-engine/pull/71), [#72](https://github.com/vitalvightz/cartoon-football-engine/pull/72), [#73](https://github.com/vitalvightz/cartoon-football-engine/pull/73) |
| 27 Dec | 2 | Passes start from where the players really are | [#69](https://github.com/vitalvightz/cartoon-football-engine/pull/69) |
| 27 Dec | tooling | Native property sweeps, paired benchmarks, first divergence, roster tests | [#63](https://github.com/vitalvightz/cartoon-football-engine/pull/63), [#64](https://github.com/vitalvightz/cartoon-football-engine/pull/64), [#65](https://github.com/vitalvightz/cartoon-football-engine/pull/65), [#67](https://github.com/vitalvightz/cartoon-football-engine/pull/67) |
| 26 Dec | all | This roadmap, the research index, strict test reports | [#61](https://github.com/vitalvightz/cartoon-football-engine/pull/61), [#62](https://github.com/vitalvightz/cartoon-football-engine/pull/62), [#60](https://github.com/vitalvightz/cartoon-football-engine/pull/60) |

### Phase 7 checkpoint evidence

Historical measurements from the merged steps; see the [order of work](PLAYER_INTELLIGENCE_ORDER.md) for full experiments and [testing standard](TESTING_STANDARD.md) for gates.

- #89: D13 .05 vs provisional .10, computing budget 96.6%; nearest defender 5.7 m (real 5.4, step 3 6.1). #90 short options and #91 marking merged; M1–M9 pass except M8 (goal-side players 3.5 vs real 5.5); cost 95.7%. Removed the up-to-100 s standing-on-ball fault.
- #93: L1/L2/L4 pass; L3/L5/L6 fail. #95: progress after a deep regain 1.4 m in 3 s (before −.4, real 7.2), 7.8 m in 7 s (before 1.9, real 17.5); F3 3.1 vs previous 3.0 and real 6.0, cost 103%. #96: offsides ~11 to 3.3 (real 1.7); three wrong beliefs fixed, cost 102%; excess running 15.4 km vs real 13.4 deferred.
- #97: nearest defender goal-side .62 vs real .78; roughly half the gap is playback, rest real; no wrong belief isolated, brain unchanged. #98: teamwork out-of-sight mate position error 3.3 m at rating 40, 2.95 at 75; 75+ unchanged; rating 95 runs 15% more than 40, deferred to Steps 5/8.
- #101: caught short at deep turnover 4.7 to 2.5 per 100 (real 2.8); pitch control fixed, brain unchanged; F3 3.2 vs real 6.0 measures something else. #104: players trust turnovers too soon; experimental doubt improved movement but worsened attacks/defence, not merged into brain. #105: 7 s after deep regain the ball moves 18 m (before 8, real 17.5), more goal-side players; back four still rise too soon. #106: premature forward choice pays because midfield attacks are not stopped; choice unchanged, pass reception fixed.
- #112: balls won back in the other half .19 to .28 (real .44). Goals (+3.3 a side) and running (+4.5%) fail L7 and are written down with the steps they belong to; cost 107.1%, but 114.3% when counted again.
- #115: high balls are no longer kept at once at head height (17 of 17 before, 0 of 8); high passes come off .62 (real .65); cost check N8 failed at 115 to 118%, merged with the user's yes. Then cut, play unchanged: 111.1% to 99.5% in one steadier count (not merged yet).

### Standing of each strand

| Work | State | Evidence / next action |
|---|---|---|
| C++ migration | Complete for the scoped migration | [#33](https://github.com/vitalvightz/cartoon-football-engine/pull/33); [migration report](superpowers/plans/2026-12-23-cpp-migration.md#phase-8-whole-engine-validation-26-december-2026). Not proof of a 90-minute physical match. |
| Performance optimisation | Initial work complete | [#51](https://github.com/vitalvightz/cartoon-football-engine/pull/51); [bounded passage audit](POST_MIGRATION_PERFORMANCE_AUDIT.md). Matched replay hashes; about 2.08× speedup for the measured workloads, not a full-match runtime. |
| Legacy outcome replacement | Partial, merged | [#58](https://github.com/vitalvightz/cartoon-football-engine/pull/58): actual physical shot/pass/clearance outcomes in converted paths. [#52](https://github.com/vitalvightz/cartoon-football-engine/pull/52): restart lifecycle fixes. Other statistical paths remain. |
| Physical tackles/crosses/aerial recovery/shot blocks | Open, not merged | [#59](https://github.com/vitalvightz/cartoon-football-engine/pull/59) at `fc9cbcc`; [CI 52286789036](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52286789036) fails. Check against the current base, validate seeded matches and clock, restart, foul and attribution invariants before merge. |
| Player intelligence | Prototype and partial implementation | [#32](https://github.com/vitalvightz/cartoon-football-engine/pull/32) is practice-pitch work, not full-engine integration, as is everything since; the nine steps are in the [order of work](PLAYER_INTELLIGENCE_ORDER.md); [design map](PLAYER_INTELLIGENCE_MAP.md) distinguishes agreed designs from implementation. |
| Player attributes | Partial | [#37](https://github.com/vitalvightz/cartoon-football-engine/pull/37), [#38](https://github.com/vitalvightz/cartoon-football-engine/pull/38) merged; character-specific profiles are estimates; downstream calibration remains. |
| Analytics and ratings | Partial | [#49](https://github.com/vitalvightz/cartoon-football-engine/pull/49), [#55](https://github.com/vitalvightz/cartoon-football-engine/pull/55), [#57](https://github.com/vitalvightz/cartoon-football-engine/pull/57) merged; V8 and V8.1 opt-in. All, and legacy, [checked on real players](PLAYER_RATING_VALIDATION.md); each position still needs its own scale on the engine's matches. Drafts [#48](https://github.com/vitalvightz/cartoon-football-engine/pull/48) (analytics/ratings) and [#56](https://github.com/vitalvightz/cartoon-football-engine/pull/56) (DTP proposal, deferred until V8 validation) are not merged functionality. |
| Testing infrastructure | Complete for scoped tooling | [#60](https://github.com/vitalvightz/cartoon-football-engine/pull/60) merged; [commands and artifact format](../tools/checks/README.md#test-and-benchmark-efficiency). |

### Validation snapshot

- `Mainn` at `1b3c7a9`, 28 December: [CI 52292999393](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52292999393) ran 620 tests: 9 failures, 7 expected failures, no errors. None is accepted; they are listed in [known failures](KNOWN_TEST_FAILURES.md). Fix or explicitly document rather than weaken tests.
- The public practice-pitch page has not been rebuilt since [#79](https://github.com/vitalvightz/cartoon-football-engine/pull/79): [CI 52292999269](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52292999269) stops because `numpy` isn't installed there. The mend (`7bd2a9c`) is on `claude/step3-choosing`.
- The migration's long bounded kickoff attempt stopped at a recovery horizon after 29.24 s, not 90 minutes. See the migration report above. Later merges made parts of the legacy match physically authoritative; current `match/__init__.py` still separates bounded execution from the full match flow, and `match/passes.py` retains legacy interception/ownership paths. Full authority and full-match speed remain unverified.

## Permanent architecture

Team tactics (formation, roles, pressing, strategy) → player intelligence (perception, anticipation, decision) → player capabilities (attributes, technique, fatigue, limitations) → physical execution (movement, ball, contacts, control) → match rules/outcomes (goals, fouls, possession, restarts) → presentation (statistics, ratings, commentary, visuals). The committed match state feeds the next decision.

**Intelligence decides what a player attempts. Physics determines what actually happens.** The rules classify physical events; legitimate legal restart placement is not a live-play shortcut. Statistics describe outcomes, never independently select them. Decision uncertainty and execution error are permitted, not a second authority over the same outcome. Keep native/Python boundaries and package ordering in [README](../README.md).

## Development order

Status key: **Complete** = scoped implementation and evidence verified; **Partial** = code/evidence exists but gate not met; **In progress** = active work with an identified branch/PR; **Verify** = reported defect or claim needs reproduction on current code; **Later** = not yet validated/scheduled. A merged PR or agreed design is not by itself proof of realism.

| Phase | Focus | Status / priority |
|---|---|---|
| 1 | Physical foundations | In progress; first priority in the physical engine |
| 2 | Continuous physical match execution | Partial; after Phase 1 |
| 3 | Possession and ground football | Partial; next |
| 4 | Attacking and defending | Partial; next |
| 5 | Aerial football and set pieces | Partial; later |
| 6 | Individual player capabilities / attribute calibration | Partial; integrate as needed in earlier phases |
| 7 | Player and tactical intelligence | Partial; practice pitch independently, full-engine integration later. Follow the [current state](#current-development-state) and [agreed order](PLAYER_INTELLIGENCE_ORDER.md). |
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
| Existing CI failures | Open | Eight reproduced locally on `b7b2e75`; later `f13f03d` CI shows eight failures and nine errors. See [exact assertions and baseline](KNOWN_TEST_FAILURES.md). No physics changes or weakened checks in the reporting follow-up. |
| Balance, lateral movement, stumbling, falling and recovery | Partial | [Testing standard](TESTING_STANDARD.md#open-failures) and current contact/gait failures. Collisions follow ratings more since [#114](https://github.com/vitalvightz/cartoon-football-engine/pull/114); open: body still explains more than ratings across the squads (K11), strength hardly holds ground in shielding, and overlap in contests is above the guideline ([results](TESTING_STANDARD.md#collisions-between-players)). |
| A falling player's legs no longer flip over | Partial, merged | From `physics/lying-leg-pose`. In 240 collisions, ticks with a leg over 72 km/h: 809 to 232, over 216 km/h: 91 to 6 (on `Mainn` of 28 December, `e07f727`: 755 to 211, 125 to 3). A leg out of the foot's reach comes along instead of snapping, and a fall under way no longer starts over. Open: legs shoved hard by another body in a fall. |
| Physical clothing, boot grip and environmental effects | Verify | Existing grip/holding checks; audit missing effects before adding mechanics. |
| A player getting up no longer lifts the one on top of him | Partial, merged | From `physics/lifted-too-high`. He waits until the other is off. 480 runs into a standing player at 13.7-22 km/h, against `Mainn` at `989056b`: held up over 60 cm while either gets up, 13 runs to 3; at any time, 21 to 11; the highest, 1.50 m to .97 m. **Open:** one who trips over a player on the ground can still be held up while he falls (over 60 cm in 10 of the 480, 11 before); sudden losses of height over 5 cm are as many as before (35, 37 before); getting up runs on a fixed clock; on `physics/looser-falls` (not merged) a shove in its second half fells him, but the order of his limbs is still set. |

Gate: physical defects preventing reliable continuous play resolved or explicitly accepted with evidence; no artificial caps, cosmetic fixes or rebuilding functioning physics.

## Phase 2 — Continuous physical match execution

| Task | Status | Evidence / next step |
|---|---|---|
| Match statistics have drifted from real football | Waits for this phase | [Known drift](#known-drift-match-statistics): find the cause first |
| C++ migration and initial performance changes | Complete (scoped) | [#33](https://github.com/vitalvightz/cartoon-football-engine/pull/33), [#51](https://github.com/vitalvightz/cartoon-football-engine/pull/51); migration and performance reports above. |
| Replace independent shot, pass and clearance outcome rolls | Partial | [#58](https://github.com/vitalvightz/cartoon-football-engine/pull/58) merged, [#57](https://github.com/vitalvightz/cartoon-football-engine/pull/57) records location-based xG, [#69](https://github.com/vitalvightz/cartoon-football-engine/pull/69) starts open-play passes from the physical positions ([finding](history/PASS_AUTHORITY_FINDING_2026-12-27.md)); inspect remaining outcome shortcuts, including progression/final passes and stopped-ball recovery. |
| Physical tackles, crosses, aerial recovery and shot blocks | In progress | [#59](https://github.com/vitalvightz/cartoon-football-engine/pull/59) open; validation outstanding. It overlaps with merged [#69](https://github.com/vitalvightz/cartoon-football-engine/pull/69): how to reconcile them is in the [finding](history/PASS_AUTHORITY_FINDING_2026-12-27.md). |
| Consistent possession, loose-ball recovery and restart lifecycle | Partial | [#52](https://github.com/vitalvightz/cartoon-football-engine/pull/52), [#58](https://github.com/vitalvightz/cartoon-football-engine/pull/58); validate across action transitions and legal restarts; remove duplicate state writers only when replacement is proven. **Open on `Mainn`:** the carrier is 8.9 to 9.3 m from the ball on average when he strikes it ([finding](history/PASS_AUTHORITY_FINDING_2026-12-27.md)). |
| Validate all three execution paths | Verify | Legacy/full-match orchestration, diagnostic shadow and bounded physical paths; do not confuse passage results with whole-match realism. In bounded mode the passer touches his own pass first in 13 of 100 ([finding](history/PASS_AUTHORITY_FINDING_2026-12-27.md)). See [architecture recovery plan](ENGINE_ARCHITECTURE_PLAN.md). |
| Match timing and added time | Partial (foundation merged, isolated) | [#92](https://github.com/vitalvightz/cartoon-football-engine/pull/92): independently test actual lost-time interval union, fractional seconds, announced minimum, extra losses, independent halves and penalty extension; keeper eight-second and warned restart five-second timers. Four new factual timing tests plus three existing shared-clock regressions pass. The legacy 90-minute loop and physical clock are unchanged; live event accounting, referee eligibility decisions and full-match integration remain later. [Law 7](https://www.theifab.com/laws/latest/the-duration-of-the-match/), [countdown protocol](https://www.theifab.com/laws/latest/throw-in-and-goal-kick-countdown-protocol/). |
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
| Dribbling / jockeying and tackling | Partial | [Batch 4C](BATCH_4C_IMPLEMENTATION_PLAN.md); [#59](https://github.com/vitalvightz/cartoon-football-engine/pull/59) open. |
| Runs behind / tracking runners | Partial | Practice-pitch design and tactical work; verify full engine. |
| Chance creation / closing passing lanes | Partial | Legacy and physical choice paths coexist; replace shortcuts. |
| Finishing / goalkeeping | Partial | Existing mechanics, known keeper calibration issues in testing standard. |
| Rebounds / defensive recovery | Partial | Remaining stopped-ball/second-ball authority. |

## Phase 5 — Aerial football and set pieces

- **Partial:** jumping and aerial contact, heading technique, crosses and long passes. Existing physical mechanics and [#59](https://github.com/vitalvightz/cartoon-football-engine/pull/59) open; validate contact, timing and skill.
- **Partial (foundation merged):** independent IFAB 2026/27 factual rules approved 28 December and merged in [#92](https://github.com/vitalvightz/cartoon-football-engine/pull/92). One shared restart spot function fixes both existing goal-kick paths (5.775 m → 5.5 m); attacking indirect-free-kick spot and direct/own-goal restart distinctions independently tested; bounded enforcement and known restart strikes now integrated in #94 as described below. Fourteen distinct targeted tests passed (including existing boundary and persistent-clock tests); the full-match boundary test could not run locally due to missing existing `xgboost` dependency; Combined CI verified against base. Isolated point-position restrictions (including goal kick opponents outside the box and corner arc distance), ordinary repeat touches, accidental penalty double touch, dropped-ball recipient/location and 2026/27 expired delay consequences are now tested in both directions. Full legal execution still needs match event history, keeper feet and throw mechanics, dropped-ball re-drop, actual countdowns and quick restart exceptions; those remaining rules are not wired into live play yet. [Law 1](https://www.theifab.com/laws/latest/the-field-of-play/), [Law 8](https://www.theifab.com/laws/latest/the-start-and-restart-of-play/), [Laws 13–17](https://www.theifab.com/laws/latest/free-kicks/).
- **Partial:** corners, free kicks, penalties and throw-ins; restart fixes [#52](https://github.com/vitalvightz/cartoon-football-engine/pull/52) are not complete set-piece validation.
- **Partial (foundation merged):** [#92](https://github.com/vitalvightz/cartoon-football-engine/pull/92) checks Law 11 from existing collision zones (eligible head/body/leg/foot support, exclude hands/arms), forward ball surface and second-last opponent in both directions, freezes candidates at teammate contact, exempts only the three direct restarts, distinguishes involvement from position and applies already-established opponent deliberate-play vs save/deflection facts. Three new law tests and two existing passing tests pass. Physical geometry is a proxy, not measured VAR precision; bounded launch snapshots and first eligible teammate touch now wired in #94; reliable legacy contact-time snapshots, off-field effective positions and judgement of obstruction/deliberate play remain outstanding. No change to legacy random calls or practice brain. [IFAB Law 11](https://www.theifab.com/laws/latest/offside/), [FIFA SAOT geometry](https://inside.fifa.com/innovation/innovating-the-game/semi-automated-offside-technology).
- **Verify:** offside enforcement at the actual pass; current `match/passes.py` still has legacy probability logic. Validate all laws and restarts.

### Factual match integration (merged #94; development paused)

| Rule | Active on `Mainn` | Still isolated / dependency |
|---|---|---|
| Restarts and direct scoring | Existing shared spots; normal bounded kick-off, corner, goal kick, throw-in proxy and IFK check actual non-taker positions with `restart_player_ready`. First kick follows the ready frame without a pre-kick possession/press phase. Boundary resolution uses the committed frame and actual touch history for known restart strikes (including legacy physical first passes, cross flight and direct shots). | True throw execution, penalty keeper feet, quick restarts and encroachment judgement, dropped ball procedure/re-drop, delay warnings. Repeat-touch enforcement waits for reliable release/foot contact: existing bounded self-contact defect means a model collision cannot always prove a distinct touch. |
| Offside | Bounded actual ball flight: freeze eligible body extents at launch; stop exactly at first eligible teammate ball contact if flagged, award IFK, resume on shared clock. Direct corner/goal-kick/throw-in exemptions. Fixed fixture verifies offside and onside receptions. | Legacy random decision retained until carrier actually strikes from reliable possession (8.9–9.3 m mean separation in the existing audit); no fake factual replacement. Interference without touch, save/deflection vs deliberate play, handball precedence, off-field legal positions and precise body surfaces remain incomplete. |
| Timing | Bounded restarts preserve clock; no extra pre-kick simulated hold. | HalfTiming and warning/keeper timers are still independent: no committed loss-of-time or continuous hand-control evidence in the full match. Do not convert every ordinary restart wait into added time. |
| Fouls, cards and advantage | Existing physical challenge diagnostic uses `law12_decision` for known severity and actual contact position; existing yellow/red roster bookkeeping preserved. | Full authoritative foul stopping/rewind, actual arm/intent/severity, SPA/DOGSO and advantage evidence, handball, minimum roster/forfeit lifecycle and referee perception. No new judgement, physical action integration or body/brain changes. |

Evidence: 56 targeted tests on the combined candidate, including real bounded offside/onside and indirect free-kick resumption, actual direct goal-kick into own goal and indirect kick into opponent goal (both disallowed), touchline/corner/goal-kick/kickoff continuity, physical frame and existing rules checks. Updated restart-clock assertions to require the actual next kick at the ready timestamp (rather than an artificial one-second hold), and assert legal non-taker positions; no tolerance weakened. Five matched warm local restart/clearance regression tests took 5.589 s on base and 5.806 s on candidate (+3.9%; test-run wall time, not full-match performance). [#94 CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52409385754): smoke, physics properties, all ten benchmark jobs and summary passed; unit CI ran 641 tests (base 639), with the same eight baseline failures and seven expected failures, but one new error: `MovingPassDecisionTests.test_strike_physical_pass_uses_physical_state_and_preserves_origin` fails because its `fake_shadow` does not accept the new `restart_kind` argument. The fixture was updated to accept `restart_kind` in test-only commit [`7ffcdf4`](https://github.com/vitalvightz/cartoon-football-engine/commit/7ffcdf4dddb56ad324fb82dc1fd81c41d8f2b631); the exact formerly errored test passed locally (0.058 s) against the reviewed #94 tree, with matching corrected test blob. No production change; the original push runs were cancelled by later commits. [Mainn CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52412347431) at `9e657b6` (includes the repair and #93) ran 641 tests, with the identical eight baseline assertion failures, seven expected failures and zero errors; smoke and sandbox passed. Physics properties/benchmarks were skipped in this push run, having passed on #94; no reruns required for the test-only repair. Rules development stays paused. [#59](https://github.com/vitalvightz/cartoon-football-engine/pull/59) remains untouched.

### Final rules review and conditions to resume (28 December)

**Pause now.** No further high-value independent integration is justified from the current evidence. The pure rules are ready to consume real events; a bounded passage is not a complete physical match, and the ordinary 90-minute entry point still uses statistical decisions. Keep the existing authority and tests; do not remove working legacy paths before replacements are proven.

| Resume when | Work enabled / acceptance evidence |
|---|---|
| Phase 2: genuine strikes from the holder's foot, reliable release and ordered contact history (resolve the existing 8.9–9.3 m legacy carrier separation and false first self-contacts in 13/100 bounded runs). | Replace remaining legacy offside rolls; enforce distinct repeat touches and direct-restart exceptions through subsequent contacts. Prove actual offside/onside, deflection/save vs deliberate-play facts and restart resumption in both directions; not just geometry or a contact count. |
| Phases 1–5: validated body/ball contacts and continuous execution supply actual hand/foot control, release, challenge location, ball-in-play state, keeper feet and legal throw/penalty/drop execution. | Finish handball and keeper handling/time, penalty/throw/dropped-ball and encroachment rules from that evidence; stop at the offence frame and restart once. Hand contact alone is not handball, nor is a false self-contact a repeat touch. |
| Phase 2/3 integration: one authoritative clock, stoppage causes and observed duration, actual restart attempt/warning state, confirmed dismissals and a committed active roster plus abandonment/report/competition handling. | Wire HalfTiming, penalty completion, warned five-second delay and seven-player gate. Existing minute loop resets at half-time and only stops for empty lineups; adding time to arbitrary waits or ending at six without abandonment handling is not a validated solution. |
| Phases 4/7/8: credible incident chronology and player actions/intent, physical contest outcomes, reliable opportunity/possession/goal facts and an advantage window that can return to the original offence. | Integrate factual foul/restart/card consequences, then assess dangerous play, interference, SPA/DOGSO and advantage. Existing diagnostic speed bands are assumptions, not IFAB limits. Preserve valid incident attribution, score, restart, clock and roster invariants. |

Resume each factual capability only when its own gate is met and a targeted actual-match scenario can validate the decision without duplicate authority or arbitrary outcome rolls. Run affected regression checks and ultimately Phase 2's continuous 90-minute gate. Subjective referee judgement/perception is a separate later decision: factual events must be reliable first; then validate positioning, sightlines, occlusion and decisions against those events, not random misses. Unreal is a useful visual check, not a prerequisite for factual laws. Body physics and player intelligence continue only under their existing separate plans; neither is restarted or changed by this review.

## Phase 6 — Individual player capabilities / attribute calibration

Basic integration belongs in earlier phases too. [Attribute definitions](../ATTRIBUTES.md) and the [testing standard](TESTING_STANDARD.md) own detailed scales and evidence.

| Group | Status | Intended influence / remaining gate |
|---|---|---|
| Physical | Partial | Movement and physical contests; isolate conflicting body/attribute effects. |
| Technical | Partial | Quality of actual execution, not outcome rolls. |
| Mental | Partial | Perception and choice, including concentration. |
| Hidden | Partial | Behaviour/tendencies, not guaranteed ability. |
| Fatigue | Partial | Declining capabilities; integrated calibration across a match. |

Follow the [Player Ability Principles](../AGENTS.md#player-ability-principles) in all relevant phases.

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

- **Partial (branch only):** [instincts and protective responses](superpowers/specs/2026-12-29-neurological-foundations-design.md): bracing only for what he has noticed is built and approved; so is flinching from a ball; guarding the face with the hands and answering rivals' arms, heads and boots are approved as provisional, off in matches. **Paused.** [What each open point waits for](superpowers/specs/2026-12-29-neurological-foundations-design.md#what-each-open-point-waits-for): Unreal and Chaos, refereeing, player intelligence, Layer 10.
- **Partial (foundation merged):** [#92](https://github.com/vitalvightz/cartoon-football-engine/pull/92): shared Law 12 restart/card classifier for established incident facts: direct/indirect offence, contact location including area line, illegal handling/keeper timeout, severity, DOGSO/SPA and penalty/advantage consequences (2026/27), handball and keeper backpass/rehandling conditions, seven-player gate and existing second-yellow/red bookkeeping. Four new legal-fact tests and seven existing physical foul/dirtiness tests pass. `_sanction` reuses the classifier without altering existing severity thresholds. Missing actual offence evidence/intent, handball arm-position judgement, pending advantage timing, live roster/clock changes, off-field incidents and perception; continue only after the relevant physical and event authority gates. [IFAB Law 12](https://www.theifab.com/laws/latest/fouls-and-misconduct/), [Law 3](https://www.theifab.com/laws/latest/the-players/).
- **Partial:** fouls, misconduct and referee decisions; diving, dissent, time-wasting; physical battles, shirt pulling and aggression. Existing rules and contacts need real incident attribution.
- **Later (waiting for reliable physical foul evidence):** referee perception. He judges an incident from what he saw of it, with the players' existing sight code (`practice/mind/sight.cpp`, `practice/look.cpp`); `law12_decision` then says what follows. It replaces the flat chance in `discipline.sees`. Gate: [factual match integration](#factual-match-integration-merged-94-development-paused); checks: [R1 to R3](TESTING_STANDARD.md#knowing-the-rules-planned-steps-7-and-8-and-the-referee).
- **Partial / Verify:** personality, playing style, injuries, mistakes and fatigue-related errors; audit existing effects before implementation.
- **Later / Verify:** celebrations and emotional responses; check existing event logic, integrate emergent behaviour where applicable rather than independent event rolls.

## Phase 9 — Full-match calibration and optimisation

- **Partial (recording audited; #107/#108 merged):** [match statistics audit](MATCH_STATISTICS_AUDIT.md). Event integrity and model outcome realism are separate; possession is attack-start share, no reliable whole-match distance/possession clock yet. Goals, shots, xG, pass completion, possession, turnovers, defensive actions, tactical spacing, movement and player/attribute differences. Reported statistics exist; full-authority distributions are not yet validated.
- **Partial:** simulation speed, consistency and reproducibility. Native migration and bounded benchmarks are evidence, not 90-minute performance.
- **Complete (tooling scope):** [#60](https://github.com/vitalvightz/cartoon-football-engine/pull/60) strict test reports, exact-base artifact comparison, paired benchmarks and conservative affected-test suggestions. Use [existing tools](../tools/checks/README.md) rather than new tools for the same purpose.
- **Known fault:** [match statistics have drifted](#known-drift-match-statistics).
- **Later:** representative continuous 90-minute matches; calibrate against real data using [testing standard](TESTING_STANDARD.md) and [physical pass targets](PHYSICAL_PASS_TARGETS.md). Never run obsolete `tools/batch4b/bench30.py` or tune thresholds to pass.

## Phase 10 — Game presentation

- **Reporting follow-up (candidate):** kickoff passes count as pass features for V7c/V8/V8.1 while keeping restart metadata and excluding open-play xT/key-pass credit. Fifteen rating-report tests and one bounded kickoff integration test passed; no rating weights changed. Updated Mainn CI pending.

- **Partial:** PlayerRank and match ratings; [#50](https://github.com/vitalvightz/cartoon-football-engine/pull/50), [#53](https://github.com/vitalvightz/cartoon-football-engine/pull/53), [#55](https://github.com/vitalvightz/cartoon-football-engine/pull/55), [#57](https://github.com/vitalvightz/cartoon-football-engine/pull/57); [V7c documentation](PLAYERANK_V7C.md), [check on real players](PLAYER_RATING_VALIDATION.md). V8.1 is opt-in and requires a scale for each position; paused. Draft [#48](https://github.com/vitalvightz/cartoon-football-engine/pull/48) and [#56](https://github.com/vitalvightz/cartoon-football-engine/pull/56) are proposals/experiments, not merged features.
- **Partial:** statistics and analytics; reported xG and xT ([#49](https://github.com/vitalvightz/cartoon-football-engine/pull/49), [#57](https://github.com/vitalvightz/cartoon-football-engine/pull/57)) must describe the match, not decide it.
- **Prepared (pre-install scope):** [Unreal movement data contract and scene evidence](SANDBOX_GUIDE.md#unreal-visual-layer--movement-data-contract-29-december-2026). Existing sandbox raw frames supply positions, motion, named joint landmarks, body sizes, fingers, boot/toe fits and ball spin; full bone rotations and ball surface orientation are not exported. Actual 60/120 Hz interpolation misses wrists at discontinuities; raw terminal repeats and finesse preset error recorded. After installation, replay one source clip, retarget one rig/MetaHuman, then measure 22-player visual cost. Six independent coordinate-contract tests pass outside Unreal (see sandbox guide); actual rig and ball-rotation conventions still need Unreal. No new API or physics development.
- **Later / Verify:** commentary, highlights, visuals, kits, animations, league and game experience; league already expanded ([#35](https://github.com/vitalvightz/cartoon-football-engine/pull/35)), presentation completeness unverified.

## Maintain this state

- Before work, read the current snapshot and relevant phase only. Confirm branch/base and overlapping work (open PRs, concurrent edits); a dated snapshot is not the current branch state.
- **At every checkpoint** (a step finished or approved, a branch pushed for review, a merge), in the same branch: update the relevant current-state row; add a checkpoint only on merge or approval; change the affected phase row only when its status or gate changes; correct the "Last updated" date. Link evidence rather than repeating it in each section. Record status, tested commit/PR, evidence link and remaining limitation. Mark branch-only work explicitly until merged; do not mark a gate complete merely because tests pass.
- **Status lives only here.** Other documents link to this page instead of saying what is current, waiting or next. Their results and designs stay where they are.
- CI already produces test/benchmark artifacts. Link the exact run or artifact and commit rather than copying long output or creating another status file. Use the existing test-report comparison for equivalent baselines; if absent or incompatible, record that.
- Keep technical research, benchmark values/tolerances and detailed designs in their existing authoritative docs. This roadmap governs **overall sequencing and status**; the older plans remain evidence and technical references. It does not waive the testing standard, user approvals, design gates or branch-specific validation. Do not repeat completed investigations without new evidence, uncertainty or regression risk.
- No automatic phase completion or full-roadmap rewrite on every PR. If a separate branch is editing the same status, use a small follow-up documentation change to reconcile after merge. Keep findings factual and dated.
