"""The engine's C++: one library, built from every .cpp here on first use.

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
CONSTANTS={'movement':('SPEED_EPSILON','STEP_TIME','BACK_ACCEL_SHARE','MONITOR_MARGIN')}
FLAGS=('-std=c++17','-O3','-flto','-shared','-fPIC','-fno-math-errno','-fno-trapping-math','-Wall','-Wextra','-Werror')


def build(here=HERE):
    """The library's path, compiling it unless this very source has been before."""
    figures=''.join(f'constexpr double {name}={float(getattr(importlib.import_module(package),name)).hex()};\n'
                    for package,names in CONSTANTS.items() for name in names)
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
