# Historical research and checkpoints

The active [master roadmap](../MASTER_ROADMAP.md), [testing standard](../TESTING_STANDARD.md), [attribute calibration](../ATTRIBUTE_CALIBRATION.md), [benchmarks](../BENCHMARKS.md), and [research index](../RESEARCH_INDEX.md) should lead you to the relevant evidence. Read only what the task needs.

| Topic | Archive |
|---|---|
| Test criteria, measured results, rejected brain proposals and uncertainty | [Testing research](testing/README.md) |
| Physical authority and historical migration audits | [Authority](authority/README.md) |
| Player intelligence steps and investigation history | [Intelligence](intelligence/README.md) |
| Locomotion experiments, regressions and limitations | [Locomotion](locomotion/README.md) |
| Historical milestone snapshots and exact PR/CI results | [Roadmap](roadmap/README.md) |
| Other historical batches, counterfactuals, continuity and kinematics | [Existing archive files](.) |
| Diagnostic patches, logs and rejected variants | [Experiments](../experiments/) |
| Protective instincts design and research | [Reference specification](../superpowers/specs/2026-12-29-neurological-foundations-design.md#all-four-steps-together-where-it-stands) |

Do not rewrite historical results as if measured today. Add dated evidence to its owning archive and link the new result from active status.

## Retired duplicates and obsolete tools

- Repository organisation is complete. Its [approved design](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/docs/superpowers/specs/2026-12-23-repo-organisation-design.md) and [completed checklist](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/docs/superpowers/plans/2026-12-23-repo-organisation.md) remain available at the pinned revision. The design required identical results after each stage; the recorded test baseline was 486 tests, four failures and one unexpected success. Current architecture, review and verification instructions are in [AGENTS.md](../../AGENTS.md), [README](../../README.md) and [test tools](../../tools/checks/README.md).
- The prohibited [old 30-match runner](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/tools/batch4b/bench30.py) and superseded [parallel test runner](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/tools/batch4b/par_tests.py) are historical only; use the existing bounded benchmarks and strict test reports. All historical benchmark measurements and distinct diagnostics remain.
- The [final duplicate moving-pass output](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/benchmarks/results/MOVING_PASS_FINAL_2026-12-20.jsonl) is byte-identical to the [retained lane experiment](../../benchmarks/results/MOVING_PASS_LANE_EXPERIMENT_2026-12-20.jsonl) (Git blob `b07174cda0c0f8df3f4ef6d46669efbf0e1ebb01`); the final reproduction finding is retained in the [authority evidence](authority/GROUND_PASS_AUTHORITY.md#experiments-and-independent-sample).
