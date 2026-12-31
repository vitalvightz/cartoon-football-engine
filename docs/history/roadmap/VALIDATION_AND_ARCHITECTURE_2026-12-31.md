# Validation And Architecture 2026-12-31

Historical evidence migrated from [MASTER_ROADMAP.md](../../MASTER_ROADMAP.md). Exact source: [pre-reorganisation 46faeff](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/docs/MASTER_ROADMAP.md). Dated results are not current status; see [roadmap](../../MASTER_ROADMAP.md#current-development-state).

### Standing of each strand

| Work | State | Evidence / next action |
|---|---|---|
| C++ migration | Complete for the scoped migration | [#33](https://github.com/vitalvightz/cartoon-football-engine/pull/33); [migration report](../../superpowers/plans/2026-12-23-cpp-migration.md#phase-8-whole-engine-validation-26-december-2026). Not proof of a 90-minute physical match. |
| Performance optimisation | Initial work complete | [#51](https://github.com/vitalvightz/cartoon-football-engine/pull/51); [bounded passage audit](../../POST_MIGRATION_PERFORMANCE_AUDIT.md). Matched replay hashes; about 2.08× speedup for the measured workloads, not a full-match runtime. |
| Legacy outcome replacement | Partial, merged | [#58](https://github.com/vitalvightz/cartoon-football-engine/pull/58): actual physical shot/pass/clearance outcomes in converted paths. [#52](https://github.com/vitalvightz/cartoon-football-engine/pull/52): restart lifecycle fixes. Other statistical paths remain. |
| Physical tackles/crosses/aerial recovery/shot blocks | Open, not merged | [#59](https://github.com/vitalvightz/cartoon-football-engine/pull/59) at `fc9cbcc`; [CI 52286789036](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52286789036) fails. Check against the current base, validate seeded matches and clock, restart, foul and attribution invariants before merge. |
| Player intelligence | Prototype and partial implementation | [#32](https://github.com/vitalvightz/cartoon-football-engine/pull/32) is practice-pitch work, not full-engine integration, as is everything since; the nine steps are in the [order of work](../../PLAYER_INTELLIGENCE_ORDER.md); [design map](../../PLAYER_INTELLIGENCE_MAP.md) distinguishes agreed designs from implementation. |
| Player attributes | Partial | [#37](https://github.com/vitalvightz/cartoon-football-engine/pull/37), [#38](https://github.com/vitalvightz/cartoon-football-engine/pull/38) merged; character-specific profiles are estimates; downstream calibration remains. |
| Analytics and ratings | Partial | [#49](https://github.com/vitalvightz/cartoon-football-engine/pull/49), [#55](https://github.com/vitalvightz/cartoon-football-engine/pull/55), [#57](https://github.com/vitalvightz/cartoon-football-engine/pull/57) merged; V8 and V8.1 opt-in. All, and legacy, [checked on real players](../../PLAYER_RATING_VALIDATION.md); each position still needs its own scale on the engine's matches. Drafts [#48](https://github.com/vitalvightz/cartoon-football-engine/pull/48) (analytics/ratings) and [#56](https://github.com/vitalvightz/cartoon-football-engine/pull/56) (DTP proposal, deferred until V8 validation) are not merged functionality. |
| Testing infrastructure | Complete for scoped tooling | [#60](https://github.com/vitalvightz/cartoon-football-engine/pull/60) merged; [commands and artifact format](../../../tools/checks/README.md#test-and-benchmark-efficiency). |

### Validation snapshot

- `Mainn` at `1b3c7a9`, 28 December: [CI 52292999393](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52292999393) ran 620 tests: 9 failures, 7 expected failures, no errors. None is accepted; they are listed in [known failures](../../KNOWN_TEST_FAILURES.md). Fix or explicitly document rather than weaken tests.
- The public practice-pitch page has not been rebuilt since [#79](https://github.com/vitalvightz/cartoon-football-engine/pull/79): [CI 52292999269](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52292999269) stops because `numpy` isn't installed there. The mend (`7bd2a9c`) is on `claude/step3-choosing`.
- The migration's long bounded kickoff attempt stopped at a recovery horizon after 29.24 s, not 90 minutes. See the migration report above. Later merges made parts of the legacy match physically authoritative; current `match/__init__.py` still separates bounded execution from the full match flow, and `match/passes.py` retains legacy interception/ownership paths. Full authority and full-match speed remain unverified.

## Permanent architecture

Team tactics (formation, roles, pressing, strategy) → player intelligence (perception, anticipation, decision) → player capabilities (attributes, technique, fatigue, limitations) → physical execution (movement, ball, contacts, control) → match rules/outcomes (goals, fouls, possession, restarts) → presentation (statistics, ratings, commentary, visuals). The committed match state feeds the next decision.

**Intelligence decides what a player attempts. Physics determines what actually happens.** The rules classify physical events; legitimate legal restart placement is not a live-play shortcut. Statistics describe outcomes, never independently select them. Decision uncertainty and execution error are permitted, not a second authority over the same outcome. Keep native/Python boundaries and package ordering in [README](../../../README.md).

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
| 7 | Player and tactical intelligence | Partial; practice pitch independently, full-engine integration later. Follow the [current state](STATUS_AND_DRIFT_2026-12-31.md#current-development-state) and [agreed order](../../PLAYER_INTELLIGENCE_ORDER.md). |
| 8 | Human behaviour and match realism | Partial; later |
| 9 | Full-match calibration and optimisation | Partial tooling; final validation |
| 10 | Game presentation | Partial analytics; later |
