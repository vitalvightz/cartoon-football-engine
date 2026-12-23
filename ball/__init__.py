"""The ball.

paths.py       Statistical-match ball paths on the pitch.
air.py         Ball constants, drag, lift, weather and ball properties.
ground.py      The pitch surface, rolling and ground-pass speeds.
strikes.py     Kicks: launch speed, spin and error.
contact.py     Ball contacts: impulses, joint contacts, first touch, body parts.
controls.py    What a player does with a limb: sweeps, foot and body control.
bounds.py      Ground, goal frame and touchline crossings.
motion.py      The ball's state and stepping it through time with its contacts.
delivery.py    Passes, clearances and crosses, and who can cut them out.
shots.py       Shots, keeper contact and shot blocking.

Files are listed from the lowest up: each uses only those above it."""
from .paths import locate, ball_path, inaccurate_path, deflect_path, tackle_path, in_box
from .air import (
    BALL_MASS, BALL_RADIUS, DRAG_SCALE, air_drag, DROP_DRAG, AIR_DRAG, band_drag, air_lift, ROLL_DECEL, ROLLING_SHARE, WALL_REBOUND,
    PHYSICS_DT, Atmosphere, DEFAULT_ATMOSPHERE, BallProperties, restitution_at, GROUND_REST_SPEED)
from .ground import (
    GROUND_RESTITUTION, Surface, estimate_pitch_roll, slowed, ground_run, ground_motion, ground_launch_speed, striking_speed,
    routine_ground_pass_speed, DEFAULT_SURFACE)
from .strikes import STRIKES, strike_error, touch_spread, strike_velocity
from .contact import (
    swept_contact, contact_impulse, solve_contacts, player_contact_restitution, _slip_normal, player_contact_response,
    contact_impulse_envelope, first_touch_assessment, contact_velocity, MovingContact, along_bone, thick, part_at, nearest_part, room,
    EFFECTIVE_MASS_RANGES, CONTACT_ACTION_ZONES, effective_mass_range, bone_contact)
from .controls import LimbSweep, FootControl, BodyControl, foot_anchor, limb_anchor, STANDING, standing_contact_zones
from .bounds import (
    swept_plane, swept_ground, POST_RADIUS, swept_goal_frame, earliest_impact, earliest_boundary, goal_crossing, boundary_restart)
from .motion import (
    BallState, advance_ball, earliest_player_contact, step_ball_with_events, step_ball_with_contacts, predict_trajectory, BallPath,
    forecast_ball)
from .delivery import (
    Interception, find_interception, trace_pass, aim_speed, flight_at, launch_clearance, trace_clearance, delivery_height,
    launch_delivery, trace_cross, trace_shot)
from .shots import launch_shot, keeper_contact, shot_shadow

# Defined elsewhere, but also reached through this package.
from utils import GRAVITY
