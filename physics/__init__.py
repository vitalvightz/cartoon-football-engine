"""Shared ball/player clock and diagnostic post-contact continuation.

settings.py    Switches. Read as settings.NAME so that a change reaches every file.
constants.py   How stiff, grippy and yielding bodies are in contact, and how arms, hands and heads are used there.
frame.py       One moment of the match: ball, players and clock.
falling.py     Body shape while falling, sliding and lying.
zones.py       A player's collision parts at a moment (body_zones).
play.py        Handing the ball and the players to the C++ together, and reading back what came of it; watching its ticks.
dives.py       Starting jumps and dives.
touch.py       Which bodies are touching the ball, and letting go.
contacts.py    Player against player: pushes, trips and knocks (press_players).
tick.py        One tick of the shared clock (advance_tick).
possession.py  Who holds the ball, and following play after a contact.
reach.py       Getting to the ball: receiving, pursuing.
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
    CONTACT_STIFFNESS, CONTACT_DAMPING, SETTLED_DEPTH, LIMB_STIFFNESS, SKIN_GRIP, CLOTH_GRIP, CAUGHT, SWEPT_MASS, GIVE_SPEED,
    GIVE_MOST, GIVE_BACK, FLESH, BENDS, LIMB_MASS, TOUCH, SLIP, FORCE_RATE, ARM_SPEED, YIELDING,
    BAR_IN, BAR_OUT, BAR_BEHIND, BAR_LOW, BAR_BACK, BAR_UP, LIFTS, SHOULDER_OUT, SIDE_ON_NEAR, SIDE_ON_TIME, SIDE_ON_SPEED, LEAN_IN, LEAN_MESS,
    GRIPS, PARRIES, TONE, CURL_FLAT, CURL_GRIP, BRACED_LOW, ON_BALL, SHOWS, LOOK_RATE, LOOK_FASTEST, LOOK_ROUND, LOOK_MOST,
    FLINCH_LATENCY, FLINCH_NEAR, FLINCH_SOON, FLINCH_AWAY, SWUNG_SLOWEST, GUARD_FULL, GUARD_THINKS, HOP_SIGHT, UNDERFOOT, TWIST_HOLDS, TWIST_GIVES)
from .frame import PhysicalFrame
from .falling import (
    on_bone, _from_frame, HIP_CENTRE, SLIDE_TRUNK, SLIDE_TUCK, SLIDE_WAIT, SLIDE_HURDLE, SLIDE_ROLL, SLIDE_HIP, SLIDE_HAND, SLIDE_SIT,
    SLIDE_ARM, HURDLE_FROM, HOOK_PART, HOOK_WIDE, HOOK_TURN, HOOK_DRAW, HOOK_ROOM, HOOK_SIDE, LEGS_APART, LEGS_CLOSE, LUNGE_PUSH, LIES,
    FALLEN_SHINS, SHIN_DROP, LEG_DROP, NECK_TUCKS, SAVES, SAVES_CLEAR, TUCKS, TUCKED, CURLED, NURSED)
from .zones import (
    foot_points, body_parts, lying_leg, grounded_shift, with_gait, bending, body_zones,
    closing_speed)
from .dives import takeoff_jump, build_dive
from .play import watching
from .touch import RELEASE_TOLERANCE, overlapping, still_struck, consume_deliberate
from .contacts import meeting, parts_meet, arm_contacts, firmness, press_players, last_pushes
from .tick import advance_tick
from .possession import (
    moving_retention, holds_ball, Possession, retains_reach, resolve_contact, trace_contact_response, trace_live_pass)
from .reach import (
    TOUCH_ABOVE, TOUCH_GIVE, foot_out_and_back, plan_receiving_control, plan_foot_control, earliest_reach, plan_pursuit,
    pursue_loose_ball)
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
