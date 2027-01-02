# Sandbox Scientific Benchmarks & Discrepancy Report

Shared benchmark layer for the Football Physics Sandbox (`tools/viz/scientific_benchmarks.py`).
Both the agent CLI (`tools/viz/lab.py validate`) and Web Studio (`tools/viz/sandbox.py` / `studio.html`) read the same preset definitions, citations, protocols, and evaluation logic.
**No core physics, locomotion, or attribute code was modified.** All discrepancies below are recorded as evidence for future repairs.

## Evidence Tiers (136 total presets)

| Tier | Count | Meaning |
|---|---:|---|
| `validated` | 12 | Direct peer-reviewed protocol, matched population/anthropometry, verified measurement window, empirical range. |
| `estimate` | 4 | Literature-anchored protocol where free-arm/run-up synthesis or engine scalar mapping (`fitness`, `sprint_load`) is estimated. |
| `exploratory` | 120 | Existing mechanical, visual, and tactical presets preserved without pass/fail human targets. |

`protocol_verified` (experiment ran and produced every required measurement) is always reported separately from `all_in_range` (whether the current engine hits the empirical range).

## CLI Usage

```bash
py -3.12 tools/viz/lab.py list --tier validated
py -3.12 tools/viz/lab.py validate
py -3.12 tools/viz/lab.py validate --tier validated
py -3.12 tools/viz/lab.py validate bmk_accel_5m_loturco eng_505_agility
py -3.12 tools/viz/lab.py validate --suite playing_level_sprint
```

Stratified suites (`--suite`): `playing_level_sprint`, `anthropometry_height_mass`, `gait_style_invariance`, `surface_grip_braking`, `stamina_fatigue_resilience`.

## Audit Corrections Made to Sandbox Infrastructure

- **Sprint timing separation (`geometry.py`, `controls.py`):** Added `gate_splits_s` (clocked from `gate_offset_m` = 0.3 m B1 / 0.5 m B2) separate from `splits_s` (0.0 m first-movement radar start), plus best `flying_10m_kmh`.
- **505 Agility (`eng_505_agility`):** Replaced clock-triggered 23 km/h spawn reversal with a standing start 0.30 m behind start gate, a 15 m approach, 5 m-in / 5 m-out timing gate (`cod_505_s`), plant GCT (`plant_gct_ms`), and paired linear 10 m runner for COD deficit. The runner sprints at a target past the line, is told to turn at `action_x=28.25 m`, and the line is where its furthest foot lands (`turn_approach_m`, checked at 14.5–15.5 m). See [the 505 results](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/locomotion/START_BRAKE_AND_TURN.md#the-505-attacks-its-line); the 505 rows below are from the older stop-target approach.
- **Braking (`bmk_brake_15m_lin`, `geometry.py`):** Replaced instant 25.4 km/h spawn with 15 m sprint build-up to spatial brake line (`action_x=35.0 m`) and added radar window (`radar_decel_mps2`: 99% v_peak to `<2.52 km/h`).
- **Jumping, Balance, Push, Collision, Keeper (`geometry.py`, `controls.py`):** Added `com_rise_cm` / `flight_time_ms` / `takeoff_up_kmh`, `step_lift_latency_s` / `step_duration_s`, `peak_hand_push_n` + `fixed_anchor=True` (B4), `contact_duration_ms` (>100 N, Seminati), `steady_speed=True`, `keeper_plan_params` matching `match/physical.py`, and faithful `SCN` rating extraction (`lone_touch_*`, `lone_header_*`, `av_timid`/`av_brave`).

The [independent Phase 1A rerun](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/BRAKING_TURNING_ROOT_CAUSE.md#independent-phase-1a-verification) corrects the timing-gate and plant measurements below and records the suite-reporting repair. The snapshot preserves the original values for comparison.

## Benchmark Results Snapshot (`Mainn` `be53e81`, connected body ON)

Speeds shown in km/h. Protocol checks ran on 2026-12-27 with `lab.py validate`.

| Preset (Tier) | Source & Population | Metric | Actual | Expected Range | Status |
|---|---|---|---:|---:|---|
| `bmk_accel_5m_loturco` (`validated`, B1) | Loturco 2019 (`10.1371/journal.pone.0216806`, n=49 pros); Lockie 2019 | Pro 5 m gate (0.3 m) | 1.193 s | 0.98–1.06 s | Above (+0.133 s slow) |
| | | Rec (50) 5 m gate | 1.371 s | 1.01–1.18 s | Above (+0.191 s slow) |
| `bmk_sprint_20m_reinhardt` (`validated`, B2) | Reinhardt 2019 (`10.1371/journal.pone.0217782`, n=34 pros, turf) | Pro 10 m gate (0.5 m) | 1.797 s | 1.67–1.78 s | Above (+0.017 s slow) |
| | | Pro 20 m gate (0.5 m) | 2.997 s | 2.93–3.06 s | **In range** |
| `bmk_sprint_30m_haugen` (`validated`) | Haugen 2014 (`10.1123/ijspp.2013-0121`, n=628 pros); Jiménez-Reyes 2018 | Pro (65) 20 m first-move | 3.648 s | 3.30–3.52 s | Above (+0.128 s slow) |
| | | Pro (65) flying 10 m | 31.88 km/h | 30.8–32.8 km/h | **In range** |
| | | Elite (90) flying 10 m | 35.50 km/h | 33.5–36.2 km/h | **In range** |
| | | Pro sprint min GCT | 95.8 ms | 80–125 ms | **In range** |
| `bmk_brake_15m_lin` (`validated`, B3) | Lin 2025 (`10.1002/ejsc.70014`, n=32); Harper 2022/2025 | Radar decel | 3.78 m/s² | 4.63–5.57 m/s² | Below (-0.85 m/s²) |
| | | 15 m entry speed | 27.49 km/h | 23.0–28.0 km/h | **In range** |
| | | Braking distance | 10.01 m | 3.6–6.2 m | Above (+3.81 m) |
| `eng_505_agility` (`validated`) | Dos'Santos 2018 (`10.3390/sports6040174`); Lockie 2019; Asimakidis 2025 | 505 gate time | 3.795 s | 2.16–2.48 s | Above (+1.315 s slow) |
| | | COD deficit | 1.907 s | 0.35–0.58 s | Above (+1.327 s slow) |
| | | Plant GCT | 816.6 ms | 370–560 ms | Above (+256.6 ms) |
| `bmk_cut_angles_dossantos` (`validated`) | Dos'Santos 2018/2021 (`10.1080/02640414.2021.1948258`); Schreurs 2017 | 45° cut min speed | 22.58 km/h | 13.5–22.5 km/h | Above (+0.08 km/h) |
| | | 90° cut min speed | 16.68 km/h | 8.5–16.5 km/h | Above (+0.18 km/h) |
| | | 45°–90° speed advantage | 5.90 km/h | 1.5–10.0 km/h | **In range** |
| `bmk_turn180_onspot_khobkhun` (`validated`, B5) | Khobkhun 2023 (healthy adults, rating 30) | Steps (+170° left) | 4 steps | 2–4 steps | **In range** (left first) |
| `bmk_balance_lateral_step` (`validated`, B6) | PMC7815571; Borrelli 2020 (`10.1016/j.jbiomech.2020.110161`) | Foot-off / step swing | 0.133 / 0.321 s | 0.10–0.18 / 0.22–0.34 s | **In range** |
| `bmk_push_fixed_halim` (`validated`, B4) | Halim 2022 (n=24 young men, fixed handle) | Peak hand push | 271.6 N | 233–291 N | **In range** |
| `bmk_collision_tackle_seminati` (`validated`) | Seminati 2017 (`10.1080/14763141.2016.1194453`, n=15, 50 kg @ 13.46 km/h) | Peak force / impulse | 2646 N / 189.6 N·s | 1800–3580 / 135–210 | **In range** |
| | | Contact duration (>100 N) | 262.5 ms | 85–135 ms | Above (+127.5 ms) |
| `bmk_cmj_standing_haugen` (`estimate`) | Haugen 2014 (n=411 pros) + Asimakidis 2024 (+6.7 cm free arm) | Pro (65) / Elite (85) rise | 56.85 / 69.98 cm | 41.5–50.0 / 49.5–58.0 cm | Above (+6.85 / +11.98 cm) |
| `bmk_jump_runup_header` (`estimate`) | PLoS One 2025 (`10.1371/journal.pone.0336672`, n=10 pros) | Run-up 15 km/h rise | 28.40 cm | 41.0–58.0 cm | Below (-12.60 cm) |
| | | Run-up − standing gain | -28.45 cm | +2.0 to +12.0 cm | Below (inverted!) |
| `bmk_keeper_dive_high_ibrahim` (`validated`, B7) | Ibrahim 2019 (`10.1080/02640414.2018.1499413`, n=10 keepers) | Dive/jump launched? | `False` | `True` | **Protocol/planner finding** |
| `bmk_keeper_dive_low_ibrahim` (`validated`, B8) | Ibrahim 2019 (same n=10 keepers) | Sideways / upward take-off | 18.27 / 9.05 km/h | 14.04–16.56 / 0.0–1.80 km/h | Above (+1.71 / +7.25 km/h) |
| `bmk_fatigue_sprint_rampinini` (`estimate`) | Rampinini 2011 (`10.1249/MSS.0b013e31821e9c5c`); Krustrup 2006 | 30 m time / speed drop | +20.78% / -19.85% | 2.0–8.5% | Above (too severe) |
| `bmk_fatigue_jump_brownstein` (`estimate`) | Brownstein 2017 (`10.3389/fphys.2017.00831`); Silva 2018 | CMJ CoM rise drop | 18.72% | 4.0–14.0% | Above (+4.72%) |

## Key Engine Discrepancies (Evidence for Future Repairs)

1. **Connected-body 0–5 m start latency (`B1`, `bmk_sprint_30m_haugen`):** Flying 10 m top speed matches Haugen 2014 closely across all playing levels (50: 28.93 km/h, 60: 30.97 km/h, 65: 31.88 km/h, 90: 35.51 km/h), and `gait_style_invariance` shows <0.15 km/h spread across styles at fixed ratings. However, standing-start 0–5 m is 0.13–0.19 s slow and 20 m first-movement is 0.13–0.28 s slow across every level.
2. **Braking & 180° agility deficit (`B3`, `eng_505_agility`):** Radar deceleration is 3.78 m/s² vs 4.63–5.57 m/s² (10.01 m stop distance vs 3.6–6.2 m). On the 505 shuttle, 180° turnaround takes 3.795 s (COD deficit 1.907 s vs 0.35–0.58 s; plant GCT 816.6 ms vs 370–560 ms). Surface grip sweep confirms dry (3.78 m/s²) and wet (3.80 m/s²) barely differ until heavy mud (3.49 m/s²).
3. **Jump height & running-jump inversion (`bmk_cmj_standing_haugen`, `bmk_jump_runup_header`):** Standing CMJ overshoots pro free-arm estimates by +7 to +12 cm, while a controlled 15 km/h single-foot run-up jump drops sharply to 28.40 cm (**-28.45 cm below standing**, opposite of PLoS One 2025's +7 cm gain).
4. **Goalkeeper planner divergence with gait attached (`B7`, `B8`):** With `CONNECTED_LEG_GEOMETRY=True`, `plan_keeper` chooses a non-jumping running hand reach for B7 high ball (vs a jump without gait in `test_keeper.py`). On B8 low ball, upward take-off is 5× too high (9.05 vs 1.30 km/h) and sideways speed is 1.7 km/h above the upper bound.
5. **Fatigue severity (`bmk_fatigue_sprint_rampinini`, `bmk_fatigue_jump_brownstein`):** At `fitness=42, sprint_load=36`, sprint speed drops 19.85% (30 m time +20.78%) vs real post-match/intense-spell drops of 2.8–3.6% (up to ~8% under extreme RSA acidosis). Even `stamina=90` still loses 12.0% peak speed (31.89 → 28.05 km/h).
6. **Multi-capsule collision duration (`bmk_collision_tackle_seminati`):** Peak force (2646 N) and impulse (189.6 N·s) match Seminati 2017, but articulated two-body secondary contacts extend >100 N duration to 262.5 ms vs 85–135 ms for a rigid bag.
