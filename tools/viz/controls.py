"""Player archetypes, scenario preset discovery, and Mainn physics runner.

Connects UI controls directly to the real Mainn engine (`match.players.Players`,
`body.Style`, `body.movement_style`, `physics.advance_tick`, `GroundDuel`,
`plan_receiving_control`, `plan_ground_touch`, `plan_keeper`, `ball.launch_delivery`,
`ball.launch_shot`). Presets are editable starting points, never locked black-boxes.
"""
from __future__ import annotations

import copy
import dataclasses
import functools
import json
import math
import random
import time
import zlib
from dataclasses import replace
from typing import Callable

import scenes
from attributes import GROUPS
from ball import (
     Atmosphere,
    BALL_RADIUS,
    BallState,
    DEFAULT_ATMOSPHERE,
    DEFAULT_SURFACE,
    Surface,
    launch_delivery,
    launch_shot,
    touch_spread,
)
from body import GAIT_STYLES, STYLE_SPREAD, Style, movement_style, own_limbs
from match.players import Players
from movement import BodyPose, Jump, PhysicalPlayer, PlayerIntent, Reach
from players import choose_gait_style
import scientific_benchmarks as sb

pc = scenes.pc
pc.settings.CONNECTED_LEG_GEOMETRY = True

PLAYER_SLOTS = (('a', 'Red'), ('b', 'Blue'), ('c', 'Green'))

# What the timed ``action`` / ``stance`` / ... of a player may be. The UI and ``lab.py schema`` read these.
CHOICES = {
    'action': ['None', 'Brake', 'Turn', 'Turn on spot', 'Jump', 'Standing tackle', 'Sliding tackle', 'Poke tackle', 'Block tackle', 'Recovery lunge', 'Fall / trip', 'First-touch receive', 'Dribble carry',
               'Ground pass', 'Chipped pass', 'Whipped cross', 'Driven shot', 'Finesse shot', 'Goalkeeper save', 'Sudden push'],
    'action_aim': ['auto', 'ball', 'opponent', 'target', 'facing'],
    'stance': ['normal', 'low_shield', 'side_on_shield', 'braced_wide'],
    'arm_action': ['none', 'bar_nearest', 'hold_nearest', 'shove_nearest'],
    'slide_trail': ['fold', 'along', 'apart'],
    'detail': ['full', 'fast', 'zones'],
}


def keeper_plan_params(profile: dict) -> dict:
    """Match ``match/physical.py`` goalkeeper planning parameters directly."""
    reflex = float(profile.get('gk_reflexes', 65))
    handling = float(profile.get('gk_handling', 65))
    diving = float(profile.get('gk_diving', 65))
    return {
        'delay': 0.35 - 0.002 * reflex,
        'quality': max(0.01, min(0.99, handling / 100.0)),
        'dive_speed': math.sqrt(2.0 * 9.81 * (0.2 + 0.4 * diving / 100.0)),
    }

GAIT_STYLE_LABELS = {
    'Automatic': 'Automatic (from build & ratings)',
    'textbook': 'Textbook (balanced)',
    'long_strider': 'Long strider',
    'quick_stepper': 'Quick stepper (high cadence)',
    'powerful': 'Powerful drive',
    'pumping_arms': 'Pumping arms',
    'compact_arms': 'Compact arms',
    'loose_elbows': 'Loose elbows',
    'wide_carriage': 'Wide arm carriage',
    'tucked': 'Tucked & narrow',
    'rolling_hips': 'Rolling hips',
    'stiff_hips': 'Stiff hips',
    'left_dominant': 'Left-arm dominant',
    'right_dominant': 'Right-arm dominant',
    'off_beat': 'Off-beat rhythm',
    'uneven_elbows': 'Uneven elbows',
}

# Pure, immutable archetype definitions: applying one 1x or 50x gives identical values.
ARCHETYPES = {
    'Balanced': {
        'summary': 'Well-rounded professional outfielder across all physical and technical areas.',
        'height_cm': 180, 'weight_kg': 76, 'leg_build': 1.00, 'arm_build': 1.00,
        'running_style': 'Automatic', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 78, 'acceleration': 78, 'agility': 78, 'balance': 78, 'strength': 78,
            'stamina': 78, 'jumping_reach': 78, 'shot_power': 78, 'first_touch': 78,
            'dribbling': 78, 'passing': 78, 'finish': 76, 'technique': 78, 'heading': 76,
            'defend': 76, 'anticipation': 78, 'decision': 78, 'composure': 78,
            'bravery': 78, 'aggression': 75,
        },
    },
    'Speedster': {
        'summary': 'Blistering top speed and rapid acceleration; lighter frame in shoulder battles.',
        'height_cm': 180, 'weight_kg': 72, 'leg_build': 0.98, 'arm_build': 0.95,
        'running_style': 'pumping_arms', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 97, 'acceleration': 95, 'agility': 86, 'balance': 74, 'strength': 58,
            'stamina': 82, 'jumping_reach': 72, 'shot_power': 76, 'first_touch': 80,
            'dribbling': 86, 'passing': 72, 'finish': 78, 'technique': 78, 'heading': 64,
            'defend': 52, 'anticipation': 78, 'decision': 75, 'composure': 76,
            'bravery': 70, 'aggression': 65,
        },
    },
    'Powerhouse': {
        'summary': 'Heavy, muscular build with dominant strength, shielding and shot power.',
        'height_cm': 188, 'weight_kg': 94, 'leg_build': 1.09, 'arm_build': 1.10,
        'running_style': 'powerful', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 79, 'acceleration': 76, 'agility': 64, 'balance': 91, 'strength': 98,
            'stamina': 76, 'jumping_reach': 86, 'shot_power': 94, 'first_touch': 72,
            'dribbling': 68, 'passing': 70, 'finish': 80, 'technique': 70, 'heading': 88,
            'defend': 86, 'anticipation': 76, 'decision': 75, 'composure': 80,
            'bravery': 94, 'aggression': 92,
        },
    },
    'Explosive': {
        'summary': 'Maximum burst off the mark, high jump leap and fierce strike power.',
        'height_cm': 176, 'weight_kg': 75, 'leg_build': 1.06, 'arm_build': 1.02,
        'running_style': 'quick_stepper', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 88, 'acceleration': 98, 'agility': 90, 'balance': 85, 'strength': 78,
            'stamina': 72, 'jumping_reach': 89, 'shot_power': 90, 'first_touch': 80,
            'dribbling': 85, 'passing': 74, 'finish': 84, 'technique': 80, 'heading': 78,
            'defend': 62, 'anticipation': 80, 'decision': 76, 'composure': 78,
            'bravery': 82, 'aggression': 82,
        },
    },
    'Agile': {
        'summary': 'Low centre of mass, razor-sharp cuts, quick recovery steps and tight footwork.',
        'height_cm': 170, 'weight_kg': 65, 'leg_build': 0.96, 'arm_build': 0.94,
        'running_style': 'compact_arms', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 85, 'acceleration': 92, 'agility': 98, 'balance': 95, 'strength': 52,
            'stamina': 82, 'jumping_reach': 64, 'shot_power': 70, 'first_touch': 90,
            'dribbling': 93, 'passing': 84, 'finish': 76, 'technique': 88, 'heading': 55,
            'defend': 58, 'anticipation': 82, 'decision': 82, 'composure': 84,
            'bravery': 70, 'aggression': 62,
        },
    },
    'Tall and lean': {
        'summary': '1.95 m stature with long stride reach and aerial presence; slower tight turns.',
        'height_cm': 195, 'weight_kg': 79, 'leg_build': 0.92, 'arm_build': 0.92,
        'running_style': 'long_strider', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 84, 'acceleration': 73, 'agility': 66, 'balance': 68, 'strength': 70,
            'stamina': 79, 'jumping_reach': 91, 'shot_power': 80, 'first_touch': 75,
            'dribbling': 70, 'passing': 76, 'finish': 76, 'technique': 75, 'heading': 88,
            'defend': 78, 'anticipation': 78, 'decision': 78, 'composure': 78,
            'bravery': 80, 'aggression': 72,
        },
    },
    'Short and stocky': {
        'summary': 'Compact 1.68 m frame with rock-solid balance and strong lower-body leverage.',
        'height_cm': 168, 'weight_kg': 79, 'leg_build': 1.10, 'arm_build': 1.07,
        'running_style': 'tucked', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 78, 'acceleration': 86, 'agility': 86, 'balance': 97, 'strength': 89,
            'stamina': 80, 'jumping_reach': 66, 'shot_power': 85, 'first_touch': 80,
            'dribbling': 84, 'passing': 78, 'finish': 76, 'technique': 80, 'heading': 64,
            'defend': 80, 'anticipation': 79, 'decision': 79, 'composure': 82,
            'bravery': 88, 'aggression': 85,
        },
    },
    'Endurance runner': {
        'summary': 'Minimal fatigue loss even when tired or after repeated sprints.',
        'height_cm': 179, 'weight_kg': 71, 'leg_build': 0.95, 'arm_build': 0.95,
        'running_style': 'textbook', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 82, 'acceleration': 80, 'agility': 81, 'balance': 80, 'strength': 68,
            'stamina': 99, 'jumping_reach': 74, 'shot_power': 75, 'first_touch': 78,
            'dribbling': 76, 'passing': 80, 'finish': 72, 'technique': 78, 'heading': 72,
            'defend': 80, 'anticipation': 82, 'decision': 82, 'composure': 82,
            'bravery': 84, 'aggression': 78,
        },
    },
    'Technically gifted': {
        'summary': 'Silk first touch, elite passing/shooting accuracy, composure and ball control.',
        'height_cm': 177, 'weight_kg': 72, 'leg_build': 0.98, 'arm_build': 0.97,
        'running_style': 'loose_elbows', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 78, 'acceleration': 82, 'agility': 89, 'balance': 88, 'strength': 62,
            'stamina': 76, 'jumping_reach': 68, 'shot_power': 82, 'first_touch': 97,
            'dribbling': 96, 'passing': 96, 'finish': 91, 'technique': 98, 'heading': 68,
            'defend': 56, 'anticipation': 90, 'decision': 93, 'composure': 96,
            'bravery': 68, 'aggression': 58,
        },
    },
    'Physically weak': {
        'summary': 'Light frame with low strength, balance and stamina — easily knocked off stride.',
        'height_cm': 178, 'weight_kg': 62, 'leg_build': 0.89, 'arm_build': 0.88,
        'running_style': 'Automatic', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 72, 'acceleration': 72, 'agility': 72, 'balance': 40, 'strength': 30,
            'stamina': 50, 'jumping_reach': 44, 'shot_power': 54, 'first_touch': 74,
            'dribbling': 72, 'passing': 74, 'finish': 66, 'technique': 74, 'heading': 44,
            'defend': 42, 'anticipation': 70, 'decision': 72, 'composure': 65,
            'bravery': 38, 'aggression': 34,
        },
    },
    'Aerial specialist': {
        'summary': 'Towering target player built for vertical leap, contested headers and duels.',
        'height_cm': 196, 'weight_kg': 90, 'leg_build': 1.04, 'arm_build': 1.04,
        'running_style': 'long_strider', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 75, 'acceleration': 72, 'agility': 65, 'balance': 84, 'strength': 92,
            'stamina': 78, 'jumping_reach': 98, 'shot_power': 86, 'first_touch': 74,
            'dribbling': 66, 'passing': 70, 'finish': 82, 'technique': 72, 'heading': 97,
            'defend': 84, 'anticipation': 84, 'decision': 78, 'composure': 82,
            'bravery': 95, 'aggression': 86,
        },
    },
    'Goalkeeper': {
        'summary': 'Tall shot-stopper with elite reflexes, diving reach and handling.',
        'height_cm': 192, 'weight_kg': 86, 'leg_build': 1.02, 'arm_build': 1.04,
        'running_style': 'textbook', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 68, 'acceleration': 74, 'agility': 82, 'balance': 84, 'strength': 84,
            'stamina': 75, 'jumping_reach': 90, 'shot_power': 84, 'first_touch': 72,
            'dribbling': 55, 'passing': 74, 'finish': 45, 'technique': 70, 'heading': 65,
            'defend': 55, 'anticipation': 86, 'decision': 84, 'composure': 86,
            'bravery': 92, 'aggression': 74, 'gk_reflexes': 92, 'gk_diving': 91,
            'gk_handling': 90, 'gk_positioning': 91, 'gk_kicking': 86,
        },
    },
    'Ball-winning destroyer': {
        'summary': 'Relentless tackler who hunts duels, lunges cleanly and covers ground all match.',
        'height_cm': 181, 'weight_kg': 80, 'leg_build': 1.04, 'arm_build': 1.03,
        'running_style': 'tucked', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 81, 'acceleration': 83, 'agility': 79, 'balance': 87, 'strength': 89,
            'stamina': 94, 'jumping_reach': 80, 'shot_power': 79, 'first_touch': 76,
            'dribbling': 74, 'passing': 76, 'finish': 62, 'technique': 74, 'heading': 79,
            'defend': 95, 'anticipation': 89, 'decision': 82, 'composure': 78,
            'bravery': 95, 'aggression': 96,
        },
    },
    'Aggressive stopper': {
        'summary': 'Front-foot centre-back who steps out early for hard blocks, slides and headers.',
        'height_cm': 189, 'weight_kg': 89, 'leg_build': 1.06, 'arm_build': 1.06,
        'running_style': 'powerful', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 77, 'acceleration': 76, 'agility': 68, 'balance': 85, 'strength': 93,
            'stamina': 80, 'jumping_reach': 90, 'shot_power': 80, 'first_touch': 70,
            'dribbling': 62, 'passing': 72, 'finish': 58, 'technique': 68, 'heading': 91,
            'defend': 93, 'anticipation': 86, 'decision': 80, 'composure': 79,
            'bravery': 94, 'aggression': 92,
        },
    },
    'Sweeper defender': {
        'summary': 'Composed recovery centre-back with elite reading, sprint speed and calm passing.',
        'height_cm': 186, 'weight_kg': 80, 'leg_build': 1.00, 'arm_build': 0.99,
        'running_style': 'textbook', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 88, 'acceleration': 84, 'agility': 79, 'balance': 82, 'strength': 81,
            'stamina': 84, 'jumping_reach': 84, 'shot_power': 76, 'first_touch': 82,
            'dribbling': 76, 'passing': 85, 'finish': 60, 'technique': 82, 'heading': 83,
            'defend': 91, 'anticipation': 95, 'decision': 90, 'composure': 91,
            'bravery': 82, 'aggression': 72,
        },
    },
    'Inverted winger': {
        'summary': 'Sharp inside-cutting attacker with burst acceleration, close dribbling and curl.',
        'height_cm': 175, 'weight_kg': 70, 'leg_build': 0.98, 'arm_build': 0.96,
        'running_style': 'quick_stepper', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 92, 'acceleration': 95, 'agility': 94, 'balance': 89, 'strength': 60,
            'stamina': 82, 'jumping_reach': 70, 'shot_power': 83, 'first_touch': 90,
            'dribbling': 94, 'passing': 84, 'finish': 87, 'technique': 91, 'heading': 62,
            'defend': 48, 'anticipation': 84, 'decision': 82, 'composure': 85,
            'bravery': 70, 'aggression': 66,
        },
    },
    'Box-to-box engine': {
        'summary': 'Athletic two-way midfielder built for sustained sprints, duels and late runs.',
        'height_cm': 182, 'weight_kg': 77, 'leg_build': 1.02, 'arm_build': 1.00,
        'running_style': 'pumping_arms', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 84, 'acceleration': 84, 'agility': 82, 'balance': 84, 'strength': 81,
            'stamina': 96, 'jumping_reach': 80, 'shot_power': 83, 'first_touch': 82,
            'dribbling': 81, 'passing': 83, 'finish': 76, 'technique': 82, 'heading': 76,
            'defend': 82, 'anticipation': 84, 'decision': 84, 'composure': 83,
            'bravery': 86, 'aggression': 82,
        },
    },
    'Deep playmaker': {
        'summary': 'Press-resistant controller with elite touch, passing weight and composure.',
        'height_cm': 176, 'weight_kg': 70, 'leg_build': 0.96, 'arm_build': 0.96,
        'running_style': 'loose_elbows', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 68, 'acceleration': 72, 'agility': 84, 'balance': 86, 'strength': 64,
            'stamina': 84, 'jumping_reach': 66, 'shot_power': 79, 'first_touch': 95,
            'dribbling': 88, 'passing': 98, 'finish': 72, 'technique': 96, 'heading': 64,
            'defend': 72, 'anticipation': 94, 'decision': 96, 'composure': 96,
            'bravery': 74, 'aggression': 62,
        },
    },
    'Poacher / striker': {
        'summary': 'Explosive penalty-box finisher with razor anticipation and calm strikes.',
        'height_cm': 181, 'weight_kg': 76, 'leg_build': 1.01, 'arm_build': 0.99,
        'running_style': 'Automatic', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 86, 'acceleration': 91, 'agility': 86, 'balance': 84, 'strength': 75,
            'stamina': 76, 'jumping_reach': 82, 'shot_power': 88, 'first_touch': 87,
            'dribbling': 83, 'passing': 72, 'finish': 96, 'technique': 85, 'heading': 84,
            'defend': 42, 'anticipation': 95, 'decision': 88, 'composure': 93,
            'bravery': 84, 'aggression': 78,
        },
    },
    'Target man': {
        'summary': 'Physical hold-up striker who pins defenders, shields smoothly and attacks crosses.',
        'height_cm': 193, 'weight_kg': 92, 'leg_build': 1.08, 'arm_build': 1.07,
        'running_style': 'powerful', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 74, 'acceleration': 73, 'agility': 64, 'balance': 90, 'strength': 96,
            'stamina': 78, 'jumping_reach': 92, 'shot_power': 91, 'first_touch': 84,
            'dribbling': 72, 'passing': 76, 'finish': 86, 'technique': 79, 'heading': 95,
            'defend': 52, 'anticipation': 84, 'decision': 80, 'composure': 85,
            'bravery': 93, 'aggression': 88,
        },
    },
    'Overlapping fullback': {
        'summary': 'High-energy touchline runner combining recovery pace, stamina and clean tackling.',
        'height_cm': 178, 'weight_kg': 73, 'leg_build': 1.00, 'arm_build': 0.98,
        'running_style': 'pumping_arms', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 92, 'acceleration': 91, 'agility': 85, 'balance': 80, 'strength': 72,
            'stamina': 95, 'jumping_reach': 74, 'shot_power': 76, 'first_touch': 79,
            'dribbling': 82, 'passing': 82, 'finish': 64, 'technique': 80, 'heading': 70,
            'defend': 84, 'anticipation': 83, 'decision': 80, 'composure': 78,
            'bravery': 84, 'aggression': 80,
        },
    },
    'Youth prospect': {
        'summary': 'Lighter, developing academy player — useful for maturity & strength comparisons.',
        'height_cm': 174, 'weight_kg': 64, 'leg_build': 0.92, 'arm_build': 0.91,
        'running_style': 'quick_stepper', 'fitness': 100, 'sprint_load': 0,
        'ratings': {
            'pace': 82, 'acceleration': 84, 'agility': 85, 'balance': 62, 'strength': 50,
            'stamina': 72, 'jumping_reach': 64, 'shot_power': 66, 'first_touch': 76,
            'dribbling': 80, 'passing': 74, 'finish': 68, 'technique': 76, 'heading': 58,
            'defend': 56, 'anticipation': 68, 'decision': 64, 'composure': 60,
            'bravery': 62, 'aggression': 58,
        },
    },
}


def default_player_config(slot: str = 'a') -> dict:
    base = ARCHETYPES['Balanced']
    offsets = {
        'a': {'x': 24.0, 'y': 34.0, 'facing_deg': 0.0, 'move_deg': 0.0, 'target_x': 54.0, 'target_y': 34.0},
        'b': {'x': 29.0, 'y': 35.2, 'facing_deg': 180.0, 'move_deg': 180.0, 'target_x': 20.0, 'target_y': 34.0},
        'c': {'x': 27.0, 'y': 31.5, 'facing_deg': 0.0, 'move_deg': 0.0, 'target_x': 54.0, 'target_y': 31.5},
    }[slot]
    return {
        'engine': {},             # raw PhysicalPlayer field overrides, e.g. {"grip": .8, "reaction": .2, "capacity": {"top": 9}}
        'archetype': 'Balanced',
        'height_cm': base['height_cm'],
        'weight_kg': base['weight_kg'],
        'leg_build': base['leg_build'],
        'arm_build': base['arm_build'],
        'running_style': base['running_style'],
        'pure_style': False,
        'fitness': 100,
        'sprint_load': 0,
        'ratings': dict(base['ratings']),
        'x': offsets['x'],
        'y': offsets['y'],
        'speed_kmh': 0.0,
        'steady_speed': False,
        'fixed_anchor': False,
        'facing_deg': offsets['facing_deg'],
        'move_deg': offsets['move_deg'],
        'use_target': True,
        'target_x': offsets['target_x'],
        'target_y': offsets['target_y'],
        'stance': 'normal',       # normal, low_shield, side_on_shield, braced_wide
        'arm_action': 'none',     # none, bar_nearest, hold_nearest, shove_nearest
        'action': 'None',         # None, Brake, Turn, Turn on spot, Jump, ...
        'action_time': 0.6,
        'action_x': None,         # Optional spatial trigger X coordinate (m) for Brake / Turn
        'action_aim': 'auto',     # auto, ball, opponent, target, facing
        'turn_deg': 90.0,
        'slide_trail': 'fold',    # fold, along, apart
        'slide_drive': 0.5,
        'push_speed_kmh': 10.0,
        'push_dir_deg': 90.0,
    }


def default_config() -> dict:
    return {
        'mode': 'custom',
        'seed': 0,                # 0: engine defaults. Else drives player luck (falls, jumps) and strike execution error
        'preset_id': '',
        'use_preset_script': False,
        'player_count': 2,
        'duration_s': 3.0,
        'fps': 60,
        'detail': 'full',
        'gate_offset_m': 0.0,
        'ball_enabled': True,
        'ball': {
            'x': 32.0,
            'y': 34.0,
            'height_m': 0.0,
            'speed_kmh': 0.0,
            'direction_deg': 0.0,
            'elevation_deg': 0.0,
            'spin_side_rps': 0.0,
            'spin_top_rps': 0.0,
        },
        'env': {
            'pitch_grip': 0.97,
            'pitch_uneven': 0.0,
            'wetness': 0.0,
            'wind_kmh': 0.0,
            'wind_deg': 0.0,
            'temperature_c': 15.0,
            'ball_rolling_decel': 0.80,
            'ball_restitution': float(DEFAULT_SURFACE.restitution),
        },
        'players': {
            'a': default_player_config('a'),
            'b': default_player_config('b'),
            'c': default_player_config('c'),
        },
    }


def apply_archetype(pcfg: dict, name: str) -> dict:
    """``pcfg`` with archetype ``name`` applied: a pure copy, so applying it any number of times gives the same player."""
    a = ARCHETYPES[name]
    out = dict(pcfg, archetype=name, ratings=dict(a['ratings']))
    out.update({k: a[k] for k in ('height_cm', 'weight_kg', 'leg_build', 'arm_build', 'running_style', 'fitness', 'sprint_load')})
    return out


def _make_style(key: str, style_name: str | None, balance: float, leg_build: float, arm_build: float, pure_style: bool) -> Style:
    """Create a body.Style connecting running style and limb proportions to native C++."""
    if pure_style and style_name in GAIT_STYLES:
        centre = GAIT_STYLES[style_name]
        values = {}
        for name, (norm, spread, limit) in STYLE_SPREAD.items():
            z = max(-limit, min(limit, float(centre.get(name, 0.0))))
            values[name] = norm + spread * z
        values['arm_asymmetry'] = max(-0.25, min(0.25, values['arm_asymmetry']))
        values['arm_balance'] = 1.3 + (0.7 - 1.3) * min(1.0, max(0.0, balance / 99.0))
        limbs = (float(leg_build), float(leg_build), float(arm_build), float(arm_build))
        return Style(**values, limbs=limbs)

    base = movement_style(key, style_name, balance)
    nat = own_limbs(key) if (abs(leg_build - 1.0) < 1e-4 and abs(arm_build - 1.0) < 1e-4 and not pure_style) else (1.0, 1.0, 1.0, 1.0)
    limbs = (
        nat[0] * float(leg_build),
        nat[1] * float(leg_build),
        nat[2] * float(arm_build),
        nat[3] * float(arm_build),
    )
    return replace(base, limbs=limbs)


def build_engine_player(key: str, pcfg: dict, env: dict, other_keys: list[str], seed: int = 0) -> PhysicalPlayer:
    """Construct a Mainn PhysicalPlayer using match.players.Players as the single source of truth."""
    eng = Players()
    eng.players = {}
    eng.reserve = {}
    eng.sprint_load = {}
    eng.wet = {}
    eng.score = (0, 0)
    eng.variation = {key: 0}
    eng.entered = {}
    eng.minute = 1
    eng.role = lambda _: 'ST'

    profile = {attr: 75 for grp, attrs in GROUPS.items() if grp != 'Hidden' for attr in attrs}
    profile.update({attr: 12 for attr in GROUPS['Hidden']})
    for attr, val in pcfg.get('ratings', {}).items():
        profile[attr] = max(1, min(99, int(round(float(val)))))

    height_m = max(1.45, min(2.20, float(pcfg.get('height_cm', 180)) / 100.0))
    weight_kg = max(45.0, min(130.0, float(pcfg.get('weight_kg', 76))))
    fitness = max(35.0, min(100.0, float(pcfg.get('fitness', 100))))
    profile.update(height=height_m, mass=weight_kg, fitness=fitness, traits=[], form=0, pos='ST')

    eng.players[key] = profile
    eng.sprint_load[key] = max(0.0, min(36.0, float(pcfg.get('sprint_load', 0.0))))
    eng.wet[key] = max(0.0, min(1.0, float(env.get('wetness', 0.0))))

    raw_style = pcfg.get('running_style', 'Automatic')
    chosen_style = choose_gait_style(profile, key) if (not raw_style or raw_style == 'Automatic') else raw_style
    abilities = eng.abilities(key)

    x = float(pcfg.get('x', 24.0))
    y = float(pcfg.get('y', 34.0))
    speed_mps = max(0.0, float(pcfg.get('speed_kmh', 0.0))) / 3.6
    facing_rad = math.radians(float(pcfg.get('facing_deg', 0.0)))
    move_rad = math.radians(float(pcfg.get('move_deg', pcfg.get('facing_deg', 0.0))))
    vx = speed_mps * math.cos(move_rad)
    vy = speed_mps * math.sin(move_rad)

    if pcfg.get('use_target', True):
        tx = float(pcfg.get('target_x', x))
        ty = float(pcfg.get('target_y', y))
        target = (tx, ty)
        intent_facing = math.atan2(ty - y, tx - x) if math.hypot(tx - x, ty - y) > 0.25 else facing_rad
    else:
        if speed_mps > 0.05:
            target = (x + 60.0 * math.cos(move_rad), y + 60.0 * math.sin(move_rad))
            intent_facing = move_rad
        else:
            target = (x, y)
            intent_facing = facing_rad

    p = PhysicalPlayer(
        state=(x, y, vx, vy),
        facing=facing_rad,
        active=PlayerIntent(target, intent_facing, 0.0, 0.0),
        mass=weight_kg,
        height=height_m,
        strength=profile['strength'],
        balance=profile['balance'],
        gait_style=chosen_style,
        grip=max(0.2, min(1.3, float(env.get('pitch_grip', 0.97)))),
        turf=(max(0.0, min(0.4, float(env.get('pitch_uneven', 0.0)))), 1),
        luck=zlib.crc32(f'{seed}:{key}'.encode()) if seed else 0,
        **abilities,
    )
    raw = dict(pcfg.get('engine') or {})
    if raw:
        bad = set(raw) - {f.name for f in dataclasses.fields(PhysicalPlayer)}
        if bad: raise KeyError(f"players.{key}.engine: not PhysicalPlayer fields: {sorted(bad)}")
        if isinstance(raw.get('capacity'), dict): raw['capacity'] = {**(p.capacity or {}), **raw['capacity']}
        p = replace(p, **raw)

    if pcfg.get('steady_speed', False) and speed_mps > 0.05:
        cap = dict(p.capacity or {})
        cap['top'] = speed_mps
        cap['side_speed'] = min(float(cap.get('side_speed', speed_mps)), speed_mps)
        cap['back_speed'] = min(float(cap.get('back_speed', speed_mps)), speed_mps)
        p = replace(p, capacity=cap)

    p = pc.with_gait(key, p, 0.0)
    custom_style = _make_style(
        key,
        chosen_style,
        profile['balance'],
        float(pcfg.get('leg_build', 1.0)),
        float(pcfg.get('arm_build', 1.0)),
        bool(pcfg.get('pure_style', False)),
    )
    if p.gait is not None:
        p = replace(p, gait=replace(p.gait, style=custom_style))

    stance = pcfg.get('stance', 'normal')
    if stance == 'low_shield':
        p = replace(p, pose=BodyPose(facing_rad, (0.25, 0.0), (0.2, 0.25), ((0.0, 0.32), (0.0, -0.32)), 0.12))
    elif stance == 'side_on_shield':      # leaning into what comes from the right, that foot nearer
        p = replace(p, pose=BodyPose(facing_rad, (0.1, 0.4), (0.2, 0.25), ((0.0, 0.55), (0.0, -0.25)), 0.12))
    elif stance == 'braced_wide':
        p = replace(p, pose=BodyPose(facing_rad, (0.12, 0.25), (0.2, 0.25), ((0.05, 0.30), (0.05, -0.30)), 0.14))

    arm_act = pcfg.get('arm_action', 'none')
    if arm_act != 'none' and other_keys:
        other = other_keys[0]
        if arm_act == 'bar_nearest':
            p = replace(p, arms=(None, Reach(other, 0.5, 0.0)))
        elif arm_act == 'hold_nearest':
            p = replace(p, arms=(Reach(other, 0.0, 1.0), Reach(other, 0.0, 1.0)))
        elif arm_act == 'shove_nearest':
            p = replace(p, arms=(Reach(other, 1.0, 0.0), Reach(other, 1.0, 0.0)))

    return p, profile


# --- Scenario Preset Discovery across all 8 required categories ---

def _categorize_scn(key: str) -> str:
    if any(w in key for w in ('touch',)):
        return 'Ball control'
    if any(w in key for w in ('header', 'jump', 'air_headon')):
        return 'Jumping and aerial duels'
    if any(w in key for w in ('shield', 'arm_', 'hazard', 'bump_')):
        return 'Shoulder challenges'
    if any(w in key for w in ('slide', 'tackle', 'reach_round', 'headon', 'pile', 'trip_over', 'leg_to_leg', 'round_run', 'av_', 'hop_', 'sprint_')):
        return 'Tackles and collisions'
    if any(w in key for w in ('lone_side', 'lone_back', 'lone_front', 'lone_run', 'lone_sprint', 'lone_trip', 'lone_roll', 'lone_act', 'lone_braced', 'slip_fall', 'knock_getup')):
        return 'Balance and falling'
    if any(w in key for w in ('turn', 'cut', 'curve', 'stop', 'slip_')):
        return 'Braking and turning'
    return 'Running and acceleration'


def _friendly_title(key: str, raw_title: str) -> str:
    clean = raw_title.split(':')[0].strip()
    if len(clean) > 48:
        clean = clean[:46].rsplit(' ', 1)[0] + '…'
    return clean


def _custom_preset(
    pid: str,
    category: str,
    title: str,
    description: str,
    camera_yaw: float,
    overrides: dict,
) -> dict:
    return {
        'id': pid,
        'category': category,
        'title': title,
        'description': description,
        'source': 'engine',
        'camera_yaw': camera_yaw,
        'overrides': overrides,
    }


ENGINE_PRESETS = [
    _custom_preset(
        'eng_sprint_30m', 'Running and acceleration',
        '30 m Sprint Split Test (Side-by-Side)',
        'Two players accelerate from rest over 30 m on parallel lanes to compare split times and running styles.',
        -90,
        {
            'player_count': 2, 'duration_s': 5.0, 'ball_enabled': False,
            'players': {
                'a': {'archetype': 'Speedster', 'x': 20.0, 'y': 33.0, 'speed_kmh': 0.0, 'facing_deg': 0.0, 'move_deg': 0.0, 'use_target': True, 'target_x': 75.0, 'target_y': 33.0},
                'b': {'archetype': 'Explosive', 'x': 20.0, 'y': 35.0, 'speed_kmh': 0.0, 'facing_deg': 0.0, 'move_deg': 0.0, 'use_target': True, 'target_x': 75.0, 'target_y': 35.0},
            },
        },
    ),
    _custom_preset(
        'eng_sprint_100m', 'Running and acceleration',
        '100 m Full-Pitch Race',
        'Full 100 m sprint from X=2.5 m to X=102.5 m comparing top-end speed, stride length and cadence.',
        -90,
        {
            'player_count': 2, 'duration_s': 13.0, 'ball_enabled': False,
            'players': {
                'a': {'archetype': 'Speedster', 'running_style': 'long_strider', 'x': 2.5, 'y': 33.0, 'speed_kmh': 0.0, 'facing_deg': 0.0, 'move_deg': 0.0, 'use_target': True, 'target_x': 104.0, 'target_y': 33.0},
                'b': {'archetype': 'Speedster', 'running_style': 'quick_stepper', 'x': 2.5, 'y': 35.0, 'speed_kmh': 0.0, 'facing_deg': 0.0, 'move_deg': 0.0, 'use_target': True, 'target_x': 104.0, 'target_y': 35.0},
            },
        },
    ),
    _custom_preset(
        'eng_505_agility', 'Braking and turning',
        '505 Agility Shuttle Test (15 m Approach, 5 m Gate)',
        'Standing start 0.30 m behind start gate (x=20.3 m): A sprints flat out, is told to turn at x=28.25 m so its foot reaches a line about 15 m from the gate, and returns; timed over the 5 m before that line and back. B runs linear sprint for COD deficit.',
        -80,
        {
            'player_count': 2, 'duration_s': 7.5, 'ball_enabled': False, 'gate_offset_m': 0.3,
            'players': {
                'a': {
                    'archetype': 'Custom', 'height_cm': 178, 'weight_kg': 76.0,
                    'running_style': 'textbook', 'pure_style': True,
                    'ratings': sb.uniform_ratings(65),
                    'x': 20.0, 'y': 33.0, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': True, 'target_x': 60.0, 'target_y': 33.0,
                    'action': 'Turn', 'action_x': 28.25, 'action_time': 0.0, 'turn_deg': 180.0,
                },
                'b': {
                    'archetype': 'Custom', 'height_cm': 178, 'weight_kg': 76.0,
                    'running_style': 'textbook', 'pure_style': True,
                    'ratings': sb.uniform_ratings(65),
                    'x': 20.0, 'y': 35.5, 'speed_kmh': 0.0,
                    'facing_deg': 0.0, 'move_deg': 0.0,
                    'use_target': True, 'target_x': 55.0, 'target_y': 35.5,
                },
            },
        },
    ),
    _custom_preset(
        'eng_shoulder_race', 'Shoulder challenges',
        'Shoulder-to-Shoulder Loose Ball Race',
        'Powerhouse and Speedster, level, after one ball rolling away: they lean on each other all the way to it.',
        -35,
        {
            'player_count': 2, 'duration_s': 3.0, 'ball_enabled': True,
            'ball': {'x': 31.0, 'y': 34.0, 'height_m': 0.0, 'speed_kmh': 24.0, 'direction_deg': 0.0, 'elevation_deg': 0.0},
            'players': {
                'a': {'archetype': 'Speedster', 'x': 22.0, 'y': 33.68, 'speed_kmh': 14.0, 'facing_deg': 0.0, 'move_deg': 0.0, 'use_target': True, 'target_x': 41.0, 'target_y': 34.0},
                'b': {'archetype': 'Powerhouse', 'x': 22.0, 'y': 34.32, 'speed_kmh': 14.0, 'facing_deg': 0.0, 'move_deg': 0.0, 'use_target': True, 'target_x': 41.0, 'target_y': 34.0},
            },
        },
    ),
    # Contests between two equal players: change one rating of one of them to see what it is worth.
    _custom_preset(
        'eng_barge', 'Shoulder challenges',
        'Side-by-Side Shoulder Barge',
        'Two equal players running level at 18 km/h come together shoulder to shoulder.',
        -35,
        {
            'player_count': 2, 'duration_s': 2.0, 'ball_enabled': False,
            'players': {
                'a': {'archetype': 'Balanced', 'x': 22.0, 'y': 33.45, 'speed_kmh': 18.0, 'facing_deg': 0.0, 'move_deg': 12.0, 'use_target': True, 'target_x': 42.0, 'target_y': 36.0},
                'b': {'archetype': 'Balanced', 'x': 22.0, 'y': 34.55, 'speed_kmh': 18.0, 'facing_deg': 0.0, 'move_deg': -12.0, 'use_target': True, 'target_x': 42.0, 'target_y': 32.0},
            },
        },
    ),
    _custom_preset(
        'eng_shield', 'Shoulder challenges',
        'Shielding: Defender Arrives in the Side',
        'Red stands side-on over the ball, low and with an arm out; an equal defender jogs in and leans on him.',
        -60,
        {
            'player_count': 2, 'duration_s': 2.5, 'ball_enabled': True,
            'ball': {'x': 29.0, 'y': 34.15, 'height_m': 0.0, 'speed_kmh': 0.0, 'direction_deg': 0.0, 'elevation_deg': 0.0},
            'players': {
                'a': {'archetype': 'Balanced', 'x': 30.0, 'y': 34.0, 'speed_kmh': 0.0, 'facing_deg': 90.0, 'move_deg': 90.0, 'use_target': True, 'target_x': 30.0, 'target_y': 34.0, 'stance': 'side_on_shield', 'arm_action': 'bar_nearest'},
                'b': {'archetype': 'Balanced', 'x': 31.6, 'y': 34.05, 'speed_kmh': 5.0, 'facing_deg': 180.0, 'move_deg': 180.0, 'use_target': True, 'target_x': 29.0, 'target_y': 34.05},
            },
        },
    ),
    _custom_preset(
        'eng_jostle', 'Shoulder challenges',
        'Jostling for the Same Spot',
        'Two equal players, side by side at a walk with an arm across, both want the same place.',
        -35,
        {
            'player_count': 2, 'duration_s': 2.5, 'ball_enabled': False,
            'players': {
                'a': {'archetype': 'Balanced', 'x': 28.5, 'y': 33.65, 'speed_kmh': 5.0, 'facing_deg': 0.0, 'move_deg': 0.0, 'use_target': True, 'target_x': 31.0, 'target_y': 34.0, 'arm_action': 'bar_nearest'},
                'b': {'archetype': 'Balanced', 'x': 28.5, 'y': 34.35, 'speed_kmh': 5.0, 'facing_deg': 0.0, 'move_deg': 0.0, 'use_target': True, 'target_x': 31.0, 'target_y': 34.0, 'arm_action': 'bar_nearest'},
            },
        },
    ),
    _custom_preset(
        'eng_dribble_carry', 'Ball control',
        'Close-Control Dribble Carry',
        'Technically gifted player carrying and touching the ball at pace using plan_carry_touch.',
        -70,
        {
            'player_count': 1, 'duration_s': 3.2, 'ball_enabled': True,
            'ball': {'x': 24.75, 'y': 34.0, 'height_m': 0.0, 'speed_kmh': 10.0, 'direction_deg': 0.0, 'elevation_deg': 0.0},
            'players': {
                'a': {'archetype': 'Technically gifted', 'x': 24.0, 'y': 34.0, 'speed_kmh': 12.0, 'facing_deg': 0.0, 'move_deg': 0.0, 'use_target': True, 'target_x': 48.0, 'target_y': 34.0, 'action': 'Dribble carry', 'action_time': 0.05},
            },
        },
    ),
    _custom_preset(
        'eng_1v1_ground_duel', 'Ball control',
        '1v1 Dribble vs Standing Tackle Duel',
        'Live GroundDuel solver: Red carries the ball towards space while Blue times a standing challenge.',
        -65,
        {
            'player_count': 2, 'duration_s': 3.2, 'ball_enabled': True,
            'ball': {'x': 25.65, 'y': 34.0, 'height_m': 0.0, 'speed_kmh': 12.0, 'direction_deg': 0.0, 'elevation_deg': 0.0},
            'players': {
                'a': {'archetype': 'Technically gifted', 'x': 25.0, 'y': 34.0, 'speed_kmh': 16.0, 'facing_deg': 0.0, 'move_deg': 0.0, 'use_target': True, 'target_x': 45.0, 'target_y': 34.0, 'action': 'Dribble carry', 'action_time': 0.0},
                'b': {'archetype': 'Balanced', 'x': 30.2, 'y': 34.25, 'speed_kmh': 6.0, 'facing_deg': 180.0, 'move_deg': 180.0, 'use_target': True, 'target_x': 25.0, 'target_y': 34.0, 'action': 'Standing tackle', 'action_time': 0.05},
            },
        },
    ),
    _custom_preset(
        'eng_aerial_trap', 'Ball control',
        'Dropping High Ball First-Touch Control',
        'Player cushions a high dropping pass with foot/thigh/chest via plan_receiving_control.',
        -75,
        {
            'player_count': 1, 'duration_s': 2.5, 'ball_enabled': True,
            'ball': {'x': 36.0, 'y': 34.12, 'height_m': 2.4, 'speed_kmh': 34.0, 'direction_deg': 180.0, 'elevation_deg': 8.0},
            'players': {
                'a': {'archetype': 'Technically gifted', 'x': 24.0, 'y': 34.0, 'speed_kmh': 0.0, 'facing_deg': 0.0, 'move_deg': 0.0, 'use_target': True, 'target_x': 24.0, 'target_y': 34.0, 'action': 'First-touch receive', 'action_time': 0.02},
            },
        },
    ),
    _custom_preset(
        'eng_aerial_cross_duel', 'Jumping and aerial duels',
        'Cross & Contested Aerial Header',
        'In-swinging aerial ball met by two leaping players (Aerial specialist vs Balanced defender).',
        -30,
        {
            'player_count': 2, 'duration_s': 2.4, 'ball_enabled': True,
            'ball': {'x': 92.0, 'y': 22.0, 'height_m': 0.4, 'speed_kmh': 48.0, 'direction_deg': 82.0, 'elevation_deg': 24.0},
            'players': {
                'a': {'archetype': 'Aerial specialist', 'x': 93.5, 'y': 33.7, 'speed_kmh': 8.0, 'facing_deg': 0.0, 'move_deg': 0.0, 'use_target': True, 'target_x': 96.0, 'target_y': 33.8, 'action': 'Jump', 'action_time': 0.45},
                'b': {'archetype': 'Powerhouse', 'x': 94.1, 'y': 34.3, 'speed_kmh': 5.0, 'facing_deg': 180.0, 'move_deg': 180.0, 'use_target': True, 'target_x': 93.5, 'target_y': 34.1, 'action': 'Jump', 'action_time': 0.50},
            },
        },
    ),
    _custom_preset(
        'eng_ground_pass_receive', 'Passing and shooting',
        'Crisp Ground Pass & First-Touch Cushion',
        'Red strikes a ground pass using launch_delivery; Blue cushions the arrival with plan_receiving_control.',
        -75,
        {
            'player_count': 2, 'duration_s': 2.8, 'ball_enabled': True,
            'ball': {'x': 35.45, 'y': 34.0, 'height_m': 0.0, 'speed_kmh': 0.0, 'direction_deg': 0.0, 'elevation_deg': 0.0},
            'players': {
                'a': {'archetype': 'Technically gifted', 'x': 34.8, 'y': 34.1, 'speed_kmh': 5.0, 'facing_deg': 0.0, 'move_deg': 0.0, 'use_target': True, 'target_x': 52.0, 'target_y': 34.0, 'action': 'Ground pass', 'action_time': 0.15},
                'b': {'archetype': 'Balanced', 'x': 52.0, 'y': 34.0, 'speed_kmh': 0.0, 'facing_deg': 180.0, 'move_deg': 180.0, 'use_target': True, 'target_x': 52.0, 'target_y': 34.0, 'action': 'First-touch receive', 'action_time': 0.20},
            },
        },
    ),
    _custom_preset(
        'eng_chipped_pass', 'Passing and shooting',
        'Lofted Switch Pass Over Defender (3 Players)',
        'Red chips a pass over Blue pressing in midfield to Green waiting in space.',
        -65,
        {
            'player_count': 3, 'duration_s': 3.4, 'ball_enabled': True,
            'ball': {'x': 38.5, 'y': 30.0, 'height_m': 0.0, 'speed_kmh': 0.0, 'direction_deg': 15.0, 'elevation_deg': 28.0},
            'players': {
                'a': {'archetype': 'Technically gifted', 'x': 37.9, 'y': 30.0, 'speed_kmh': 4.0, 'facing_deg': 18.0, 'move_deg': 18.0, 'use_target': True, 'target_x': 60.0, 'target_y': 38.0, 'action': 'Chipped pass', 'action_time': 0.12},
                'b': {'archetype': 'Balanced', 'x': 47.0, 'y': 33.5, 'speed_kmh': 12.0, 'facing_deg': -160.0, 'move_deg': -160.0, 'use_target': True, 'target_x': 38.5, 'target_y': 30.0},
                'c': {'archetype': 'Speedster', 'x': 59.5, 'y': 38.0, 'speed_kmh': 0.0, 'facing_deg': -162.0, 'move_deg': -162.0, 'use_target': True, 'target_x': 59.5, 'target_y': 38.0, 'action': 'First-touch receive', 'action_time': 0.20},
            },
        },
    ),
    _custom_preset(
        'eng_driven_shot_keeper', 'Passing and shooting',
        'Driven Box Shot vs Goalkeeper Dive',
        'Explosive striker fires a driven shot towards the corner at X=105 m; Blue goalkeeper plans a dive save via plan_keeper.',
        -125,
        {
            'player_count': 2, 'duration_s': 2.4, 'ball_enabled': True,
            'ball': {'x': 88.5, 'y': 33.2, 'height_m': 0.0, 'speed_kmh': 0.0, 'direction_deg': 6.0, 'elevation_deg': 8.0},
            'players': {
                'a': {'archetype': 'Explosive', 'x': 87.8, 'y': 33.2, 'speed_kmh': 11.0, 'facing_deg': 4.0, 'move_deg': 4.0, 'use_target': True, 'target_x': 105.0, 'target_y': 35.8, 'action': 'Driven shot', 'action_time': 0.12},
                'b': {'archetype': 'Goalkeeper', 'x': 103.6, 'y': 34.0, 'speed_kmh': 0.0, 'facing_deg': 180.0, 'move_deg': 180.0, 'use_target': True, 'target_x': 103.6, 'target_y': 34.0, 'action': 'Goalkeeper save', 'action_time': 0.15},
            },
        },
    ),
    _custom_preset(
        'eng_finesse_shot_keeper', 'Passing and shooting',
        'Curled Finesse Shot Outside Box vs Keeper (3 Players)',
        'Technically gifted attacker curls a side-spinning shot past a defender towards the far corner against a diving keeper.',
        -135,
        {
            'player_count': 3, 'duration_s': 2.6, 'ball_enabled': True,
            'ball': {'x': 84.0, 'y': 29.5, 'height_m': 0.0, 'speed_kmh': 0.0, 'direction_deg': 16.0, 'elevation_deg': 15.0},
            'players': {
                'a': {'archetype': 'Technically gifted', 'x': 83.3, 'y': 29.4, 'speed_kmh': 9.0, 'facing_deg': 14.0, 'move_deg': 14.0, 'use_target': True, 'target_x': 105.0, 'target_y': 36.2, 'action': 'Finesse shot', 'action_time': 0.12},
                'b': {'archetype': 'Goalkeeper', 'x': 103.8, 'y': 34.0, 'speed_kmh': 0.0, 'facing_deg': 180.0, 'move_deg': 180.0, 'use_target': True, 'target_x': 103.8, 'target_y': 34.0, 'action': 'Goalkeeper save', 'action_time': 0.15},
                'c': {'archetype': 'Powerhouse', 'x': 88.0, 'y': 31.2, 'speed_kmh': 14.0, 'facing_deg': -165.0, 'move_deg': -165.0, 'use_target': True, 'target_x': 84.0, 'target_y': 29.5},
            },
        },
    ),
]

CATEGORY_ORDER = [
    'Running and acceleration',
    'Braking and turning',
    'Shoulder challenges',
    'Tackles and collisions',
    'Balance and falling',
    'Jumping and aerial duels',
    'Ball control',
    'Passing and shooting',
]


@functools.lru_cache(maxsize=1)
def discover_presets() -> list[dict]:
    """Return all benchmark, engine, and scenes.py presets grouped cleanly across the 8 categories."""
    items = []
    for bp in sb.BENCHMARK_PRESETS:
        items.append({
            'id': bp['id'],
            'category': bp['category'],
            'title': bp['title'],
            'description': bp['description'],
            'source': 'benchmark',
            'tier': bp['tier'],
            'camera_yaw': float(bp['camera_yaw']),
            'benchmark': bp['benchmark'],
        })
    for ep in ENGINE_PRESETS:
        meta = sb.EXISTING_PRESET_BENCHMARKS.get(ep['id'], {})
        entry = {
            'id': ep['id'],
            'category': ep['category'],
            'title': ep['title'],
            'description': ep['description'],
            'source': 'engine',
            'tier': meta.get('tier', 'exploratory'),
            'camera_yaw': float(ep['camera_yaw']),
        }
        if 'benchmark' in meta:
            entry['benchmark'] = meta['benchmark']
        items.append(entry)
    for key, entry in scenes.SCN.items():
        raw_title, na, nb, _, yaw, _ = entry
        cat = _categorize_scn(key)
        meta = sb.EXISTING_PRESET_BENCHMARKS.get(key, {})
        item = {
            'id': key,
            'category': cat,
            'title': _friendly_title(key, raw_title),
            'description': raw_title,
            'source': 'scenes',
            'tier': meta.get('tier', 'exploratory'),
            'role_a': na,
            'role_b': None if nb == 'x' else nb,
            'camera_yaw': float(yaw),
        }
        if 'benchmark' in meta:
            item['benchmark'] = meta['benchmark']
        items.append(item)
    cat_rank = {c: i for i, c in enumerate(CATEGORY_ORDER)}
    src_rank = {'benchmark': 0, 'engine': 1, 'scenes': 2}
    items.sort(key=lambda x: (cat_rank.get(x['category'], 99), src_rank.get(x['source'], 9), x['title']))
    return items


def _deep_merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


_SCN_INIT_PLAYERS: dict[str, dict] = {}
_LAST_SCN_RUN: tuple[str, list, dict] | None = None


def _run_scn_capture(preset_id: str, make, lone: bool, cancel_event=None, progress_cb=None):
    """Run an SCN preset builder once while capturing per-tick pushes."""
    push_log: dict[int, dict[str, list]] = {}
    if progress_cb:
        progress_cb(0.15, f'Running engine preset {preset_id}…')
    orig_tick = pc.advance_tick
    tick_counter = [0]

    def watched_tick(ball, players, **how):
        if cancel_event is not None and cancel_event.is_set():
            raise InterruptedError('Simulation cancelled')
        out = orig_tick(ball, players, **how)
        pushes = {k: plist for k, plist in pc.last_pushes(out[1]).items() if plist}
        if pushes:
            push_log[tick_counter[0]] = pushes
        tick_counter[0] += 1
        return out

    pc.advance_tick = watched_tick
    try:
        rows = make()
    finally:
        pc.advance_tick = orig_tick
    if lone:
        rows = [(t, {'a': p['a']}, b) for t, p, b in rows]
    return rows, push_log


# Delayed-callback SCN presets whose actions fire after t=0 (mirroring tools/viz/scenes.py).
_SCN_KNOCK_MAP = {
    'lone_side': (2.6, 90),
    'lone_back': (2.4, 180),
    'lone_front': (4.0, 0),
    'lone_run': (2.8, 60),
    'lone_sprint': (2.8, 75),
}
_SCN_TRIP_TIME = {
    'lone_trip4': 0.60,
    'lone_trip7': 0.65,
    'lone_trip7b': 0.70,
    'lone_trip9': 0.60,
    'lone_roll9': 0.59,
    'lone_act7': 0.45,
    'lone_trip_free': 0.55,
}
_SCN_SOLO_ACTION = {
    'lone_turn90': ('Turn on spot', 0.20, 90),
    'lone_turn180': ('Turn on spot', 0.20, 180),
    'lone_cut90': ('Turn', 0.20, 90),
    'lone_cut_front': ('Turn', 0.20, 90),
    'lone_cut60': ('Turn', 0.20, 60),
    'lone_stop': ('Brake', 0.20, None),
}


@functools.lru_cache(maxsize=128)
def _inspect_scn_initial(preset_id: str) -> dict:
    """Run the existing SCN builder once to inspect exact initial t=0 physical state & duration."""
    global _LAST_SCN_RUN
    title, na, nb, make, yaw, _ = scenes.SCN[preset_id]
    lone = (nb == 'x') or preset_id.startswith('lone')
    rows, push_log = _run_scn_capture(preset_id, make, lone)
    _SCN_INIT_PLAYERS[preset_id] = copy.deepcopy(rows[0][1])
    _LAST_SCN_RUN = (preset_id, rows, push_log)
    t0, pl0, ball0 = rows[0]
    t_end = rows[-1][0]
    dur = max(0.8, round(float(t_end - t0), 2))

    cfg = default_config()
    cfg['mode'] = 'custom'
    cfg['preset_id'] = preset_id
    cfg['use_preset_script'] = True
    cfg['player_count'] = 1 if (lone or 'b' not in pl0) else min(3, len(pl0))
    cfg['duration_s'] = dur

    bx, by, bz = ball0.position
    bvx, bvy, bvz = ball0.velocity
    bspeed = math.hypot(bvx, bvy, bvz)
    # Check if ball was parked far off-pitch (80, 10) or (80, 60) as dummy in scenes.py
    ball_parked = (abs(bx - 80.0) < 0.05 and abs(by - 10.0) < 0.05) or (abs(bx - 80.0) < 0.05 and abs(by - 60.0) < 0.05)
    cfg['ball_enabled'] = not ball_parked
    cfg['ball'].update({
        'x': round(float(bx if not ball_parked else pl0['a'].position[0] + 2.0), 2),
        'y': round(float(by if not ball_parked else pl0['a'].position[1]), 2),
        'height_m': round(max(0.0, float(bz) - BALL_RADIUS), 2),
        'speed_kmh': round(bspeed * 3.6, 2),
        'direction_deg': round(math.degrees(math.atan2(bvy, bvx)), 1) if bspeed > 0.05 else 0.0,
        'elevation_deg': round(math.degrees(math.asin(max(-1.0, min(1.0, bvz / bspeed)))), 1) if bspeed > 0.05 else 0.0,
    })

    first_p = pl0['a']
    cfg['env']['pitch_grip'] = round(float(first_p.grip), 2)
    cfg['env']['pitch_uneven'] = round(float(first_p.turf[0]), 2)
    cfg['env']['wetness'] = round(float(first_p.wet), 2)

    for k in ('a', 'b', 'c'):
        if k not in pl0 or (lone and k != 'a'):
            continue
        p = pl0[k]
        px, py, pvx, pvy = p.state
        spd = math.hypot(pvx, pvy)
        f_deg = math.degrees(p.facing)
        m_deg = math.degrees(math.atan2(pvy, pvx)) if spd > 0.05 else f_deg
        tx, ty = p.active.target
        pcfg = cfg['players'][k]
        pcfg.update({
            'archetype': 'Custom',
            'height_cm': round(float(p.height * 100.0)),
            'weight_kg': round(float(p.mass)),
            'running_style': p.gait_style if p.gait_style in GAIT_STYLES else 'Automatic',
            'x': round(float(px), 2),
            'y': round(float(py), 2),
            'speed_kmh': round(spd * 3.6, 2),
            'facing_deg': round(f_deg, 1),
            'move_deg': round(m_deg, 1),
            'use_target': True,
            'target_x': round(float(tx), 2),
            'target_y': round(float(ty), 2),
            'stance': 'low_shield' if p.pose is not None else 'normal',
        })
        if p.strength is not None:
            pcfg['ratings']['strength'] = max(1, min(99, round(float(p.strength))))
        if p.balance is not None:
            pcfg['ratings']['balance'] = max(1, min(99, round(float(p.balance))))
        pcfg['ratings']['bravery'] = max(1, min(99, round(float(p.bravery * 99.0))))
        if p.reading is not None:
            pcfg['ratings']['anticipation'] = max(1, min(99, round(float(p.reading * 99.0))))
        if p.judgement is not None:
            pcfg['ratings']['decision'] = max(1, min(99, round(float(p.judgement * 99.0))))
        # Infer the preset's native action so editing height/direction/placement keeps the action firing.
        inferred_action = None
        if p.dive is not None and getattr(p.dive, 'ground_decel', 0):
            inferred_action = 'Sliding tackle'
            pcfg['action_time'] = round(max(0.0, float(getattr(p.dive, 'launch', 0.0))), 2)
            pcfg['slide_trail'] = getattr(p.dive, 'trail', 'fold') or 'fold'
            pcfg['action_aim'] = 'target' if ball_parked else 'auto'
        elif p.control is not None and getattr(p.control, 'action', None) == 'tackle_contact':
            inferred_action = 'Standing tackle'
            pcfg['action_time'] = 0.0
            pcfg['action_aim'] = 'target' if ball_parked else 'auto'
        elif preset_id.startswith('lone_touch_') and k == 'a':
            inferred_action = 'First-touch receive'
            pcfg['action_time'] = 0.0
        elif k == 'a' and any(preset_id.startswith(pref) for pref in ('slide_', 'sprint_', 'hop_', 'av_')):
            inferred_action = 'Sliding tackle'
            pcfg['action_time'] = 0.0
            pcfg['slide_trail'] = 'apart' if 'scissors' in preset_id else 'fold'
            pcfg['slide_drive'] = 1.0 if 'scissors' in preset_id else 0.5
            pcfg['action_aim'] = 'target' if ball_parked else 'auto'
        elif p.jump is not None:
            inferred_action = 'Jump'
            pcfg['action_time'] = round(max(0.0, float(getattr(p.jump, 'launch', 0.0))), 2)
        elif k == 'a' and preset_id in _SCN_KNOCK_MAP:
            dv_mps, ang_deg = _SCN_KNOCK_MAP[preset_id]
            inferred_action = 'Sudden push'
            pcfg['action_time'] = 0.20
            pcfg['push_speed_kmh'] = round(dv_mps * 3.6, 1)
            pcfg['push_dir_deg'] = float(ang_deg)
        elif k == 'a' and preset_id in _SCN_TRIP_TIME:
            inferred_action = 'Fall / trip'
            pcfg['action_time'] = _SCN_TRIP_TIME[preset_id]
            pcfg['push_dir_deg'] = 0.0
        elif preset_id == 'header':
            inferred_action = 'Jump'
            pcfg['action_time'] = 0.40
        elif preset_id == 'header_run':
            inferred_action = 'Jump'
            pcfg['action_time'] = 0.40 if k == 'a' else 0.45
        elif k == 'a' and (preset_id.startswith('lone_header_') or preset_id in ('lone_jump', 'lone_jumprun')):
            inferred_action = 'Jump'
            pcfg['action_time'] = 0.50
        elif k == 'a' and preset_id in _SCN_SOLO_ACTION:
            act_name, act_t, turn_deg = _SCN_SOLO_ACTION[preset_id]
            inferred_action = act_name
            pcfg['action_time'] = act_t
            if turn_deg is not None:
                pcfg['turn_deg'] = float(turn_deg)
        if inferred_action:
            pcfg['action'] = inferred_action
    # Preserve explicit SCN preset rating arguments (e.g. lone_touch_40/70/95, lone_header_0..5)
    if preset_id.startswith('lone_touch_'):
        try:
            ft_val = max(1, min(99, int(preset_id.rsplit('_', 1)[-1])))
            cfg['players']['a']['ratings']['first_touch'] = ft_val
            cfg['players']['a']['ratings']['composure'] = 70
        except ValueError:
            pass
    elif preset_id.startswith('lone_header_'):
        suffix = preset_id.rsplit('_', 1)[-1]
        bal_seq = (35, 50, 65, 75, 85, 95)
        if suffix.isdigit() and 0 <= int(suffix) < len(bal_seq):
            cfg['players']['a']['ratings']['balance'] = bal_seq[int(suffix)]
    meta = sb.EXISTING_PRESET_BENCHMARKS.get(preset_id, {})
    return {
        'config': cfg,
        'camera_yaw': float(yaw),
        'title': title,
        'tier': meta.get('tier', 'exploratory'),
        'benchmark': meta.get('benchmark'),
    }


def extract_preset_config(preset_id: str) -> dict:
    """Return an editable studio configuration populated from any benchmark, engine, or SCN preset."""
    for bp in sb.BENCHMARK_PRESETS:
        if bp['id'] == preset_id:
            cfg = _deep_merge(default_config(), bp['overrides'])
            cfg['preset_id'] = preset_id
            cfg['use_preset_script'] = False
            for slot in ('a', 'b', 'c'):
                mine = bp['overrides'].get('players', {}).get(slot, {})
                arch = cfg['players'][slot].get('archetype')
                if arch in ARCHETYPES:
                    cfg['players'][slot] = _deep_merge(apply_archetype(cfg['players'][slot], arch), mine)
            return {
                'config': cfg,
                'camera_yaw': bp['camera_yaw'],
                'title': bp['title'],
                'tier': bp['tier'],
                'benchmark': copy.deepcopy(bp['benchmark']),
            }

    for ep in ENGINE_PRESETS:
        if ep['id'] == preset_id:
            cfg = _deep_merge(default_config(), ep['overrides'])
            cfg['preset_id'] = preset_id
            cfg['use_preset_script'] = False
            for slot in ('a', 'b', 'c'):
                mine = ep['overrides'].get('players', {}).get(slot, {})
                if cfg['players'][slot].get('archetype') in ARCHETYPES:
                    cfg['players'][slot] = _deep_merge(apply_archetype(cfg['players'][slot], cfg['players'][slot]['archetype']), mine)
            meta = sb.EXISTING_PRESET_BENCHMARKS.get(preset_id, {})
            return {
                'config': cfg,
                'camera_yaw': ep['camera_yaw'],
                'title': ep['title'],
                'tier': meta.get('tier', 'exploratory'),
                'benchmark': copy.deepcopy(meta.get('benchmark')),
            }

    if preset_id in scenes.SCN:
        return copy.deepcopy(_inspect_scn_initial(preset_id))
    raise KeyError(f'Unknown preset: {preset_id}')


def _build_ball_and_world(cfg: dict):
    bcfg = cfg.get('ball', {})
    env = cfg.get('env', {})
    if cfg.get('ball_enabled', True):
        bx = float(bcfg.get('x', 32.0))
        by = float(bcfg.get('y', 34.0))
        bz = BALL_RADIUS + max(0.0, float(bcfg.get('height_m', 0.0)))
        spd = max(0.0, float(bcfg.get('speed_kmh', 0.0))) / 3.6
        d_rad = math.radians(float(bcfg.get('direction_deg', 0.0)))
        e_rad = math.radians(max(-85.0, min(85.0, float(bcfg.get('elevation_deg', 0.0)))))
        horiz = spd * math.cos(e_rad)
        vx, vy, vz = horiz * math.cos(d_rad), horiz * math.sin(d_rad), spd * math.sin(e_rad)
        side_w = float(bcfg.get('spin_side_rps', 0.0)) * math.tau
        top_w = float(bcfg.get('spin_top_rps', 0.0)) * math.tau
        spin = (-top_w * math.sin(d_rad), top_w * math.cos(d_rad), side_w)
        ball = BallState((bx, by, bz), (vx, vy, vz), spin)
    else:
        ball = BallState((-50.0, -50.0, BALL_RADIUS))

    wind_mps = max(0.0, float(env.get('wind_kmh', 0.0))) / 3.6
    wind_rad = math.radians(float(env.get('wind_deg', 0.0)))
    atmosphere = Atmosphere(
        wind=(wind_mps * math.cos(wind_rad), wind_mps * math.sin(wind_rad), 0.0),
        temperature_c=max(-20.0, min(50.0, float(env.get('temperature_c', 15.0)))),
    )
    surface = replace(
        DEFAULT_SURFACE,
        rolling_decel=max(0.1, min(3.0, float(env.get('ball_rolling_decel', 0.80)))),
        restitution=max(0.2, min(0.95, float(env.get('ball_restitution', DEFAULT_SURFACE.restitution)))),
        sliding=True,
    )
    return ball, surface, atmosphere


def _with_edits(scene: PhysicalPlayer, as_shown: PhysicalPlayer, edited: PhysicalPlayer) -> PhysicalPlayer:
    """The scene's own player with what the user edited: whatever differs between the studio's player for the settings
    the scene was shown with (``as_shown``) and for the edited ones."""
    changes = {}
    for name in (f.name for f in dataclasses.fields(PhysicalPlayer)):
        own, was, now = (getattr(p, name) for p in (scene, as_shown, edited))
        if was == now: continue
        if name == 'capacity': own = own or scenes.L   # a player without limits of his own moves by the scenes'
        if all(isinstance(v, dict) for v in (own, was, now)): now = {**own, **{k: v for k, v in now.items() if was.get(k) != v}}
        changes[name] = now
    return replace(scene, **changes)


def _run_edited_scn_preset(cfg: dict, cancel_event=None, progress_cb=None):
    """Run an existing SCN preset while applying any user edits (attributes, positions, 3rd player, duration)."""
    global _LAST_SCN_RUN
    preset_id = cfg['preset_id']
    base_snap = _inspect_scn_initial(preset_id)['config']
    # If the user left everything identical to the SCN snapshot, run SCN directly while capturing pushes;
    # if they edited positions, speeds, ratings, player count, ball or environment, run our unified clock seeded from SCN's initial pose/control!
    _, _, nb, make, _, _ = scenes.SCN[preset_id]
    lone = (nb == 'x') or preset_id.startswith('lone')

    unchanged = (
        cfg.get('player_count') == base_snap.get('player_count')
        and abs(float(cfg.get('duration_s', 0)) - float(base_snap.get('duration_s', 0))) < 0.05
        and cfg.get('ball_enabled') == base_snap.get('ball_enabled')
        and cfg.get('ball') == base_snap.get('ball')
        and cfg.get('env') == base_snap.get('env')
        and all(
            cfg['players'][k] == base_snap['players'][k]
            for k in ('a', 'b', 'c')[:int(cfg.get('player_count', 2))]
        )
    )

    if unchanged:
        if cancel_event is None and _LAST_SCN_RUN is not None and _LAST_SCN_RUN[0] == preset_id:
            _, rows, push_log = _LAST_SCN_RUN
            _LAST_SCN_RUN = None
            return rows, push_log, {}
        rows, push_log = _run_scn_capture(preset_id, make, lone, cancel_event=cancel_event, progress_cb=progress_cb)
        return rows, push_log, {}

    # User modified the preset: the scene's own players at t=0, changed only where the user changed them.
    pl_init = _SCN_INIT_PLAYERS.get(preset_id)
    if pl_init is None:
        raw_rows = make()
        pl_init = raw_rows[0][1]
        _SCN_INIT_PLAYERS[preset_id] = copy.deepcopy(pl_init)
    count = max(1, min(3, int(cfg.get('player_count', 2))))
    active_keys = [k for k, _ in PLAYER_SLOTS[:count]]
    env = cfg.get('env', {})
    ball, surface, atmosphere = _build_ball_and_world(cfg)

    players = {}
    profiles = {}
    for k in active_keys:
        built_p, prof = build_engine_player(k, cfg['players'][k], env, [o for o in active_keys if o != k], int(cfg.get('seed', 0)))
        if k in pl_init and not (lone and k != 'a'):
            as_shown, _ = build_engine_player(k, base_snap['players'][k], base_snap['env'], [o for o in active_keys if o != k], int(base_snap.get('seed', 0)))
            built_p = _with_edits(pl_init[k], as_shown, built_p)
            # An action of the studio's own starts by itself; the scene's would run beside it.
            if cfg['players'][k].get('action') != 'None': built_p = replace(built_p, control=None, jump=None, dive=None)
        players[k] = built_p
        profiles[k] = prof

    return _step_unified_clock(cfg, players, profiles, ball, surface, atmosphere, cancel_event, progress_cb)


def _step_unified_clock(
    cfg: dict,
    players: dict[str, PhysicalPlayer],
    profiles: dict[str, dict],
    ball: BallState,
    surface: Surface,
    atmosphere: Atmosphere,
    cancel_event=None,
    progress_cb: Callable[[float, str], None] | None = None,
):
    duration_s = max(0.5, min(25.0, float(cfg.get('duration_s', 3.0))))
    total_ticks = max(10, int(round(duration_s * 240)))
    active_keys = list(players.keys())

    action_meta = {}
    triggered = set()
    fixed_snapshots = {}
    struck = {}
    used = {}
    push_log: dict[int, dict[str, list]] = {}
    rows = []

    gate_offset_m = max(0.0, float(cfg.get('gate_offset_m', 0.0)))
    for k in active_keys:
        pcfg = cfg['players'][k]
        act = pcfg.get('action', 'None')
        at_s = max(0.0, float(pcfg.get('action_time', 0.0)))
        act_x = pcfg.get('action_x')
        turn_rad = math.radians(float(pcfg.get('turn_deg', 90.0)))
        action_meta[k] = {
            'action': act,
            'time': at_s,
            'action_x': float(act_x) if act_x is not None else None,
            'turn_rad': turn_rad,
            'gate_offset_m': gate_offset_m,
            'start_x': float(players[k].position[0]),
            'start_y': float(players[k].position[1]),
            'steady_speed': bool(pcfg.get('steady_speed', False)),
            'fixed_anchor': bool(pcfg.get('fixed_anchor', False)),
        }
        if pcfg.get('fixed_anchor', False):
            fixed_snapshots[k] = players[k]

    for n in range(total_ticks):
        if cancel_event is not None and cancel_event.is_set():
            raise InterruptedError('Simulation cancelled')
        if progress_cb is not None and n % 60 == 0:
            progress_cb(0.05 + 0.48 * (n / total_ticks), f'Simulating 240 Hz physics ({n / 240.0:.1f}s / {duration_s:.1f}s)…')

        t = ball.elapsed

        # Hold anchored targets immobile (e.g. Halim 2022 B4 fixed-handle push protocol)
        for fk, snap_p in fixed_snapshots.items():
            players = {**players, fk: snap_p}

        # Execute scheduled & continuous physical intentions
        for k in active_keys:
            pcfg = cfg['players'][k]
            act = pcfg.get('action', 'None')
            if act == 'None':
                continue
            at_tick = int(round(max(0.0, float(pcfg.get('action_time', 0.0))) * 240))
            act_x = action_meta[k]['action_x']
            p = players[k]
            prof = profiles[k]
            lim = dict(scenes.L, **(p.capacity or {}))

            # Continuous / repeatable ball actions
            if act == 'Dribble carry' and n >= at_tick and cfg.get('ball_enabled', True):
                if (p.control is None or t >= p.control.end_at) and p.dive is None:
                    tx, ty = p.active.target
                    aim_dx, aim_dy = tx - p.position[0], ty - p.position[1]
                    alen = math.hypot(aim_dx, aim_dy)
                    aim = (aim_dx / alen, aim_dy / alen) if alen > 0.1 else (math.cos(p.facing), math.sin(p.facing))
                    qual = 0.5 * (prof['dribbling'] + prof['first_touch']) / 99.0
                    p_follow = pc.follow_ball(k, p, ball, t + 0.20, math.atan2(aim[1], aim[0]), time_origin=0.0, surface=surface)
                    touched, placement = pc.plan_carry_touch(
                        ball, p_follow, k, aim, quality=qual, delay=0.02, limits=lim,
                        time_origin=0.0, surface=surface, duration=0.20,
                        swing_limit=lim['top'] * (0.4 + 0.6 * qual), pace_target=(tx, ty),
                    )
                    if placement is not None:
                        p = p_follow.target(placement[0], placement[1], t, 0.0)
                    else:
                        p = touched
                    players = {**players, k: p}
                continue

            start_x = action_meta[k]['start_x']
            spatial_ready = (
                act_x is not None
                and ((p.position[0] >= act_x - 0.15) if start_x <= act_x else (p.position[0] <= act_x + 0.15))
            )
            time_ready = (act_x is None and n >= at_tick)
            if k in triggered or not (spatial_ready or time_ready):
                continue

            if act == 'Brake':
                p = p.target(tuple(p.position[:2]), p.facing, t, 0.0)
                action_meta[k]['trigger_time_s'] = t
                players = {**players, k: p}
                triggered.add(k)
            elif act == 'Turn':
                ang = math.radians(float(pcfg.get('turn_deg', 90.0)))
                px, py = p.position[:2]
                p = p.target((px + 50.0 * math.cos(ang), py + 50.0 * math.sin(ang)), ang, t, 0.0)
                action_meta[k]['trigger_time_s'] = t
                players = {**players, k: p}
                triggered.add(k)
            elif act == 'Turn on spot':
                ang = math.radians(float(pcfg.get('turn_deg', 170.0)))
                px, py = p.position[:2]
                p = p.target((px, py), ang, t, 0.0)
                action_meta[k]['trigger_time_s'] = t
                players = {**players, k: p}
                triggered.add(k)
            elif act == 'Jump':
                up_v = math.sqrt(2.0 * 9.81 * (p.leap['height'] if p.leap else 0.55))
                rec = p.leap['recovery'] if p.leap else 0.45
                lead = max(0.22, min(0.55, p.jump_lead(up_v)))
                p = replace(p, jump=Jump(t + lead, up_v, rec, (0.0, 0.0)))
                action_meta[k]['trigger_time_s'] = t
                players = {**players, k: p}
                triggered.add(k)
            elif act in ('Standing tackle', 'Sliding tackle', 'Poke tackle', 'Block tackle', 'Recovery lunge'):
                tech_map = {
                    'Standing tackle': 'standing',
                    'Sliding tackle': 'sliding',
                    'Poke tackle': 'poke',
                    'Block tackle': 'block',
                    'Recovery lunge': 'recovery',
                }
                tech = tech_map[act]
                px, py = p.position[0], p.position[1]
                aim_mode = pcfg.get('action_aim', 'auto')
                others = {ok: op for ok, op in players.items() if ok != k}
                ball_on = bool(cfg.get('ball_enabled', True))
                b_dx, b_dy = ball.position[0] - px, ball.position[1] - py
                b_dist = math.hypot(b_dx, b_dy)
                t_dx, t_dy = p.active.target[0] - px, p.active.target[1] - py
                t_dist = math.hypot(t_dx, t_dy)

                def _nearest_opp():
                    if not others:
                        return None
                    return min(others.values(), key=lambda op: math.hypot(op.position[0] - px, op.position[1] - py))

                dx = dy = 0.0
                if aim_mode == 'ball' and ball_on and b_dist > 0.05:
                    dx, dy = b_dx, b_dy
                elif aim_mode == 'opponent' and others:
                    op = _nearest_opp()
                    dx, dy = op.position[0] - px, op.position[1] - py
                elif aim_mode == 'target' and t_dist > 0.05:
                    dx, dy = t_dx, t_dy
                elif aim_mode == 'facing':
                    dx, dy = math.cos(p.facing), math.sin(p.facing)
                else:
                    # Auto: ball if enabled and near; else target; else nearest opponent; else facing.
                    if ball_on and b_dist <= 12.0 and b_dist > 0.05:
                        dx, dy = b_dx, b_dy
                    elif t_dist > 0.35:
                        dx, dy = t_dx, t_dy
                    elif others:
                        op = _nearest_opp()
                        dx, dy = op.position[0] - px, op.position[1] - py
                    else:
                        dx, dy = math.cos(p.facing), math.sin(p.facing)

                dlen = math.hypot(dx, dy)
                if dlen < 0.05:
                    dir_u = (math.cos(p.facing), math.sin(p.facing))
                else:
                    dir_u = (dx / dlen, dy / dlen)

                # When ball is disabled or tackle aims away from ball, place a local target ball strictly for planning the real tackle biomechanics.
                use_real_ball = ball_on and (aim_mode == 'ball' or (aim_mode == 'auto' and b_dist <= 12.0))
                if use_real_ball:
                    tackle_ball = ball
                else:
                    reach = 1.15 if tech == 'sliding' else (0.95 if tech in ('poke', 'recovery') else 0.75)
                    tackle_ball = BallState((px + dir_u[0] * reach, py + dir_u[1] * reach, BALL_RADIUS), (0.0, 0.0, 0.0))

                qual = max(0.15, min(0.99, prof['defend'] / 99.0))
                p_planned = pc.plan_ground_touch(
                    tackle_ball, p, k, dir_u, action='tackle_contact', quality=qual, delay=0.02,
                    limits=lim, time_origin=0.0, surface=surface, technique=tech,
                    trail=pcfg.get('slide_trail', 'fold'),
                    drive=float(pcfg.get('slide_drive', 0.5)),
                    others=others,
                )
                action_meta[k]['trigger_time_s'] = t
                players = {**players, k: p_planned}
                triggered.add(k)
            elif act == 'Fall / trip':
                ang = math.radians(float(pcfg.get('push_dir_deg', 0.0))) + p.facing
                action_meta[k]['trigger_time_s'] = t
                players = {**players, k: p._fall((math.cos(ang), math.sin(ang)), t)}
                triggered.add(k)
            elif act == 'First-touch receive' and cfg.get('ball_enabled', True):
                spread = touch_spread(prof['first_touch'], prof['composure'])
                miss = (0.35 * spread[0], 0.35 * spread[1], -0.35 * spread[2], 0.35 * spread[3])
                p_rec = pc.plan_receiving_control(
                    ball, p, k, limits=lim, time_origin=0.0,
                    reaction_delay=max(0.05, p.reaction * 0.5), miss=miss, surface=surface,
                )
                players = {**players, k: p_rec}
                triggered.add(k)
            elif act in ('Ground pass', 'Chipped pass', 'Whipped cross') and cfg.get('ball_enabled', True):
                if math.hypot(ball.position[0] - p.position[0], ball.position[1] - p.position[1]) <= 1.65:
                    kind = {'Ground pass': 'short', 'Chipped pass': 'chipped', 'Whipped cross': 'whipped_cross'}[act]
                    target_xy = p.active.target if math.hypot(p.active.target[0] - p.position[0], p.active.target[1] - p.position[1]) > 2.0 else (p.position[0] + 18.0 * math.cos(p.facing), p.position[1] + 18.0 * math.sin(p.facing))
                    skill = 0.5 * (prof['passing'] + prof['technique']) / 99.0
                    rng = random.Random(42 + int(cfg.get('seed', 0)))
                    launched, _ = launch_delivery(ball.position[:2], target_xy, kind, skill, 0.0, rng, 0, atmosphere=atmosphere)
                    ball = BallState(ball.position, launched.velocity, launched.spin, ticks=ball.ticks, tick_fraction=ball.tick_fraction)
                    # Re-plan any receiver waiting for first touch
                    for rk in active_keys:
                        if rk != k and cfg['players'][rk].get('action') == 'First-touch receive':
                            triggered.discard(rk)
                    triggered.add(k)
            elif act in ('Driven shot', 'Finesse shot') and cfg.get('ball_enabled', True):
                if math.hypot(ball.position[0] - p.position[0], ball.position[1] - p.position[1]) <= 1.65:
                    kind = 'driven' if act == 'Driven shot' else 'curled'
                    rng = random.Random(7 + int(cfg.get('seed', 0)))
                    team = 0 if p.position[0] <= 52.5 or math.cos(p.facing) >= -0.2 else 1
                    launched, _ = launch_shot(
                        ball.position, team, kind,
                        prof['shot_power'], prof['technique'], prof['finish'],
                        prof['composure'], prof['balance'], 0.0, rng,
                    )
                    ball = BallState(ball.position, launched.velocity, launched.spin, ticks=ball.ticks, tick_fraction=ball.tick_fraction)
                    for rk in active_keys:
                        if rk != k and cfg['players'][rk].get('action') == 'Goalkeeper save':
                            triggered.discard(rk)
                    triggered.add(k)
            elif act == 'Goalkeeper save' and cfg.get('ball_enabled', True):
                if math.hypot(*ball.velocity) > 1.5:
                    team = 1 if p.position[0] > 52.5 else 0
                    gk_p = keeper_plan_params(prof)
                    p_gk = pc.plan_keeper(
                        ball, p, k, team, limits=lim, time_origin=0.0,
                        delay=gk_p['delay'], quality=gk_p['quality'], dive_speed=gk_p['dive_speed'], surface=surface,
                    )
                    action_meta[k]['trigger_time_s'] = t
                    players = {**players, k: p_gk}
                    triggered.add(k)
            elif act == 'Sudden push':
                # Apply sudden impulse over 0.10 s (24 ticks), matching scenes.LONE
                end_push = at_tick + 24
                if at_tick <= n < end_push:
                    if 'trigger_time_s' not in action_meta[k]:
                        action_meta[k]['trigger_time_s'] = t
                    dv_mps = float(pcfg.get('push_speed_kmh', 10.0)) / 3.6
                    ang = math.radians(float(pcfg.get('push_dir_deg', 90.0))) + p.facing
                    imp = ((p.mass * dv_mps * math.cos(ang) / 24.0, p.mass * dv_mps * math.sin(ang) / 24.0), 1.05, 0.0)
                    players = {**players, k: p.pushed((imp,), t, 1.0 / 240.0)}
                if n >= end_push - 1:
                    triggered.add(k)

        struck = pc.still_struck(ball, players, struck, ball.elapsed, scenes.L)
        ball, players, events = pc.advance_tick(
            ball, players, limits=scenes.L, body_contacts=True,
            exclude_zones=struck, time_origin=0.0, surface=surface, atmosphere=atmosphere,
        )
        pushes = {k: plist for k, plist in pc.last_pushes(players).items() if plist}
        if pushes:
            push_log[n] = pushes

        for e in events:
            if e['kind'] == 'player_contact':
                e = pc.consume_deliberate(e, players, used)
                mode_mass = 'max_mass' if e.get('action') in ('tackle_contact', 'kick') else 'mid_mass'
                ball = pc.resolve_contact(ball, e, mode_mass, surface, players, ball.elapsed)
                struck[e['player'], e['zone']] = ball.elapsed

        rows.append((ball.elapsed, players, ball))

    return rows, push_log, action_meta


def simulate_config(cfg: dict, cancel_event=None, progress_cb: Callable[[float, str], None] | None = None):
    """Entry point: run custom or edited-preset simulation against Mainn physics."""
    preset_id = cfg.get('preset_id', '')
    if cfg.get('use_preset_script') and preset_id in scenes.SCN:
        return _run_edited_scn_preset(cfg, cancel_event=cancel_event, progress_cb=progress_cb)

    count = max(1, min(3, int(cfg.get('player_count', 2))))
    active_keys = [k for k, _ in PLAYER_SLOTS[:count]]
    env = cfg.get('env', {})
    ball, surface, atmosphere = _build_ball_and_world(cfg)

    players = {}
    profiles = {}
    for k in active_keys:
        p, prof = build_engine_player(k, cfg['players'][k], env, [o for o in active_keys if o != k], int(cfg.get('seed', 0)))
        players[k] = p
        profiles[k] = prof

    return _step_unified_clock(cfg, players, profiles, ball, surface, atmosphere, cancel_event, progress_cb)


# --- One experiment API, shared by the web studio (sandbox.py) and the agent CLI (lab.py) ---

def get_path(obj, path: str):
    for part in path.split('.'):
        obj = obj[part]
    return obj


def set_path(obj: dict, path: str, value, *, create: bool = False):
    """Set ``a.b.c`` in nested dicts. Unknown keys are errors (typos must not pass silently), except under ratings/engine."""
    parts, cur = path.split('.'), obj
    ratings = {a for g, attrs in GROUPS.items() for a in attrs}
    for i, part in enumerate(parts[:-1]):
        if part not in cur:
            if not create: raise KeyError(f'{path}: no "{part}" (have: {sorted(cur)})')
            cur[part] = {}
        cur = cur[part]
    last = parts[-1]
    parent = parts[-2] if len(parts) > 1 else ''
    if last not in cur and not create and parent not in ('engine', 'ratings', 'capacity'):
        raise KeyError(f'{path}: no "{last}" (have: {sorted(cur)})')
    if parent == 'ratings' and last not in ratings:
        raise KeyError(f'{path}: not an attribute (see attributes.GROUPS): {last}')
    cur[last] = value


def _take(entry: str) -> dict:
    """``preset`` (all of it) or ``preset:src.path[=>dest.path]`` (one part of it, e.g. ``slide_scissors:players.a=>players.b``)."""
    pid, _, sel = entry.partition(':')
    cfg = extract_preset_config(pid)['config']
    if not sel: return cfg
    src, _, dst = sel.partition('=>')
    out: dict = {}
    set_path(out, dst or src, copy.deepcopy(get_path(cfg, src)), create=True)
    return out


def resolve_config(spec: dict) -> dict:
    """A complete config from a partial one. ``extends`` (a preset id, or a list of ``_take`` entries, merged in order)
    gives the starting point; everything else in ``spec`` is deep-merged over it onto the defaults."""
    spec = copy.deepcopy(spec)
    ext = spec.pop('extends', None)
    ext = [ext] if isinstance(ext, str) else list(ext or [])
    cfg = default_config()
    for entry in ext:
        cfg = _deep_merge(cfg, _take(entry))
    cfg = _deep_merge(cfg, spec)
    if ext:   # the engine's own scene script runs only for exactly one whole scene preset; combinations are built from parts
        whole = len(ext) == 1 and ':' not in ext[0] and ext[0] in scenes.SCN
        cfg['use_preset_script'] = bool(whole and spec.get('use_preset_script', True))
    return cfg


def apply_overrides(cfg: dict, sets: list[str]) -> dict:
    """``path=value`` edits (value is JSON, else text; ``@path`` copies another part of the config). An archetype is applied first."""
    cfg = copy.deepcopy(cfg)
    order = sorted(sets, key=lambda s: not s.partition('=')[0].endswith('.archetype'))
    for item in order:
        path, eq, raw = item.partition('=')
        if not eq: raise ValueError(f'expected path=value, got {item!r}')
        if raw.startswith('@'): value = copy.deepcopy(get_path(cfg, raw[1:]))
        else:
            try: value = json.loads(raw)
            except ValueError: value = raw
        if path.endswith('.archetype') and value in ARCHETYPES:
            slot = path.split('.')[1]
            cfg['players'][slot] = apply_archetype(cfg['players'][slot], value)
        else:
            set_path(cfg, path, value)
    return cfg


def run(cfg: dict, *, fps: int | None = None, build_geometry: bool = True, cancel_event=None, progress_cb=None) -> dict:
    """Simulate ``cfg`` on the real engine and measure it. The only path from a config to results; the UI and the CLI both use it."""
    import geometry
    t0 = time.perf_counter()
    rows, pushes, action_meta = simulate_config(cfg, cancel_event=cancel_event, progress_cb=progress_cb)
    t1 = time.perf_counter()
    packed, overlays, telemetry = geometry.pack_simulation(
        rows, pushes, fps=fps or int(cfg.get('fps', 60)), detail=cfg.get('detail', 'full'), action_meta=action_meta,
        cancel_event=cancel_event, progress_cb=progress_cb, build_geometry=build_geometry)
    t2 = time.perf_counter()
    bmk_eval = None
    pid = cfg.get('preset_id', '')
    if pid:
        pmeta = next((p for p in discover_presets() if p['id'] == pid), None)
        if pmeta and pmeta.get('benchmark'):
            bmk_eval = sb.evaluate_benchmark(telemetry, pmeta)
    return dict(rows=rows, packed=packed, overlays=overlays, telemetry=telemetry, benchmark=bmk_eval,
                timing=dict(physics_s=round(t1 - t0, 3), geometry_s=round(t2 - t1, 3), total_s=round(t2 - t0, 3)))
