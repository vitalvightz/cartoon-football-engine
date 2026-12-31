# AGENTS.md

## Start here

1. Read this file, including the rules below. Check the branch/base, working tree and overlapping PRs. Read only the [roadmap's current state](docs/MASTER_ROADMAP.md#current-development-state) and relevant phase; confirm the requested work is approved.
2. Choose the matching route in the [documentation directory](docs/README.md). Read only the linked task-specific sections and follow their binding rules. Use heading/symbol searches instead of loading whole documents. For unrelated tasks, do not read other routes.
3. Before proposing any new mechanism, trace the relevant existing code, brain/body map, prior experiments and tests. Report what already exists, what's missing and why earlier approaches do not solve it. Do not repeat completed investigations without new evidence.
4. If testing, read the binding [testing standard](docs/TESTING_STANDARD.md#three-kinds-of-test) through **Maintain this documentation**; the legacy anchor directory below that is for lookup only. For foundational positional work, read the [positional standard](docs/POSITIONAL_INTELLIGENCE_STANDARD.md) and only the current position checklist and relevant evidence. Physics work must additionally follow the [physical development guide](docs/agent-guides/PHYSICS.md).

## Goal and scope

- Build realistic football, not perfect human biomechanics. Prioritise visible realism, meaningful match outcomes, performance and maintainability. Before a behaviour change, define success from a broadcast camera and in measurable outcomes.
- Fix visible or outcome-changing faults even if the cause is tiny. Weigh frequency, severity, physical accuracy and cost. Minor numerical errors and very rare edge cases may be documented/deferred only if correction costs disproportionate time, complexity or performance; never excuse recurring faults or meaningful regressions.
- Keep one behaviour per branch. Preserve concurrent work; independent systems may proceed in parallel, but merge dependencies before building on them. No unrelated changes or merges without authorisation.

## Player Ability Principles

- Attributes represent player ability. Relevant ability ratings should be the primary driver of the capabilities they describe. Height, weight, proportions and gait shape how those capabilities are expressed, but must not consistently overpower them under comparable conditions. Preserve genuine physical constraints (including the distinction between relative strength and absolute force). Validate through controlled comparisons across body types; do not force outcomes or add artificial bonuses.

## Investigation

- Trace the affected code, callers, dependencies, shared state and tests, including the Python/C++ boundary. Expand investigation when evidence, uncertainty or regression risk warrants it; inspect all affected layers for architectural changes. Do not assume the first apparent cause is the root cause.
- Search specific symbols and relevant sections first. Batch independent reads where practical. Do not repeat completed audits or failed approaches without new evidence.
- Locate and reuse research through the research index. Consult original peer-reviewed sources ([OpenAlex](https://api.openalex.org/works) (no API key)/PubMed first, Consensus/Deep Research next; Asta in `.mcp.json` is a backup). Check population, protocol, measurements and source access; distinguish observations, hypotheses, estimates and validated conclusions.

## Implementation

- Prefer deletion and simplification. Make the smallest complete fix; reuse mechanics, anatomy, solvers and tools. No unnecessary abstractions, dependencies or duplicate systems. Preserve behaviour outside scope. Arms take part in every body movement.
- Keep physical execution in C++ (`native/`), Python for orchestration, bindings, data and tests; follow the README's package/file ownership and import order, maintain data contracts and keep the code map accurate.
- Intelligence reads state and writes intentions; physics determines outcomes. Rules classify events and statistics describe them. No cosmetic fixes hiding physical flaws, hardcoded outcomes or forced statistical matches.

## Testing and calibration

- Follow the binding [testing standard](docs/TESTING_STANDARD.md#three-kinds-of-test) before implementation/testing; use the relevant [rating scale](docs/ATTRIBUTE_CALIBRATION.md), [benchmark](docs/BENCHMARKS.md) and tolerance rules. Never alter ratings, hardcode outcomes or loosen tests to pass.
- Run targeted tests, then affected integration/regressions proportional to risk; slow checks before merging if relevant. Do not recreate the retired 30-match batch4b runner; use targeted checks and the documented benchmark tools. For behaviour-preserving work use `tools/checks/same.py record FILE` before and `compare FILE` after. Fix or document failures; distinguish baseline failures from regressions.
- Stop tuning when credible benchmarks and acceptance criteria are met; do not chase exact matches.

## Efficient workflow

- Push every validated checkpoint to a remote working branch immediately and verify the SHA on GitHub before continuing. Update the roadmap in the same branch per its [maintenance rules](docs/MASTER_ROADMAP.md#maintain-this-state). Do not merge unfinished work into `Mainn`.
- Save quota by avoiding wasted work, not necessary investigation/validation. No arbitrary file, token or test limits. Active plans contain current gates; detailed research and historical checkpoints belong in their owning archive. Use the neurological design as a reference by section only. Use plugins/tools only where needed; avoid unnecessary subagents, repeated explanations, output and audits.
- If a complex problem is still unresolved after roughly 40 minutes, explain attempts, findings, risks and next step instead of continuing blindly.
- Record important findings and limitations in the existing owning documents. Follow the [documentation maintenance rule](docs/TESTING_STANDARD.md#maintain-this-documentation): do not append experiment reports to the permanent testing standard. Keep updates concise: change, reason, evidence, cost and risks. Before asking approval, explain the change, cost and how to check it. Ask only when a missing decision materially affects implementation.
