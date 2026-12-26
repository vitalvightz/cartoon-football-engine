"""The engine's C++: one library, built from every .cpp here on first use.

maths.hpp              Small vector and smoothing helpers.
ball/ball.hpp          The ball: its state, the world it moves in and all it can meet. Its files go
ball/ground.cpp        from drag, rolling and ground-pass speeds,
ball/contact.cpp       impulses, joint contacts and the first body part in its way,
ball/bounds.cpp        the goal frame and the lines,
ball/motion.cpp        stepping it through time and forecasting it,
ball/delivery.cpp      aiming it,
ball/calls.cpp         to what Python asks of it.
body/limbs.cpp         Placing arms and legs: joint solving within anatomical limits.
body/boots.cpp         Boots: their parts, how they bend and how they rest on the turf.
body/gait.hpp          A player's stride: its state, and what every part of the stride asks of it (Moment).
body/stride.cpp        Stride numbers from speed, the lean and pelvis that go with them, and where feet are set down.
body/stance.cpp        The leg on the ground, springing off it, and the path of a foot through the air.
body/rise.cpp          How the body rises and drops through a step.
body/landing.cpp       Bringing a foot down, and adjusting a step in progress.
body/gait.cpp          One tick of walking or running, and what planted feet hold.
body/upper.hpp         Trunk, arms and hands, and the solid body round all the bones:
body/trunk.cpp         how trunk, shoulders and pelvis lean and turn,
body/arms.cpp          arms that swing, balance, hold off or reach,
body/hands.cpp         hands and wrists,
body/shape.cpp         and how thick, heavy and hard it all is.
body/calls.cpp         What Python asks of the stride and of single joints.
movement/stepping.cpp  Running, turning and stopping; predicting where a player can get to.
movement/player.hpp    All of a player that its own tick reads or changes. Its files go
movement/balance.cpp   from weight, balance and how long knocks go unanswered,
movement/footing.cpp   what the boots can push and hold, and answering a push,
movement/jumps.cpp     getting ready for a jump and leaving the ground,
movement/awareness.cpp what it sees and knows, and steering clear of others,
movement/falls.cpp     going down, tumbling and getting up,
movement/strides.cpp   and carrying the stride and arms along,
movement/player.cpp    to moving a player through time.
physics/person.hpp     All of a player that says where its body is.
physics/falling.cpp    Body shape while falling, sliding and lying.
physics/zones.cpp      A player's collision parts at a moment.
physics/press.hpp      One tick of bodies touching. Its files go
physics/hands.cpp      from necks, eyes and wrists,
physics/arms.cpp       barring, holding and leaning in with the arms,
physics/solid.cpp      and no body going deeper into another, a post or itself than flesh gives,
physics/contacts.cpp   to pushes, trips and knocks, and the whole of it.
physics/play.hpp       The ball and the players on one clock, and what players do with it. Its files go
physics/touch.cpp      from a body through a tick, which of its parts touch the ball, and letting go,
physics/tick.cpp       one tick of the shared clock,
physics/possession.cpp who holds the ball, and following play after a contact,
physics/dives.cpp     choosing a take-off and finding the landing,
physics/sweeps.cpp    choosing limb paths,
physics/receiving.cpp preparing for a touch,
physics/reach.cpp     choosing a physical approach to the ball,
physics/keeper.cpp    planning a reach or dive to save,
physics/calls.cpp      to what Python asks of it all.

Folders and files are named like the Python that calls them. Constants stay in
Python, listed in CONSTANTS, and reach the C++ as constants.hpp."""
import ctypes
import functools
import importlib
import os
import platform
import subprocess
import sys
import tempfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE=Path(__file__).parent
CONSTANTS={
    'utils':('GRAVITY',),
    'movement':(
        'SPEED_EPSILON STEP_TIME BACK_ACCEL_SHARE MONITOR_MARGIN GATHERS TAKEOFF PUSH_FLAT PUSH_BACK RUNUP JUMP_DIPS SPRUNG AIR_FULL HOP_ARMS HOP_HEIGHT '
        'BRACE EFFORT STRENGTH BALANCE RECOVERY_LEAN BALANCE_RANGE BALANCE_SHARE CENTRE_OF_MASS HIP_HEIGHT '
        'OWN_INERTIA TRUNK_INERTIA BALANCE_DELAY LATENCY REACTION AGILITY STEP_AGILITY STOPS LIMB_SUPPORT TURNING_GRIP TURN_INERTIA PATCHES TORN SLIP_SPEED ARMS_LAG '
        'FALL_DROP LEGS_BEAR TOPPLED GET_UP SLIDE_FRICTION ARM_LATENCY ARM_SAVE TWIST_LATENCY TWIST BOW LOG ON_SIDE HOLDS_BACK ROLLS CURLS_UP HURTS ACHES SPRINT_FALL '
        'SHOULDER_UNDER OVER ON_HEAD MIDDLE OVER_INERTIA ROUND ROUNDER DRAGS_ASIDE LIES_ON SWINGS TAPER GOES_WITH ACTS ACT_SPIN ACT_PUSH STRIDE_FADE SWINGS_ON '
        'HOP_SPARE READY FIELD_OF_VIEW BODY_WIDTH MEMORY LIGHT_TOUCH HOP_BERTH HOP_TUCK HOP_BALANCE SWERVE_BERTH SWERVES ROUND_BERTH ROUND_AHEAD ROUND_AGAIN ROUND_WAYS ROUND_SPEEDS '
        'STEPS_ASIDE DREAD ARM_EFFORT ARM_PUSH ARM_PULL HAND_GRIP HURTFUL').split(),
    'movement.traits':'LEGS TIPS SET_KNEES SET_LOWEST STAGGER SET_WIDE EASES'.split(),
    'body':(
        'ANKLE HIP THIGH SHIN HIP_JOINT HIP_FLEXION HIP_ABDUCTION KNEE_FLEXION SHOULDER_FLEXION ELBOW_FLEXION ANKLE_DORSIFLEXION REACH_AHEAD HIP_ROTATION '
        'HEEL_LIFTS FOOT BALL_BREADTH ANKLE_FROM_HEEL FIRST_MTP BOOT_SOLE BOOT_UPPER '
        'STRIDE_COEFFICIENT STRIDE_EXPONENT CONTACT_LENGTH TOUCHDOWN_WALK TOUCHDOWN_JOG TOUCHDOWN_SPRINT JOG_SPEED SPRINT_SPEED PLACE_ACCELERATING PLACE_STARTING '
        'SET_OUT TRUNK_BALANCE SET_FOR SOLE_STEP BRAKING_LEAN MAX_DUTY MAX_SWING RESCUE_SWING LEG_SPEED MAX_STEP_RATE BACK_REACH SIDE_REACH BEND_CONTACT RUNNING_LEAN '
        'SPRING_TRAVEL WALKS_IN WALK_SWING RUN_SWING SPRINT_SWING RUN_PUSH LEAN_TIME LEAN_STIFFNESS CHEST_TIME TRUNK_LEAD PELVIS_TURN PELVIS_LIST '
        'FEET_STANDING FEET_LINE STANCE_NARROWEST LOWEST_HIPS STANCE_WIDEST CROSSED_WIDEST HEEL_RISE SWING_ANKLE STANCE_KNEE TOE_OFF_THIGH TOE_OFF_SPEED '
        'HOP_FOLDS JUMP_ANKLE JUMP_TUCK SPRINGS SPRING_DIP STEP_PACE LEG_FORCE TOE_IN SWING_HEIGHT LANDING_SPEED CROSS_SPEED FOOT_FLAT LOADING_RESPONSE DESCENT '
        'VAULT_RATE VAULT_SPEED MAX_FLIGHT SOFT_DROP SWING_CORRECTION SWING_HURRY HEEL_LOWERS JOINT_HOLD KNEE_LIGAMENTS STRETCHED SOLE_SPOTS SLANTS').split(),
    'body.anatomy':(
        'SHOULDER UPPER_ARM FOREARM ANKLE_PLANTARFLEXION SHOULDER_ABDUCTION ARM_SPHERE LAYOUT_SHOULDER SHOULDER_JOINT AVERAGE_BUILD AVERAGE_STATURE SLIMMER THICK GIRTH '
        'THIGH_TAPER SHIN_TAPER UPPER_TAPER FORE_TAPER TRUNK_LEVELS SKULL SHIN_INSIDE TOE_EXTENSION TOE_ROOM STUDS STUD_TIP').split(),
    'body.boots':('BOOT_BARS','BOOT_STUDS'),
    'body.trunk':'TRUNK_ROTATION SHOULDERS_SWING SPINE_TWIST LOW_TWIST BACK_BENDS NECK_TURN NECK_EASY NECK_LOOKS NECK_LEVELS EYES'.split(),
    'body.arms':'BALANCE_ARM THROWN_ARMS ARMS_BACK AIR_SWING AIR_SPEED AIR_MESS AIR_LIFT AIR_BEND FULL_SPIN'.split(),
    'body.shape':'LIMBS HEAD_MASS HAND_MASS FOOT_MASS TRUNK_MASS FIRM BONE FACE MUSCLE KNEECAP_SPOT ELBOW_SPOT HOLLOW CALF FACED OUT_FRONT REACH_ROUND ELBOW_HANGS BALL_SPRINGS BALL_FIRM'.split(),
    'body.hands':(
        'HAND_LENGTH KNUCKLES FINGERS CURLS WRIST_RANGE FOREARM_TWIST WRIST_OFF HAND_SWINGS HAND_HELD HAND_DAMPING TENSES RELAXES TWISTS CLOSES WRIST_RATE').split(),
    'ball':'BALL_MASS BALL_RADIUS POST_RADIUS DRAG_SCALE DRAG_FIT ROLLING_SHARE WALL_REBOUND GROUND_REST_SPEED EFFECTIVE_MASS_RANGES'.split(),
    'physics.constants':(
        'CONTACT_STIFFNESS CONTACT_DAMPING SETTLED_DEPTH LIMB_STIFFNESS CAUGHT SWEPT_MASS GIVE_SPEED GIVE_MOST GIVE_BACK FLESH BENDS LIMB_MASS HIP_HOLDS '
        'TOUCH SLIP FORCE_RATE ARM_SPEED YIELDING BAR_IN BAR_OUT BAR_BEHIND BAR_LOW BAR_BACK BAR_UP LIFTS SHOULDER_OUT SIDE_ON_NEAR SIDE_ON_TIME SIDE_ON_SPEED LEAN_IN LEAN_MESS '
        'GRIPS PARRIES TONE CURL_FLAT CURL_GRIP BRACED_LOW ON_BALL SHOWS LOOK_RATE LOOK_FASTEST LOOK_ROUND LOOK_MOST HOP_SIGHT UNDERFOOT TWIST_HOLDS TWIST_GIVES').split(),
    'physics.reach':('TOUCH_ABOVE','TOUCH_GIVE'),
    'physics.touch':('RELEASE_TOLERANCE',),
    'physics.falling':(
        'HIP_CENTRE SLIDE_TRUNK SLIDE_TUCK SLIDE_HURDLE SLIDE_ROLL SLIDE_HIP SLIDE_HAND SLIDE_ARM LEGS_APART LEGS_CLOSE LIES FALLEN_SHINS SHIN_DROP LEG_DROP NECK_TUCKS '
        'SAVES SAVES_CLEAR TUCKS TUCKED CURLED NURSED').split()}
FLAGS=('-std=c++17','-O3','-flto=auto','-fPIC','-fno-math-errno','-fno-trapping-math','-Wall','-Wextra','-Werror')


def _figures():
    """The constants as C++: a number, or for a tuple or a table all the numbers in it, one after another."""
    def flat(value): return [v for part in value for v in flat(part)] if isinstance(value,(tuple,list)) else flat(tuple(value.values())) if isinstance(value,dict) else [value]
    lines=[]
    for package,names in CONSTANTS.items():
        for name in names:
            value=getattr(importlib.import_module(package),name)
            row=not isinstance(value,(int,float))
            text=','.join(float(v).hex() for v in flat(value))
            lines.append(f'constexpr double {name}[]={{{text}}};\n' if row else f'constexpr double {name}={text};\n')
    return ''.join(lines)


def build(here=HERE):
    """The library's path, compiling it unless this very source has been before."""
    figures=_figures()
    command=[os.environ.get('CXX','c++'),*FLAGS]
    if os.environ.get('NATIVE_CHECKS'): command+=['-g','-fno-lto','-fsanitize=address,undefined']
    sources=sorted(path for path in here.rglob('*.[ch]pp') if '__pycache__' not in path.relative_to(here).parts)
    text=repr(command)+figures+''.join(f'{path.relative_to(here)}\n{path.read_text()}' for path in sources)
    built=here/'__pycache__'/f'engine-{zlib.crc32(text.encode()):08x}-{sys.platform}-{platform.machine()}.so'
    if not built.exists():
        built.parent.mkdir(exist_ok=True)
        # Made to one side and moved into place whole: another process may be building it too.
        with tempfile.TemporaryDirectory(dir=built.parent) as made:
            Path(made,'constants.hpp').write_text(f'#pragma once\n{figures}')
            run=lambda *rest: subprocess.run([*command,*rest],check=True,capture_output=True,text=True)
            compiled=lambda n,path: run('-c',f'-I{made}',f'-I{here}','-o',f'{made}/{n}.o',str(path)) and f'{made}/{n}.o'
            try:
                with ThreadPoolExecutor(os.cpu_count()) as pool: parts=list(pool.map(compiled,*zip(*enumerate(path for path in sources if path.suffix=='.cpp'))))
                run('-shared','-o',f'{made}/engine.so',*parts)
            except OSError as error: raise RuntimeError(f'The engine needs a C++ compiler ({command[0]} not found). On Ubuntu: sudo apt install g++') from error
            except subprocess.CalledProcessError as error: raise RuntimeError(f'The C++ did not compile:\n{error.stderr}') from error
            os.replace(f'{made}/engine.so',built)
    return built


@functools.lru_cache(maxsize=1)
def library():
    made=ctypes.CDLL(str(build()))
    for name in ('movement_jump_height','movement_push_speed','movement_push_elevation','movement_push_reach','movement_facing','movement_imbalance','movement_balance_limit','movement_jump_lead','movement_turf_grip','movement_mix','physics_grounded_shift','physics_firmness','physics_hurts_like','physics_swung','movement_sure_of','ball_roll','ball_rebound','ball_launch_speed','ball_aim_speed','ball_along_bone','ball_sweep'): getattr(made,name).restype=ctypes.c_double
    for name in ('physics_presses','movement_foresees','ball_step','ball_trace','ball_scores'): getattr(made,name).restype=ctypes.c_bool
    for name in ('movement_plan_takeoff','physics_foot_out_and_back'): getattr(made,name).restype=None
    return made
