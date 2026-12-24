"""The engine's C++: one library, built from every .cpp here on first use.

maths.hpp              Small vector and smoothing helpers.
body/limbs.cpp         Placing arms and legs: joint solving within anatomical limits.
body/gait.hpp          A player's stride: its state, and what every part of the stride asks of it (Moment).
body/stride.cpp        Stride numbers from speed, the lean and pelvis that go with them, and where feet are set down.
body/stance.cpp        The leg on the ground, springing off it, and the path of a foot through the air.
body/rise.cpp          How the body rises and drops through a step.
body/landing.cpp       Bringing a foot down, and adjusting a step in progress.
body/gait.cpp          One tick of walking or running, and what planted feet hold.
body/calls.cpp         What Python asks of the stride.
movement/stepping.cpp  Running, turning and stopping; predicting where a player can get to.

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
from pathlib import Path

HERE=Path(__file__).parent
CONSTANTS={
    'utils':('GRAVITY',),
    'movement':('SPEED_EPSILON','STEP_TIME','BACK_ACCEL_SHARE','MONITOR_MARGIN'),
    'body':(
        'ANKLE HIP THIGH SHIN HIP_JOINT HIP_FLEXION HIP_ABDUCTION KNEE_FLEXION SHOULDER_FLEXION ELBOW_FLEXION ANKLE_DORSIFLEXION REACH_AHEAD HIP_ROTATION '
        'HEEL_LIFTS FOOT BALL_BREADTH ANKLE_FROM_HEEL FIRST_MTP BOOT_SOLE BOOT_UPPER '
        'STRIDE_COEFFICIENT STRIDE_EXPONENT CONTACT_LENGTH TOUCHDOWN_WALK TOUCHDOWN_JOG TOUCHDOWN_SPRINT JOG_SPEED SPRINT_SPEED PLACE_ACCELERATING PLACE_STARTING '
        'SET_OUT TRUNK_BALANCE SET_FOR SOLE_STEP BRAKING_LEAN MAX_DUTY MAX_SWING RESCUE_SWING LEG_SPEED MAX_STEP_RATE BACK_REACH SIDE_REACH BEND_CONTACT RUNNING_LEAN '
        'SPRING_TRAVEL WALKS_IN WALK_SWING RUN_SWING SPRINT_SWING RUN_PUSH LEAN_TIME LEAN_STIFFNESS CHEST_TIME TRUNK_LEAD PELVIS_TURN PELVIS_LIST '
        'FEET_STANDING FEET_LINE STANCE_NARROWEST LOWEST_HIPS STANCE_WIDEST CROSSED_WIDEST HEEL_RISE SWING_ANKLE STANCE_KNEE TOE_OFF_THIGH TOE_OFF_SPEED '
        'HOP_FOLDS JUMP_ANKLE JUMP_TUCK SPRINGS SPRING_DIP LEG_FORCE TOE_IN SWING_HEIGHT LANDING_SPEED CROSS_SPEED FOOT_FLAT LOADING_RESPONSE DESCENT '
        'VAULT_RATE VAULT_SPEED MAX_FLIGHT SOFT_DROP SWING_CORRECTION SWING_HURRY HEEL_LOWERS JOINT_HOLD KNEE_LIGAMENTS STRETCHED SOLE_SPOTS SLANTS').split()}
FLAGS=('-std=c++17','-O3','-flto','-shared','-fPIC','-fno-math-errno','-fno-trapping-math','-Wall','-Wextra','-Werror')


def _figures():
    """The constants as C++: a number, or a row of them for a tuple, or for a table of tuples one after another."""
    lines=[]
    for package,names in CONSTANTS.items():
        for name in names:
            value=getattr(importlib.import_module(package),name)
            if isinstance(value,dict): value=[v for row in value.values() for v in row]
            row=not isinstance(value,(int,float))
            text=','.join(float(v).hex() for v in (value if row else (value,)))
            lines.append(f'constexpr double {name}[]={{{text}}};\n' if row else f'constexpr double {name}={text};\n')
    return ''.join(lines)


def build(here=HERE):
    """The library's path, compiling it unless this very source has been before."""
    figures=_figures()
    command=[os.environ.get('CXX','c++'),*FLAGS]
    if os.environ.get('NATIVE_CHECKS'): command+=['-g','-fno-lto','-fsanitize=address,undefined']
    sources=sorted(here.rglob('*.[ch]pp'))
    text=repr(command)+figures+''.join(f'{path.relative_to(here)}\n{path.read_text()}' for path in sources)
    built=here/'__pycache__'/f'engine-{zlib.crc32(text.encode()):08x}-{sys.platform}-{platform.machine()}.so'
    if not built.exists():
        built.parent.mkdir(exist_ok=True)
        # Made to one side and moved into place whole: another process may be building it too.
        with tempfile.TemporaryDirectory(dir=built.parent) as made:
            Path(made,'constants.hpp').write_text(f'#pragma once\n{figures}')
            try: subprocess.run([*command,f'-I{made}',f'-I{here}','-o',f'{made}/engine.so',*(str(p) for p in sources if p.suffix=='.cpp')],check=True,capture_output=True,text=True)
            except OSError as error: raise RuntimeError(f'The engine needs a C++ compiler ({command[0]} not found). On Ubuntu: sudo apt install g++') from error
            except subprocess.CalledProcessError as error: raise RuntimeError(f'The C++ did not compile:\n{error.stderr}') from error
            os.replace(f'{made}/engine.so',built)
    return built


@functools.lru_cache(maxsize=1)
def library():
    made=ctypes.CDLL(str(build()))
    made.movement_facing.restype=ctypes.c_double
    return made
