"""Shared scientific benchmark library for the Football Physics Sandbox.

Single source of truth for CLI (`tools/viz/lab.py`) and Web Studio (`tools/viz/sandbox.py`),
linking sandbox presets to peer-reviewed sports science protocols, comparable populations,
stratified variations (playing level, height/mass, gait style, surface, fatigue), and
empirical acceptance ranges without modifying engine physics.

Evidence tiers:
- ``validated``: Direct peer-reviewed protocol, matched population anthropometry/ratings,
  verified measurement definition, and empirical performance range.
- ``estimate``: Protocol anchored in peer-reviewed studies where rating extrapolation,
  multi-study synthesis (e.g. free-arm + run-up jump gain), or engine state mapping
  (e.g. scalar match fitness / sprint load) involves an explicit estimate.
- ``exploratory``: Visual, mechanical, or tactical scenario with no pass/fail human range.
"""
from __future__ import annotations

import math

TIER_LABELS = {
    'validated': 'Validated Benchmark (peer-reviewed protocol & matched population)',
    'estimate': 'Estimated Benchmark (literature-anchored synthesis / extrapolated scale)',
    'exploratory': 'Exploratory / Mechanical Demo (unrestricted experimentation)',
}


def uniform_ratings(base: int = 65, **overrides: int) -> dict[str, int]:
    keys = (
        'pace', 'acceleration', 'agility', 'balance', 'strength', 'stamina',
        'jumping_reach', 'shot_power', 'first_touch', 'dribbling', 'passing',
        'finish', 'technique', 'heading', 'defend', 'anticipation', 'decision',
        'composure', 'bravery', 'aggression', 'gk_reflexes', 'gk_diving',
        'gk_handling', 'gk_positioning', 'gk_kicking',
    )
    out = {k: int(base) for k in keys}
    out.update({k: int(v) for k, v in overrides.items()})
    return out


def _bench_preset(
    pid: str,
    category: str,
    title: str,
    description: str,
    camera_yaw: float,
    tier: str,
    overrides: dict,
    benchmark: dict,
) -> dict:
    return {
        'id': pid,
        'category': category,
        'title': title,
        'description': description,
        'source': 'benchmark',
        'tier': tier,
        'camera_yaw': float(camera_yaw),
        'overrides': overrides,
        'benchmark': benchmark,
    }


BENCHMARK_PRESETS: list[dict] = [
    # 1. Acceleration 0-5 m timing-gate start (B1 — Loturco et al. 2019)
    _bench_preset(
        'bmk_accel_5m_loturco',
        'Running and acceleration',
        'Benchmark B1: 5 m Gate Acceleration (Loturco 2019)',
        'Standing start 0.3 m behind first timing gate; compares average pro (A, rating 65) vs recreational adult (B, rating 50, Lockie 2019).',
        -90,
        'validated',
        {
            'player_count': 2,
            'duration_s': 2.8,
            'ball_enabled': False,
            'gate_offset_m': 0.3,
            'players': {
                'a': {
                    'archetype': 'Custom',
                    'height_cm': 178,
                    'weight_kg': 75.4,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(65, strength=75),
                    'x': 20.0, 'y': 33.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': True, 'target_x': 55.0, 'target_y': 33.0,
                },
                'b': {
                    'archetype': 'Custom',
                    'height_cm': 178,
                    'weight_kg': 76.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(50),
                    'x': 20.0, 'y': 35.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': True, 'target_x': 55.0, 'target_y': 35.0,
                },
            },
        },
        {
            'standard_id': 'B1',
            'domains': ['acceleration', 'sprinting'],
            'citation': 'Loturco et al. (2019) PLoS One 14(5):e0216806; Lockie et al. (2019) Sports 7(2):45; Altmann et al. (2015)',
            'doi': '10.1371/journal.pone.0216806',
            'source_access': 'original_paper',
            'population': 'A: 49 male pro footballers (24.3±4.2 y, 177.9±6.4 cm, 75.4±5.4 kg); B: recreationally trained men / sports students (rating 50)',
            'protocol': 'Standing start 0.30 m behind first timing gate; 5 m split timed from x0+0.30 m to x0+5.30 m.',
            'protocol_notes': 'Gate crossing measured at body centre X-plane; real single-beam gates are broken by leaning torso (~0.15-0.25 m ahead of CoM).',
            'limitations': 'Indoor track in Loturco 2019 vs model dry turf (grip 0.97); B1 retains strength=75 from TESTING_STANDARD.md.',
            'checks': [
                {
                    'id': 'pro_5m_gate_s',
                    'label': 'Pro 5 m gate split (0.3 m start)',
                    'metric': 'a.gate_splits_s.5m',
                    'range': [0.98, 1.06],
                    'central': 1.03,
                    'unit': 's',
                    'direction': 'lower_better',
                },
                {
                    'id': 'rec_5m_gate_s',
                    'label': 'Recreational 5 m gate split (0.3 m start)',
                    'metric': 'b.gate_splits_s.5m',
                    'range': [1.01, 1.18],
                    'central': 1.09,
                    'unit': 's',
                    'direction': 'lower_better',
                },
            ],
            'invariants': [
                {'id': 'no_fall', 'label': 'Sprinter stays upright', 'metric': 'a.forces.fell', 'equals': False},
            ],
        },
    ),

    # 2. Acceleration & 10/20 m timing-gate sprint (B2 — Reinhardt et al. 2019)
    _bench_preset(
        'bmk_sprint_20m_reinhardt',
        'Running and acceleration',
        'Benchmark B2: 10 m & 20 m Turf Gate Sprint (Reinhardt 2019)',
        'Standing start 0.5 m behind first single-beam timing gate on turf for male club professionals (180 cm, 74 kg).',
        -90,
        'validated',
        {
            'player_count': 1,
            'duration_s': 4.4,
            'ball_enabled': False,
            'gate_offset_m': 0.5,
            'players': {
                'a': {
                    'archetype': 'Custom',
                    'height_cm': 180,
                    'weight_kg': 74.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(65, strength=75),
                    'x': 20.0, 'y': 34.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': True, 'target_x': 60.0, 'target_y': 34.0,
                },
            },
        },
        {
            'standard_id': 'B2',
            'domains': ['acceleration', 'sprinting'],
            'citation': 'Reinhardt et al. (2019) PLoS One 14(5):e0217782',
            'doi': '10.1371/journal.pone.0217782',
            'source_access': 'original_paper',
            'population': '34 German male club professionals (20±4 y, 180 cm, 74 kg) on artificial turf',
            'protocol': 'Standing start 0.50 m behind first single-beam timing gate; 10 m and 20 m splits from x0+0.50 m.',
            'protocol_notes': 'Never mix 0.5 m timing-gate splits with 0.0 m first-movement radar times (differ by ~0.39-0.52 s).',
            'limitations': 'Single-beam height error ±0.03 s; artificial turf vs model dry grass.',
            'checks': [
                {
                    'id': 'pro_10m_gate_s',
                    'label': 'Pro 10 m gate split (0.5 m start)',
                    'metric': 'a.gate_splits_s.10m',
                    'range': [1.67, 1.78],
                    'central': 1.75,
                    'unit': 's',
                    'direction': 'lower_better',
                },
                {
                    'id': 'pro_20m_gate_s',
                    'label': 'Pro 20 m gate split (0.5 m start)',
                    'metric': 'a.gate_splits_s.20m',
                    'range': [2.93, 3.06],
                    'central': 3.03,
                    'unit': 's',
                    'direction': 'lower_better',
                },
            ],
            'invariants': [
                {'id': 'no_fall', 'label': 'Sprinter stays upright', 'metric': 'a.forces.fell', 'equals': False},
            ],
        },
    ),

    # 3. 35 m First-Movement & Flying 10 m Top-Speed Sprint (Jiménez-Reyes 2018 & Haugen 2014)
    _bench_preset(
        'bmk_sprint_30m_haugen',
        'Running and acceleration',
        'Benchmark: 35 m First-Movement & Flying 10 m Speed (Haugen 2014 / Jiménez-Reyes 2018)',
        'First-movement 20 m time (0.0 m start) and best flying 10 m speed over 35 m: Average Pro (A, 65) vs Elite Pro (B, 90).',
        -90,
        'validated',
        {
            'player_count': 2,
            'duration_s': 5.6,
            'ball_enabled': False,
            'gate_offset_m': 0.0,
            'players': {
                'a': {
                    'archetype': 'Custom',
                    'height_cm': 180,
                    'weight_kg': 76.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(65),
                    'x': 15.0, 'y': 33.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': True, 'target_x': 65.0, 'target_y': 33.0,
                },
                'b': {
                    'archetype': 'Custom',
                    'height_cm': 180,
                    'weight_kg': 75.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(90),
                    'x': 15.0, 'y': 35.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': True, 'target_x': 65.0, 'target_y': 35.0,
                },
            },
        },
        {
            'standard_id': None,
            'domains': ['sprinting', 'acceleration'],
            'citation': 'Haugen et al. (2014) IJSPP 9(2):332-341 (n=628 pros); Jiménez-Reyes et al. (2018) PeerJ 6:e5937 (n=333 men); Weyand et al. (2000)',
            'doi': '10.1123/ijspp.2013-0121',
            'source_access': 'original_tables',
            'population': 'Norwegian male pros (n=628, 50th pct 31.7 km/h, 90th-99th 33.5-35.0 km/h flying 10 m) & male pros first-movement 20 m (3.42±0.10 s)',
            'protocol': 'Maximal 35 m sprint from standing rest; 20 m clocked from first movement (t=0, Samozino radar start) and best flying 10 m average speed.',
            'protocol_notes': 'Separates best 10 m average speed (Haugen 2014) from instantaneous tracked peak speed (Serie A / EPL ~1.0-1.5 km/h higher).',
            'limitations': 'Elite first-movement 20 m at rating 90-99 has ~0.10-0.15 s literature uncertainty (TESTING_STANDARD.md).',
            'checks': [
                {
                    'id': 'pro65_20m_first_move_s',
                    'label': 'Pro (65) 20 m from first movement',
                    'metric': 'a.splits_s.20m',
                    'range': [3.30, 3.52],
                    'central': 3.42,
                    'unit': 's',
                    'direction': 'lower_better',
                },
                {
                    'id': 'pro65_flying_10m_kmh',
                    'label': 'Pro (65) best flying 10 m speed (25th-75th pct)',
                    'metric': 'a.flying_10m_kmh',
                    'range': [30.8, 32.8],
                    'central': 31.7,
                    'unit': 'km/h',
                    'direction': 'higher_better',
                },
                {
                    'id': 'elite90_flying_10m_kmh',
                    'label': 'Elite Pro (90) best flying 10 m speed',
                    'metric': 'b.flying_10m_kmh',
                    'range': [33.5, 36.2],
                    'central': 34.6,
                    'unit': 'km/h',
                    'direction': 'higher_better',
                },
                {
                    'id': 'pro_sprint_gct_ms',
                    'label': 'Pro sprint ground contact time',
                    'metric': 'a.stride.min_gct_ms',
                    'range': [80.0, 125.0],
                    'central': 105.0,
                    'unit': 'ms',
                    'direction': 'target_band',
                },
            ],
            'invariants': [
                {'id': 'no_fall', 'label': 'Both sprinters stay upright', 'metric': 'a.forces.fell', 'equals': False},
            ],
        },
    ),

    # 4. Maximal Horizontal Braking after 15 m Sprint (B3 — Lin et al. 2025 / Harper et al. 2022-2025)
    _bench_preset(
        'bmk_brake_15m_lin',
        'Braking and turning',
        'Benchmark B3: 15 m Sprint-to-Stop Horizontal Deceleration (Lin 2025 / Harper ADA)',
        'Maximal 15 m sprint from standing rest followed by maximal horizontal braking at X=35 m (radar 99% v_max to <2.52 km/h window).',
        -90,
        'validated',
        {
            'player_count': 1,
            'duration_s': 6.0,
            'ball_enabled': False,
            'players': {
                'a': {
                    'archetype': 'Custom',
                    'height_cm': 180,
                    'weight_kg': 71.3,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(50),
                    'x': 20.0, 'y': 34.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': True, 'target_x': 55.0, 'target_y': 34.0,
                    'action': 'Brake',
                    'action_x': 35.0,
                    'action_time': 0.0,
                },
            },
        },
        {
            'standard_id': 'B3',
            'domains': ['braking'],
            'citation': 'Lin et al. (2025) Eur J Sport Sci 25:e70014; Harper et al. (2022) Sports Med 52:2489 (PMC9474351); Harper et al. (2025) Sports Med 56:1-22 (PMC12913331)',
            'doi': '10.1002/ejsc.70014',
            'source_access': 'original_paper',
            'population': '32 male team-sport players (21.85±0.33 y, 180±11 cm, 71.28±1.39 kg; competitive standard unstated -> rating 50 provisional)',
            'protocol': 'Accelerate maximally over 15 m (x=20->35 m, ~25.4 km/h entry) then brake maximally to full stop; radar window 99% v_peak to <0.70 m/s (2.52 km/h).',
            'protocol_notes': 'Reproduces full 15 m acceleration build-up before spatial braking line x=35 m rather than spawning instantaneously at 25.4 km/h.',
            'limitations': 'Competitive level not stated in Lin 2025 (rated 50 per B3); Harper university/academy samples measure 4.33-4.45±0.62 m/s² after 20 m sprint.',
            'checks': [
                {
                    'id': 'b3_radar_decel_mps2',
                    'label': 'Mean horizontal deceleration (radar window)',
                    'metric': 'a.braking.radar_decel_mps2',
                    'range': [4.63, 5.57],
                    'central': 4.87,
                    'unit': 'm/s²',
                    'direction': 'higher_better',
                },
                {
                    'id': 'b3_entry_speed_kmh',
                    'label': '15 m approach speed at brake line',
                    'metric': 'a.braking.entry_speed_kmh',
                    'range': [23.0, 28.0],
                    'central': 25.38,
                    'unit': 'km/h',
                    'direction': 'target_band',
                },
                {
                    'id': 'b3_brake_dist_m',
                    'label': 'Stopping distance from 15 m sprint',
                    'metric': 'a.braking.braking_distance_m',
                    'range': [3.6, 6.2],
                    'central': 5.1,
                    'unit': 'm',
                    'direction': 'lower_better',
                },
            ],
            'invariants': [
                {'id': 'came_to_stop', 'label': 'Player came to a full stop', 'metric': 'a.braking.stopped', 'equals': True},
                {'id': 'no_fall', 'label': 'Braking completed without falling', 'metric': 'a.forces.fell', 'equals': False},
            ],
        },
    ),

    # 5. Angled Cutting 45° vs 90° Angle-Velocity Trade-Off (Dos'Santos et al. 2018/2021 & Schreurs et al. 2017)
    _bench_preset(
        'bmk_cut_angles_dossantos',
        'Braking and turning',
        'Benchmark: 45° vs 90° Cut Angle-Velocity Trade-Off (Dos\'Santos 2018/2021)',
        'Matched professionals approach from standing over 5 m and execute a 45° side-step cut (A) vs 90° cut (B) at spatial line X=25 m.',
        -65,
        'validated',
        {
            'player_count': 2,
            'duration_s': 3.6,
            'ball_enabled': False,
            'players': {
                'a': {
                    'archetype': 'Custom',
                    'height_cm': 179,
                    'weight_kg': 76.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(65),
                    'x': 20.0, 'y': 31.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': True, 'target_x': 42.0, 'target_y': 31.0,
                    'action': 'Turn', 'action_x': 25.0, 'action_time': 0.0, 'turn_deg': 45.0,
                },
                'b': {
                    'archetype': 'Custom',
                    'height_cm': 179,
                    'weight_kg': 76.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(65),
                    'x': 20.0, 'y': 36.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': True, 'target_x': 42.0, 'target_y': 36.0,
                    'action': 'Turn', 'action_x': 25.0, 'action_time': 0.0, 'turn_deg': 90.0,
                },
            },
        },
        {
            'standard_id': None,
            'domains': ['turning', 'agility', 'braking'],
            'citation': 'Dos\'Santos et al. (2018) Sports Med 48:2235-2253 (PMC6132493); Dos\'Santos et al. (2021) J Sports Sci 39:2203-2215; Schreurs et al. (2017) J Biomech 63:144-150',
            'doi': '10.1080/02640414.2021.1948258',
            'source_access': 'original_paper',
            'population': '27 male multidirectional athletes (Dos\'Santos 2021) & 13 male invasion-sport athletes (Schreurs 2017: 45° 16.9 km/h vs 90° 13.7 km/h)',
            'protocol': '5 m approach sprint to spatial cut gate (X=25 m), cutting 45° (A) vs 90° (B) and accelerating 5 m into new heading.',
            'protocol_notes': 'Spatial trigger at X=25 m ensures identical 5 m run-up distance; real pre-planned 90° cuts also decelerate slightly in penultimate step.',
            'limitations': 'Schreurs 2017 laboratory force-plate runway speeds (~13.7-16.9 km/h) reflect 5 m indoor approach and constrained 0.6 m plant zone.',
            'checks': [
                {
                    'id': 'cut45_min_speed_kmh',
                    'label': '45° cut minimum speed through turn',
                    'metric': 'a.turning.turn_min_speed_kmh',
                    'range': [13.5, 22.5],
                    'central': 16.9,
                    'unit': 'km/h',
                    'direction': 'target_band',
                },
                {
                    'id': 'cut90_min_speed_kmh',
                    'label': '90° cut minimum speed through turn',
                    'metric': 'b.turning.turn_min_speed_kmh',
                    'range': [8.5, 16.5],
                    'central': 13.7,
                    'unit': 'km/h',
                    'direction': 'target_band',
                },
                {
                    'id': 'angle_velocity_tradeoff_kmh',
                    'label': '45° vs 90° speed conservation advantage (A - B)',
                    'kind': 'diff',
                    'metric_a': 'a.turning.turn_min_speed_kmh',
                    'metric_b': 'b.turning.turn_min_speed_kmh',
                    'range': [1.5, 10.0],
                    'central': 3.2,
                    'unit': 'km/h',
                    'direction': 'higher_better',
                },
            ],
            'invariants': [
                {'id': 'no_fall_a', 'label': '45° cutter stays upright', 'metric': 'a.forces.fell', 'equals': False},
                {'id': 'no_fall_b', 'label': '90° cutter stays upright', 'metric': 'b.forces.fell', 'equals': False},
            ],
        },
    ),

    # 6. 180° On-Spot Turn Stepping Pattern (B5 — Khobkhun et al. 2023)
    _bench_preset(
        'bmk_turn180_onspot_khobkhun',
        'Braking and turning',
        'Benchmark B5: 180° On-Spot Turn Pattern (Khobkhun 2023)',
        'Standing healthy adult (rating 30) turns +170° on the spot at t=0.20 s; verifies ipsilateral first step and 2-4 step completion.',
        -70,
        'validated',
        {
            'player_count': 1,
            'duration_s': 2.0,
            'ball_enabled': False,
            'players': {
                'a': {
                    'archetype': 'Custom',
                    'height_cm': 180,
                    'weight_kg': 75.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(30),
                    'x': 30.0, 'y': 34.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': False, 'target_x': 30.0, 'target_y': 34.0,
                    'action': 'Turn on spot', 'action_time': 0.20, 'turn_deg': 170.0,
                },
            },
        },
        {
            'standard_id': 'B5',
            'domains': ['turning', 'balance'],
            'citation': 'Khobkhun et al. (2023) healthy young adults rapid 180° on-spot turning (TESTING_STANDARD.md B5)',
            'doi': 'TESTING_STANDARD:B5',
            'source_access': 'abstract_and_standard',
            'population': 'Healthy young adults (untrained -> agility, balance, strength 30; 180 cm, 75 kg)',
            'protocol': 'Standing still, commanded to turn +170° (leftward nearly 180°) on the spot at t=0.20 s.',
            'protocol_notes': '+170° breaks exact ±180° tie unambiguously to the left so ipsilateral first-foot selection is deterministic.',
            'limitations': 'Kinematic pattern benchmark rather than maximal athletic performance limit.',
            'checks': [
                {
                    'id': 'b5_turn_steps',
                    'label': 'Steps taken to complete ~180° turn',
                    'metric': 'a.turning.turn_step_count',
                    'range': [2.0, 4.0],
                    'central': 3.0,
                    'unit': 'steps',
                    'direction': 'target_band',
                },
            ],
            'invariants': [
                {'id': 'ipsilateral_first_foot', 'label': 'Ipsilateral (left) foot steps first', 'metric': 'a.turning.first_step_side', 'equals': 'left'},
                {'id': 'no_fall', 'label': 'Stays balanced over feet', 'metric': 'a.forces.fell', 'equals': False},
            ],
        },
    ),

    # 7. Standing Countermovement Jump with Arm Swing (Haugen 2013/2014 + Asimakidis 2024)
    _bench_preset(
        'bmk_cmj_standing_haugen',
        'Jumping and aerial duels',
        'Benchmark: Standing Vertical Jump Rise (Haugen 2014 + Asimakidis 2024)',
        'Standing vertical jump (CoM rise): Average Pro (A, jumping 65) vs Elite Aerial Pro (B, jumping 85).',
        -70,
        'estimate',
        {
            'player_count': 2,
            'duration_s': 2.0,
            'ball_enabled': False,
            'players': {
                'a': {
                    'archetype': 'Custom',
                    'height_cm': 180,
                    'weight_kg': 76.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(65),
                    'x': 30.0, 'y': 33.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': False, 'target_x': 30.0, 'target_y': 33.0,
                    'action': 'Jump', 'action_time': 0.35,
                },
                'b': {
                    'archetype': 'Custom',
                    'height_cm': 185,
                    'weight_kg': 80.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(75, jumping_reach=85),
                    'x': 30.0, 'y': 35.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': False, 'target_x': 30.0, 'target_y': 35.0,
                    'action': 'Jump', 'action_time': 0.35,
                },
            },
        },
        {
            'standard_id': None,
            'domains': ['jumping'],
            'citation': 'Haugen et al. (2014) IJSPP 9(2):332-341 (n=411 pros CMJ hands-on-hips); Asimakidis et al. (2024) Sports Med (+6.7 cm free-arm swing across 8 pro cohorts); Lees et al. (2004)',
            'doi': '10.1007/s40279-024-02071-8',
            'source_access': 'original_tables',
            'population': 'Norwegian male pros (n=411: hands-on-hips 50th pct 38.7 cm, 95th pct 47.0 cm) + senior male pro free-arm gain (+5.9 to +7.5 cm, mean +6.7 cm)',
            'protocol': 'Standing countermovement jump with active arm swing; vertical CoM rise measured from settled standing CoM to flight apex.',
            'protocol_notes': 'Engine jump always includes arm swing (Lees 2004), so target compares against hands-on-hips percentile + group-mean free-arm gain (+6.7 cm) -> tier=estimate.',
            'limitations': 'Hands-on-hips (38.7 cm) and free-arm (+6.7 cm) come from separate pro syntheses; whether +6.7 cm is constant across all ratings is unmeasured.',
            'checks': [
                {
                    'id': 'pro65_cmj_free_arm_cm',
                    'label': 'Pro (65) standing free-arm CoM rise',
                    'metric': 'a.jump.com_rise_cm',
                    'range': [41.5, 50.0],
                    'central': 45.7,
                    'unit': 'cm',
                    'direction': 'target_band',
                },
                {
                    'id': 'pro85_cmj_free_arm_cm',
                    'label': 'Elite (85) standing free-arm CoM rise',
                    'metric': 'b.jump.com_rise_cm',
                    'range': [49.5, 58.0],
                    'central': 53.7,
                    'unit': 'cm',
                    'direction': 'target_band',
                },
            ],
            'invariants': [
                {'id': 'jumped_a', 'label': 'Player A became airborne', 'metric': 'a.jump.jumped', 'equals': True},
                {'id': 'jumped_b', 'label': 'Player B became airborne', 'metric': 'b.jump.jumped', 'equals': True},
            ],
        },
    ),

    # 8. Running Single-Leg Header Jump vs Standing Jump (PLoS One 2025)
    _bench_preset(
        'bmk_jump_runup_header',
        'Jumping and aerial duels',
        'Benchmark: Running Single-Foot Header Jump vs Standing (PLoS One 2025)',
        'Controlled 15 km/h run-up single-foot jump (A) vs matched standing free-arm jump (B) at rating 65.',
        -85,
        'estimate',
        {
            'player_count': 2,
            'duration_s': 2.1,
            'ball_enabled': False,
            'players': {
                'a': {
                    'archetype': 'Custom',
                    'height_cm': 180,
                    'weight_kg': 76.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(65),
                    'x': 26.0, 'y': 33.0, 'speed_kmh': 15.0,
                    'steady_speed': True,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': True, 'target_x': 55.0, 'target_y': 33.0,
                    'action': 'Jump', 'action_time': 0.45,
                },
                'b': {
                    'archetype': 'Custom',
                    'height_cm': 180,
                    'weight_kg': 76.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(65),
                    'x': 30.0, 'y': 35.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': False, 'target_x': 30.0, 'target_y': 35.0,
                    'action': 'Jump', 'action_time': 0.45,
                },
            },
        },
        {
            'standard_id': None,
            'domains': ['jumping'],
            'citation': 'PLoS One (2025) 10.1371/journal.pone.0336672 (Tables 10-11, n=10 male pro footballers: standing 41±7 cm, running header 48±7 cm)',
            'doi': '10.1371/journal.pone.0336672',
            'source_access': 'original_tables',
            'population': '10 male professional footballers (standing free-arm 41±7 cm, running single-leg header 48±7 cm on force plates)',
            'protocol': 'Controlled 15 km/h (4.17 m/s) approach run (steady_speed=True) into single-foot jump take-off vs matched standing jump.',
            'protocol_notes': 'Controlled run-up prevents sprinting to 28+ km/h where short 105 ms ground contact slashes vertical impulse.',
            'limitations': 'Single small sample (n=10, SD 7 cm); study run-up is a short laboratory header approach rather than full-pitch sprint.',
            'checks': [
                {
                    'id': 'runup_jump_rise_cm',
                    'label': 'Running single-leg CoM jump rise (rating 65)',
                    'metric': 'a.jump.com_rise_cm',
                    'range': [41.0, 58.0],
                    'central': 48.0,
                    'unit': 'cm',
                    'direction': 'target_band',
                },
                {
                    'id': 'runup_vs_standing_gain_cm',
                    'label': 'Running vs standing jump gain (A - B)',
                    'kind': 'diff',
                    'metric_a': 'a.jump.com_rise_cm',
                    'metric_b': 'b.jump.com_rise_cm',
                    'range': [2.0, 12.0],
                    'central': 7.0,
                    'unit': 'cm',
                    'direction': 'target_band',
                },
            ],
            'invariants': [
                {'id': 'jumped_a', 'label': 'Running jumper became airborne', 'metric': 'a.jump.jumped', 'equals': True},
            ],
        },
    ),

    # 9. Lateral Balance Perturbation Recovery Step (B6 — PMC7815571 / Borrelli et al. 2020)
    _bench_preset(
        'bmk_balance_lateral_step',
        'Balance and falling',
        'Benchmark B6: Lateral Perturbation Protective Step (PMC7815571)',
        'Standing young adult (rating 30) receives a 4.32 km/h (1.2 m/s) sideways knock over 0.10 s; measures foot-off latency and step time.',
        -25,
        'validated',
        {
            'player_count': 1,
            'duration_s': 1.5,
            'ball_enabled': False,
            'players': {
                'a': {
                    'archetype': 'Custom',
                    'height_cm': 180,
                    'weight_kg': 76.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(30),
                    'engine': {'reaction': 0.28},
                    'x': 20.0, 'y': 34.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': False, 'target_x': 20.0, 'target_y': 34.0,
                    'action': 'Sudden push',
                    'action_time': 0.20,
                    'push_speed_kmh': 4.32,
                    'push_dir_deg': 90.0,
                },
            },
        },
        {
            'standard_id': 'B6',
            'domains': ['balance'],
            'citation': 'Lateral reactive stepping in young adults (PMC7815571; Borrelli et al. 2020 J Biomech 114:110161; TESTING_STANDARD.md B6)',
            'doi': '10.1016/j.jbiomech.2020.110161',
            'source_access': 'abstract_and_standard',
            'population': 'Untrained healthy young adults (balance=30, strength=30, model average visual/vestibular reaction=0.28 s)',
            'protocol': '1.20 m/s (4.32 km/h) lateral CoM velocity perturbation delivered over 0.10 s (24 ticks from t=0.20 s) during quiet standing.',
            'protocol_notes': 'Foot-off latency and step swing duration clocked from perturbation onset t=0.20 s at 240 Hz.',
            'limitations': 'No athlete-specific lateral waist-pull study exists; rating >30 scaling is an estimate (Thelen 2000 covers age, not sport training).',
            'checks': [
                {
                    'id': 'b6_foot_off_latency_s',
                    'label': 'Protective step foot-off latency',
                    'metric': 'a.balance.step_lift_latency_s',
                    'range': [0.10, 0.18],
                    'central': 0.13,
                    'unit': 's',
                    'direction': 'target_band',
                },
                {
                    'id': 'b6_step_duration_s',
                    'label': 'Protective lateral step swing duration',
                    'metric': 'a.balance.step_duration_s',
                    'range': [0.22, 0.34],
                    'central': 0.27,
                    'unit': 's',
                    'direction': 'target_band',
                },
            ],
            'invariants': [
                {'id': 'recovered_balance', 'label': 'Recovers balance without falling', 'metric': 'a.forces.fell', 'equals': False},
            ],
        },
    ),

    # 10. Two-Handed Standing Push Against Fixed Resistance (B4 — Halim et al. 2022)
    _bench_preset(
        'bmk_push_fixed_halim',
        'Shoulder challenges',
        'Benchmark B4: Standing Two-Handed Fixed Push (Halim 2022)',
        'Untrained young adult (strength 30, 170 cm, 73.3 kg) performs maximal two-handed standing push against an anchored body 0.60 m ahead.',
        -65,
        'validated',
        {
            'player_count': 2,
            'duration_s': 1.4,
            'ball_enabled': False,
            'players': {
                'a': {
                    'archetype': 'Custom',
                    'height_cm': 170,
                    'weight_kg': 73.3,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(30),
                    'x': 20.0, 'y': 34.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': False, 'target_x': 20.0, 'target_y': 34.0,
                    'arm_action': 'shove_nearest',
                },
                'b': {
                    'archetype': 'Custom',
                    'height_cm': 175,
                    'weight_kg': 75.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(65),
                    'fixed_anchor': True,
                    'x': 20.6, 'y': 34.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': False, 'target_x': 20.6, 'target_y': 34.0,
                },
            },
        },
        {
            'standard_id': 'B4',
            'domains': ['collisions', 'balance'],
            'citation': 'Halim et al. (2022) Malays J Med Health Sci 18(5) (24 young men, staggered-stance two-handed fixed-handle push)',
            'doi': 'TESTING_STANDARD:B4',
            'source_access': 'original_paper',
            'population': '24 university men (25.7 y, 170 cm, 73.3 kg, training unreported -> strength 30)',
            'protocol': 'Staggered-stance maximal two-handed push at elbow height against an immovable handle (fixed_anchor=True on target B) over 1.4 s.',
            'protocol_notes': 'Fixes target B in space (matching Halim\'s rigid load-cell handle and TESTING_STANDARD.md 2026-12-23 correction).',
            'limitations': 'Individual men ranged 145-357 N (mean 233±57 N); benchmark acceptance band [233, 291] N is mean to +1 SD.',
            'checks': [
                {
                    'id': 'b4_peak_hand_push_n',
                    'label': 'Peak two-handed horizontal push force',
                    'metric': 'a.forces.peak_hand_push_n',
                    'range': [233.0, 291.0],
                    'central': 233.0,
                    'unit': 'N',
                    'direction': 'target_band',
                },
            ],
            'invariants': [
                {'id': 'anchor_immovable', 'label': 'Fixed target remained stationary', 'metric': 'b.distance_m', 'equals': 0.0},
            ],
        },
    ),

    # 11. Shoulder Impact Force, Impulse & Contact Duration (Seminati et al. 2016/2017)
    _bench_preset(
        'bmk_collision_tackle_seminati',
        'Tackles and collisions',
        'Benchmark: Shoulder Tackle Impact Force & Impulse (Seminati 2017)',
        'Stationary braced tackler (A, 80 kg) absorbs a direct shoulder impact from a 50 kg body translating at 13.46 km/h (3.74 m/s).',
        -80,
        'validated',
        {
            'player_count': 2,
            'duration_s': 1.1,
            'ball_enabled': False,
            'players': {
                'a': {
                    'archetype': 'Custom',
                    'height_cm': 182,
                    'weight_kg': 80.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(75),
                    'x': 20.0, 'y': 34.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': False, 'target_x': 20.0, 'target_y': 34.0,
                    'stance': 'braced_wide',
                },
                'b': {
                    'archetype': 'Custom',
                    'height_cm': 172,
                    'weight_kg': 50.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(60),
                    'x': 21.8, 'y': 34.0, 'speed_kmh': 13.46,
                    'steady_speed': True,
                    'facing_deg': 180.0, 'move_deg': 180.0,
                    'use_target': True, 'target_x': 15.0, 'target_y': 34.0,
                },
            },
        },
        {
            'standard_id': None,
            'domains': ['collisions'],
            'citation': 'Seminati, Cazzola, Preatoni & Trewartha (2017) Sports Biomechanics 16(1):58-75 (published online Jul 2016, PMID 27398838)',
            'doi': '10.1080/14763141.2016.1194453',
            'source_access': 'original_paper',
            'population': '15 male union players tackling an instrumented 50 kg punch bag incoming horizontally at 3.74±0.24 m/s (13.46 km/h)',
            'protocol': 'Stationary braced defender (80 kg) struck front-on by 50 kg incoming mass at 13.46 km/h; contact duration counted above 100 N.',
            'protocol_notes': 'Table 2 stationary non-dominant / dominant: Peak F = 2.44±0.64 to 2.84±0.74 kN, Impulse = 163±28 to 170±30 N·s, dt = 102±12 to 111±21 ms.',
            'limitations': 'Study used a rigid-rail 50 kg cylindrical bag (single continuous impact); two articulated multi-capsule human bodies distribute contact across chest/arms/legs.',
            'checks': [
                {
                    'id': 'seminati_peak_force_n',
                    'label': 'Peak collision contact force',
                    'metric': 'a.forces.peak_contact_force_n',
                    'range': [1800.0, 3580.0],
                    'central': 2840.0,
                    'unit': 'N',
                    'direction': 'target_band',
                },
                {
                    'id': 'seminati_impulse_ns',
                    'label': 'Total collision horizontal impulse',
                    'metric': 'a.forces.total_contact_impulse_ns',
                    'range': [135.0, 210.0],
                    'central': 170.0,
                    'unit': 'N·s',
                    'direction': 'target_band',
                },
                {
                    'id': 'seminati_contact_duration_ms',
                    'label': 'Contact duration (>100 N)',
                    'metric': 'a.forces.contact_duration_ms',
                    'range': [85.0, 135.0],
                    'central': 102.0,
                    'unit': 'ms',
                    'direction': 'target_band',
                },
            ],
            'invariants': [],
        },
    ),

    # 12. Goalkeeper High-Ball Dive Take-Off Momentum (B7 — Ibrahim et al. 2019)
    _bench_preset(
        'bmk_keeper_dive_high_ibrahim',
        'Passing and shooting',
        'Benchmark B7: Goalkeeper High-Ball Dive Take-Off (Ibrahim 2019)',
        'Average pro goalkeeper (rating 65, 186 cm, 82.6 kg) dives for a high ball (1.9 m high, 0.7 m inside post, arriving at 1.285 s).',
        -15,
        'validated',
        {
            'player_count': 1,
            'duration_s': 1.6,
            'ball_enabled': True,
            'ball': {
                'x': 12.0, 'y': 34.0, 'height_m': 0.19,
                'speed_kmh': 47.2127, 'direction_deg': 164.7981, 'elevation_deg': 38.1203,
                'spin_side_rps': 0.0, 'spin_top_rps': 0.0,
            },
            'players': {
                'a': {
                    'archetype': 'Custom',
                    'height_cm': 186,
                    'weight_kg': 82.6,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(65),
                    'x': 1.0, 'y': 34.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': False, 'target_x': 1.0, 'target_y': 34.0,
                    'action': 'Goalkeeper save', 'action_time': 0.0,
                },
            },
        },
        {
            'standard_id': 'B7',
            'domains': ['jumping', 'acceleration', 'agility'],
            'citation': 'Ibrahim et al. (2019) J Sports Sci 37(4):418-426',
            'doi': '10.1080/02640414.2018.1499413',
            'source_access': 'original_paper',
            'population': '10 male keepers (18.4±2.6 y, 186±6 cm, 82.6±9.1 kg; 2 Eredivisie, 6 2nd tier, 2 U17 -> rating 65)',
            'protocol': 'Maximal dive from goal line to ball 1.9 m high, 0.7 m inside post, reached 1.285 s after signal; whole-body CoM take-off speed (step + push).',
            'protocol_notes': 'Uses real match/physical.py keeper mapping (delay=220 ms, dive_speed=3.01 m/s at rating 65).',
            'limitations': 'Flying ball arrives at target spot at 1.285 s vs hung stationary ball in lab; speeds reported in km/h (3.41 m/s = 12.28 km/h; 1.73 m/s = 6.23 km/h).',
            'checks': [
                {
                    'id': 'b7_sideways_kmh',
                    'label': 'High-dive sideways take-off speed',
                    'metric': 'a.dive.takeoff_sideways_kmh',
                    'range': [11.52, 15.12],
                    'central': 12.28,
                    'unit': 'km/h',
                    'direction': 'higher_better',
                },
                {
                    'id': 'b7_upward_kmh',
                    'label': 'High-dive upward take-off speed',
                    'metric': 'a.dive.takeoff_up_kmh',
                    'range': [4.68, 7.92],
                    'central': 6.23,
                    'unit': 'km/h',
                    'direction': 'target_band',
                },
            ],
            'invariants': [
                {'id': 'dive_launched', 'label': 'Keeper launched dive/jump', 'metric': 'a.dive.launched', 'equals': True},
            ],
        },
    ),

    # 13. Goalkeeper Low-Ball Dive Take-Off Momentum (B8 — Ibrahim et al. 2019)
    _bench_preset(
        'bmk_keeper_dive_low_ibrahim',
        'Passing and shooting',
        'Benchmark B8: Goalkeeper Low-Ball Dive Take-Off (Ibrahim 2019)',
        'Average pro goalkeeper (rating 65, 186 cm, 82.6 kg) dives for a low corner ball (0.3 m high, 0.7 m inside post, arriving at 1.228 s).',
        -15,
        'validated',
        {
            'player_count': 1,
            'duration_s': 1.6,
            'ball_enabled': True,
            'ball': {
                'x': 12.0, 'y': 34.0, 'height_m': 0.19,
                'speed_kmh': 45.0193, 'direction_deg': 164.8169, 'elevation_deg': 30.4935,
                'spin_side_rps': 0.0, 'spin_top_rps': 0.0,
            },
            'players': {
                'a': {
                    'archetype': 'Custom',
                    'height_cm': 186,
                    'weight_kg': 82.6,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'ratings': uniform_ratings(65),
                    'x': 1.0, 'y': 34.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': False, 'target_x': 1.0, 'target_y': 34.0,
                    'action': 'Goalkeeper save', 'action_time': 0.0,
                },
            },
        },
        {
            'standard_id': 'B8',
            'domains': ['jumping', 'acceleration', 'agility'],
            'citation': 'Ibrahim et al. (2019) J Sports Sci 37(4):418-426',
            'doi': '10.1080/02640414.2018.1499413',
            'source_access': 'original_paper',
            'population': 'Same 10 male keepers as B7 (18.4±2.6 y, 186 cm, 82.6 kg, rating 65)',
            'protocol': 'Maximal dive to low ball 0.3 m high, 0.7 m inside post, reached 1.228 s after signal; whole-body CoM take-off speed.',
            'protocol_notes': 'Low-ball real keepers drive almost flat horizontally (14.65 km/h sideways, 1.30 km/h up, <1 cm CoM rise).',
            'limitations': 'Same laboratory sample (n=10) as B7; no senior international keeper force-plate dataset published.',
            'checks': [
                {
                    'id': 'b8_sideways_kmh',
                    'label': 'Low-dive sideways take-off speed',
                    'metric': 'a.dive.takeoff_sideways_kmh',
                    'range': [14.04, 16.56],
                    'central': 14.65,
                    'unit': 'km/h',
                    'direction': 'higher_better',
                },
                {
                    'id': 'b8_upward_kmh',
                    'label': 'Low-dive upward take-off speed',
                    'metric': 'a.dive.takeoff_up_kmh',
                    'range': [0.0, 1.80],
                    'central': 1.30,
                    'unit': 'km/h',
                    'direction': 'target_band',
                },
            ],
            'invariants': [
                {'id': 'dive_launched', 'label': 'Keeper launched dive', 'metric': 'a.dive.launched', 'equals': True},
            ],
        },
    ),

    # 14. Match-End & Repeated-Sprint Fatigue Decrement (Rampinini 2011 / Krustrup 2006 / Brownstein 2017)
    _bench_preset(
        'bmk_fatigue_sprint_rampinini',
        'Running and acceleration',
        'Benchmark: Match-End & Repeated-Sprint Fatigue Loss (Rampinini 2011 / Krustrup 2006)',
        'Identical 30 m pro sprinters (rating 65): Fresh kickoff state (A, fitness 100, load 0) vs 90th-min intense spell (B, fitness 42, sprint_load 36).',
        -90,
        'estimate',
        {
            'player_count': 2,
            'duration_s': 7.2,
            'ball_enabled': False,
            'gate_offset_m': 0.3,
            'players': {
                'a': {
                    'archetype': 'Custom',
                    'height_cm': 180,
                    'weight_kg': 76.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'fitness': 100,
                    'sprint_load': 0,
                    'ratings': uniform_ratings(65),
                    'x': 15.0, 'y': 33.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': True, 'target_x': 60.0, 'target_y': 33.0,
                },
                'b': {
                    'archetype': 'Custom',
                    'height_cm': 180,
                    'weight_kg': 76.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'fitness': 42,
                    'sprint_load': 36,
                    'ratings': uniform_ratings(65),
                    'x': 15.0, 'y': 35.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': True, 'target_x': 60.0, 'target_y': 35.0,
                },
            },
        },
        {
            'standard_id': None,
            'domains': ['fatigue', 'sprinting', 'acceleration'],
            'citation': 'Rampinini et al. (2011) Med Sci Sports Exerc 43(11):2161-2170 (-3% sprint, -11% MVC); Krustrup et al. (2006) MSSE 38(6):1165 (+2.8±0.7% post-match, +3.6±0.5% intense spell 30 m time); Impellizzeri et al. (2008) IJSM 29:899',
            'doi': '10.1249/MSS.0b013e31821e9c5c',
            'source_access': 'original_paper',
            'population': '20 male pro players post-90 min match (Rampinini 2011) & male pros post-intense 2nd-half spell 5x30 m sprints (Krustrup 2006)',
            'protocol': 'Matched 30 m gate sprint (0.3 m start) comparing fresh pro (fitness=100, load=0) vs end-of-match intense spell (fitness=42, sprint_load=36).',
            'protocol_notes': 'Tier=estimate because mapping physiological glycogen/central/PCr depletion to engine scalars (fitness=42, sprint_load=36) is an engine representation.',
            'limitations': 'Post-match sprint drop in pros is modest (+2.1% to +4.5% post-match, up to ~6-8% at peak repeated-sprint acidosis), smaller than knee-extensor MVC loss (11-14%, Brownstein 2017).',
            'checks': [
                {
                    'id': 'fatigue_30m_time_increase_pct',
                    'label': '30 m sprint time increase under match+RSA fatigue',
                    'kind': 'pct_change',
                    'metric_a': 'a.gate_splits_s.30m',
                    'metric_b': 'b.gate_splits_s.30m',
                    'range': [2.0, 8.5],
                    'central': 3.6,
                    'unit': '%',
                    'direction': 'target_band',
                },
                {
                    'id': 'fatigue_peak_speed_drop_pct',
                    'label': 'Peak sprint speed loss under match+RSA fatigue',
                    'kind': 'pct_drop',
                    'metric_a': 'a.peak_speed_kmh',
                    'metric_b': 'b.peak_speed_kmh',
                    'range': [2.0, 8.5],
                    'central': 3.5,
                    'unit': '%',
                    'direction': 'target_band',
                },
            ],
            'invariants': [
                {'id': 'no_fall_tired', 'label': 'Fatigued sprinter stays upright', 'metric': 'b.forces.fell', 'equals': False},
            ],
        },
    ),

    # 15. Neuromuscular Fatigue Effect on Vertical Jump & Balance Recovery (Brownstein et al. 2017)
    _bench_preset(
        'bmk_fatigue_jump_brownstein',
        'Jumping and aerial duels',
        'Benchmark: Post-Match Jump & Strength Fatigue Loss (Brownstein 2017 / Silva 2018)',
        'Standing CMJ comparing fresh pro (A, fitness 100) vs post-match fatigued pro (B, fitness 42, sprint_load 36) at rating 65.',
        -70,
        'estimate',
        {
            'player_count': 2,
            'duration_s': 2.0,
            'ball_enabled': False,
            'players': {
                'a': {
                    'archetype': 'Custom',
                    'height_cm': 180,
                    'weight_kg': 76.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'fitness': 100,
                    'sprint_load': 0,
                    'ratings': uniform_ratings(65),
                    'x': 30.0, 'y': 33.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': False, 'target_x': 30.0, 'target_y': 33.0,
                    'action': 'Jump', 'action_time': 0.35,
                },
                'b': {
                    'archetype': 'Custom',
                    'height_cm': 180,
                    'weight_kg': 76.0,
                    'running_style': 'textbook',
                    'pure_style': True,
                    'fitness': 42,
                    'sprint_load': 36,
                    'ratings': uniform_ratings(65),
                    'x': 30.0, 'y': 35.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': False, 'target_x': 30.0, 'target_y': 35.0,
                    'action': 'Jump', 'action_time': 0.35,
                },
            },
        },
        {
            'standard_id': None,
            'domains': ['fatigue', 'jumping'],
            'citation': 'Brownstein et al. (2017) Front Physiol 8:831 (PMC5661001, n=16 semi-pros: -14% MVC, ~-5 to -10% CMJ); Silva et al. (2018) Sports Med 48:539-583',
            'doi': '10.3389/fphys.2017.00831',
            'source_access': 'original_paper',
            'population': '16 male semi-pro/pro footballers immediately after 90-min competitive match',
            'protocol': 'Matched standing vertical jump comparing fresh (fitness=100, load=0) vs full-time fatigued state (fitness=42, sprint_load=36).',
            'protocol_notes': 'Tier=estimate due to scalar fitness/sprint_load mapping to 90-min competitive match depletion.',
            'limitations': 'Post-match CMJ height drop varies across studies from ~4% to 12% depending on post-whistle measurement delay (10-60 min).',
            'checks': [
                {
                    'id': 'fatigue_cmj_drop_pct',
                    'label': 'Post-match CMJ CoM rise drop',
                    'kind': 'pct_drop',
                    'metric_a': 'a.jump.com_rise_cm',
                    'metric_b': 'b.jump.com_rise_cm',
                    'range': [4.0, 14.0],
                    'central': 8.0,
                    'unit': '%',
                    'direction': 'target_band',
                },
            ],
            'invariants': [
                {'id': 'both_jumped', 'label': 'Fatigued player executes jump', 'metric': 'b.jump.jumped', 'equals': True},
            ],
        },
    ),
]


# Metadata attached to upgraded existing ENGINE_PRESETS so we avoid creating duplicate presets!
EXISTING_PRESET_BENCHMARKS: dict[str, dict] = {
    'eng_505_agility': {
        'tier': 'validated',
        'benchmark': {
            'standard_id': None,
            'domains': ['agility', 'turning', 'braking', 'acceleration'],
            'citation': 'Draper & Lancaster (1985); Lockie et al. (2019) Sports 7(2):45; Dos\'Santos et al. (2018) Sports 6(4):174; Asimakidis et al. (2025) Strength Cond J',
            'doi': '10.3390/sports6040174',
            'source_access': 'original_paper',
            'population': 'A: Senior male pro footballer (rating 65, 178 cm, 76 kg) performing 505 shuttle; B: Matched pro running linear sprint for COD deficit',
            'protocol': 'Standing start 0.30 m behind start gate (x=20.3 m), flat-out approach, told to turn at x=28.25 m; the turn line is where the furthest foot lands (15 m from the start gate, checked), the timing gate 5 m before it; 505 time = gate exit minus gate entry; COD deficit = 505 minus B\'s linear 10 m split.',
            'protocol_ready': True,
            'protocol_notes': 'The order point is fixed; if braking changes, move action_x until turn_approach_m is 15 m again. One stride phase per run: neighbouring order points spread the time by about 0.3 s.',
            'limitations': 'Senior pro 505 anchor (2.31±0.15 s) comes from Asimakidis 2025 review + Dos\'Santos 2018 (2.37±0.11 s, deficit 0.44±0.09 s); recreational men 2.54±0.19 s (Lockie 2019).',
            'checks': [
                {
                    'id': 'pro_505_approach_m',
                    'label': 'Approach from start gate to turning foot (protocol)',
                    'metric': 'a.turning.turn_approach_m',
                    'range': [14.5, 15.5],
                    'central': 15.0,
                    'unit': 'm',
                    'direction': 'target_band',
                },
                {
                    'id': 'pro_505_time_s',
                    'label': 'Pro 505 shuttle gate time (5 m in + 5 m out)',
                    'metric': 'a.turning.cod_505_s',
                    'range': [2.16, 2.48],
                    'central': 2.31,
                    'unit': 's',
                    'direction': 'lower_better',
                },
                {
                    'id': 'pro_cod_deficit_s',
                    'label': 'COD deficit (505 time minus linear 10 m sprint)',
                    'kind': 'diff',
                    'metric_a': 'a.turning.cod_505_s',
                    'metric_b': 'b.gate_splits_s.10m',
                    'range': [0.35, 0.58],
                    'central': 0.44,
                    'unit': 's',
                    'direction': 'lower_better',
                },
                {
                    'id': 'pro_505_plant_gct_ms',
                    'label': '180° final foot contact plant time',
                    'metric': 'a.turning.plant_gct_ms',
                    'range': [370.0, 560.0],
                    'central': 450.0,
                    'unit': 'ms',
                    'direction': 'target_band',
                },
            ],
            'invariants': [
                {'id': 'no_fall', 'label': 'Shuttle runner stays on feet', 'metric': 'a.forces.fell', 'equals': False},
            ],
        },
    },
}


# Stratified validation suites across playing level, height/mass, gait style, surface grip, and stamina
STRATA_SUITES: dict[str, dict] = {
    'playing_level_sprint': {
        'title': 'Playing Level Stratification — 35 m Sprint (Student 50 -> Semi-Pro 60 -> Pro 65 -> Elite 90)',
        'preset_id': 'bmk_sprint_30m_haugen',
        'citation': 'Jiménez-Reyes et al. (2018) PeerJ 6:e5937; Haugen et al. (2014) IJSPP 9:332-341',
        'tier': 'validated',
        'cases': [
            {'name': 'recreational_50', 'sets': ['player_count=1', 'players.a.ratings.pace=50', 'players.a.ratings.acceleration=50', 'players.a.ratings.strength=50'],
             'expected': {'a.splits_s.20m': [3.50, 3.85], 'a.flying_10m_kmh': [27.5, 29.8]}},
            {'name': 'semipro_60', 'sets': ['player_count=1', 'players.a.ratings.pace=60', 'players.a.ratings.acceleration=60', 'players.a.ratings.strength=60'],
             'expected': {'a.splits_s.20m': [3.38, 3.62], 'a.flying_10m_kmh': [29.8, 31.6]}},
            {'name': 'avg_pro_65', 'sets': ['player_count=1'],
             'expected': {'a.splits_s.20m': [3.30, 3.52], 'a.flying_10m_kmh': [30.8, 32.8]}},
            {'name': 'elite_pro_90', 'sets': ['player_count=1', 'players.a.ratings.pace=90', 'players.a.ratings.acceleration=90', 'players.a.ratings.strength=90'],
             'expected': {'a.splits_s.20m': [3.15, 3.35], 'a.flying_10m_kmh': [33.5, 36.2]}},
        ],
    },
    'anthropometry_height_mass': {
        'title': 'Height & Body Mass Stratification at Fixed Ratings 65 (168 cm/64 kg vs 180 cm/76 kg vs 195 cm/92 kg)',
        'preset_id': 'bmk_sprint_30m_haugen',
        'citation': 'Weyand et al. (2000) J Appl Physiol 89:1991; Haugen et al. (2014) stature independence of pro top speed',
        'tier': 'validated',
        'cases': [
            {'name': 'short_light_168cm_64kg', 'sets': ['player_count=1', 'players.a.height_cm=168', 'players.a.weight_kg=64'],
             'expected': {'a.flying_10m_kmh': [30.5, 33.2], 'a.splits_s.20m': [3.28, 3.55]}},
            {'name': 'mean_pro_180cm_76kg', 'sets': ['player_count=1', 'players.a.height_cm=180', 'players.a.weight_kg=76'],
             'expected': {'a.flying_10m_kmh': [30.5, 33.2], 'a.splits_s.20m': [3.28, 3.55]}},
            {'name': 'tall_heavy_195cm_92kg', 'sets': ['player_count=1', 'players.a.height_cm=195', 'players.a.weight_kg=92'],
             'expected': {'a.flying_10m_kmh': [30.5, 33.2], 'a.splits_s.20m': [3.28, 3.55]}},
        ],
    },
    'gait_style_invariance': {
        'title': 'Phase 1A Check — Gait Style Effect at Identical Ratings 65 & Stature (180 cm, 76 kg)',
        'preset_id': 'bmk_sprint_30m_haugen',
        'citation': 'MASTER_ROADMAP.md Phase 1A: visual running gait style must not disproportionately distort speed/splits at identical ratings',
        'tier': 'estimate',
        'cases': [
            {'name': f'style_{st}', 'sets': ['player_count=1', f'players.a.running_style={st}', 'players.a.pure_style=true'],
             'expected': {'a.flying_10m_kmh': [30.8, 32.8], 'a.splits_s.20m': [3.30, 3.52]}}
            for st in ('textbook', 'long_strider', 'quick_stepper', 'powerful', 'compact_arms')
        ],
    },
    'surface_grip_braking': {
        'title': 'Pitch Grip / Wet Turf Condition Stratification — 15 m Sprint-to-Stop Braking',
        'preset_id': 'bmk_brake_15m_lin',
        'citation': 'ifab / turf traction biomechanics: lower stud-turf friction reduces peak horizontal braking force and extends stopping distance',
        'tier': 'estimate',
        'cases': [
            {'name': 'dry_grass_097', 'sets': ['env.pitch_grip=0.97', 'env.wetness=0.0'],
             'expected': {'a.braking.radar_decel_mps2': [4.63, 5.57]}},
            {'name': 'wet_slick_072', 'sets': ['env.pitch_grip=0.72', 'env.wetness=0.65'],
             'expected': {'a.braking.radar_decel_mps2': [3.20, 4.80]}},
            {'name': 'heavy_mud_058', 'sets': ['env.pitch_grip=0.58', 'env.wetness=0.90'],
             'expected': {'a.braking.radar_decel_mps2': [2.40, 4.20]}},
        ],
    },
    'stamina_fatigue_resilience': {
        'title': 'Stamina Rating × Match Fatigue Stratification (Stamina 50 vs 65 vs 90 at fitness=42, sprint_load=36)',
        'preset_id': 'bmk_fatigue_sprint_rampinini',
        'citation': 'Rampinini et al. (2011); Impellizzeri et al. (2008); Schmitz et al. (2018) Yo-Yo IR1 stamina scaling',
        'tier': 'estimate',
        'cases': [
            {'name': 'low_stamina_50', 'sets': ['players.a.ratings.stamina=50', 'players.b.ratings.stamina=50'], 'expected': {}},
            {'name': 'pro_stamina_65', 'sets': ['players.a.ratings.stamina=65', 'players.b.ratings.stamina=65'], 'expected': {}},
            {'name': 'elite_stamina_90', 'sets': ['players.a.ratings.stamina=90', 'players.b.ratings.stamina=90'], 'expected': {}},
        ],
    },
}


def flat_telemetry(tel: dict) -> dict:
    """Flatten per-player and interaction telemetry into dot-path keys (matching lab.flat)."""
    out: dict = {}

    def walk(prefix: str, obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                walk(f'{prefix}.{k}' if prefix else k, v)
        else:
            out[prefix] = obj

    for k, p in tel.get('players', {}).items():
        walk(k, {a: b for a, b in p.items() if a != 'series'})
    walk('interaction', tel.get('interaction', {}))
    out['duration_s'] = tel.get('duration_s')
    return out


def _compute_check_value(flat: dict, chk: dict):
    kind = chk.get('kind', 'metric')
    if kind == 'metric':
        return flat.get(chk['metric'])
    a = flat.get(chk['metric_a'])
    b = flat.get(chk['metric_b'])
    if a is None or b is None or not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        return None
    if kind == 'diff':
        return round(float(a) - float(b), 4)
    if kind == 'pct_change':
        return round(100.0 * (float(b) - float(a)) / a, 2) if abs(a) > 1e-9 else None
    if kind == 'pct_drop':
        return round(100.0 * (float(a) - float(b)) / a, 2) if abs(a) > 1e-9 else None
    raise ValueError(f'Unknown benchmark check kind: {kind}')


def evaluate_benchmark(telemetry: dict, preset_meta: dict) -> dict | None:
    """Evaluate simulation telemetry against a preset's scientific benchmark checks.

    Explicitly separates ``protocol_verified`` (whether the experimental setup ran and
    produced every required protocol measurement) from ``all_in_range`` (whether the
    current engine's physical outputs fall inside the empirical human range).
    """
    bmk = preset_meta.get('benchmark')
    if not bmk:
        return None
    flat = flat_telemetry(telemetry)
    check_results = []
    protocol_ok = bmk.get('protocol_ready', True)

    for chk in bmk.get('checks', ()):
        actual = _compute_check_value(flat, chk)
        lo, hi = float(chk['range'][0]), float(chk['range'][1])
        central = chk.get('central')
        if actual is None or (isinstance(actual, float) and not math.isfinite(actual)):
            protocol_ok = False
            in_range = False
            status = 'unmeasured'
            deviation = None
        else:
            val = float(actual)
            in_range = lo <= val <= hi
            if in_range:
                status = 'in_range'
                deviation = 0.0
            elif val < lo:
                status = 'below_range'
                deviation = round(val - lo, 4)
            else:
                status = 'above_range'
                deviation = round(val - hi, 4)
        check_results.append({
            'id': chk['id'],
            'label': chk['label'],
            'actual': round(float(actual), 4) if isinstance(actual, (int, float)) and actual is not None else actual,
            'range': [lo, hi],
            'central': central,
            'unit': chk.get('unit', ''),
            'in_range': in_range,
            'status': status,
            'bound_delta': deviation,
        })

    invariant_results = []
    for inv in bmk.get('invariants', ()):
        actual = flat.get(inv['metric'])
        expected = inv['equals']
        ok = actual == expected
        if actual is None:
            protocol_ok = False
        invariant_results.append({
            'id': inv['id'],
            'label': inv['label'],
            'metric': inv['metric'],
            'actual': actual,
            'expected': expected,
            'passed': ok,
        })

    all_checks_in_range = all(c['in_range'] for c in check_results) and all(i['passed'] for i in invariant_results)
    return {
        'preset_id': preset_meta['id'],
        'title': preset_meta['title'],
        'tier': preset_meta['tier'],
        'standard_id': bmk.get('standard_id'),
        'domains': list(bmk.get('domains', ())),
        'citation': bmk['citation'],
        'doi': bmk['doi'],
        'source_access': bmk.get('source_access', 'original_paper'),
        'population': bmk['population'],
        'protocol': bmk['protocol'],
        'protocol_notes': bmk.get('protocol_notes', ''),
        'limitations': bmk['limitations'],
        'protocol_verified': protocol_ok,
        'all_in_range': bool(protocol_ok and all_checks_in_range),
        'checks': check_results,
        'invariants': invariant_results,
    }
