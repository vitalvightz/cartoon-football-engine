"""Connected two-segment limb geometry. No independent physics or animation clock.

maths.py       Small vector and smoothing helpers.
anatomy.py     Measurements: bone lengths, joint limits, thickness, foot and boot sizes.
boots.py       Boots: their parts, how they bend and how they rest on the turf.
limbs.py       Placing arms and legs: joint solving within anatomical limits.
hands.py       Hands, wrists and fingers.
shape.py       The solid body: collision shapes, mass, and how hard each spot is.
stride.py      Stride numbers from speed: length, timing, ground contact, braking.
style.py       Each player's own way of moving.
arms.py        Arm swing, balancing arms and the shoulders they hang from.
trunk.py       The gait state, and lean and turn of trunk, spine and pelvis.
steps.py       Where feet are set down.
stance.py      The leg on the ground: hip, knee and ankle through a step.
springs.py     Springing off the ground, hops and time in the air.
swing.py       The path of a foot through the air and how far a leg reaches.
rise.py        How the body rises and drops through a step.
landing.py     Bringing a foot down, and adjusting a step in progress.
gait.py        Advancing the gait: one tick of walking or running (step_gait).

Files are listed from the lowest up: each uses only those above it."""
from .maths import _bar, _between, _unit, _square, _cross, _frame, _smooth, SOFT_DROP, _soft_max
from .anatomy import (
    ANKLE, KNEE, HIP, WRIST, ELBOW, SHOULDER, THIGH, SHIN, HIP_JOINT, UPPER_ARM, FOREARM, TRUNK, THIGH_SPHERE, LAYOUT_HIP, HIP_FLEXION,
    HIP_ABDUCTION, KNEE_FLEXION, SHOULDER_FLEXION, SHOULDER_ABDUCTION, ELBOW_FLEXION, ANKLE_DORSIFLEXION, ANKLE_PLANTARFLEXION,
    REACH_AHEAD, ARM_SPHERE, AVERAGE_BUILD, AVERAGE_STATURE, SLIMMER, THICK, GIRTH, LAYOUT_SHOULDER, SHOULDER_JOINT, SHIN_TAPER,
    SHIN_INSIDE, THIGH_TAPER, FORE_TAPER, UPPER_TAPER, TRUNK_LEVELS, SKULL, LIMB_SPREAD, FOREARM_WITH_ARM, HIP_ROTATION, HEEL_LIFTS,
    FOOT, BALL_BREADTH, HEEL_BREADTH, ANKLE_FROM_HEEL, FIRST_MTP, FIFTH_MTP, TOE_EXTENSION, TOE_ROOM, BOOT_SOLE, BOOT_UPPER, STUDS,
    STUD_TIP)
from .boots import shoe_size, ankle_height, boot_parts, _mtp_axis, _rotate, _toes, on_edge, pose_boot, rests_at, fit_boot
from .limbs import (
    segment_lengths, solve_limb, bounded_lean, ankle_tilt, reach_behind, leg_target, hip_angles, solve_leg, folded_leg, knee_way,
    connected_leg, trunk_axis, arm_joints)
from .hands import (
    HAND_LENGTH, KNUCKLES, FINGERS, ACROSS, CURLS, SPREADS, WRIST_RANGE, TWIST, WRIST_OFF, HAND_SWINGS, HAND_HELD, HAND_DAMPING, TENSES,
    EASES, TWISTS, CLOSES, WRIST_RATE, forearm_frame, _hand_way, _hand_bend, _off_turf, finger_bends, hand_reach, lay_hand, move_wrist,
    with_hands, fingers)
from .shape import (
    own_limbs, build, shin_inside, bones, LIMBS, HEAD_MASS, HAND_MASS, FOOT_MASS, TRUNK_MASS, _masses, weigh, swung, FIRM, BONE, FACE,
    FLESH, KNEECAP_SPOT, ELBOW_SPOT, HOLLOW, CALF, FACED, firmness, BALL_FIRM, BALL_SPRINGS, rebound, OUT_FRONT, REACH_ROUND,
    ELBOW_HANGS, in_front)
from .stride import (
    STRIDE_COEFFICIENT, STRIDE_EXPONENT, CONTACT_LENGTH, TOUCHDOWN_WALK, TOUCHDOWN_JOG, TOUCHDOWN_SPRINT, JOG_SPEED, SPRINT_SPEED,
    PLACE_ACCELERATING, SET_OUT, TRUNK_BALANCE, SET_FOR, SOLE_STEP, BRAKING_LEAN, MAX_DUTY, MAX_SWING, RESCUE_SWING, LEG_SPEED,
    MAX_STEP_RATE, _running, BACK_REACH, SIDE_REACH, heading_style, touchdown_share, push, braking, BEND_CONTACT, contact_share,
    placement, gait_timing, flight_time, RUNNING_LEAN, _on_the_spot, SPRING_TRAVEL, WALKS_IN)
from .style import Foot, Style, STYLE, STYLE_SPREAD, MAX_ASYMMETRY, GAIT_STYLES, STYLE_VARIATION, movement_style, ARM_BALANCE
from .arms import (
    shoulder_joint, connected_arms, WALK_SWING, RUN_SWING, SPRINT_SWING, RUN_PUSH, BALANCE_ARM, THROWN_ARMS, ARMS_BACK, AIR_SWING, AIR_SPEED,
    AIR_MESS, AIR_LIFT, AIR_BEND, FULL_SPIN, balance_arms, jump_arms, arm_swing, _arm_angles)
from .trunk import (
    Gait, LEAN_TIME, LEAN_STIFFNESS, CHEST_TIME, trunk_lean, set_for, trunk_tilt, TRUNK_LEAD, TRUNK_ROTATION, SHOULDERS_SWING, SPINE_TWIST,
    LOW_TWIST, BACK_BENDS, NECK_TURN, NECK_EASY, EYES, NECK_LOOKS, NECK_LEVELS, shoulders_turn, spine, trunk_turn, PELVIS_TURN,
    PELVIS_LIST, pelvis_range, pelvis_turn, current_pelvis, pelvis_lean, _hip, _hip_rise)
from .steps import (
    SIDES, FEET_STANDING, FEET_LINE, _foot_line, _foot_offset, jumping, leads, _rate, STANCE_NARROWEST, LOWEST_HIPS, STANCE_WIDEST,
    _narrowest, leaned, own_side, crosses, landing_point, _landing_aim)
from .stance import (
    meeting_rise, roll_ankle, HEEL_RISE, SWING_ANKLE, _pitches, STANCE_KNEE, TOE_OFF_THIGH, TOE_OFF_SPEED, toe_off_thigh,
    push_off_behind, stance_leg, meeting_leg, _reach, _top, stance_pitch, shin_lean, heel_up)
from .springs import (
    HOP_FOLDS, JUMP_ANKLE, JUMP_TUCK, SPRINGS, SPRING_DIP, _spring_time, spring_drive, running_spring, spring_time, spring_carry,
    STEP_PACE, step_pace, springs_from, in_flight, hop_share, hop_times, LEG_FORCE)
from .swing import within_reach, TOE_IN, turn_ahead, foot_yaw, SWING_HEIGHT, LANDING_SPEED, CROSS_SPEED, foot_point
from .rise import (
    touchdown, _foot_path, FOOT_FLAT, bounce, LOADING_RESPONSE, DESCENT, _walking_transfer, contact_travel, running_level, rising_speed,
    VAULT_RATE, VAULT_SPEED, pelvis_drop, _push_off_force, stance_left, stays_down, leg_room, step_rise, MAX_FLIGHT, stance_drop)
from .landing import (
    SWING_CORRECTION, moved, knocked, steered, landed_short, hung, meets_turf, SWING_HURRY, landing_rate, steady_gait, turned_over, _pre_swing,
    gait_foot, HEEL_LOWERS, hold_heels)
from .gait import _settle, _keep_rhythm, footing, foothold, JOINT_HOLD, KNEE_LIGAMENTS, leg_bears, left_at, catch_foot, step_gait
