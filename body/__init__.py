"""Connected two-segment limb geometry. No independent physics or animation clock.

The stride and the placing of every part are C++ (native/body/): here are the
measurements they rest on, and what Python asks of them.

maths.py       Small vector and smoothing helpers, and how Python asks the C++ about a body.
anatomy.py     Measurements: bone lengths, joint limits, thickness, foot and boot sizes.
boots.py       Boots: their parts, how they bend and how they rest on the turf.
limbs.py       Placing arms and legs: joint solving within anatomical limits.
hands.py       Hands, wrists and fingers.
shape.py       The solid body: collision shapes, mass, and how hard each spot is.
stride.py      Stride numbers from speed: length, timing, ground contact, braking.
style.py       Each player's own way of moving.
trunk.py       The gait state, and lean and turn of trunk, shoulders and pelvis.
arms.py        How arms swing, balance and are thrown up in a jump.
steps.py       Where feet are set down.
stance.py      The leg on the ground: hip, knee and ankle through a step.
springs.py     Springing off the ground, hops and time in the air.
swing.py       The path of a foot through the air and how far a leg reaches.
rise.py        How the body rises and drops through a step.
landing.py     Bringing a foot down, and adjusting a step in progress.
gait.py        Advancing the gait: one tick of walking or running (step_gait).

Files are listed from the lowest up: each uses only those above it."""
from .maths import _unit, _square, _cross, _smooth, SOFT_DROP
from .anatomy import (
    ANKLE, KNEE, HIP, WRIST, ELBOW, SHOULDER, THIGH, SHIN, HIP_JOINT, UPPER_ARM, FOREARM, TRUNK, HIP_FLEXION,
    HIP_ABDUCTION, KNEE_FLEXION, SHOULDER_FLEXION, SHOULDER_ABDUCTION, ELBOW_FLEXION, ANKLE_DORSIFLEXION, ANKLE_PLANTARFLEXION, REACH_AHEAD,
    ARM_SPHERE, AVERAGE_BUILD, AVERAGE_STATURE, SLIMMER, THICK, GIRTH, LAYOUT_SHOULDER, SHOULDER_JOINT, SHIN_TAPER, SHIN_INSIDE,
    THIGH_TAPER, FORE_TAPER, UPPER_TAPER, TRUNK_LEVELS, SKULL, LIMB_SPREAD, FOREARM_WITH_ARM, HIP_ROTATION, HEEL_LIFTS, FOOT, BALL_BREADTH, ANKLE_FROM_HEEL, FIRST_MTP, FIFTH_MTP, TOE_EXTENSION, TOE_ROOM, BOOT_SOLE, BOOT_UPPER, STUDS, STUD_TIP)
from .boots import shoe_size, ankle_height, boot_parts, pose_boot, fit_boot, rests_at
from .limbs import solve_limb, solve_leg, hip_angles, ankle_tilt, bounded_lean, arm_joints
from .hands import (
    HAND_LENGTH, KNUCKLES, FINGERS, ACROSS, CURLS, SPREADS, WRIST_RANGE, TWIST, WRIST_OFF, HAND_SWINGS, HAND_HELD, HAND_DAMPING, TENSES,
    EASES, TWISTS, CLOSES, WRIST_RATE, forearm_frame, _hand_way, _hand_bend, _off_turf, finger_bends, hand_reach, lay_hand, move_wrist,
    fingers)
from .shape import (
    own_limbs, build, shin_inside, LIMBS, HEAD_MASS, HAND_MASS, FOOT_MASS, TRUNK_MASS, _masses, weigh, swung, FIRM, BONE, FACE,
    FLESH, KNEECAP_SPOT, ELBOW_SPOT, HOLLOW, CALF, FACED, firmness, BALL_FIRM, BALL_SPRINGS, rebound, OUT_FRONT, REACH_ROUND, ELBOW_HANGS,
    in_front)
from .stride import (
    STRIDE_COEFFICIENT, STRIDE_EXPONENT, CONTACT_LENGTH, TOUCHDOWN_WALK, TOUCHDOWN_JOG, TOUCHDOWN_SPRINT, JOG_SPEED, SPRINT_SPEED,
    PLACE_ACCELERATING, PLACE_STARTING, SET_OUT, TRUNK_BALANCE, SET_FOR, SOLE_STEP, BRAKING_LEAN, MAX_DUTY, MAX_SWING, RESCUE_SWING,
    LEG_SPEED, MAX_STEP_RATE, _running, BACK_REACH, SIDE_REACH, BEND_CONTACT, gait_timing, flight_time, RUNNING_LEAN, _on_the_spot,
    SPRING_TRAVEL, WALKS_IN)
from .style import Foot, Style, STYLE, STYLE_SPREAD, MAX_ASYMMETRY, GAIT_STYLES, STYLE_VARIATION, movement_style, ARM_BALANCE
from .trunk import (
    Gait, gait_row, LEAN_TIME, LEAN_STIFFNESS, CHEST_TIME, TRUNK_LEAD, TRUNK_ROTATION, SHOULDERS_SWING, SPINE_TWIST, LOW_TWIST, BACK_BENDS,
    NECK_TURN, NECK_EASY, EYES, NECK_LOOKS, NECK_LEVELS, shoulders_turn, trunk_turn, PELVIS_TURN, PELVIS_LIST)
from .arms import (
    WALK_SWING, RUN_SWING, SPRINT_SWING, RUN_PUSH, BALANCE_ARM, THROWN_ARMS, ARMS_BACK, AIR_SWING, AIR_SPEED, AIR_MESS, AIR_LIFT, AIR_BEND,
    FULL_SPIN, balance_arms, arm_swing, jump_arms)
from .steps import (
    SIDES, FEET_STANDING, FEET_LINE, _rate, STANCE_NARROWEST, LOWEST_HIPS, STANCE_WIDEST, CROSSED_WIDEST, landing_point, heading_style,
    touchdown_share, braking, placement)
from .stance import meeting_rise, roll_ankle, HEEL_RISE, SWING_ANKLE, STANCE_KNEE, TOE_OFF_THIGH, TOE_OFF_SPEED, stance_pitch, heel_up
from .springs import (
    HOP_FOLDS, JUMP_ANKLE, JUMP_TUCK, SPRINGS, SPRING_DIP, _spring_time, spring_drive, running_spring, spring_time, spring_carry, STEP_PACE,
    step_pace, springs_from, in_flight, hop_share, LEG_FORCE)
from .swing import within_reach, TOE_IN, SWING_HEIGHT, LANDING_SPEED, CROSS_SPEED, foot_point
from .rise import FOOT_FLAT, bounce, LOADING_RESPONSE, DESCENT, rising_speed, VAULT_RATE, VAULT_SPEED, pelvis_drop, stance_left, MAX_FLIGHT
from .landing import SWING_CORRECTION, knocked, steered, landed_short, SWING_HURRY, steady_gait, turned_over, gait_foot, HEEL_LOWERS
from .gait import _settle, footing, foothold, JOINT_HOLD, KNEE_LIGAMENTS, STRETCHED, SOLE_SPOTS, SLANTS, leg_gives, left_at, catch_foot, step_gait
