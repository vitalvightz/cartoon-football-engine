# AGENTS.md

## Goal and scope

- Build realistic football, not perfect human biomechanics. Prioritise visible realism, meaningful match outcomes, performance and maintainability.
- Follow the applicable project rules in `CLAUDE.md` and the binding `docs/TESTING_STANDARD.md`. Read relevant sections for the task; do not treat this summary as a replacement.
- Before a behaviour change, define what success looks like from a broadcast camera and in measurable outcomes.
- Keep one behaviour per branch. Check the current branch and working tree; preserve concurrent work. Do not mix unrelated fixes or merge without authorisation.

## Player Ability Principles

- Attributes represent player ability. Relevant ability ratings should be the primary driver of the capabilities they describe. Height, weight, proportions and gait shape how those capabilities are expressed, but must not consistently overpower them under comparable conditions. Preserve genuine physical constraints (including the distinction between relative strength and absolute force). Validate through controlled comparisons across body types; do not force outcomes or add artificial bonuses.

## Investigation

- Use [docs/MASTER_ROADMAP.md](docs/MASTER_ROADMAP.md) for shared sequencing and persistent status; read its current state and relevant phase when starting roadmap work, and update it at every checkpoint, in the same branch. It is the only record of progress: other documents hold designs and results, not status.

- Start with the code map in `README.md`. Trace the affected code, callers, dependencies, shared state and tests across layers, including the Python/C++ boundary where applicable.
- Expand investigation whenever evidence, uncertainty or regression risk warrants it. For architectural changes, inspect all affected layers. Do not assume the first apparent cause is the root cause.
- Search for specific symbols and read relevant sections before loading large files. Avoid indiscriminate scans, repeated reads and already-completed audits unless needed. Batch independent searches and reads where practical.
- Use [docs/RESEARCH_INDEX.md](docs/RESEARCH_INDEX.md) to locate and reuse existing research, benchmarks and known conflicts. Check original peer-reviewed sources and populations when new research is needed; distinguish evidence from estimates.
- Before writing new physics mathematics, look for an established algorithm, published or in a maintained library. Check the licence of any code or asset, cite the source in the code, and borrow the algorithm, not the dependency. Where none fits, say what was considered and why.
- Check new physics against measured people first. An outside simulator ([benchmarks/physics_library](benchmarks/physics_library/README.md)) checks the mathematics, never realism; say which of its numbers are assumed.

## Implementation

- Prefer deletion and simplification. Make the smallest complete, correct change; reuse existing mechanics, solvers and tools. Avoid unnecessary abstractions, dependencies and duplicate implementations.
- Keep outside physics libraries out of the game's runtime. An exception needs approval, a licence check, a repeat-run determinism check and a 22-player timing on the target machine.
- Follow the architecture and import order in `README.md`. Native physical execution lives in `native/` (C++); Python remains for orchestration, bindings, data and tests where appropriate. Follow existing ownership, and maintain Python/C++ data contracts when changing them.
- Player intelligence reads physical state and writes intentions; physical execution determines physical outcomes. Never hide a physical flaw with cosmetic corrections or force an outcome to match a statistic.
- Preserve behaviour outside the agreed scope. Prioritise root causes and meaningful regressions over insignificant numerical deviations.

## Testing and calibration

- Try a new solver or force law in `benchmarks/` before production, against an outside reference, with limits fixed before the first run. Cover the poses, movement, builds, directions and tick rates the game will meet; a few easy cases are not enough.
- A new spring or contact on a light part must add no energy of its own at 120 and 240 Hz. A change to a contact law also reports its peak force at 120, 240, 480 and 960 Hz.
- Prefer existing native C++ test harnesses for large physics sweeps and calibration, and use the shared Football Physics Sandbox (`tools/viz/lab.py` for agents/CLI, `tools/viz/sandbox.py` for humans) as the preferred environment for engine experiments and physical validation; see [docs/SANDBOX_GUIDE.md](docs/SANDBOX_GUIDE.md). Retain Python integration and regression tests.
- Before writing temporary testing scripts, discover existing sandbox capabilities (`lab.py list`, `schema`, `metrics`). Establish baselines (`--out`), isolate variables (`ab`), run large sweeps locally (`sweep`), and prefer compact JSON summaries over screenshots, videos, or raw telemetry unless numbers are insufficient.
- Extend the existing sandbox backend (`tools/viz/controls.py`, `geometry.py`, `lab.py`) when capabilities are missing rather than duplicating testing infrastructure. Distinguish observed behaviour, hypotheses, and validated conclusions.
- Follow `docs/TESTING_STANDARD.md`: read the relevant test categories, benchmark method and attribute scales before implementation or testing. Define evidence, conditions, ratings, expected values and tolerances before benchmark runs. Record results; mark unsupported expectations provisional.
- Run targeted tests first, then affected integration and regression checks proportional to risk. Run slow checks before merging when relevant; never run `tools/batch4b/bench30.py`. Use existing equivalence checks for changes intended to preserve behaviour.
- Never alter ratings, hardcode outcomes or relax tests simply to pass. Follow the approval rules in `CLAUDE.md` for tolerance changes. Report unresolved failures and distinguish known baseline failures from regressions.
- For physical changes, measure and visually validate affected scenes with existing tools; investigate unrealistic movement even when tests pass. Time comparable scenes before and after; flag slowdowns above roughly 10%. Show speeds in km/h.

## Efficient workflow

- Push every validated checkpoint to a remote working branch immediately. Verify the commit SHA exists on GitHub before continuing. Do not wait until an entire phase is complete or merge unfinished work into `Mainn`.
- Save quota by reducing wasted work, not necessary reasoning, investigation or validation. No arbitrary file, token or test limits.
- Avoid unnecessary subagents, repeated explanations and tool calls. Keep command output focused on relevant results and diagnostics.
- Do not repeat failed approaches without new evidence. If a complex problem remains unresolved after roughly 40 minutes, summarise attempts, findings, remaining risks and the next step rather than continuing blindly.
- Stop tuning when acceptance criteria and credible benchmarks are met. Record important findings and limitations in existing documentation so future sessions can build on them.
- Keep updates concise and plain: what changed, why, evidence, cost and remaining risks. Ask only when a missing decision materially affects implementation.
