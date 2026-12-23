import ctypes
import os
import platform
import re
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

GRAVITY=9.81

def clamp(x,a,b): return max(a,min(b,x))
def mean(xs): return sum(xs)/max(1,len(xs))


def replace(thing, **changes):
    """``dataclasses.replace`` for a frozen dataclass, checks and all, several
    times faster: a posed body is some hundred such copies."""
    new=object.__new__(type(thing)); fields=new.__dict__
    fields.update(thing.__dict__); known=len(fields); fields.update(changes)
    if len(fields)!=known: raise TypeError(f'{type(thing).__name__} has no such field: {changes.keys()-thing.__dict__.keys()}')
    if hasattr(new,'__post_init__'): new.__post_init__()
    return new


def load_c(beside, *names, given=()):
    """The functions ``names`` of the C file that goes with the Python file
    ``beside``, built on first use; None each without a C compiler. A capital name
    the C uses is the constant of that name in the packages ``given``, as far as they are loaded."""
    try:
        source=Path(beside).with_suffix('.c'); taken=set()
        def whole(path):
            # With each file it includes put in its place, once.
            if path in taken: return ''
            taken.add(path)
            return re.sub(r'#include "(.+)"',lambda found: whole(Path(__file__).parent/found[1]),path.read_text())
        text=whole(source); known={name:value for of,module in list(sys.modules.items()) if of.split('.')[0] in given for name,value in vars(module).items()}
        def number(v): return f'{{{",".join(map(number,v))}}}' if isinstance(v,tuple) else float(v).hex()
        def size(v): return f'[{len(v)}]{size(v[0])}' if isinstance(v,tuple) else ''
        figures=''.join(f'static const double {name}{size(known[name])}={number(known[name])};\n'
                        for name in sorted(set(re.findall(r'\b[A-Z][A-Z_]+\b',text))&known.keys()))
        text=f'#define KEEPS_LOST {int(sys.version_info>=(3,12))}\n{figures}{text}'
        mark=zlib.crc32(text.encode())
        built=source.parent/'__pycache__'/f'{source.stem}-{mark:08x}-{sys.platform}-{platform.machine()}.so'
        if not built.exists():
            built.parent.mkdir(exist_ok=True)
            with tempfile.TemporaryDirectory(dir=built.parent) as made:
                # No fused or rewritten sums: they would round differently from Python.
                subprocess.run([os.environ.get('CC','cc'),'-O2','-ffp-contract=off','-fno-builtin','-shared','-fPIC',
                                '-x','c','-','-o',f'{made}/step','-lm'],input=text,text=True,check=True,capture_output=True)
                os.replace(f'{made}/step',built)
        return [ctypes.CDLL(str(built))[name] for name in names]
    except (OSError,subprocess.CalledProcessError):
        return [None]*len(names)
