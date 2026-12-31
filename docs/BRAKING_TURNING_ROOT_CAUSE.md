# Braking, Turning, and Plant-GCT Root-Cause Investigation

Baseline: `origin/Mainn` at `35e27bc` (includes PR #71 and PR #72), connected body geometry enabled.
Scope: read-only investigation of the braking, turning, and plant-GCT discrepancies recorded in [SANDBOX_BENCHMARKS.md](SANDBOX_BENCHMARKS.md). **No core physics, locomotion, or preset code was modified.**

> The 505 approach is corrected since; its figures here come from the old stop-target approach. See [the 505 attacks its line](history/locomotion/START_BRAKE_AND_TURN.md#the-505-attacks-its-line).

## Executive Summary

| Discrepancy | Benchmark | Actual vs Expected | Primary Root Cause Category | Secondary Causes |
|---|---|---|---|---|
| Excessive braking distance | `bmk_brake_15m_lin` (B3) | `10.01 m` vs `3.6–6.2 m`; radar decel `3.78 m/s²` vs `4.63–5.57 m/s²` | **Movement control** (`STOPS = 0.4` cap) + **Force/torque production** (`leg_gives` strength scaling) | Airborne/stride-start lag (~2.65 m lost over first 0.35 s after trigger) |
| Slow direction changes | `eng_505_agility` (505) | `3.795 s` vs `2.16–2.48 s`; COD deficit `1.907 s` vs `0.35–0.58 s` | **Experimental implementation** (`target_x=35.3` pre-stop creep) + **Movement control** (`turned_over` `HIP_ROTATION` clamp) | Same `STOPS = 0.4` / `leg_gives` decel cap when approaching at speed |
| Prolonged plant GCT | `eng_505_agility` (505) | `816.6 ms` vs `370–560 ms` | **Experimental implementation** (quiet-standing creep caused by `target_x=35.3`) | Discontinuous phase sensitivity in `geometry.py` (`t_turn ± 0.15 s` window) |
| Cut-angle min speeds slightly high | `bmk_cut_angles_dossantos` | 45° `22.58` vs `13.5–22.5 km/h`; 90° `16.68` vs `8.5–16.5 km/h` | **Movement control** (`turned_over` caps yaw at `~194.4 deg/s`) | Weak deceleration during pre-cut step |

Traction (`pitch_grip` on dry/wet turf) and `balance` are **not** the primary causes of any of these discrepancies.

## Evidence: Controlled Experiments

All runs executed on `origin/Mainn` (`35e27bc`) with `tools/viz/controls.py` (`fps=30`, `build_geometry=False`). Speeds in km/h.

### 1. Braking (`bmk_brake_15m_lin`, B3)

| Variant | Entry (km/h) | Distance (m) | Time (s) | Mean decel (m/s²) | Radar decel (m/s²) |
|---|---:|---:|---:|---:|---:|
| `baseline` (`grip=0.97`, `strength=50`) | 27.49 | **10.01** | 2.108 | 3.55 | **3.78** |
| `env.pitch_grip=1.30` | 27.53 | 10.17 | 2.125 | 3.53 | 3.87 |
| `env.pitch_grip=0.70` | 27.52 | 10.24 | 2.117 | 3.54 | 3.81 |
| `env.pitch_grip=0.50` | 27.51 | 13.08 | 2.642 | 2.78 | 3.37 |
| `env.pitch_grip=0.35` | 25.65 | 10.75 | 2.100 | 2.25 | `None` |
| **`ratings.strength=99`** | 27.48 | **8.25** | 1.829 | **4.09** | **4.49** |
| `ratings.balance=99` | 27.51 | 10.06 | 2.113 | 3.54 | 3.83 |
| `ratings.agility=99` | 27.48 | 10.01 | 2.104 | 3.55 | 3.78 |
| `engine.capacity.brake=15.0` | 27.49 | 9.62 | 2.104 | 3.55 | 3.83 |
| `engine.capacity.brake=3.0` | 27.49 | 12.16 | 2.513 | 2.52 | `None` |
| `engine.capacity.brake=20,lat=20` | 27.61 | 9.37 | 1.942 | 3.87 | 4.45 |

**Key trace facts (`bmk_brake_15m_lin`, trigger `t=3.492 s`, `x=34.90 m`, `27.49 km/h`):**
- Instantaneous planted deceleration already reaches **-5.67, -6.17, and -5.87 m/s²**.
- However, from `t=3.54 s` (`x=35.28 m`) to `t=3.84 s` (`x=37.55 m`), speed stays at `26.94–27.49 km/h` (**2.65 m lost** across airborne flight + initial stance before strong braking develops).
- `grip` from `0.70` to `1.30` moves radar decel by only `0.06 m/s²`; `balance` and `agility` have `0.00–0.05 m/s²` effect.
- Raising `capacity.brake` to `15 m/s²` moves radar decel by only `+0.05 m/s²` because `limits.stops = min(STOPS, trusts) * GRAVITY = 3.924 m/s²` overrides it in `stepping.cpp`.
- Raising `strength` from `50` to `99` raises radar decel from `3.78` to `4.49 m/s²` and cuts stopping distance from `10.01 m` to `8.25 m` (`-1.76 m`), showing `leg_gives` torque capacity is the other active ceiling.

### 2. 505 Agility Shuttle (`eng_505_agility`)

| Variant | 505 gate (s) | Plant GCT (ms) | Min speed (km/h) | Turn completion (s) |
|---|---:|---:|---:|---:|
| `baseline` | **3.795** | **816.6** | 0.07 | 0.612 |
| `env.pitch_grip=1.30` | 3.849 | **320.8** | 0.75 | 0.638 |
| `ratings.strength=99` | 4.199 | **300.0** | 0.55 | 0.933 |
| `ratings.balance=99` | 3.784 | 800.0 | 0.08 | 0.617 |
| `ratings.agility=99` | 3.824 | **295.8** | 0.62 | 0.625 |
| `engine.capacity.brake=15.0` | 4.087 | **300.0** | 0.45 | 0.904 |
| `engine.capacity.lateral_accel=15.0` | **3.483** | 583.3 | 0.09 | 0.529 |
| `engine.capacity.turn_rate=20.0` | 3.794 | 816.6 | 0.07 | 0.612 |
| `str99+brk15+lat15` | 3.726 | 766.7 | 0.06 | 0.604 |
| *Probe: `target_x=55.0` (no pre-stop)* | `None` | **275.0** | 10.68 | 2.538 |

**Key trace facts (`eng_505_agility` baseline):**
- Gate-in (`x=30.31 m`): `t=2.558 s`, `21.93 km/h` (already decelerating — `target_x=35.3` is a full-stop target!).
- Peak (`x=35.18 m`, `0.12 m` short of line): `t=4.479 s`, `0.07 km/h` (`approach_in -> peak = 1.921 s`).
- The `Turn` trigger fires at `t=4.36 s` (`x=35.16 m`) when speed has already dropped to `0.36 m/s` (`1.3 km/h`).
- Gate-out (`x=30.28 m`): `t=6.354 s`, `22.72 km/h` (`peak -> exit = 1.875 s`).
- Raising `strength=99` or `brake=15` makes the 505 time **worse** (`4.199 s` / `4.087 s`) because stronger deceleration makes the runner creep even more slowly to `x=35.15 m`.
- Raising `capacity.turn_rate=20.0` changes 505 time by only `0.001 s` (`3.795 -> 3.794 s`) because `turned_over()` ignores `capacity.turn_rate` and clamps rotation to `HIP_ROTATION` (`45°`) per stance step.
- Removing the artificial pre-stop (`target_x=55.0`) causes the runner to enter `x=30.3 m` at `28.06 km/h`, **overshoot the turn line by `10.02 m`** (`peak_x=45.32 m`), sweep a wide arc (`min_spd=10.68 km/h`, `turn_s=2.538 s`), and immediately drops `plant_gct_ms` to **`275.0 ms`**.
- The discontinuous jump in `plant_gct_ms` (`816.6 ms` ↔ `295.8 ms` on tiny parameter tweaks) confirms the prolonged GCT is a quiet-standing creep / foot-pivot artefact from approaching `0.02 m/s`, not an explosive 180° braking plant.

### 3. Cut Angles (`bmk_cut_angles_dossantos`)

- 45° cut (A): `min_speed = 22.58 km/h` (97.8% retention), `turn_completion = 0.871 s`, `peak_facing_rate = 194.4 deg/s`, `peak_vel_turn_rate = 210.5 deg/s`.
- 90° cut (B): `min_speed = 16.68 km/h` (72.2% retention), `turn_completion = 1.450 s`, `peak_facing_rate = 194.3 deg/s`, `peak_vel_turn_rate = 249.0 deg/s`.

### 4. Suite Reporting Bug Found (`surface_grip_braking`)

`py -3.12 tools/viz/lab.py validate --suite surface_grip_braking` reports `a.braking.radar_decel_mps2: null` for all 3 cases (`dry_grass_097`, `wet_slick_072`, `heavy_mud_058`) because `cmd_validate` uses the default `HEADLINE` metric filter, which excludes `*.radar_decel_mps2`.

## Affected Code Locations

1. `native/constants.hpp:40` — `constexpr double STOPS = 0.4;`
2. `native/movement/player.cpp:103` — `limits.stops = std::min(STOPS, trusts)*GRAVITY;` (`3.924 m/s²` hard planning ceiling).
3. `native/movement/stepping.cpp:101` — `if (given(l.stops) && l.stops < l.brake) speed = std::min(speed, held(l.stops, passing > 0 ? dt/2 : STEP_TIME));` (throttles commanded speed even when `capacity.brake` is much higher).
4. `native/movement/footing.cpp:22` & `native/body/gait.cpp:35-65` — `gives()` / `leg_gives()` (`LEGS[] = {0.4, 0.8}`, `STRETCHED = 1.3`, `JOINT_HOLD[]`) limit braking torque as a function of `strength` (at rating 50, even without `STOPS`, max decel stays below `4.63 m/s²`).
5. `native/body/landing.cpp:99-111` — `turned_over()` clamps facing change per tick to `HIP_ROTATION` (`45°`) over remaining stance time, capping turning rate around `~194 deg/s` regardless of `capacity.turn_rate`.
6. `tools/viz/controls.py` (`eng_505_agility` preset) — Player A's initial `target_x=35.3` is a full-stop target coinciding with `action_x=35.3`, forcing a 5 m pre-stop creep down to `0.36 m/s` before the `Turn` command fires.
7. `tools/viz/geometry.py:876-882` — `plant_gct_ms` takes `max` of any foot contact overlapping `t_turn ± 0.15 s`, amplifying quiet-standing foot-pivot durations discontinuities (`816.6 ms` vs `295.8 ms`).
8. `tools/viz/lab.py` (`cmd_validate` suite branch) — suite checks are evaluated against `HEADLINE` metrics instead of including each suite case's required metric keys (causes `radar_decel_mps2: null`).

## Smallest Necessary Repairs (for Codex / follow-up PRs)

1. **Sandbox / benchmark tooling (non-physics, safe immediately):**
   - Fix `cmd_validate --suite` in `tools/viz/lab.py` to include the suite's checked metric keys so `surface_grip_braking` reports real `radar_decel_mps2` values.
   - Update `eng_505_agility` only *after* braking is repaired so Player A does not creep to a full stop at `target_x=35.3` before the turn line (using an approach target past the line and triggering braking/redirect at the intended penultimate step — otherwise current braking overshoots by 10 m).
2. **Phase 1A locomotion (Codex scope — do not duplicate):**
   - Calibrate `STOPS` (`native/constants.hpp:40`) and the `STEP_TIME` lookahead in `stepping.cpp:101` together with `leg_gives` eccentric braking capacity (`LEGS`, `STRETCHED`, `JOINT_HOLD`) against Lin 2025 (`4.63–5.57 m/s²`, `3.6–6.2 m` stop from `~25–27 km/h`).
   - Review `turned_over()` (`native/body/landing.cpp:99`) so intentional rapid 45°–180° cuts are not artificially bottlenecked to `~194 deg/s` during plant-and-redirect steps.
   - Re-measure `eng_505_agility` `plant_gct_ms` after fixing braking + pre-stop trigger, and confirm whether the prolonged GCT disappears completely once the runner attacks the line at realistic speed.

## Independent Phase 1A verification

The sandbox rerun on the original `35e27bc` engine reproduced the B3
stop at 27.49 km/h, 10.01 m and 3.78 m/s². A strength-only probe at 99
gave 8.25 m and 4.49 m/s². Raising grip to 1.30 gave 10.17 m and
3.87 m/s². Reducing grip to 0.50 gave 13.08 m and 3.37 m/s².
Requesting 15 m/s² braking gave 9.62 m and 3.83 m/s².

A scratch C++ build disconnected only the live movement assignment
to `limits.stops`. Its B3 telemetry matched baseline byte for byte
at the reported precision, including the radar window. The same
build changed the 505 diagnostic gate time from 3.795 to 4.638 s,
confirming the planner ablation took effect. The `STOPS` branch
limits planned arrival speed. It does not impose a 3.924 m/s² ceiling
on actual deceleration. Its direct contribution to the B3 deficit
was not reproduced in this protocol. Strength remains a verified
sensitivity, alongside the measured delay in building braking force.

The 505 runner entered the timing gate at 21.93 km/h and reversed
near x=35.18 m. With a far approach target and the same late trigger,
it entered at 28.06 km/h and overshot the intended line by 10.02 m.
Neither trace establishes a valid 505 comparison. Raising requested
turn rate to 20 rad/s changed the diagnostic time by only 1 ms but
changed the measured peak facing rate from 372.0 to 451.5 deg/s. The
45°/90° cut traces reproduced about 194 deg/s. That plateau is
specific to those contacts. `turned_over` computes available hip
rotation over remaining support time, which is distinct from a
universal facing-rate cap.

The sandbox now reports suite-required measurements even with a
display filter. The dry, wet and mud radar values are 3.78, 3.80 and
3.49 m/s². For gated sprints, forward displacement along the lane
drives the crossings, so lateral or return travel cannot trigger an
unreached beam. B1 pro 5 m then measures 1.186 s, and B2 10/20 m
measure 1.792/2.992 s against the original ranges.

The 505 plant measurement now selects the forward foot actually
supporting the turnaround, with a recorded touchdown and lift. The
original scene gives 566.6 ms without any change to the trajectory.
Its 3.795 s gate and 1.914 s COD deficit remain diagnostics. The old
preset still targets a stop at the line and is marked protocol
unverified. A preplanned line attack with a separately measured
timing gate and a valid plant can be evaluated after acceleration is
validated. This pass changes benchmark tooling only.
