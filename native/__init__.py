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
physics/carry.cpp     a touch on the ball while running with it, and following it,
physics/tackles.cpp   whether a tackle met the other player,
physics/reach.cpp     choosing a physical approach to the ball,
physics/keeper.cpp    planning a reach or dive to save,
physics/calls.cpp      to what Python asks of it all.

Folders and files are named like the Python that calls them. The native
physical constants are in constants.hpp."""
import ctypes
import functools
import importlib.util
import os
import platform
import shlex
import shutil
import subprocess
import sys
import tempfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE=Path(__file__).parent
FLAGS=('-std=c++17','-O3','-flto=auto','-fPIC','-fno-math-errno','-fno-trapping-math','-Wall','-Wextra','-Werror')


def _compiler():
    cxx=os.environ.get('CXX')
    if cxx: return [cxx] if Path(cxx).exists() else shlex.split(cxx,posix=sys.platform!='win32')
    for candidate in ('c++','g++','clang++'):
        if shutil.which(candidate): return [candidate]
    if importlib.util.find_spec('ziglang') is not None: return [sys.executable,'-m','ziglang','c++']
    return ['c++']


def build(here=HERE):
    """The library's path, compiling it unless this very source has been before."""
    win=sys.platform=='win32'
    compiler=_compiler()
    using_zig='ziglang' in compiler
    flags=[f for f in FLAGS if not (win and f=='-fPIC') and not (using_zig and f=='-flto=auto')]+(['-Wno-braced-scalar-init'] if using_zig else [])
    command=[*compiler,*flags]
    if os.environ.get('NATIVE_CHECKS'): command+=['-g','-fno-lto','-fsanitize=address,undefined']
    sources=sorted(path for path in here.rglob('*.[ch]pp') if '__pycache__' not in path.relative_to(here).parts)
    ext='.dll' if win else '.so'
    text=repr(command)+''.join(f'{path.relative_to(here)}\n{path.read_text()}' for path in sources)
    built=here/'__pycache__'/f'engine-{zlib.crc32(text.encode()):08x}-{sys.platform}-{platform.machine()}{ext}'
    if not built.exists():
        built.parent.mkdir(exist_ok=True)
        # Made to one side and moved into place whole: another process may be building it too.
        with tempfile.TemporaryDirectory(dir=built.parent) as made:
            run=lambda *rest: subprocess.run([*command,*rest],check=True,capture_output=True,text=True)
            compiled=lambda n,path: run('-c',f'-I{here}','-o',f'{made}/{n}.o',str(path)) and f'{made}/{n}.o'
            link_flags=['-shared',*(['-Wl,--export-all-symbols'] if win else []),'-o',f'{made}/engine{ext}']
            try:
                with ThreadPoolExecutor(os.cpu_count()) as pool: parts=list(pool.map(compiled,*zip(*enumerate(path for path in sources if path.suffix=='.cpp'))))
                run(*link_flags,*parts)
            except OSError as error: raise RuntimeError(f'The engine needs a C++ compiler ({command[0]} not found). On Ubuntu: sudo apt install g++') from error
            except subprocess.CalledProcessError as error: raise RuntimeError(f'The C++ did not compile:\n{error.stderr}') from error
            os.replace(f'{made}/engine{ext}',built)
    return built


@functools.lru_cache(maxsize=1)
def library():
    made=ctypes.CDLL(str(build()))
    for name in ('movement_jump_height','movement_push_speed','movement_push_elevation','movement_push_reach','movement_facing','movement_imbalance','movement_balance_limit','movement_jump_lead','movement_turf_grip','movement_mix','physics_grounded_shift','physics_firmness','physics_hurts_like','physics_swung','movement_sure_of','ball_roll','ball_rebound','ball_launch_speed','ball_aim_speed','ball_along_bone','ball_sweep','physics_touch_speed'): getattr(made,name).restype=ctypes.c_double
    for name in ('physics_presses','movement_foresees','ball_step','ball_trace','ball_scores'): getattr(made,name).restype=ctypes.c_bool
    for name in ('movement_plan_takeoff','physics_foot_out_and_back','physics_standing_layout'): getattr(made,name).restype=None
    return made
