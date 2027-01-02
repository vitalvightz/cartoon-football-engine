# Master roadmap
The user-approved ten-phase development order and sole record of progress. **Method updated: 1 January 2027.** Read the current state and relevant phase only. Historical checkpoints and detailed evidence are separate.

## Current development state

| Strand | State / next gate | Evidence |
|---|---|---|
| Physical body (Phase 1) | **Paused until Unreal/Chaos evaluation**, including posture, stance, feet, contacts and falls. Open: gated 5 m, sandbox braking, turning, contact and strength/stance limitations. | [Phase 1A](PHASE_1A_LOCOMOTION.md), [known failures](KNOWN_TEST_FAILURES.md), [body-contact evidence](history/testing/BODY_CONTACTS.md) |
| Player intelligence (Phase 7) | Practice pitch independent. Steps 4–6 partial: D2–D4, F3, D13; width, deep progression, defensive line, handovers and combinations remain. #140 future-holder accepted for judgement only. #141 cover rejected (evidence only); positional responsibilities deferred to role stage. #131 remains superseded by merged #138. | [Order](PLAYER_INTELLIGENCE_ORDER.md), [brain map](PLAYER_INTELLIGENCE_MAP.md), [handoff](PLAYER_INTELLIGENCE_HANDOFF.md) |
| Decision-variability architecture | #143 semantic randomness/deduplication, #147 world stream isolation, #148 reaffirmation and #150 optional reference boundary merged. General median calibration and act-or-wait archived (#149). #146 forecast covariance merged (65/65, 97.1% CPU, no new CI failures), accuracy not demonstrated match improvement. | [Forecast refresh](experiments/forecast-behaviour/REFRESH.md), [reference boundary](experiments/decision-reference-boundary/README.md) |
| Step 7 clearance | **#142 merged; clearance development paused.** Original mathematical interference fixed; pre-reaction arrival and conditional control/recovery distinct (65/65, 100.1% CPU). 48 matched loss-following-shot episodes 21→9 (Mainn 13), not proven causal improvement; one mean rebound remains overconfident. Defer further clearance refinement until specific new evidence warrants it. Return to Step 7 foundational positions and set pieces; choose the positional order by evidence, dependencies and approval. Complete the [binding positional checklist](POSITIONAL_INTELLIGENCE_STANDARD.md) once for each *new* foundational position, then use [positional coaching](POSITIONAL_COACHING.md); specialist variants follow later. | [Controlled correction](experiments/clearance/CONTROL_REPORT.md), [prior audit](experiments/clearance/REFRESH.md) |
| Step 7 goalkeeper (4.1) | **Foundational goalkeeper accepted (46/46); development paused.** A/B retained; D/C approved judgement mechanisms only; 128 original first choices preserved, 48 new controls and revision checks; 65/65, same-session D 104.9%, C 106.8% (110% limit). Qualitative real-football comparison accepted, match improvement unproven. Physical, tactical and specialist dependencies documented; merged #152. Centre-back (4.2) foundational scope also accepted; goalkeeper remains paused. | [Foundational completion and resumption conditions](GOALKEEPER_INTELLIGENCE.md#84--real-football-comparison-and-foundational-acceptance-31-december-2026), [C validation](experiments/goalkeeper/C_VALIDATION.md), [D validation](experiments/goalkeeper/D_VALIDATION.md), [positional standard](POSITIONAL_INTELLIGENCE_STANDARD.md) |
| Step 7 centre-back (4.2) | 1 January 2027 · [Shared movement candidate](experiments/movement-ledger/README.md) under development on shared-movement. [Carrier approach](experiments/movement-ledger/RECOVERY.md) 3fa55a4 under review. [105-match isolation](experiments/movement-ledger/ISOLATION.md) found false tackle credit and remote cover in 1008. [Delayed cover](experiments/movement-ledger/LATE.md) passed 65 tests at 102.8% CPU. 105 fresh pairs at 0c6666a showed better goal-side recovery, 14 → 13 confirmed breaks inconclusive. Wide cover remains mixed. Earlier press positioning remains open, 65/65 and 104.3% CPU. Fresh 320 pairs confirmed lower travel and closer threat coverage. Controlled breaks 29 → 32 inconclusive, weaker high press and mixed-game possession remain concerns. [81a2f37 rejected](experiments/movement-ledger/SUPPORT.md) after replay of all 332 flags confirmed 49 → 115 breaks with control or a touch despite 65/65 tests and CPU 102.5%. #179 remains the comparison. **Foundational 46/46 assessed (#154).** Capability 1 #159 merged; capability 2 receiver-screen rejected and its evidence-only PR #160 merged. Coordinated defensive depth remains a separate capability requiring scenario/match assessment. Use coaching for individual lessons; system-wide defensive-unit or shared forecast changes retain stronger match-first validation. | [Specification and capability inventory](CENTRE_BACK_INTELLIGENCE.md#incremental-capability-development--31-december-2026), [capability 1 findings](experiments/centre-back/professional/RESULTS.md) |
| Step 7 full-back (4.3) | **Foundational 46/46 assessed; positional coaching is now the next method.** A/C retained and B previously skipped without a runtime change. Width Capability A pressure-response trial rejected, evidence branch `18b45ce` not yet merged; historical measurements remain valid for that baseline only. Start shadow-play training: attacking support → overlaps/underlaps → winger 2v1 → deliveries → recovery and tucking. Assess actual passages and decisions, not just passing lanes or overall width. Preserve CPU/data/physical gates. | [Completion and resumption conditions](FULL_BACK_INTELLIGENCE.md#84--real-football-comparison-and-foundational-acceptance), [controlled evidence](experiments/full-back/RESULTS.md) |
| Step 7 defensive midfielder (4.4) | **Foundational CDM accepted (46/46); development paused.** A/B retained, C skipped; 208/208 parity, 14/14 checks, no runtime change. Qualitative research agreement, match performance unproven. Settled-midfield possession and deep-regain progression remain open; reopen only recurring incorrect judgement (exploratory phase filter zero rows; eligibility not established). Last accepted CPU 103.4% of 4859ec6 (110% limit). Physical/tactical/specialist dependencies deferred; await next handoff. Merge authorised after relevant checks/no new failures. | [Completion and resumption conditions](DEFENSIVE_MIDFIELDER_INTELLIGENCE.md#84--real-football-comparison-and-foundational-acceptance), [controlled evidence](experiments/defensive-midfielder/RESULTS.md) |
| Continuous physical match (Phase 2) | **Paused with body**; [#59](https://github.com/vitalvightz/cartoon-football-engine/pull/59) open, overlaps #69; three execution paths not unified. | [Authority audit](PHYSICS_AUTHORITY_AUDIT.md), [pass finding](history/PASS_AUTHORITY_FINDING_2026-12-27.md) |
| Factual rules (Phases 2/5/8) | #92/#94 merged. **Paused:** only evidence-backed bounded integrations active. No subjective referee judgement yet. | [Rules integration and resumption gates](#factual-match-integration-merged-94-development-paused) |
| Protective instincts (Phase 8) | Four steps approved/consolidated on branch `claude/magical-einstein-87c4tq`, **not merged**. Paused pending Unreal/Chaos, rule and player-intelligence dependencies. | [Reference status and remaining limits](superpowers/specs/2026-12-29-neurological-foundations-design.md#all-four-steps-together-where-it-stands) |
| Statistics / PlayerRank (Phases 9/10) | #107–109 recording audit merged, no gameplay changes. Continuous possession/distance/incident evidence deferred. V8.1 opt-in; rating development paused until stats are reliable and fresh unseen matches available. Kickoff reporting follow-up was recorded as candidate, CI pending in prior checkpoint; verify before relying on it. | [Recording audit](MATCH_STATISTICS_AUDIT.md), [rating validation](PLAYER_RATING_VALIDATION.md) |
| Unreal visual layer (Phase 10) | Pre-install preparation complete; standalone C++ remains source of simulation. Replay raw 240 Hz data, map one rig/MetaHuman, validate ball rotation and 22-player visual cost after installation. Chaos replacement undecided. | [Sandbox movement contract](SANDBOX_GUIDE.md#unreal-visual-layer--movement-data-contract-29-december-2026) |

**Practice-pitch interface:** mobile player inspector and match controls revised on `ui/practice-brain-inspector`. UI-only; uses existing recorded thoughts and replay frames, with no brain/physics or saved-set-up format changes. Browser acceptance checks cover all inspector tabs, full option list, target preview and mobile width. Review/CI pending. See [practice pitch guide](../practice/README.md).

**Current boundary:** detailed physical work waits for Unreal evaluation; Phase 1 before Phase 2, Phase 3 after a complete authoritative match. Practice brain development proceeds independently only with approval. Keep reserved data locked and do not force behaviour to hit averages.

### Known drift: match statistics

Underlying gameplay distribution drift is separate from corrected recording. The same ten fixtures showed large shot/pass/xG and computing differences after #58; the cause is not isolated. Investigate only when Phase 2 resumes. [Original measurements and limitations](history/roadmap/STATUS_AND_DRIFT_2026-12-31.md#known-drift-match-statistics).

### Checkpoints, newest first

[Historical checkpoint log (through 31 December)](history/roadmap/CHECKPOINTS_2026-12-31.md#checkpoints-newest-first); For later merged or approved checkpoints, write a new dated record and link from here. Avoid duplicating checkpoint history in the live plan.

- 31 Dec: [#144](https://github.com/vitalvightz/cartoon-football-engine/pull/144) merged documentation/evidence reorganised; no runtime change. [#143](https://github.com/vitalvightz/cartoon-football-engine/pull/143) latest approved runtime gate; 98.1% cumulative computing cost (limit 110%).

### Phase 7 checkpoint evidence

[Archived phase 7 measurements](history/roadmap/CHECKPOINTS_2026-12-31.md#phase-7-checkpoint-evidence) and [brain investigation history](history/intelligence/README.md).

### Standing of each strand

See the table above for current state. [Historical strand breakdown](history/roadmap/VALIDATION_AND_ARCHITECTURE_2026-12-31.md#standing-of-each-strand).

### Validation snapshot

Latest merged #147: practice **65/65** locally; sandbox build and deployment passed; detailed engine **697** tests with identical base eight failures, eight errors and seven expected failures, no new/changed findings; all 13 non-unit jobs passed. [Benchmarks and exact CI](BENCHMARKS.md#latest-verified-measurements). Earlier dated CI records are [archived](history/roadmap/VALIDATION_AND_ARCHITECTURE_2026-12-31.md#validation-snapshot). Do not claim whole-match authority, runtime performance or realism from bounded results.

## Current positional development method — football coaching

After GK, CB, FB and CDM foundational review, use the [positional coaching guide](POSITIONAL_COACHING.md) for individual learning: shadow play → varying opposition/negative cases → positional interactions → ordinary match passages. Judge decision realism, overlapping/underlapping opportunities, delivery, defensive protection and recovery in context. Do not rerun broad research or require a statistically improved team aggregate to teach a basic football responsibility. Escalate consequential shared-brain, unit and team changes to the [match-first protocol](TESTING_STANDARD.md#shared-brain-unit-and-team-changes-match-first). **Retain all regressions, protected data, paused physical work, independent capability review and the fixed 110% CPU ceiling versus 4859ec6.**

## Permanent architecture

Team tactics (formation, roles, pressing, strategy) → player intelligence (perception, anticipation, decision) → player capabilities (attributes, technique, fatigue, limitations) → physical execution (movement, ball, contacts, control) → match rules/outcomes (goals, fouls, possession, restarts) → presentation (statistics, ratings, commentary, visuals). The committed match state feeds the next decision.

**Intelligence decides what a player attempts. Physics determines what actually happens.** The rules classify physical events; legitimate legal restart placement is not a live-play shortcut. Statistics describe outcomes, never independently select them. Decision uncertainty and execution error are permitted, not a second authority over the same outcome. Keep native/Python boundaries and package ordering in [README](../README.md).

## Development order

Status key: **Complete** = scoped implementation and evidence verified; **Partial** = code/evidence exists but gate not met; **In progress** = active work with an identified branch/PR; **Verify** = reported defect or claim needs reproduction on current code; **Later** = not yet validated/scheduled. A merged PR or agreed design is not by itself proof of realism.

| Phase | Focus | Status / priority |
|---|---|---|
| 1 | Physical foundations | Paused pending Unreal; first physical priority on resumption |
| 2 | Continuous physical match execution | Partial, paused; after Phase 1 |
| 3 | Possession and ground football | Partial; next |
| 4 | Attacking and defending | Partial; next |
| 5 | Aerial football and set pieces | Partial; later |
| 6 | Individual player capabilities / attribute calibration | Partial; integrate as needed in earlier phases |
| 7 | Player and tactical intelligence | Partial; practice pitch independently, full-engine integration later. Follow the [current state](#current-development-state) and [agreed order](PLAYER_INTELLIGENCE_ORDER.md). |
| 8 | Human behaviour and match realism | Partial; later |
| 9 | Full-match calibration and optimisation | Partial tooling; final validation |
| 10 | Game presentation | Partial analytics; later |

## Phase 1 — Physical foundations

**Paused pending Unreal/Chaos evaluation.** When approved, address meaningful movement/contact failures, body/attribute interactions, energy/non-penetration, recoil, grip, falls and recovery. No artificial caps or cosmetic fixes. Open locomotion and contact cases are listed in [Phase 1A](PHASE_1A_LOCOMOTION.md), [authority evidence](PHYSICS_AUTHORITY_AUDIT.md), [known test failures](KNOWN_TEST_FAILURES.md) and [historical Phase 1 detail](history/roadmap/PHASES_1_TO_5_2026-12-31.md#phase-1--physical-foundations).

Gate: physical defects preventing reliable continuous play resolved or explicitly accepted with evidence; no artificial caps, cosmetic fixes or rebuilding functioning physics.

## Phase 2 — Continuous physical match execution

**Partial, paused.** C++ migration and initial performance optimisation complete for their scope. Physical shot/pass/clearance outcomes are partial; #59 tackles, crosses, aerial recovery and blocks unmerged. Resolve actual carrier strike/release, ordered contacts and shared-clock possession, then legal restarts; preserve legacy paths until replacements are proven. Validate legacy, diagnostic and bounded paths independently. [Authority evidence](PHYSICS_AUTHORITY_AUDIT.md), [pass audit](history/PASS_AUTHORITY_FINDING_2026-12-27.md), [historical Phase 2 detail](history/roadmap/PHASES_1_TO_5_2026-12-31.md#phase-2--continuous-physical-match-execution).

Gate: one continuous authoritative physical 90-minute match, legal restarts, no artificial outcome overrides or unresolved horizon. Timing and factual rules depend on actual events (below).

## Phase 3 — Possession and ground football

After Phase 2: finish first touch, carry/turn/braking, retention/shielding, physical feasibility and support/interception. [Historical Batch 4B evidence and gate](history/roadmap/PHASES_1_TO_5_2026-12-31.md#phase-3--possession-and-ground-football).

## Phase 4 — Attacking and defending

Develop opposing actions together: shots/blocks, dribbles/jockeying/tackles, runs/tracking, chance creation/closed lanes, keeper/finishing, rebound recovery. Reuse Phase 3 and existing solvers. [Historical Phase 4 detail](history/roadmap/PHASES_1_TO_5_2026-12-31.md#phase-4--attacking-and-defending).

## Phase 5 — Aerial football and set pieces

Partial: physical aerial contact, headers, crosses/long passing and set pieces. Factual IFAB foundation merged #92; bounded integration #94. Remaining legality depends on actual match evidence and physical actions, not random decisions. [Historical foundation evidence](history/roadmap/PHASES_1_TO_5_2026-12-31.md#phase-5--aerial-football-and-set-pieces).

### Factual match integration (merged #94; development paused)

| Rule | Active on `Mainn` | Still isolated / dependency |
|---|---|---|
| Restarts and direct scoring | Existing shared spots; normal bounded kick-off, corner, goal kick, throw-in proxy and IFK check actual non-taker positions with `restart_player_ready`. First kick follows the ready frame without a pre-kick possession/press phase. Boundary resolution uses the committed frame and actual touch history for known restart strikes (including legacy physical first passes, cross flight and direct shots). | True throw execution, penalty keeper feet, quick restarts and encroachment judgement, dropped ball procedure/re-drop, delay warnings. Repeat-touch enforcement waits for reliable release/foot contact: existing bounded self-contact defect means a model collision cannot always prove a distinct touch. |
| Offside | Bounded actual ball flight: freeze eligible body extents at launch; stop exactly at first eligible teammate ball contact if flagged, award IFK, resume on shared clock. Direct corner/goal-kick/throw-in exemptions. Fixed fixture verifies offside and onside receptions. | Legacy random decision retained until carrier actually strikes from reliable possession (8.9–9.3 m mean separation in the existing audit); no fake factual replacement. Interference without touch, save/deflection vs deliberate play, handball precedence, off-field legal positions and precise body surfaces remain incomplete. |
| Timing | Bounded restarts preserve clock; no extra pre-kick simulated hold. | HalfTiming and warning/keeper timers are still independent: no committed loss-of-time or continuous hand-control evidence in the full match. Do not convert every ordinary restart wait into added time. |
| Fouls, cards and advantage | Existing physical challenge diagnostic uses `law12_decision` for known severity and actual contact position; existing yellow/red roster bookkeeping preserved. | Full authoritative foul stopping/rewind, actual arm/intent/severity, SPA/DOGSO and advantage evidence, handball, minimum roster/forfeit lifecycle and referee perception. No new judgement, physical action integration or body/brain changes. |

Full targeted results (56 checks), exact CI and fixture correction are retained in [historical integration evidence](history/roadmap/PHASES_1_TO_5_2026-12-31.md#factual-match-integration-merged-94-development-paused).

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

Partial: physical, technical, mental, hidden and fatigue effects. Confirm each meaningful ability through controlled comparisons, genuine constraints and observed interactions. Use [attributes](../ATTRIBUTES.md), [calibration](ATTRIBUTE_CALIBRATION.md), [benchmarks](BENCHMARKS.md), and [Player Ability Principles](../AGENTS.md#player-ability-principles). Character profiles are not universal calibration.

## Phase 7 — Player and tactical intelligence

Current individual-position priority is coaching the established brain on the practice pitch, subject to the gate at the top. Read the relevant [brain map](PLAYER_INTELLIGENCE_MAP.md), [nine-step order](PLAYER_INTELLIGENCE_ORDER.md), [handoff](PLAYER_INTELLIGENCE_HANDOFF.md) and [research index](RESEARCH_INDEX.md). Preserve verified perception, imperfect prediction, decision-making, support/recovery and realistic variability. Remaining team/role intelligence and full body integration are partial. No duplicate systems, hardcoded tactical outcomes or private intentions. [Historical phase detail](history/roadmap/PHASES_6_TO_10_2026-12-31.md#phase-7--player-and-tactical-intelligence).

## Phase 8 — Human behaviour and match realism

Protective instincts branch paused; use the [specific reference section](superpowers/specs/2026-12-29-neurological-foundations-design.md#what-each-open-point-waits-for), not the entire design by default. Factual Law 12 classifier merged; complete incident evidence before subjective referee perception, positioning, decisions, advantage, misconduct and roster/clock effects. Personality, injury, fatigue, mistakes and emotional responses need staged validation. [Historical Phase 8 detail](history/roadmap/PHASES_6_TO_10_2026-12-31.md#phase-8--human-behaviour-and-match-realism).

## Phase 9 — Full-match calibration and optimisation

Recording audit done for scoped events; whole-match movement, time possession, outcome distributions and speed are not verified. Use existing [test tools](../tools/checks/README.md), [statistics audit](MATCH_STATISTICS_AUDIT.md), [physical pass targets](PHYSICAL_PASS_TARGETS.md) and paired matches after Phase 2. Do not recreate the retired 30-match batch4b runner or tune thresholds for averages.

## Phase 10 — Game presentation

PlayerRank V8.1 opt-in; rating weights unchanged, needs accurate match evidence and fresh validation. Statistics/xG/xT describe outcomes. Unreal is visual first, standalone engine retained; no new API or Chaos commitment. [Movement contract](SANDBOX_GUIDE.md#unreal-visual-layer--movement-data-contract-29-december-2026), [rating study](PLAYER_RATING_VALIDATION.md), [historical Phase 10 detail](history/roadmap/PHASES_6_TO_10_2026-12-31.md#phase-10--game-presentation). Commentary, highlights, kits, animations and league/game experience remain later or unverified.

### Centre-back recognition review checkpoint

Responsibility recognition: the shared `Moment::protection` query separates observed direct body screening, possible interception, pressure, delay, arrival and existing uncertainty by defender and legal route. It does not establish intention or guarantee a handover. 32 paired coaching passages exactly unchanged; native and 5 focused regressions pass; CPU 108.38% fixed ceiling (same-session Mainn 107.35%). Diagnostic alternative screen options did not demonstrate a recurring gap; no new decision scorer or option retained. Coordinated future response remains open pending independent approval. [Evidence](experiments/centre-back/responsibility-query/RESULTS.md).

### Forecast availability correction review

Forecast availability correction: an absent-player sentinel could become a phantom deepest defender during the retreat forecast; an uncertain-player pressure prior also counted absent slots. Two factual guards preserve absence and neutral pressure; real unseen players retain uncertainty. New native regressions fail before and pass final. 14 full-roster passages exact, 58 inspected ghost slots → 0 in sparse/dismissal controls, 65/65 initial-guard and 19/19 affected final checks, final CPU 106.12% (fixed 110%, #166 104.49% same session). No cooperative judgement improvement claimed. [Evidence](experiments/centre-back/absence-forecast/RESULTS.md).

## Maintain this state

- Before work, read the current snapshot and relevant phase only; verify branch/base, approvals and overlapping PRs.
- On a checkpoint, update the corresponding live row and date. Add a dated record to the [roadmap archive](history/roadmap/README.md) only on merge/approval; link exact PR, test/benchmark artifact and remaining limitations instead of duplicating evidence.
- **Status lives only here.** Keep detailed design, test criteria, research and failed experiments in their owning documents. Dated historical measurements are not current pass/fail.
- Never mark a phase complete merely because one check passes. Do not repeat completed audits without new evidence. No automatic roadmap rewrite on every PR; reconcile concurrent changes with a small follow-up.
- Follow [testing rules](TESTING_STANDARD.md), [calibration](ATTRIBUTE_CALIBRATION.md), [benchmarks](BENCHMARKS.md) and [research index](RESEARCH_INDEX.md). User-approved boundaries remain binding.

### CB pair coaching — unresolved early containment (2027-01-01)

[Coaching evidence](experiments/centre-back/pair-coaching/RESULTS.md): corrected sparse exercise inception to seed initial perception with the intended six-player roster. Two clean mirrored accelerating-carrier failures recur; some ordinary transfers already elicit complementary protection. Endpoint-based assumed carry stop diverges from existing on-ball pressure/path robbery estimate. Three proposed replacements rejected (including calibrated robbery substitution: paired and fixed-attacker passages do not restore early protection). No runtime retained; #166 recognition and #168 availability remain prerequisite reviews. Reopen only with a validated conditional route feasibility/observable acceleration and pressure estimate that protects accessible high-threat paths without predicting fixed intention, duplicating scores or sacrificing other current protection. CB professional-level collective depth remains unfinished.

### Shared proactive danger — timing and recovery (2027-01-01)

[Evidence](experiments/centre-back/proactive-danger/RESULTS.md): exact same-clock carry example exposes fictional recovery time (2.299s immediately vs 3.572s projected). Late-holder pressure can discount an already possible early route. Forced diagnostic of an existing movement option on identical frozen opposition shows early cover physically feasible, but 0.9s waiting removes it. Three bounded experiments (clock, conditional pressure, existing positional-delay relief) failed live and frozen cooperative coaching; all rejected, no runtime changes or broad gate. Preserve #166/#168. Reopen with a coherent shared feasible-action/recovery horizon including real coverage and other responsibilities, not another drift forecast or shape discount.

### Shared decision architecture — positional responsibility (2027-01-01)

[Evidence](experiments/shared-decision-architecture/RESULTS.md): formation provides manager anchoring, global reserve shape, an uncertain teammate-location prior and latent opponent marking (the sole marking-attribute runtime use), not all covered by immediate tactical value. Sparse 2v2 still priced ten nominal roles; two-role test-only diagnosis changed costs but did not repair defending. Original carrier-delay relief reduces negative occupied-space benefits and discounts already-existing nominal debt almost entirely unrelated to the contemplated movement. Signed-only and marginal-only corrections rejected in paired play. Integrated same-clock, conditional-pressure and causal new-vacancy relief improved exact local raw early-cover ranking and one fixed-path defender but exposed full-roster protection and new goals. No production retained, no broad gate. Reopen only with coherent responsibility consequences over own action, uncertain future role/coverage and succession/loose-ball states that preserve actual cooperative football; do not lower formation weights or repeat generic peer forecast/discount experiments.

### Whole-passage cooperative defending diagnosis (evidence only)
[#171 rejected integrated variant was mixed independently by team with exact replay parity](experiments/whole-passage-defense/RESULTS.md). Experimental defenders alone caused earlier shots and loss of protective depth; actual contact slowed/redirected the carrier without dispossession. Same mirrored initial retreat could succeed when subsequent pace and partner cover persisted. Existing endpoint robbery and fitted goal-side delay cannot express the conditional consequence of reachable non-dispossessing obstruction on remaining recovery time. No runtime adopted. Reopen only after uncertainty-aware single-clock path/pressure/recovery representation is validated against complete native passages (including cases where early pressure exposes defence), and before broader match/CPU validation. Do not resume detailed physics or repeat generic pressure/formation tuning. Full held-out/protected data remain locked.

### Human-source coaching evidence
[Complete professional passages](experiments/human-sourced-defense/RESULTS.md) replace invented geometry for discovery: source FIFA/FA drills cannot faithfully execute under fixed 105×68 and goal/entry/restart contracts; actual fixed-camera German learning passage (29.4s, preceding own possession through clearance, second attack and actual stoppage) shows individual shadow trajectories diverge before turnover. Next question is rest-defence positioning/receiving readiness and simultaneous recovery, not automatic pressure/position adjustments. Exact native/direct trace and extension parity; no runtime claims or changes, no protected data and no new benchmark. SkillCorner broadcast inferred frames annotated separately.

### Complete counterattack evidence (no runtime changes)
[83 genuine professional source passages, 166 exact independent CB shadows](experiments/professional-counterattack-audit/RESULTS.md). German76 (67 source clusters) primary: 46/116 relevant shadows sustained loss of protective depth; 36 already shallower, seven deeper at loss, three similar. Matched non-adverse flags: scanning14→15, urgency3→5 and reconsideration1→3 not enriched; anticipatory readiness6→1 (five source passages, five already loose-model holder), physical starting motion7→3, 24 unclassified each. Do not infer universal fault or human intent. Next bounded question: existing anticipation and movement readiness for uncertain/loose-ball possession and likely receivers, before actual recovery. No proposed code, protected data, CPU or new 320 gate; await independent review.


### Positional discipline (all phases; four variants rejected)

[Professional source discipline review](experiments/positional-discipline/RESULTS.md) finds excess longitudinal travel across original 318 ownership spans and tests 22 outcome-independent full settled phases (44 CB shadows). A consistent possession-conditional role cost improves some trajectories but fails case1006; preserving the original perception/role reference does not rescue it. A factual late-holder `held` relief correction alone and its combination fail real settled case1008 (ball-side threat abandoned despite available central teammate cover). No runtime retained. Same-identified-holder controls show noisy anchor does **not** generally cause extra reversal, so do not smooth or force line. Reopening requires one consistent time-indexed representation of continuing responsibility, attainable disruption at contact, and actual role release after uncertain ownership change, reusing existing `race`, `Way`, `Moment` and `Places`. No 320/CPU gate before a functional candidate, no protected data or physics changes; capability 1 incomplete, later positional capabilities await review.

### Continuing responsibility follow-up (four further variants rejected)

[Evidence and exact trial patches](experiments/continuing-responsibility/RESULTS.md): the centre-back can value actual lane screens, and an existing menu option can substantially improve the relevant route-arrival forecast, yet hypothetical future coverage and independent nominal role cost often outweigh early responsibility. Four separate opponent-mark substitutions failed complete real passage controls (including #1006, #1008), even when the new-mark reward was removed while preserving manager shape. No runtime retained or 320/CPU gate claimed. The next independently reviewed architectural boundary is aligning `Way`, `race`, `Moment` and the residual `Places` role responsibility on the same event timeline, preserving current screen vs uncertain future support and not conflating reaching with resolved danger. No further local mark/cost tuning without new evidence; positional discipline remains incomplete.

### Event-clock refactor and conditional availability evidence

[Event-clock experiments](experiments/event-clock/RESULTS.md) isolate candidate scene time alignment, current-holder response timing and conditional role release. All five runtime variants fail complete real-source control gate; no production retained, no 320/CPU claim. Exact #1008 matched-state diagnostic shows actual same-time wide movement substantially improves own interception/delay, but strongest existing forecast teammate stop dominates correlated aerial landing. Conditional unavailability of that teammate on the wide route increases the defensive difference 6.85x, still insufficient after uncertainty relative to independent manager/effort costs. Do not infer private intention or remove correlated aerial rule. Next approved investigation distinguishes physical future reach from availability without abandoning another actual responsibility, preserves simultaneous current screens and existing uncertainty. No fixed assignment/route bonuses; capability 1 remains incomplete.

### Shared availability / collective consequences follow-up

[Evidence and exact rejected trial patches](experiments/shared-availability/RESULTS.md): physically possible intervention is not necessarily available when an existing threat would become exposed; compatible simultaneous screens remain valid. Exact diagnostic across 12 genuine learning passages proves conditional conflicts and occasionally material team-value effects, not teammates’ intentions. Five bounded runtime variants including the final decision-time-anchored helper trajectory failed source controls, despite partial individual improvement. No runtime retained, no 320 or fixed CPU gate claim. Positional discipline remains incomplete. Further work would require a reviewed common time-indexed public protection consequence representation, not another helper selection or positional-cost adjustment. Existing #166/#168 intelligence preserved.
