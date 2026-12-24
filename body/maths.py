"""Small vector and smoothing helpers, and how Python asks the C++ about a body (native/body/calls.cpp)."""
import ctypes
import math
import struct
from native import library

_answer = (ctypes.c_double*145)()


def _asks(what, row):
    """Ask the C++ ``what`` of a packed row of numbers. The numbers of its answer are in ``_answer``."""
    getattr(library(), 'body_'+what)(row, _answer)
    return _answer


def _solve(what, *numbers):
    return _asks(what, struct.pack(f'{len(numbers)}d', *numbers))


def _unit(v):
    size = math.hypot(*v)
    return tuple(a/size for a in v)


def _square(v, along):
    """``v`` less what of it goes ``along``."""
    part = sum(a*b for a,b in zip(v, along))
    return tuple(a-part*b for a,b in zip(v, along))


def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def _smooth(x):
    x = min(1., max(0., x))
    return x*x*(3-2*x)


# Where two pelvis preferences cross, the body does not switch from one to
# the other within a tick: a soft maximum rounds the corner over about this
# many metres of difference (never lower than either).
SOFT_DROP = .01
