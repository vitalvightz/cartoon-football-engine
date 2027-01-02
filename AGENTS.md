# AGENTS.md

## Start here

1. Read this file, including the rules below. Check the branch/base, working tree and overlapping PRs. Read only the [roadmap's current state](docs/MASTER_ROADMAP.md#current-development-state) and relevant phase; confirm the requested work is approved.
2. Choose the matching route in the [documentation directory](docs/README.md). Read only the linked task-specific sections and follow their binding rules. Use heading/symbol searches instead of loading whole documents. For unrelated tasks, do not read other routes. Historical evidence lives at pinned Git revisions, not in the active checkout.
3. Before proposing any new mechanism, trace the relevant existing code, brain/body map, prior experiments and tests. Report what already exists, what's missing and why earlier approaches do not solve it. Do not repeat completed investigations without new evidence.
4. If testing, read the binding [testing standard](docs/TESTING_STANDARD.md#three-kinds-of-test) through **Maintain this documentation**; the historical acceptance/check-ID index is linked there for lookup only. For foundational positional work, read the [positional standard](docs/POSITIONAL_INTELLIGENCE_STANDARD.md) and only the current position checklist and relevant evidence. Physics work must additionally follow the [physical development guide](docs/agent-guides/PHYSICS.md).

**For simulation batches:** use the existing [parallel testing tools](README.md#fast-testing--use-the-existing-tools): `practice.lab.many()` for 2D intelligence, `tools/viz/lab.py sweep` or native checks for detailed physics. Follow the [scenario diversity rule](docs/TESTING_STANDARD.md#scenario-diversity-test-football-not-seed-counts): vary the football before repeating seeds. No duplicate runner, serial loops for independent runs, competing pools or routine worker/timing reports. Investigate unusual slowness; keep interleaved CPU comparisons serial and isolated.

## Goal and scope

- Build realistic football, not perfect human biomechanics. Prioritise visible football decisions, meaningful match outcomes, performance and maintainability. For individual positional development, define the football lesson and show it in shadow-play recordings; numerical improvement is not a prerequisite. Use quantitative acceptance for broad systems or where the claim itself requires measurement.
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

## Positional coaching and engineering validation

- **Individual positional coaching:** after the foundational 46-point inventory, follow [positional coaching](docs/POSITIONAL_COACHING.md) for live shadow play, varied headless starts, negative cases, stronger opposition and ordinary match passages. Judge football understanding, not forced statistical improvement; do not repeat completed inventories or demand 320 matches for basic lessons.
- Inspect the relevant existing brain/body maps, positional specification, implementation, tests and prior experiments before touching code. Separate perception, expectation, choice and physical execution. Reuse the functional shared brain; change only the demonstrated missing understanding. No scripted movement, forced formation, arbitrary reward or new subsystem per position.
- **Escalate for system-wide risk.** For changes to shared prediction, perception, valuations, team/unit coordination or broadly consequential gameplay, follow [match-first engineering validation](docs/TESTING_STANDARD.md#shared-brain-unit-and-team-changes-match-first): causal controls, relevant professional evidence, fresh paired 320 ordinary matches when appropriate, uncertainty, regressions and independent review. Basic football teaching does not need a statistical proof of improved team results.
- All runtime changes preserve applicable focused regression tests and the fixed cumulative **110% CPU ceiling against `4859ec6`** (benchmark affected thinking changes). Keep protected datasets locked and production physical changes paused; approved isolated musculoskeletal research may proceed under the roadmap gates. Review one capability before progressing. A ticked positional checklist is not a claim of match realism.
- Follow the binding [testing standard](docs/TESTING_STANDARD.md#three-kinds-of-test) and relevant rating/benchmark limits for physical, scientific and architectural changes. Never change ratings, hardcode outcomes or loosen tests to pass.
- Run targeted tests, then affected integration/regressions proportional to risk; slow checks before merging if relevant. Do not recreate the retired 30-match batch4b runner; use targeted checks and the documented benchmark tools. For behaviour-preserving work use `tools/checks/same.py record FILE` before and `compare FILE` after. Fix or document failures; distinguish baseline failures from regressions.
- Stop tuning when credible benchmarks and acceptance criteria are met; do not chase exact matches.

## Efficient workflow

- Push every validated checkpoint to a remote working branch immediately and verify the SHA on GitHub before continuing. Update the roadmap in the same branch per its [maintenance rules](docs/MASTER_ROADMAP.md#maintain-this-state). Do not merge unfinished work into `Mainn`.
- Save quota by avoiding wasted work, not necessary investigation/validation. No arbitrary file, token or test limits. Active plans contain only current gates. Consult historical research/checkpoints through the pinned research index, by relevant section only. Use plugins/tools only where needed; avoid unnecessary subagents, repeated explanations, output and audits.
- If a complex problem is still unresolved after roughly 40 minutes, explain attempts, findings, risks and next step instead of continuing blindly.
- **Minimal documentation is mandatory.** A normal investigation or pull request does not justify a new Markdown file, experiment directory, transcript, patch, plot, recording, raw CSV/JSON, log or duplicate report in the active repository. Put the concise change, reason, measured evidence, cost, risks and limitations in the PR description; update an existing map/roadmap/benchmark only when its current state actually changes. Preserve detailed evidence in a verified pinned Git checkpoint or authorised external evidence storage and link it from the PR. Do not re-commit historical archives or bulky generated artefacts on Mainn. Keep executable regression tests and genuinely reusable tools in the existing test/tool directories, not an experiment library. New standalone documentation is justified only for a durable specification, necessary reusable instruction or active prerequisite not already covered; explain why in review. Never duplicate an existing source of truth.
- Follow the [documentation maintenance rule](docs/TESTING_STANDARD.md#maintain-this-documentation). Before asking approval, explain the change, cost and how to check it. Ask only when a missing decision materially affects implementation.
