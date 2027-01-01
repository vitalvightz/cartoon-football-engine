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
- **Editing a scene:** a `scenes.py` preset keeps its own players, limits and poses; only what you change is changed. A tackle or jump is the exception: after any edit it is planned afresh for the players as they now stand.
- **Contests:** `eng_barge`, `eng_shield`, `eng_jostle` (equal players: change one rating) and `eng_shoulder_race`.
- **Who falls is one moment's luck in one run.** To judge ratings or bodies use `tools/checks/collisions.py`, which runs many stride positions.
- **Force unified builder:** pass `--free` to build a `scenes.py` preset from parts instead of invoking its original Python script.

Output is single-line compact JSON on stdout. Errors emit `{"error": "..."}` with exit status `2`.

## Human Web Studio

```bash
py -3.12 tools/viz/sandbox.py --port 8765
```

Features: 1–3 players, drag-and-drop 2D pitch with facing/movement/target arrows, 12 editable archetypes, 144 discovered presets across 8 categories, paired slider + numeric inputs, independent 3D Three.js camera (orbit/pan/zoom/WASD, tracking, view presets, fullscreen), slow-motion / frame-step / timeline scrubbing, 3D overlays (CoM, planted feet, contact forces, overlaps, trails), A/B ghost and split-screen views, clickable time-series graphs, and non-overlapping MP4 export.

## Agent Workflow (Quota-Efficient)

For connected football movement/contact claims, apply the [full-passage analysis and recording protocol](FULL_PASSAGE_ANALYSIS.md). Use existing raw 240 Hz time series and exports, review contextual lead-in through resolution, retain source data and distinguish actual simulation samples from rendered frames. No extra runtime instrumentation for ordinary benchmarks.

1. Discover existing presets and keys with `lab.py list` / `schema` / `metrics` before writing any one-off script.
2. Establish a baseline with `--out baseline.json` (saves full config + hashes + metrics).
3. Isolate one variable per experiment with `ab`; run multi-point sweeps locally with `sweep` instead of looping in chat.
4. Default to compact JSON (`--metrics headline` or targeted glob patterns). Use `--series`, `--png`, `--video`, or the browser studio when numbers cannot explain what happened, and as required for full-passage football evidence (selected scenes only).
5. Re-run `lab.py check baseline.json` after changes to detect unintended drift.
6. Separate **observed measurements**, **hypotheses**, and **validated conclusions** in summaries. Always show speeds in **km/h**.
7. When the sandbox lacks a capability, extend `controls.py` / `geometry.py` / `lab.py` instead of creating duplicate test scripts.


## Unreal visual layer — movement data contract (29 December 2026)

Design and measured data availability at [`7b91a8b`](https://github.com/vitalvightz/cartoon-football-engine/commit/7b91a8be031dfecd91dbaf087b6960d08481d4fc) (#105). For development status see the [master roadmap](MASTER_ROADMAP.md). The simulation stays authoritative and independently executable. Unreal owns rendering, not the ball, contact or body dynamics. This is a specification for the first **offline replay** of existing sandbox output, not a new transport or runtime API.

### Existing data and minimum contract

The sandbox already calls `controls.run` → `simulate_config` → actual engine rows `(t, players, BallState)` → `geometry.pack_simulation`. The studio's existing metadata supplies ordered player keys, sampled `times`, capsule `offsets`, ball, CoM, HUD, pushes and overlaps; `/api/capsules` returns the existing float32 array (10 fields per capsule: ax, ay, az, radiusA, bx, by, bz, radiusB, packed RGB, player index). This is enough to draw exactly the existing capsule view. It is **not** a semantic skeleton export: capsule indices, boot studs and clothing are not bone IDs. The CLI skips mesh packing for ordinary diagnostics.

Use the existing SI snapshots, before HUD rounding, as the semantic source for a rig. This is the smallest logical contract, not a committed wire format:

| Field | Source / meaning | Status |
|---|---|---|
| Clip metadata | Scene/config, engine revision, pitch origin/axes, units, stable player keys and roster; time origin and coverage/end. A match uses persistent player IDs rather than sandbox slots a/b/c. | Known/configurable; no versioned rig metadata packet yet. |
| Player root and motion | `PhysicalPlayer.state=(x,y,vx,vy)` in m, m/s; `facing` radians, horizontal. 3D pelvis location from geometry, not an assumed height or the HUD CoM. Derive pelvis/root vertical motion from time-stamped positions where needed; body-zone velocity is not each joint's exact velocity. | Raw available; HUD only rounded x/y, speed in km/h and facing in degrees, not vector velocity or full root pose. |
| 15 body landmarks | `geometry.joints(body_zones(k,p,t))`: bilateral hip/knee/ankle/shoulder/elbow/wrist, pelvis midpoint, shoulder midpoint labelled neck, head centre. Preserve left/right names. Collision endpoints are model landmarks, not a measured anatomical rig's neck/skull pivots. | Existing function; named points not included in packed metadata; extract from the same body zones used to draw. |
| Body orientations | Trunk/pelvis axes from hip/shoulder lateral axes, trunk up, engine facing/gait pelvis/lean and posed zone axes. Head direction from posed head/neck and gaze; not face/eye rig. Limb axes from adjacent joints; bend-plane normal from hip–knee–ankle or shoulder–elbow–wrist. | Derivable swing and proxy orientation. A line does not determine axial twist; near-straight limbs need a previous stable bend plane/reference direction, not a fresh arbitrary twist. Full authoritative per-bone rotations, vertebral chain and precise head/neck axes are not exported. |
| Hands and feet | `body.fingers(Z,s,height,facing,wrist.curl,wrist.twist,hand_fan,wrist.spread)` gives thumb plus four fingers, four world-space points each (40 total). Palm basis from hand axis and thumb/finger directions. `body.boot_parts(height,side)` paired with posed foot zones and existing `geometry.worn_fast_packed` rigid fit gives separate sole/foot and toe transforms. Boot pose uses ankle origin; preserve toe hinge and boot sole offset. | Existing geometry used in capsules; named hand landmarks and fitted foot/toe transforms are derivable, not currently a semantic packet. Finger articulation is procedural, not individual physical joint rotation/force. |
| Physical proportions | Per player: height m, mass kg, actual `gait.style.limbs` thickness factors (when present), `body.anatomy`/native dimensions and rest landmarks. Thigh .245 × stature, shin .246, upper arm .188, forearm .145, foot .152; body/shape.py & native Build control radii/build. Capture rest reference and actual length/attachment data, not dynamic landmark distance as a bone scale each frame. | Height, mass and thickness available. Independent limb-length proportions, exact skeleton bind transforms, mesh topology and offsets confined to target assets are not supplied. Leg/arm build factors are thickness, not arbitrary length controls. |
| Ball | `BallState.position` m, `velocity` m/s, `spin` radians/s in world axes, radius .11 m; ticks/fraction for partial contact. | Export already includes position/velocity/spin, rounded. Absolute surface orientation/quaternion is **not** in BallState. Choose an initial cosmetic orientation; integrate angular velocity on actual intervals to rotate markings, preferably every source tick. Exact contact-subtick surface phase is not proven. |
| Time | Authoritative elapsed seconds on one timeline; match uses committed `PhysicalFrame.clock`, not local ball flight elapsed after a new launch. Include stable sequence/clip identity and actual times, identify terminal, reset and discontinuity boundaries. | Raw time rows and visual sample times exist. Live stream, explicit discontinuity flags and clock continuity for the whole physical 90 minutes are not implemented. Identical repeated terminal rows were observed; see below. |

**Coordinate conversion (engine → centred Unreal pitch).** Engine right-handed XYZ, +X home attack, +Y left when facing +X, Z up, metres; Unreal left-handed, +X forward, +Y right, +Z up, centimetres. Let S = diag(1, −1, 1). Position is 100 S (p − (52.5,34,0)); velocity 100 S v; a direction is S d (no metres-to-cm factor). The pitch corners map to (−5250,+3400,0) and (+5250,−3400,0), 10500 cm × 6800 cm. Facing +90° in the engine points −Y in Unreal. For a proper rotation expressed with the corresponding reflected local basis, use R_UE = S R_engine S, then convert to the Unreal quaternion; never apply a reflection as a bone rotation or mirror the left/right names. The ball spin is an **axial** vector, so its right-hand algebra representation changes as −Sω = (−ωx, ωy, −ωz), not Sω or ×100. Verified the cross-product identity (−Sω) × (S r) = S(ω × r) numerically. Validate the sign using a marked, spinning ball and an asymmetric pose in Unreal because engine quaternion conventions and target-rig local axes must be respected. [Epic coordinate spaces](https://dev.epicgames.com/documentation/en-us/unreal-engine/coordinate-system-and-spaces-in-unreal-engine), [units](https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-content-into-unreal-engine-from-maya).

**Independent coordinate checks.** The first probe checked the reflection identity and one pitch corner, but did not preserve regression tests for the full convention. The existing `tests.test_sandbox_studio.UnrealCoordinateContractTests` now checks all four pitch corners/centre, asymmetric point round trips, distance/velocity/direction scale, real named hips and shoulders facing four compass directions, body height and 11 cm ball radius, proper X/Y/Z and composed rotations (determinant +1), and axial spin including the no-slip rolling sign. Run `python -m unittest tests.test_sandbox_studio.UnrealCoordinateContractTests`. All six passed (0.064 s); the existing test-isolation check also passed. These are test-only reference equations for the documented mapping, not a runtime adapter or a claim of Unreal validation. In Unreal, still check actual `FTransform`/`FQuat` axis and composition conventions, bone-local bind transforms and retargeting, boot/mesh ground offsets for mannequin and MetaHuman, and a visibly marked ball rolling and spinning in both directions. The capsule/source-body limitations below are unchanged.

**Rig mapping.** Keep a model-space source skeleton from these world landmarks/axes and one mapping/bind pose per character rig, not one physical engine for each appearance. Set actor/pelvis transform once, convert component/world transforms into parent-local transforms (inverse parent × child), then use Unreal's IK/FK or retarget chain for upper/lower limbs, feet/toes, hands, spine and head. Match body dimensions and rest pose before retargeting; use actual foot/hand targets to check contact drift. A rig with different proportions cannot necessarily satisfy every joint and end-effector simultaneously; choose a matching rig/morph, do not stretch bones each tick or silently change the simulation. Extra spine/twist/facial bones are presentation-only, distributed or held in the reference pose; no invented physical motion. MetaHuman can consume a body AnimBP and retarget from a source mesh; face follows body and facial animation remains separate. Check shoe/ground offset per installed version (Epic changed the old +2 cm MetaHuman base-skeleton offset). [Epic IK Rig retargeting](https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-animation-retargeting-in-unreal-engine), [MetaHuman custom animation](https://dev.epicgames.com/documentation/en-us/metahuman/play-a-custom-animation), [runtime retargeting](https://dev.epicgames.com/documentation/en-us/metahuman/runtime-retargeting), [base skeleton offset](https://dev.epicgames.com/documentation/en-us/metahuman/base-skeleton-offset-update).

### Validation on existing scenes

Used `lab.py list/schema/metrics/show` to select the presets and `controls.run(controls.resolve_config({'extends': preset}), fps=60, build_geometry=True)` to inspect the real binary buffer and rows; no new simulation/tool path. Software checks: finite landmarks/5×4 hand points, consistent player IDs, valid capsule offsets and float32 records, timestamps and ball/HUD/CoM matching raw snapshots to their existing rounding precision (ball position 0.00005 m, velocity/spin 0.0005 SI, HUD position 0.0005 m). Reused the existing boot fit (centred endpoints, SVD, determinant +1) on both parts of each boot; checked orthonormality, coordinate conversion and fit residual. These are data integrity checks, not human-movement benchmarks.

| Existing preset | Raw rows / visual frames / players | What the valid frames show | Max all-interior joint position error at 60 / 120 fps* |
|---|---:|---|---:|
| `eng_sprint_30m` | 1200 / 300 / 2 | Running and two different builds (1.80 m/72 kg, 1.76 m/75 kg); all required points | 58.8 / 36.9 mm |
| `lone_cut90` | 384 / 96 / 1 | 90° cut, hip/shoulder landmarks tracked | 36.4 mm (midpoint only) / not measured |
| `slide_scissors` | 572 / 143 / 2 | Both players fall; spinning ball (10.26 rad/s), 33.85 km/h; one fractional tick | 49.4 / 26.9 mm |
| `bmk_keeper_dive_high_ibrahim` | 384 / 87 / 1 | Data valid until 1.438 s; 38 duplicate terminal rows, identical states, no continuing motion | 363.6 / 239.6 mm |
| `eng_driven_shot_keeper` | 576 / 49 / 2 | Shot (101.27 km/h, 56.34 rad/s), 1.92 m/86 kg keeper; stops at 0.813 s, 380 identical terminal repeats | 226.7 / 225.0 mm |

*Compared linearly interpolated named joint positions against the omitted actual source rows between the sandbox's selected frame times; same scene configuration, no physics alteration. This diagnoses data loss, not quality of a future Unreal bone-slerp implementation. First probe evaluated midpoints; follow-up checked **all** interior ticks for four scenes and both frame rates. Across the five clips, 1,167 player-frame snapshots and 2,334 hands had finite required geometry; all packet/rounding checks passed, the foot and toe fits at these heights reconstruct the endpoints to numerical precision (max reported 0.00000 mm), no degenerate hip/trunk axis, 18 limb bend planes nearly straight (sin(angle) < .01). Valid 60 Hz sample intervals actually ranged 12.5–20.83 ms due to tick selection; model source nominal 4.167 ms (240 Hz), shorter on a fractional event. The attempted `eng_finesse_shot_keeper` preset failed before export: `controls.py` calls `launch_shot` with `curled`, absent from `STRIKES`. Used the driven shot instead; did not fix behaviour.

**Consequences:** the existing packed stream is sufficient for a capsule replay but 60/120 fps downsampling is not bit-for-bit motion. The largest wrist jump in the high keeper scene is 481 mm across adjacent raw frames at 1.200–1.204 s; driven shot has 449 mm around 0.596 s. These are observed source-pose discontinuities, not an Unreal issue or an instruction to resume body physics. A renderer must not interpolate through terminal repeats, resets or these discontinuities or disguise them as valid continuous motion. Keep raw 240 Hz capture for the first replay; use actual timestamps, never the nominal fps grid. If duplicate rows are confirmed identical, keep one and stop at the actual terminal time; if same-time states differ, preserve event order and step to the committed state. For ordinary continuous intervals interpolate root/ball/anchors linearly (or validated velocity-aware interpolation), source rotations with normalized shortest-path slerp, enforce foot contact only where proven. Do not modify physical positions or guess missing ticks. 60 Hz is a **render rate**; select an export rate after compare tests rather than assuming 60 Hz sufficient. Use a fixed interpolation buffer for eventual live streaming; no prediction/extrapolation at unobserved events.

### What to do after Unreal is installed

1. Replay one recorded clip on a mannequin using the same source coordinates; compare joints, feet and marked ball at actual source samples with the existing capsule viewer; check left/right, height, orientation and reverse/turn, jump, collision boundaries. Validate both standing and falling, no visual collision authority.
2. Map a proportion-matched MetaHuman, compare contacts at rendered frames and demonstrate no foot slide/hand drift beyond the agreed tolerance from source pose. Resolve the known sandbox terminal/finesse issues and source discontinuities only when their respective development work permits; don't claim full uninterrupted match validation now.
3. Then measure one and 22 characters, rendering/retargeting overhead and capture cost separately, with headless capture disabled baseline. Optional capture must not be called in the standalone simulation. Current full capsule packet in the sprint is 8,112,000 bytes / 300 frames / two players (~13.5 kB/player/frame; linear 22×60 extrapolation ~17.8 MB/s). An illustrative semantic payload of 15 points, 5 root floats and 4 foot/toe transforms (7 floats each) is ~312 bytes/player/frame before metadata, ~0.41 MB/s at 60 Hz or ~1.65 MB/s at 240 Hz for 22 players; adding 40 finger points adds 480 bytes/player/frame. These are sizing estimates, not network/runtime measurements. No need to send dressed capsules, solver state or duplicate animation streams for every player in a live adapter. Only build one after a measured need. Full physical match authority and any Chaos comparison remain separate.

