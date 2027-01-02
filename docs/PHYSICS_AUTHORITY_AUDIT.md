# Physical authority audit

This is the navigation and acceptance document for the physical authority work. The original audits are preserved by subject in the [authority research archive](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/authority/README.md). Read only the relevant section. Current approvals and sequencing live in [the master roadmap](MASTER_ROADMAP.md#current-development-state).

## Current authority and dependencies

- The standalone C++ physics engine determines physical motion and contacts; Python orchestrates matches. Tactics supply intent, rules classify actual facts, statistics describe them.
- Independent physical short-pass, shot, clearance and restart paths were integrated in bounded scopes. Legacy/full-match orchestration, diagnostic shadow and bounded physical paths are still distinct. Do not equate any bounded passage with a continuous 90-minute authoritative match.
- [#59](https://github.com/vitalvightz/cartoon-football-engine/pull/59) remains unmerged; it overlaps with merged #69. Read the [pass authority finding](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/PASS_AUTHORITY_FINDING_2026-12-27.md) before touching either. Current known legacy striker-to-ball separation and first self-contact defects block reliable full rule authority.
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

- [Initial migration, classified writers, shared clock and bounded action handovers](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/authority/INITIAL_MIGRATION.md)
- [A1–A3: receiving, release, pass pace, spacing and moving receivers](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/authority/GROUND_PASS_AUTHORITY.md)
- [Take-off, running, braking, turning and control integration](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/authority/LOCOMOTION_AND_CONTROL.md)
- [Physical resistance: contact, balance, arms, sliding tackles, wetness, referee and attributes](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/authority/PHYSICAL_RESISTANCE.md)
- [Follow-up contact work: feet, non-penetration, friction, falls and remaining limits](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/authority/CONTACT_FOLLOW_UPS.md)
- [Phase 1A locomotion checkpoint](PHASE_1A_LOCOMOTION.md), [known test failures](KNOWN_TEST_FAILURES.md), [physical pass targets](PHYSICAL_PASS_TARGETS.md), [research index](RESEARCH_INDEX.md).

No test or physical change is implied by moving a report.

[Historical section-link directory](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/PHYSICS_AUTHORITY_AUDIT.md) (exact pre-cleanup snapshot).
