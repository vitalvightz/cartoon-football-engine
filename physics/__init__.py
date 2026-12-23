"""Shared ball/player clock and diagnostic post-contact continuation.

settings.py    Switches. Read as settings.NAME so that a change reaches every file.
constants.py   How stiff, grippy and yielding bodies are in contact.
frame.py       One moment of the match: ball, players and clock.
falling.py     Body shape while falling, sliding and lying.
zones.py       A player's collision parts at a moment (body_zones).
dives.py       Starting jumps and dives.
touch.py       Which bodies are touching the ball, and letting go.
arms.py        Barring, holding and leaning in with the arms.
hands.py       Necks, eyes and wrists.
contacts.py    Player against player: pushes, trips and knocks (press_players).
tick.py        One tick of the shared clock (advance_tick).
possession.py  Who holds the ball, and following play after a contact.
reach.py       Getting to the ball: where to stand, jumping for it, receiving it.
chase.py       Going after a ball nobody has: each player by his own lights (Chase).
sweeps.py      Swinging a limb at the ball.
tackles.py     Slides and standing challenges.
keeper.py      The goalkeeper.
steering.py    Following and steering the ball while running.
sole.py        Controlling the ball with the sole.
carry.py       Planning touches on the ball while carrying it.
duel.py        A ground duel from start to finish.

Files are listed from the lowest up: each uses only those above it."""
from . import settings
from .constants import (
    CONTACT_STIFFNESS, CONTACT_DAMPING, SETTLED_DEPTH, LIMB_STIFFNESS, SKIN_GRIP, CLOTH_GRIP, CAUGHT, SWEPT_MASS, GIVES, GIVE_SPEED,
    GIVE_MOST, GIVE_BACK, BRUSH, SQUASH, BENDS, TOUCH, SLIP, FORCE_RATE, ARM_SPEED, YIELDING)
from .frame import PhysicalFrame
from .falling import (
    on_bone, _in_frame, _from_frame, HIP_CENTRE, SLIDE_TRUNK, SLIDE_TUCK, SLIDE_WAIT, SLIDE_HURDLE, SLIDE_ROLL, SLIDE_HIP, SLIDE_HAND,
    SLIDE_ARM, HURDLE_FROM, HOOK_PART, HOOK_WIDE, HOOK_TURN, HOOK_DRAW, HOOK_ROOM, HOOK_SIDE, LEGS_APART, LEGS_CLOSE, LUNGE_PUSH, LIES,
    FALLEN_SHINS, SHIN_DROP, LEG_DROP, NECK, SAVES, SAVES_CLEAR, TUCKS, TUCKED, CURLED, NURSED, nursing, lying_leg, fall_shift,
    fall_frame, round_front, fall_arms, tucked_head, slide_turn, dive_points, limb_sizes)
from .zones import (
    foot_points, part_near, body_parts, _upright_body_zones, hands_led, grounded_shift, dive_zones, with_gait, gait_feet, body_zones, arms_alone,
    closing_speed)
from .dives import takeoff_jump, build_dive
from .touch import RELEASE_TOLERANCE, still_touching, overlapping, still_struck, consume_deliberate, swept_bodies
from .arms import (
    BAR_IN, BAR_OUT, BAR_BEHIND, BAR_LOW, BAR_BACK, BAR_UP, SHOULDER_OUT, SIDE_ON_NEAR, SIDE_ON_TIME, SIDE_ON_SPEED, bar_gap,
    turns_to_bar, forearm_bar, towards, holds_off, LEAN_IN, LEAN_MESS, leans_in, use_arms, arm_contacts)
from .hands import (
    GRIPS, STOPS, CURL_FLAT, CURL_GRIP, BRACED_LOW, ON_BALL, SHOWS, LOOK_RATE, LOOK_FASTEST, LOOK_ROUND, LOOK_MOST, use_neck,
    look_round, fronts, use_wrists)
from .contacts import (
    touching_companions, in_reach, meeting, parts_meet, pressing, moving, bend, leg_swings, swept_away, caught_leg, body_challenges,
    give_way, hurts_like, HURTS_AT_LEAST, HOP_SIGHT, TWIST_HOLDS, TWIST_GIVES, press_players)
from .tick import advance_tick
from .possession import (
    contested_contact, moving_retention, holds_ball, Possession, ground_playable, retains_reach, surface_bounce, resolve_contact,
    keeper_capture, wake, chases, trace_contact_response, trace_live_pass)
from .reach import (
    TOUCH_ABOVE, TOUCH_GIVE, foot_out_and_back, plan_receiving_control, plan_foot_control, stands_at, leaps, earliest_reach)
from .chase import (
    PASSES_DIE, UNSURE, LOOKS_AHEAD, TAKES, AIMS, CLOSE_IN, STANDS_OFF, OVERRATES, Chase, ball_ahead, comes_nearest, reckons)
from .sweeps import limb_sweep_towards, round_legs, left_with, ticks_on
from .tackles import slide_hook, plan_slide, challenge_contact
from .keeper import plan_keeper
from .steering import (
    touch_closing_speed, positioned_sweep, foot_placement, ground_rest, ball_goal, rolls_to, runs_into, carry_velocity, follow_ball,
    rolling)
from .sole import SOLE_OVERLAP, SOLE_STROKES, sole_stroke, plan_sole_touch
from .carry import plan_ground_touch, plan_carry_touch
from .duel import CARRY_TOUCH, trace_ground_duel

# Defined elsewhere, but also reached through this package.
from ball import DEFAULT_SURFACE, nearest_part, room, standing_contact_zones, thick
from body import bones, connected_leg
