#pragma once

// Physical constants used by the native engine.
// The named Python modules document measurement sources and retain values used by Python callers.

// utils
constexpr double GRAVITY = 9.81;

// movement
constexpr double SPEED_EPSILON = 1e-09;
constexpr double STEP_TIME = 0.3;
constexpr double BACK_ACCEL_SHARE = 0.5;
constexpr double MONITOR_MARGIN = 0.3;
constexpr double GATHERS = 3.0;
constexpr double TAKEOFF[] = {1.0, 0.08, 0.5, 0.77, 0.18, 0.8};
constexpr double PUSH_FLAT = 0.3;
constexpr double PUSH_BACK = 0.5;
constexpr double RUNUP = 3.0;
constexpr double JUMP_DIPS[] = {0.25, 0.5235987755982988};
constexpr double SPRUNG = 0.9;
constexpr double AIR_FULL = 3.1;
constexpr double HOP_ARMS = 0.6;
constexpr double HOP_HEIGHT = 0.45;
constexpr double BRACE[] = {1.8, 11.0};
constexpr double EFFORT = 0.3;
constexpr double STRENGTH = 0.75;
constexpr double BALANCE = 0.75;
constexpr double RECOVERY_LEAN[] = {0.5393067388662478, 0.3839724354387525, 0.28623399732707};
constexpr double BALANCE_RANGE[] = {0.73, 1., 1.35};
constexpr double UNTRAINED = 30/99.;
constexpr double BALANCE_SHARE = 0.7;
constexpr double CENTRE_OF_MASS = 0.55;
constexpr double HIP_HEIGHT = 0.53;
constexpr double OWN_INERTIA = 0.058959999999999985;
constexpr double TRUNK_INERTIA = 0.037;
constexpr double BALANCE_DELAY = 0.2;
constexpr double LATENCY = 0.13;
constexpr double REACTION = 0.28;
constexpr double AGILITY = 0.75;
constexpr double STEP_AGILITY = 0.4;
constexpr double STOPS = 0.4;
constexpr double LIMB_SUPPORT = 0.25;
constexpr double TURNING_GRIP = 0.05;
constexpr double TURN_INERTIA = 0.0049;
constexpr double PATCHES[] = {3.0, 0.3};
constexpr double TORN = 0.6;
constexpr double SLIP_SPEED = 5.0;
constexpr double ARMS_LAG = 20.0;
constexpr double FALL_DROP = 0.42;
constexpr double LEGS_BEAR = 0.5;
constexpr double TOPPLED = 1.0471975511965976;
constexpr double GET_UP = 1.0;
constexpr double SLIDE_FRICTION = 0.5;
constexpr double ARM_LATENCY = 0.15;
constexpr double ARM_SAVE = 0.3;
constexpr double TWIST_LATENCY = 0.23;
constexpr double TWIST = 2.6;
constexpr double BOW = 0.6981317007977318;
constexpr double LOG = 0.1;
constexpr double ON_SIDE = 0.04;
constexpr double HOLDS_BACK = 0.012;
constexpr double THUMPS = 0.4;
constexpr double ROLLS[] = {2.0, 5.0};
constexpr double CURLS_UP = 0.3;
constexpr double HURTS = 1.5;
constexpr double ACHES = 2.0;
constexpr double CLUTCHES = 0.65;
constexpr double SPRINT_FALL = 8.0;
constexpr double SHOULDER_UNDER = 1.0471975511965976;
constexpr double OVER[] = {0.1, 0.17};
constexpr double ON_HEAD[] = {0.3, 0.2};
constexpr double MIDDLE[] = {0.0, 0.12};
constexpr double OVER_INERTIA[] = {0.06, 0.03};
constexpr double ROUND[] = {1.0, 2.2};
constexpr double ROUNDER[] = {1.0, 0.4};
constexpr double DRAGS_ASIDE = 0.2;
constexpr double LIES_ON[] = {0.3, 0.15};
constexpr double SWINGS = 3.4;
constexpr double TAPER = 0.06;
constexpr double ACTS = 2.0;
constexpr double ACT_SPIN = 6.0;
constexpr double ACT_PUSH = 70.0;
constexpr double STRIDE_FADE = 0.25;
constexpr double SWINGS_ON = 0.05;
constexpr double HOP_SPARE = 0.12;
constexpr double READY = 0.3;
constexpr double FIELD_OF_VIEW = 1.7453292519943295;
constexpr double BODY_WIDTH = 0.5;
constexpr double MEMORY = 2.272727272727273;
constexpr double LIGHT_TOUCH = 0.25;
constexpr double HOP_BERTH = 0.12;
constexpr double HOP_TUCK = 0.22;
constexpr double HOP_BALANCE = 0.5;
constexpr double SWERVE_BERTH = 0.16;
constexpr double SWERVES[] = {1.0, 2.0, 3.0, 4.5};
constexpr double ROUND_BERTH = 0.4;
constexpr double ROUND_AHEAD = 1.8;
constexpr double ROUND_AGAIN = 0.3;
constexpr double ROUND_WAYS[] = {0.0, 10.0, 20.0, 30.0, 45.0, 60.0, 90.0};
constexpr double ROUND_SPEEDS[] = {1.0, 0.7, 0.4};
constexpr double STEPS_ASIDE[] = {0.08, 0.16, 0.24, 0.32, 0.4};
constexpr double DREAD[] = {1.1, 0.3};
constexpr double ARM_EFFORT = 0.5;
constexpr double ARM_PUSH = 0.53;
constexpr double ARM_PULL = 0.85;
constexpr double HAND_GRIP = 1.05;
constexpr double HURTFUL[] = {3.0, 9.0};

// movement.traits
constexpr double LEGS[] = {0.4, 0.8};
constexpr double TIPS = 3.0;
constexpr double SET_KNEES = 0.9948376736367679;
constexpr double SET_LOWEST = 1.3962634015954636;
constexpr double STAGGER = 0.6;
constexpr double SET_WIDE = 0.03;
constexpr double BACKING_LEAN = 0.17453292519943295;
constexpr double BACKING_KNEES = 0.7853981633974483;
constexpr double BACKS_IN = 0.2;
constexpr double BACKS_OFF = 1.4;
constexpr double EASES = 1.0;

// body
constexpr double ANKLE = 0.039;
constexpr double HIP = 0.53;
constexpr double THIGH = 0.24500000000000005;
constexpr double SHIN = 0.24599999999999997;
constexpr double HIP_JOINT = 0.0485;
constexpr double HIP_FLEXION[] = {-0.5235987755982988, 2.0943951023931953};
constexpr double HIP_ABDUCTION[] = {-0.5235987755982988, 0.7853981633974483};
constexpr double KNEE_FLEXION = 2.356194490192345;
constexpr double SHOULDER_FLEXION[] = {-1.0471975511965976, 3.141592653589793};
constexpr double ELBOW_FLEXION = 2.6179938779914944;
constexpr double ANKLE_DORSIFLEXION = 0.3490658503988659;
constexpr double REACH_AHEAD = 1.4;
constexpr double HIP_ROTATION = 0.7853981633974483;
constexpr double HEEL_LIFTS = 0.5235987755982988;
constexpr double FOOT = 0.152;
constexpr double BALL_BREADTH = 0.38;
constexpr double ANKLE_FROM_HEEL = 0.23;
constexpr double FIRST_MTP = 0.72;
constexpr double BOOT_SOLE = 0.012;
constexpr double BOOT_UPPER = 0.003;
constexpr double STRIDE_COEFFICIENT = 2.3;
constexpr double STRIDE_EXPONENT = 0.3;
constexpr double CONTACT_LENGTH = 0.9;
constexpr double TOUCHDOWN_WALK = 0.19;
constexpr double TOUCHDOWN_JOG = 0.101;
constexpr double TOUCHDOWN_SPRINT = 0.147;
constexpr double JOG_SPEED = 3.0;
constexpr double SPRINT_SPEED = 9.0;
constexpr double PLACE_ACCELERATING = 0.4;
constexpr double PLACE_STARTING = 0.75;
constexpr double SET_OUT = 0.45;
constexpr double TRUNK_BALANCE = 0.122;
constexpr double SET_FOR = 0.1;
constexpr double SOLE_STEP = 0.08;
constexpr double BRAKING_LEAN = -0.3490658503988659;
constexpr double MAX_DUTY = 0.75;
constexpr double MAX_SWING = 0.45;
constexpr double RESCUE_SWING[] = {0.16, 0.27};
constexpr double LEG_SPEED = 2.8;
constexpr double MAX_STEP_RATE = 5.0;
constexpr double BACK_REACH = 0.3928571428571429;
constexpr double SIDE_REACH = 0.45;
constexpr double BEND_CONTACT = 0.15;
constexpr double RUNNING_LEAN = 0.12217304763960307;
constexpr double SPRING_TRAVEL = 0.6;
constexpr double WALKS_IN = 0.5;
constexpr double WALK_SWING = 0.24434609527920614;
constexpr double RUN_SWING = 0.5235987755982988;
constexpr double SPRINT_SWING = 0.8726646259971648;
constexpr double RUN_PUSH = 0.4;
constexpr double LEAN_TIME = 0.15;
constexpr double LEAN_STIFFNESS = 14.306666666666667;
constexpr double CHEST_TIME = 0.5;
constexpr double TRUNK_LEAD = 0.2;
constexpr double PELVIS_TURN[] = {0.06981317007977318, 0.13962634015954636};
constexpr double PELVIS_LIST[] = {0.08726646259971647, 0.12217304763960307};
constexpr double FEET_STANDING = 0.095;
constexpr double FEET_LINE = 0.004;
constexpr double STANCE_NARROWEST = 0.054;
constexpr double LOWEST_HIPS = 0.11;
constexpr double STANCE_WIDEST = 0.28853000000000006;
constexpr double CROSSED_WIDEST = 0.08866;
constexpr double HEEL_RISE = 1.1693705988362009;
constexpr double SWING_ANKLE = 0.05235987755982989;
constexpr double STANCE_KNEE[] = {0.17453292519943295, 0.29670597283903605, 0.4014257279586958};
constexpr double TOE_OFF_THIGH = 0.5061454830783556;
constexpr double TOE_OFF_SPEED = 2.9;
constexpr double HOP_FOLDS = 0.15;
constexpr double JUMP_ANKLE = -0.3490658503988659;
constexpr double JUMP_TUCK = 0.085;
constexpr double SPRINGS[] = {0.7, 0.8, 1.3};
constexpr double SPRING_DIP = 0.14;
constexpr double STEP_PACE[] = {0.7, 1.15};
constexpr double LEG_FORCE = 4.5;
constexpr double TOE_IN = 0.5235987755982988;
constexpr double SWING_HEIGHT = 0.1;
constexpr double LANDING_SPEED = 0.25;
constexpr double CROSS_SPEED = 8.0;
constexpr double FOOT_FLAT = 0.05;
constexpr double LOADING_RESPONSE = 0.12;
constexpr double DESCENT = 0.4;
constexpr double VAULT_RATE = 10.5;
constexpr double VAULT_SPEED = 0.5;
constexpr double MAX_FLIGHT = 0.2;
constexpr double SOFT_DROP = 0.01;
constexpr double SWING_CORRECTION = 12.903225806451614;
constexpr double SWING_HURRY = 1.8;
constexpr double HEEL_LOWERS = 0.6981317007977318;
constexpr double JOINT_HOLD[] = {3.9, 2.3, 3.2, 0.5, 2.8, 0.7};
constexpr double KNEE_LIGAMENTS = 1.3;
constexpr double STRETCHED = 1.3;
constexpr double SOLE_SPOTS[] = {1.0, 0.5, 0.0};
constexpr double SLANTS[] = {1.0, 0.8, 0.65, 0.5, 0.4};

// body.anatomy
constexpr double SHOULDER = 0.818;
constexpr double UPPER_ARM = 0.18799999999999994;
constexpr double FOREARM = 0.14500000000000002;
constexpr double ANKLE_PLANTARFLEXION = 0.8726646259971648;
constexpr double SHOULDER_ABDUCTION = -0.6981317007977318;
constexpr double ARM_SPHERE = 0.77;
constexpr double LAYOUT_SHOULDER = 0.135;
constexpr double SHOULDER_JOINT = 0.1108;
constexpr double AVERAGE_BUILD = 23.4;
constexpr double AVERAGE_STATURE = 1.76;
constexpr double SLIMMER = -0.4;
constexpr double THICK[] = {
    0.0515, 0.09, 0.0341, 0.32, 0.0265, 0.64,
    0.065, 0.63, 0.0616, 0.67, 0.0582, 0.72,
    0.0628, 0.66, 0.0265, 0.64, 0.0205, 0.3,
    0.0445, 0.58, 0.0255, 0.37, 0.0175, 0.13
};
constexpr double GIRTH[] = {0.5534, 0.5, 0.5171, 0.56, 0.4713, 0.67, 0.54, 0.46};
constexpr double THIGH_TAPER = 0.27;
constexpr double SHIN_TAPER = 0.22;
constexpr double UPPER_TAPER = 0.12;
constexpr double FORE_TAPER = 0.3;
constexpr double TRUNK_LEVELS[] = {0.55, 0.62, 0.7, 0.78};
constexpr double SKULL = 0.0125;
constexpr double SHIN_INSIDE = 0.0036;
constexpr double TOE_EXTENSION = 1.2217304763960306;
constexpr double TOE_ROOM = 0.01694;
constexpr double STUDS = 0.012;
constexpr double STUD_TIP = 0.005;

// body.boots
constexpr double BOOT_BARS[] = {
    0.096, 0.72, -0.086, 0.0, 0.452, -0.03,
    0.076, 0.0, 0.075, 0.65, 0.108, 0.0,
    0.125, 0.045, 0.0, 0.0, 0.061, 0.9390000000000001,
    -0.118, 0.0, 0.72, -0.125, 0.0, 1.0,
    0.055, 0.858, 0.089, 0.0, 0.63, 0.134,
    0.0, 1.0, 0.119, 0.537, -0.033, 0.102,
    0.231, -0.017, 0.251, 0.0, 0.106, 0.333,
    -0.042, 0.126, 0.106, -0.005, 0.0, 0.0,
    0.058, 0.997, -0.074, 0.0, 0.843, 0.096,
    0.0, 1.0
};
constexpr double BOOT_STUDS[] = {0.12, -0.06, 0.12, 0.05, 0.0, 0.7, -0.13, 0.6, 0.13, 0.0, 0.87, -0.14, 0.87, 0.06, 1.0};

// body.trunk
constexpr double TRUNK_ROTATION = 0.5235987755982988;
constexpr double SHOULDERS_SWING = 0.4;
constexpr double SPINE_TWIST = 0.7504915783575618;
constexpr double LOW_TWIST = 0.2;
constexpr double BACK_BENDS = 0.5612244897959183;
constexpr double NECK_TURN = 1.239183768915974;
constexpr double NECK_EASY = 0.8726646259971648;
constexpr double NECK_LOOKS[] = {-0.7853981633974483, 0.7853981633974483};
constexpr double NECK_LEVELS = 0.5;
constexpr double EYES = 0.3490658503988659;

// body.arms
constexpr double BALANCE_ARM = 0.7853981633974483;
constexpr double THROWN_ARMS[] = {1.3962634015954636, 0.7853981633974483, 0.8726646259971648};
constexpr double ARMS_BACK = -0.7853981633974483;
constexpr double AIR_SWING = 0.5235987755982988;
constexpr double AIR_SPEED = 2.5;
constexpr double AIR_MESS[] = {0.4363323129985824, 0.6108652381980153, 0.4363323129985824, 0.3490658503988659};
constexpr double AIR_LIFT[] = {0.4363323129985824, 2.0943951023931953};
constexpr double AIR_BEND[] = {0.5235987755982988, 2.2689280275926285};
constexpr double FULL_SPIN = 6.981317007977318;

// body.shape
constexpr double LIMBS[] = {
    0.0271, 0.5772, 0.285, 0.158, 0.0162, 0.4574,
    0.276, 0.121, 0.1416, 0.4095, 0.329, 0.149,
    0.0433, 0.4395, 0.251, 0.102
};
constexpr double HEAD_MASS = 0.0694;
constexpr double HAND_MASS = 0.0061;
constexpr double FOOT_MASS = 0.0137;
constexpr double TRUNK_MASS[] = {0.1117, 0.049, 0.046, 0.1633, 0.058, 0.06, 0.1596, 0.046, 0.05};
constexpr double FIRM[] = {
    150000.0, 50000.0, 35000.0, 25000.0, 25000.0, 10000.0,
    25000.0, 30000.0, 40000.0, 50000.0, 60000.0, 75000.0,
    75000.0
};
constexpr double BONE = 150000.0;
constexpr double FACE = 75000.0;
constexpr double MUSCLE = 21000.0;
constexpr double KNEECAP_SPOT = 0.0125;
constexpr double ELBOW_SPOT = 0.007;
constexpr double HOLLOW = 0.02;
constexpr double CALF = 0.025;
constexpr double FACED = 0.031;
constexpr double OUT_FRONT[] = {0.81, 0.41, -0.42};
constexpr double REACH_ROUND = 1.95;
constexpr double ELBOW_HANGS[] = {-0.3, 0.6, -1.0};
constexpr double BALL_SPRINGS = 0.8;
constexpr double BALL_FIRM = 35400.0;

// body.hands
constexpr double HAND_LENGTH = 0.1092;
constexpr double KNUCKLES = 0.51;
constexpr double FINGERS[] = {0.17, 0.17, 0.13, 0.21, 0.12, 0.1, 0.235, 0.14, 0.115, 0.22, 0.135, 0.11, 0.17, 0.095, 0.1};
constexpr double CURLS[] = {0.0, 5.0, 0.0, 45.0, 40.0, 10.0, 85.0, 100.0, 70.0};
constexpr double WRIST_RANGE[] = {1.3962634015954636, 1.3089969389957472, 0.3490658503988659, 0.5410520681182421};
constexpr double FOREARM_TWIST = 1.5707963267948966;
constexpr double WRIST_OFF = 0.028353011104183153;
constexpr double HAND_SWINGS = 0.06;
constexpr double HAND_HELD[] = {353.0, 7650.0};
constexpr double HAND_DAMPING[] = {0.2, 0.5};
constexpr double TENSES = 8.0;
constexpr double RELAXES = 4.0;
constexpr double TWISTS = 10.0;
constexpr double CLOSES = 6.0;
constexpr double WRIST_RATE = 25.0;

// ball
constexpr double BALL_MASS = 0.43;
constexpr double BALL_RADIUS = 0.11;
constexpr double POST_RADIUS = 0.06;
constexpr double DRAG_SCALE = 0.05414735276542372;
constexpr double DRAG_FIT[] = {0.188995, 0.275177, 12.8644, 0.60823, 7.0, 35.0};
constexpr double ROLLING_SHARE = 0.6;
constexpr double WALL_REBOUND[] = {9.05, 0.797, 11.36, 0.783, 13.68, 0.772, 16.27, 0.753, 19.46, 0.74};
constexpr double GROUND_REST_SPEED = 0.8;
constexpr double EFFECTIVE_MASS_RANGES[] = {
    4.0, 6.0, 8.0, 12.0, 25.0, 40.0,
    10.0, 25.0, 1.0, 5.0, 2.0, 6.0,
    3.0, 12.0, 1.0, 5.0, 0.5, 3.0
};

// physics.constants
constexpr double CONTACT_STIFFNESS = 15000.0;
constexpr double CONTACT_DAMPING = 700.0;
constexpr double SETTLED_DEPTH = 0.03;
constexpr double LIMB_STIFFNESS = 2000.0;
constexpr double ARM_FLESH = 5000.0;
constexpr double ARM_JOINT = 700.0;
constexpr double CAUGHT = 0.03;
constexpr double SWEPT_MASS = 0.06;
constexpr double GIVE_SPEED = 6.0;
constexpr double GIVE_MOST = 0.2;
constexpr double GIVE_BACK = 0.15;
constexpr double FLESH[] = {0.02, 0.01, 0.035, 0.035, 0.01, 0.012, 0.035, 0.02, 0.008, 0.0};
constexpr double BENDS[] = {0.1, 0.3};
constexpr double LIMB_MASS[] = {0.03, 0.06};
constexpr double HIP_HOLDS = 3.0;
constexpr double TOUCH = 0.02;
constexpr double SLIP = 0.766044443118978;
constexpr double FORCE_RATE = 10.0;
constexpr double ARM_SPEED = 4.0;
constexpr double YIELDING = 1.3;
constexpr double BAR_IN = 0.12;
constexpr double BAR_OUT = 0.15;
constexpr double BAR_BEHIND = 0.6427876096865394;
constexpr double BAR_LOW = 0.165;
constexpr double BAR_BACK = 0.3490658503988659;
constexpr double BAR_UP = 0.08726646259971647;
constexpr double LIFTS = 1.1868238913561442;
constexpr double SHOULDER_OUT = 0.1;
constexpr double SIDE_ON_NEAR = 0.45;
constexpr double SIDE_ON_TIME = 0.5;
constexpr double SIDE_ON_SPEED = 3.0;
constexpr double LEAN_IN = 0.2792526803190927;
constexpr double LEAN_MESS = 0.08726646259971647;
constexpr double GRIPS[] = {0.6108652381980153, -0.12217304763960307};
constexpr double PARRIES[] = {0.5235987755982988, 0.0};
constexpr double TONE = 0.35;
constexpr double CURL_FLAT = 0.1;
constexpr double CURL_GRIP = 0.95;
constexpr double BRACED_LOW = 0.05;
constexpr double ON_BALL = 1.5;
constexpr double SHOWS = 0.6;
constexpr double LOOK_RATE = 12.0;
constexpr double LOOK_FASTEST = 5.235987755982989;
constexpr double LOOK_ROUND = 2.2689280275926285;
constexpr double LOOK_MOST = 1.6231562043547265;
constexpr double FLINCH_LATENCY = 0.2;
constexpr double FLINCH_NEAR = 0.4;
constexpr double FLINCH_SOON = 0.6;
constexpr double FLINCH_AWAY = 0.7853981633974483;
constexpr double SWUNG_SLOWEST = 1.5;
constexpr double GUARD_FULL = 14.0;
constexpr double GUARD_THINKS = 0.224;
constexpr double HOP_SIGHT = 9.0;
constexpr double UNDERFOOT = 0.25;
constexpr double TWIST_HOLDS = 150.0;
constexpr double TWIST_GIVES = 0.02;

// physics.reach
constexpr double TOUCH_ABOVE = 0.07;
constexpr double TOUCH_GIVE = 0.11;

// physics.touch
constexpr double RELEASE_TOLERANCE = 0.0001;

// physics.falling
constexpr double HIP_CENTRE = 0.55;
constexpr double SLIDE_TRUNK[] = {0.3333333333333333, 0.8333333333333334};
constexpr double SLIDE_TUCK[] = {0.3, 0.1, 0.03};
constexpr double SLIDE_HURDLE[] = {0.36, -0.02, 0.0};
constexpr double SLIDE_ROLL = 0.5235987755982988;
constexpr double SLIDE_HIP = 0.085;
constexpr double SLIDE_HAND = 0.22;
constexpr double SLIDE_SIT = 0.2;
constexpr double SLIDE_ARM[] = {0.24, 0.08, 0.06};
constexpr double LEGS_APART = 0.6981317007977318;
constexpr double LEGS_CLOSE = 0.35;
constexpr double LIES[] = {4.0, 12.0, 0.0, 5.0, 48.0, 96.0, 20.0, 45.0, 55.0, 85.0, 20.0, 40.0};
constexpr double FALLEN_SHINS[] = {45.0, 25.0};
constexpr double SHIN_DROP = 29.43;
constexpr double LEG_DROP = 16.349999999999998;
constexpr double NECK_TUCKS = 0.6981317007977318;
constexpr double SAVES[] = {0.07, 0.05, 0.1};
constexpr double SAVES_CLEAR = 0.17;
constexpr double TUCKS[] = {3.0, 9.0};
constexpr double TUCKED[] = {0.14, 0.05};
constexpr double CURLED[] = {115.0, 130.0, 95.0, 115.0};
constexpr double NURSED[] = {105.0, 115.0};
