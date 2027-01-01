# Physical authority audit

When assessing a football passage (movement/contact/ball/decision chain), use the [full-passage evidence protocol](FULL_PASSAGE_ANALYSIS.md). Keep physical truth, perceived belief and rendering separate; raw source evidence must remain available to extend the sequence. Isolated force/joint tests retain their own acceptance criteria.

This is the navigation and acceptance document for the physical authority work. The original audits are preserved by subject in the [authority research archive](history/authority/README.md). Read only the relevant section. Current approvals and sequencing live in [the master roadmap](MASTER_ROADMAP.md#current-development-state).

## Current authority and dependencies

- The standalone C++ physics engine determines physical motion and contacts; Python orchestrates matches. Tactics supply intent, rules classify actual facts, statistics describe them.
- Independent physical short-pass, shot, clearance and restart paths were integrated in bounded scopes. Legacy/full-match orchestration, diagnostic shadow and bounded physical paths are still distinct. Do not equate any bounded passage with a continuous 90-minute authoritative match.
- [#59](https://github.com/vitalvightz/cartoon-football-engine/pull/59) remains unmerged; it overlaps with merged #69. Read the [pass authority finding](history/PASS_AUTHORITY_FINDING_2026-12-27.md) before touching either. Current known legacy striker-to-ball separation and first self-contact defects block reliable full rule authority.
- Body physics is paused until Unreal is evaluated. Do not restart the paused body, referee perception or continuous-match work just to close a historical checklist. See [Phase 1](MASTER_ROADMAP.md#phase-1--physical-foundations), [Phase 2](MASTER_ROADMAP.md#phase-2--continuous-physical-match-execution) and [rules resumption gates](MASTER_ROADMAP.md#final-rules-review-and-conditions-to-resume-28-december).
- Reproduce reported defects on the current code; the old baseline line numbers, benchmark results and proposed designs in the archive are not current implementation claims.

## Acceptance

The original migration acceptance rules remain the reference for completing physical authority:
- One opt-in authority switch for both ball and player state, not independent half-switches.
- Tactics supply intent; physics supplies actual position, contact and boundary; match rules classify outcomes.
- Retain legitimate restart/substitution placement. No open-play teleportation.
- Preserve the legacy benchmark for comparison, not as a target for tuning physics.
- Integrate and test short passes, then other actions; do not enable partial authority in ordinary matches.
- Remove superseded outcome rolls only after their replacements are operational.
- Record unresolved contact/control limitations explicitly.

## Evidence by subject

- [Initial migration, classified writers, shared clock and bounded action handovers](history/authority/INITIAL_MIGRATION.md)
- [A1–A3: receiving, release, pass pace, spacing and moving receivers](history/authority/GROUND_PASS_AUTHORITY.md)
- [Take-off, running, braking, turning and control integration](history/authority/LOCOMOTION_AND_CONTROL.md)
- [Physical resistance: contact, balance, arms, sliding tackles, wetness, referee and attributes](history/authority/PHYSICAL_RESISTANCE.md)
- [Follow-up contact work: feet, non-penetration, friction, falls and remaining limits](history/authority/CONTACT_FOLLOW_UPS.md)
- [Phase 1A locomotion checkpoint](PHASE_1A_LOCOMOTION.md), [known test failures](KNOWN_TEST_FAILURES.md), [physical pass targets](PHYSICAL_PASS_TARGETS.md), [research index](RESEARCH_INDEX.md).

No test or physical change is implied by moving a report.

<details>
<summary>Previous section links (historical references)</summary>

- <a id="118b7e--authority-migration-audit"></a>[1.18b.7e — authority migration audit](history/authority/INITIAL_MIGRATION.md#118b7e--authority-migration-audit)
- <a id="7e3e--controlled-reception-milestone"></a>[7e.3e — controlled reception milestone](history/authority/INITIAL_MIGRATION.md#7e3e--controlled-reception-milestone)
- <a id="7e3fh--moving-and-aerial-reception-contested-recovery"></a>[7e.3f–h — moving and aerial reception, contested recovery](history/authority/INITIAL_MIGRATION.md#7e3fh--moving-and-aerial-reception-contested-recovery)
- <a id="7e3--batch-2-shared-delivery-and-shot-execution"></a>[7e.3 — Batch 2: shared delivery and shot execution](history/authority/INITIAL_MIGRATION.md#7e3--batch-2-shared-delivery-and-shot-execution)
- <a id="7e3--batch-3-ground-contests-and-goalkeeper-contact"></a>[7e.3 — Batch 3: ground contests and goalkeeper contact](history/authority/INITIAL_MIGRATION.md#7e3--batch-3-ground-contests-and-goalkeeper-contact)
- <a id="7e3k--whole-body-goalkeeper-dive"></a>[7e.3k — whole-body goalkeeper dive](history/authority/INITIAL_MIGRATION.md#7e3k--whole-body-goalkeeper-dive)
- <a id="7e3--batch-4-tackle-evidence-referee-and-collision-cost"></a>[7e.3 — Batch 4: tackle evidence, referee and collision cost](history/authority/INITIAL_MIGRATION.md#7e3--batch-4-tackle-evidence-referee-and-collision-cost)
- <a id="7e3--tackle-specific-physical-cues-before-migration"></a>[7e.3 — tackle-specific physical cues before migration](history/authority/INITIAL_MIGRATION.md#7e3--tackle-specific-physical-cues-before-migration)
- <a id="7e4a--atomic-action-state-handover"></a>[7e.4a — atomic action-state handover](history/authority/INITIAL_MIGRATION.md#7e4a--atomic-action-state-handover)
- <a id="7e4b--bounded-physical-short-pass-authority"></a>[7e.4b — bounded physical short-pass authority](history/authority/INITIAL_MIGRATION.md#7e4b--bounded-physical-short-pass-authority)
- <a id="7e4c--continuous-bounded-pursuit-reception-and-recovery"></a>[7e.4c — continuous bounded pursuit, reception and recovery](history/authority/INITIAL_MIGRATION.md#7e4c--continuous-bounded-pursuit-reception-and-recovery)
- <a id="7e4d--simplify-ground-ball-retention"></a>[7e.4d — simplify ground-ball retention](history/authority/INITIAL_MIGRATION.md#7e4d--simplify-ground-ball-retention)
- <a id="7e4e--physically-consistent-pass-pace-and-foot-cushioning"></a>[7e.4e — physically consistent pass pace and foot cushioning](history/authority/INITIAL_MIGRATION.md#7e4e--physically-consistent-pass-pace-and-foot-cushioning)
- <a id="a1--routine-ground-receiving-first-validated-increment-phase-still-open"></a>[A1 — routine ground receiving (first validated increment; phase still open)](history/authority/GROUND_PASS_AUTHORITY.md#a1--routine-ground-receiving-first-validated-increment-phase-still-open)
- <a id="a1--prepare-movement-for-a-reachable-first-touch"></a>[A1 — prepare movement for a reachable first touch](history/authority/GROUND_PASS_AUTHORITY.md#a1--prepare-movement-for-a-reachable-first-touch)
- <a id="a1--turning-and-contested-reception-benchmark-2026-12-20"></a>[A1 — turning and contested reception benchmark (2026-12-20)](history/authority/GROUND_PASS_AUTHORITY.md#a1--turning-and-contested-reception-benchmark-2026-12-20)
- <a id="external-measurements-not-hardcoded-probabilities"></a>[External measurements (not hardcoded probabilities)](history/authority/GROUND_PASS_AUTHORITY.md#external-measurements-not-hardcoded-probabilities)
- <a id="measured-synthetic-results"></a>[Measured synthetic results](history/authority/GROUND_PASS_AUTHORITY.md#measured-synthetic-results)
- <a id="failures-found--do-not-advance-authority-yet"></a>[Failures found — do not advance authority yet](history/authority/GROUND_PASS_AUTHORITY.md#failures-found--do-not-advance-authority-yet)
- <a id="a1--contact-release-pursuit-spacing-and-length-aware-pace-2026-12-20"></a>[A1 — contact release, pursuit spacing and length-aware pace (2026-12-20)](history/authority/GROUND_PASS_AUTHORITY.md#a1--contact-release-pursuit-spacing-and-length-aware-pace-2026-12-20)
- <a id="reproducible-drill-checks"></a>[Reproducible drill checks](history/authority/GROUND_PASS_AUTHORITY.md#reproducible-drill-checks)
- <a id="bounded-engine-comparison"></a>[Bounded engine comparison](history/authority/GROUND_PASS_AUTHORITY.md#bounded-engine-comparison)
- <a id="a1--real-proximity-baseline-and-pressure-aware-decisions-2026-12-20"></a>[A1 — real proximity baseline and pressure-aware decisions (2026-12-20)](history/authority/GROUND_PASS_AUTHORITY.md#a1--real-proximity-baseline-and-pressure-aware-decisions-2026-12-20)
- <a id="experiments-deliberately-not-activated"></a>[Experiments deliberately not activated](history/authority/GROUND_PASS_AUTHORITY.md#experiments-deliberately-not-activated)
- <a id="a2--legal-kickoff-collective-spacing-and-pass-selection-2026-12-20"></a>[A2 — legal kickoff, collective spacing and pass selection (2026-12-20)](history/authority/GROUND_PASS_AUTHORITY.md#a2--legal-kickoff-collective-spacing-and-pass-selection-2026-12-20)
- <a id="a3--moving-receivers-and-time-aware-ground-pass-decisions-2026-12-20"></a>[A3 — moving receivers and time-aware ground-pass decisions (2026-12-20)](history/authority/GROUND_PASS_AUTHORITY.md#a3--moving-receivers-and-time-aware-ground-pass-decisions-2026-12-20)
- <a id="experiments-and-independent-sample"></a>[Experiments and independent sample](history/authority/GROUND_PASS_AUTHORITY.md#experiments-and-independent-sample)
- <a id="limitations-and-next-gate"></a>[Limitations and next gate](history/authority/GROUND_PASS_AUTHORITY.md#limitations-and-next-gate)
- <a id="take-off-model-jumps-and-dives"></a>[Take-off model (jumps and dives)](history/authority/LOCOMOTION_AND_CONTROL.md#take-off-model-jumps-and-dives)
- <a id="curve-running-body-module-experimental"></a>[Curve running (body module, experimental)](history/authority/LOCOMOTION_AND_CONTROL.md#curve-running-body-module-experimental)
- <a id="direction-speed-caps-and-movement-orientation"></a>[Direction speed caps and movement orientation](history/authority/LOCOMOTION_AND_CONTROL.md#direction-speed-caps-and-movement-orientation)
- <a id="speed-dependent-push-off-body-module-experimental"></a>[Speed-dependent push-off (body module, experimental)](history/authority/LOCOMOTION_AND_CONTROL.md#speed-dependent-push-off-body-module-experimental)
- <a id="stopping-without-overshoot-movement-model"></a>[Stopping without overshoot (movement model)](history/authority/LOCOMOTION_AND_CONTROL.md#stopping-without-overshoot-movement-model)
- <a id="shuffle-smoothness-and-trunk-inertia-body-module-experimental"></a>[Shuffle smoothness and trunk inertia (body module, experimental)](history/authority/LOCOMOTION_AND_CONTROL.md#shuffle-smoothness-and-trunk-inertia-body-module-experimental)
- <a id="crossover-steps-investigated-deferred-to-stage-3"></a>[Crossover steps: investigated, deferred to Stage 3](history/authority/LOCOMOTION_AND_CONTROL.md#crossover-steps-investigated-deferred-to-stage-3)
- <a id="ball-control-with-locomotion-enabled-retest-2026-12-21"></a>[Ball control with locomotion enabled (retest, 2026-12-21)](history/authority/LOCOMOTION_AND_CONTROL.md#ball-control-with-locomotion-enabled-retest-2026-12-21)
- <a id="stage-2-locomotion-final-targeted-validation-2026-12-21"></a>[Stage 2 locomotion: final targeted validation (2026-12-21)](history/authority/LOCOMOTION_AND_CONTROL.md#stage-2-locomotion-final-targeted-validation-2026-12-21)
- <a id="pelvis-start-up-kink-root-cause-deferred-to-stage-4"></a>[Pelvis start-up kink: root cause (deferred to Stage 4)](history/authority/LOCOMOTION_AND_CONTROL.md#pelvis-start-up-kink-root-cause-deferred-to-stage-4)
- <a id="default-config-regression-restart-test-fixture"></a>[Default-config regression: restart test fixture](history/authority/LOCOMOTION_AND_CONTROL.md#default-config-regression-restart-test-fixture)
- <a id="ball-control-with-locomotion-enabled-35-outstanding-integration-issues"></a>[Ball control with locomotion enabled: 35 outstanding integration issues](history/authority/LOCOMOTION_AND_CONTROL.md#ball-control-with-locomotion-enabled-35-outstanding-integration-issues)
- <a id="stage-3-physical-resistance-audit-so-far-2026-12-22-still-open"></a>[Stage 3 physical resistance: audit so far (2026-12-22, still open)](history/authority/PHYSICAL_RESISTANCE.md#stage-3-physical-resistance-audit-so-far-2026-12-22-still-open)
- <a id="contact-and-balance"></a>[Contact and balance](history/authority/PHYSICAL_RESISTANCE.md#contact-and-balance)
- <a id="arms"></a>[Arms](history/authority/PHYSICAL_RESISTANCE.md#arms)
- <a id="sliding-tackle"></a>[Sliding tackle](history/authority/PHYSICAL_RESISTANCE.md#sliding-tackle)
- <a id="shove"></a>[Shove](history/authority/PHYSICAL_RESISTANCE.md#shove)
- <a id="friction-between-bodies"></a>[Friction between bodies](history/authority/PHYSICAL_RESISTANCE.md#friction-between-bodies)
- <a id="leaning-into-contact"></a>[Leaning into contact](history/authority/PHYSICAL_RESISTANCE.md#leaning-into-contact)
- <a id="giving-ground-side-on"></a>[Giving ground side-on](history/authority/PHYSICAL_RESISTANCE.md#giving-ground-side-on)
- <a id="lateral-balance-and-recovery"></a>[Lateral balance and recovery](history/authority/PHYSICAL_RESISTANCE.md#lateral-balance-and-recovery)
- <a id="falls-rolling-and-holding-what-was-hit"></a>[Falls, rolling and holding what was hit](history/authority/PHYSICAL_RESISTANCE.md#falls-rolling-and-holding-what-was-hit)
- <a id="hopping-a-slide-seen-coming"></a>[Hopping a slide seen coming](history/authority/PHYSICAL_RESISTANCE.md#hopping-a-slide-seen-coming)
- <a id="keeping-clear-of-a-slide"></a>[Keeping clear of a slide](history/authority/PHYSICAL_RESISTANCE.md#keeping-clear-of-a-slide)
- <a id="avoiding-the-tackle-or-taking-it"></a>[Avoiding the tackle or taking it](history/authority/PHYSICAL_RESISTANCE.md#avoiding-the-tackle-or-taking-it)
- <a id="limbs-that-moved-too-fast"></a>[Limbs that moved too fast](history/authority/PHYSICAL_RESISTANCE.md#limbs-that-moved-too-fast)
- <a id="running-on-in-a-crouch-after-a-clip"></a>[Running on in a crouch after a clip](history/authority/PHYSICAL_RESISTANCE.md#running-on-in-a-crouch-after-a-clip)
- <a id="knowing-who-is-behind"></a>[Knowing who is behind](history/authority/PHYSICAL_RESISTANCE.md#knowing-who-is-behind)
- <a id="wetness"></a>[Wetness](history/authority/PHYSICAL_RESISTANCE.md#wetness)
- <a id="hazard-step-and-staying-on-the-feet"></a>[Hazard step and staying on the feet](history/authority/PHYSICAL_RESISTANCE.md#hazard-step-and-staying-on-the-feet)
- <a id="referee"></a>[Referee](history/authority/PHYSICAL_RESISTANCE.md#referee)
- <a id="attributes"></a>[Attributes](history/authority/PHYSICAL_RESISTANCE.md#attributes)
- <a id="hidden-attributes-and-dirtiness"></a>[Hidden attributes and dirtiness](history/authority/PHYSICAL_RESISTANCE.md#hidden-attributes-and-dirtiness)
- <a id="open"></a>[Open](history/authority/PHYSICAL_RESISTANCE.md#open)
- <a id="feet-that-slip"></a>[Feet that slip](history/authority/CONTACT_FOLLOW_UPS.md#feet-that-slip)
- <a id="bodies-pressed-into-each-other"></a>[Bodies pressed into each other](history/authority/CONTACT_FOLLOW_UPS.md#bodies-pressed-into-each-other)
- <a id="no-body-goes-through-another"></a>[No body goes through another](history/authority/CONTACT_FOLLOW_UPS.md#no-body-goes-through-another)
- <a id="set-for-a-push-from-the-side"></a>[Set for a push from the side](history/authority/CONTACT_FOLLOW_UPS.md#set-for-a-push-from-the-side)
- <a id="one-collision-response"></a>[One collision response](history/authority/CONTACT_FOLLOW_UPS.md#one-collision-response)
- <a id="friction-and-turning"></a>[Friction and turning](history/authority/CONTACT_FOLLOW_UPS.md#friction-and-turning)
- <a id="feet-that-are-passed-over"></a>[Feet that are passed over](history/authority/CONTACT_FOLLOW_UPS.md#feet-that-are-passed-over)
- <a id="arms-and-obstacles-measured"></a>[Arms and obstacles, measured](history/authority/CONTACT_FOLLOW_UPS.md#arms-and-obstacles-measured)
- <a id="bracing-in-every-direction-not-in-yet"></a>[Bracing in every direction, not in yet](history/authority/CONTACT_FOLLOW_UPS.md#bracing-in-every-direction-not-in-yet)
- <a id="stopping-and-cutting"></a>[Stopping and cutting](history/authority/CONTACT_FOLLOW_UPS.md#stopping-and-cutting)
- <a id="getting-up"></a>[Getting up](history/authority/CONTACT_FOLLOW_UPS.md#getting-up)
- <a id="going-round-people"></a>[Going round people](history/authority/CONTACT_FOLLOW_UPS.md#going-round-people)
- <a id="open-after-this-work"></a>[Open after this work](history/authority/CONTACT_FOLLOW_UPS.md#open-after-this-work)

</details>
