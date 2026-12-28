# CLAUDE.md

A football simulation that will become a game. The goal is realistic football, not perfect human biomechanics.

## How to work

- Use [docs/MASTER_ROADMAP.md](docs/MASTER_ROADMAP.md) for shared sequencing and persistent status; read its current state and relevant phase when starting roadmap work, and update it at every checkpoint, in the same branch. It is the only record of progress: other documents hold designs and results, not status.

- Before a change, say what "done" looks like from a TV broadcast camera.
- One behaviour per branch. Independent systems may be developed in parallel; merge work before building on it.
- Hard biomechanics may take several attempts; learn from each and don't repeat a failed one. After about 40 minutes on one problem, say what was tried, what is left and whether it is worth it.
- Time the affected scene before and after. If it is more than about 10% slower, stop and say what the cost buys.
- Before asking for approval, explain in plain words what the change does, what it costs and how to check it.
- Show speeds in km/h.

## What to fix

- Fix what shows on the broadcast camera (not a close-up pro camera), or changes an outcome: who wins the ball, who falls, whether a tackle lands. Fix those even if the cause is tiny.
- Minor imperfections, negligible numerical deviations and very rare edge cases are acceptable if fixing them costs disproportionate time, complexity or performance. Otherwise list them. Contact overlap guidelines (practical, not rigid numerical limits):
  - Overlap up to 1 cm is generally acceptable.
  - Brief overlap of 1–3 cm may also be acceptable where consistent with soft-tissue compression.
  - Greater overlap during very rare, complex collisions may be documented and deferred if it has no meaningful visual or gameplay impact.
- Weigh frequency, severity, visible realism, gameplay impact and computing cost. This never excuses recurring faults, major physical inaccuracies or meaningful regressions. Prioritise frequency, severity and consequences over numerical perfection.

## Code

- `README.md` maps the code and where to look when something is wrong. Read it instead of searching the tree; keep it true.
- Put new code in the file of its topic. In `body`, `ball`, `movement` and `physics` a file imports only from those listed above it in the package's `__init__.py`.
- Prioritise physical realism, emergent behaviour and architectural consistency.
- Prefer deletion and simplification. Reuse existing mechanics, anatomy and solvers.
- No cosmetic corrections that conceal physical flaws.
- Arms take part in every body movement.

## Testing and calibration

- Prefer existing native C++ test harnesses for large physics sweeps and calibration; retain Python integration and regression tests.
- Run only the tests that cover the change: `python3 -m unittest tests.test_keeper`. Slow ones only before merging. Never run `tools/batch4b/bench30.py`.
- For a change that should alter nothing, run `tools/checks/same.py record FILE` before and `compare FILE` after.
- Don't let failing tests become normal: fix them or write down why each is acceptable.
- `docs/TESTING_STANDARD.md` is binding for implementation, tests, debugging and validation. It is long: search its headings and read only what the task needs ("Three kinds of test", "Benchmark method", "Which way to miss", and the scale for each attribute involved).
- Classify each test: universal rule, software behaviour or research benchmark. Ratings apply only to benchmarks, on each attribute's own scale (general table as fallback; only bold values set an expected result), through `tests/body_helpers.footballer`, one configuration per benchmark.
- Behaviour and hidden ratings say how much or how often, never how good a footballer is. Anchors are for choosing ratings, not a list of tests to write.
- Fix source, population, conditions, ratings, expected value and tolerance in that document **before running**; record the result after. No defensible rating or source: mark it provisional.
- Never change a rating or hardcode an outcome to pass. Never widen a tolerance just to pass: raise a test limit only if the miss can't be seen, changes no outcome and doesn't build up: one at a time, reason written down, with the user's yes.
- Allow small, credible deviations on both sides of real-world benchmarks, with slightly more leeway for exceeding human performance than falling short. Elite players may modestly exceed recorded performance without a source for each small deviation; exaggerated or implausible performance is never acceptable.
- Don't chase exact matches or artificially cap emergent outcomes. Once a physical value is on the better side within a sensible margin, stop tuning.

## Seeing it move

- Validate physical changes numerically and visually, in slow motion and from several angles where needed. Investigate unrealistic movement even when tests pass, and watch a whole passage of play regularly.
- When building a movement, find a handful of online reference illustrations and compare them with the engine's drawings.
- Use the shared Football Physics Sandbox (`tools/viz/lab.py` for CLI/agents, `tools/viz/sandbox.py` for visual review) as the preferred environment for physical experiments and validation; see [docs/SANDBOX_GUIDE.md](docs/SANDBOX_GUIDE.md). Discover existing presets/keys first, baseline with `--out`, isolate variables with `ab`, batch locally with `sweep`, and prefer compact JSON summaries over images/videos/raw telemetry unless needed. Extend the sandbox rather than writing duplicate test scripts; distinguish observations, hypotheses and validated conclusions.
- Use the existing drawing tool when visualising a scene; don't build another. Render only the scenes the change touches.

```
python3 tools/viz/draw.py strip|hands|feet SCENE OUT.png [step_s] [frames] [offset_s]  # small step = slow motion
python3 tools/viz/draw.py solid SCENE OUT.png               # five moments, side and top, pushes
python3 tools/viz/draw.py firm SCENE OUT.png [seconds_in]   # how hard the body is, all over
python3 tools/viz/draw.py overlap SCENE                     # deepest body overlap, cm
```

Scenes are the `SCN` entries in `tools/viz/scenes.py` (`lone*` = one player: use `strip`). Needs numpy, Pillow, DejaVu fonts and the connected body module.

## Research and tools

- Use [docs/RESEARCH_INDEX.md](docs/RESEARCH_INDEX.md) to find existing research, benchmarks and known conflicts before searching again.
- OpenAlex and PubMed first, then Consensus and Deep Research; Asta (`.mcp.json`) is a backup. OpenAlex: `https://api.openalex.org/works?search=...`, no key in the URL.
- Prefer peer-reviewed work, check numbers against the original study and the population against the player rating, and keep evidence separate from estimates.
- Use plugins (Superpowers, Code Simplifier, GitHub or Git CLI, Skill Creator, Design) only where the task needs them.
- No subagents, audits or repeated explanations the task doesn't need.
