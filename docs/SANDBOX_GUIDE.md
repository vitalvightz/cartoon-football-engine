# Football Physics Sandbox Guide

One engine (`native/` + `physics/` + `movement/` + `body/` + `ball/`), one testing backend (`tools/viz/controls.py` + `tools/viz/geometry.py`), two interfaces:

- **Agent / CLI:** `tools/viz/lab.py` — fast, compact JSON, no browser, skips 3D mesh generation by default.
- **Human / Web Studio:** `tools/viz/sandbox.py` — interactive 2D pitch, live Three.js 3D viewport, timeline, A/B ghost/split view, MP4 export.

Both call `controls.run(cfg, ...)` directly. Neither simulates physics on its own.

## Commands (CLI)

On Windows with `ziglang` installed in Python 3.12, use `py -3.12` (or `python3` where `g++` is available):

```bash
# Discover presets (category counts first; filter before listing all)
py -3.12 tools/viz/lab.py list
py -3.12 tools/viz/lab.py list -c "braking"
py -3.12 tools/viz/lab.py list --tier validated
py -3.12 tools/viz/lab.py list -s "slide"
py -3.12 tools/viz/lab.py list --all

# Validate benchmarks against peer-reviewed ranges (see docs/SANDBOX_BENCHMARKS.md)
py -3.12 tools/viz/lab.py validate --tier validated
py -3.12 tools/viz/lab.py validate --suite playing_level_sprint

# Discover every editable key, choice, rating, style, archetype, and metric name
py -3.12 tools/viz/lab.py schema
py -3.12 tools/viz/lab.py metrics

# Inspect what differs from defaults for a preset (+ optional edits)
py -3.12 tools/viz/lab.py show slide_scissors --set players.b.ratings.balance=40
py -3.12 tools/viz/lab.py show eng_sprint_30m --full

# Run a preset, edit it, or build a custom scenario
py -3.12 tools/viz/lab.py run eng_sprint_30m --out baseline.json
py -3.12 tools/viz/lab.py run eng_sprint_30m --set players.a.ratings.pace=99 --metrics "a.peak_speed_kmh,a.splits_s.*"
py -3.12 tools/viz/lab.py run --config scenario.json --metrics headline

# Controlled A/B comparison (isolated deltas B - A)
py -3.12 tools/viz/lab.py ab eng_sprint_30m \
  --b players.a.running_style=long_strider \
  --b players.a.pure_style=true \
  --metrics "a.peak_speed_kmh,a.splits_s.*,a.stride.mean_*,a.stride.mean_gct_ms"

# Parallel batch parameter sweep
py -3.12 tools/viz/lab.py sweep eng_sprint_30m \
  --vary players.a.running_style=textbook,long_strider,quick_stepper,powerful \
  --set players.a.pure_style=true \
  --metrics "a.splits_s.5m,a.splits_s.10m,a.splits_s.30m,a.peak_speed_kmh,a.stride.mean_stride_length_m,a.stride.mean_stride_freq_hz"

# Reproduce / regression-check a saved --out file (exits cleanly, reports any drift)
py -3.12 tools/viz/lab.py check baseline.json
py -3.12 tools/viz/lab.py check baseline.json --tol 1e-4

# Optional visuals (only when numerical output is not enough)
py -3.12 tools/viz/lab.py run slide_scissors --png 0.5
py -3.12 tools/viz/lab.py run slide_scissors --video --size 640x360
```

## Config JSON & Unrestricted Experimentation

Presets are editable starting points. Pass `--config file.json` (or `--config -` for stdin) containing any partial config.

- **`extends`:** a preset id, or a list of `preset` / `preset:src.path[=>dest.path]` entries merged in order (e.g. `{"extends": ["eng_sprint_30m", "slide_scissors:players.a=>players.b"], "duration_s": 1.5}`).
- **Raw engine overrides:** `players.a.engine.<PhysicalPlayer field>` (e.g. `reaction`, `grip`, `bravery`, `capacity.top`). Unknown field names fail loudly instead of being ignored.
- **Repeatable seeds:** top-level `seed` (int; `0` = engine defaults; non-zero seeds player `luck` and strike RNG).
- **Copy within config:** `--set players.b.ratings=@players.a.ratings`.
- **Archetypes:** applied first when set via `--set players.a.archetype=Powerhouse`, as pure immutable copies (no drift on repeated apply).
- **Custom measurements:** `--measure path/to/file.py:func` where `func(rows, telemetry, cfg) -> dict` reads raw 240 Hz engine frames.
- **Time series:** pass `--series` on `run` to include per-frame arrays.
- **Force unified builder:** pass `--free` to build a `scenes.py` preset from parts instead of invoking its original Python script.

Output is single-line compact JSON on stdout. Errors emit `{"error": "..."}` with exit status `2`.

## Human Web Studio

```bash
py -3.12 tools/viz/sandbox.py --port 8765
```

Features: 1–3 players, drag-and-drop 2D pitch with facing/movement/target arrows, 12 editable archetypes, 121 discovered presets across 8 categories, paired slider + numeric inputs, independent 3D Three.js camera (orbit/pan/zoom/WASD, tracking, view presets, fullscreen), slow-motion / frame-step / timeline scrubbing, 3D overlays (CoM, planted feet, contact forces, overlaps, trails), A/B ghost and split-screen views, clickable time-series graphs, and non-overlapping MP4 export.

## Agent Workflow (Quota-Efficient)

1. Discover existing presets and keys with `lab.py list` / `schema` / `metrics` before writing any one-off script.
2. Establish a baseline with `--out baseline.json` (saves full config + hashes + metrics).
3. Isolate one variable per experiment with `ab`; run multi-point sweeps locally with `sweep` instead of looping in chat.
4. Default to compact JSON (`--metrics headline` or targeted glob patterns). Use `--series`, `--png`, `--video`, or the browser studio only when numbers cannot explain what happened.
5. Re-run `lab.py check baseline.json` after changes to detect unintended drift.
6. Separate **observed measurements**, **hypotheses**, and **validated conclusions** in summaries. Always show speeds in **km/h**.
7. When the sandbox lacks a capability, extend `controls.py` / `geometry.py` / `lab.py` instead of creating duplicate test scripts.
