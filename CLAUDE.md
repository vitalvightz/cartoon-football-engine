# CLAUDE.md

## Plugin Usage

Use plugins selectively, only where a task needs them:

- **Superpowers:** planning, debugging, implementation and testing.
- **Code Simplifier:** minimal, maintainable code and removal of unnecessary complexity.
- **GitHub:** repository inspection, history and pull requests. Use the Git CLI if the plugin is unavailable.
- **OpenAlex and PubMed (Bio Research), then Consensus and Deep Research:** scientific validation of physics, biomechanics, physiology and football mechanics. Asta (`.mcp.json`) is a further backup.
  - OpenAlex: call `https://api.openalex.org/works?search=...` directly, with no key in the URL; the environment's network secret for `api.openalex.org` adds it.
  - Prioritise peer-reviewed research, check numerical benchmarks against the original study, and check that the tested population matches the simulated player rating.
- **Skill Creator:** reusable workflows where beneficial.
- **Design:** visualisation and interface development.

## Layout

- `README.md` maps the code: where each topic lives and where to look when something is wrong. Read it first; keep it true.
- Put new code in the file of its topic. In `body`, `ball`, `movement` and `physics` a file imports only from those listed above it in the package's `__init__.py`.
- For a change that should alter nothing, use `tools/checks/same.py` before and after.

## Development and Validation

- Prioritise physical realism, emergent behaviour and architectural consistency.
- Prefer deletion and simplification over adding code.
- Distinguish scientific evidence from estimates and assumptions.
- Reuse existing mechanics, anatomy and physical solvers.
- Validate physical changes numerically and visually with the existing drawing tool below.
- Inspect actual simulated movements in slow motion and from multiple angles where necessary.
- Investigate unrealistic movement even when tests pass.
- Avoid cosmetic corrections that conceal physical flaws.
- The goal is realistic football simulation, not perfect human biomechanics. Minor imperfections, negligible numerical deviations and very rare physical edge cases are acceptable if fixing them would cost disproportionate time, complexity or performance. Prioritise issues by frequency, severity, visible realism, gameplay impact and computational cost. This never excuses recurring faults, major physical inaccuracies or meaningful regressions.

## Testing and Calibration

Follow `docs/TESTING_STANDARD.md` for every implementation, new or changed test, debugging session and validation.

- Classify each test: universal rule, software behaviour or research benchmark. Player ratings apply only to benchmarks.
- Rate technical, physical and mental attributes on their own scales, one configuration per benchmark, using the game's mapping (`tests/body_helpers.footballer`).
- Use the attribute's own scale in that document where it has one; the general table is the fallback. Only its measured (bold) values may set an expected result.
- Behaviour and hidden ratings say how much or how often, never how good a footballer is. The anchors are for choosing ratings, not a list of tests to write.
- Fix source, population, conditions, ratings, expected value and tolerance in that document **before running**; record the actual result after.
- Allow small, credible deviations on both sides of real-world benchmarks, with slightly more leeway for exceeding human performance than falling short of it. Elite players may modestly exceed recorded human performance without a separate source for each small deviation; exaggerated or physically implausible performance is never acceptable. Do not chase exact benchmark matching or artificially cap emergent physical outcomes.
- Never change a rating, widen a tolerance or hardcode an outcome to pass. Investigate the mechanics. Without a defensible rating or source, mark it provisional.

## Drawing Tool (`tools/viz/`)

Reuse this; do not build another visualiser.

```
python3 tools/viz/draw.py strip SCENE OUT.png [step_s] [frames] [offset_s]  # movement frames; small step = slow motion
python3 tools/viz/draw.py solid SCENE OUT.png                               # five moments, side and top views, pushes
python3 tools/viz/draw.py hands SCENE OUT.png [step_s] [frames] [offset_s]  # close-ups of the first player's hands
python3 tools/viz/draw.py feet SCENE OUT.png [step_s] [frames] [offset_s]   # close-ups of the first player's left boot, each part its own colour
python3 tools/viz/draw.py firm SCENE OUT.png [seconds_in]                   # how hard the first player's body is, all over
python3 tools/viz/draw.py overlap SCENE                                     # deepest body overlap, cm
```

- Scenes are the `SCN` entries in `tools/viz/scenes.py` (`lone*` = one player). Add scenes there; use `strip` for `lone*`.
- Needs numpy, Pillow and DejaVu fonts (not engine dependencies).
- Needs the connected body module (`Reach`, body contacts). The checks behind the audit are in `tools/checks/`.

## Token Efficiency

- Reuse existing research before searching again.
- Render only the physical scenarios relevant to the change.
- Run targeted tests before any broader validation; no full-match benchmarks unless requested.
- Avoid redundant agents, audits, testing and repeated explanations.
