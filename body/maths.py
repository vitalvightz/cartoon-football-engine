"""Small vector and smoothing helpers."""
import functools
import math

def _bar(like, one, other, radius, zone=None, taper=0.):
    """A part like ``like`` with its bone from ``one`` end to the ``other``:
    ``dataclasses.replace`` here took a tenth of a tick."""
    return type(like)(like.player, tuple((a+b)/2 for a,b in zip(one, other)), like.velocity, radius, zone or like.zone,
                      like.active_until, like.swing_velocity, like.active_from, like.control_quality, like.action,
                      tuple((a-b)/2 for a,b in zip(one, other)), like.turn, like.swing_turn, taper)


def _between(origin, one, other, share):
    """The end of a bone ``share`` of the way from pointing at ``one`` to ``other``."""
    a, b = (tuple(p-o for p,o in zip(point, start)) for point,start in zip((one, other), origin))
    turn = math.acos(max(-1., min(1., sum(u*v for u,v in zip(a, b))/math.hypot(*a)/math.hypot(*b))))
    if math.sin(turn) < 1e-3: return tuple((1-share)*u+share*v for u,v in zip(a, b)) if turn < 1 else (a if share < .5 else b)
    # At an even rate, however far apart the two are.
    return tuple((math.sin((1-share)*turn)*u+math.sin(share*turn)*v)/math.sin(turn) for u,v in zip(a, b))


def _unit(v):
    size = math.hypot(*v)
    return tuple(a/size for a in v)


def _square(v, along):
    """``v`` less what of it goes ``along``."""
    part = sum(a*b for a,b in zip(v, along))
    return tuple(a-part*b for a,b in zip(v, along))


def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


@functools.lru_cache(maxsize=1024)
def _frame(facing):
    c, s = math.cos(facing), math.sin(facing)
    return (c, s), (-s, c)        # forward, left


def _smooth(x):
    x = min(1., max(0., x))
    return x*x*(3-2*x)


# Where two pelvis preferences cross, the body does not switch from one to
# the other within a tick: a soft maximum rounds the corner over about this
# many metres of difference (never lower than either).
SOFT_DROP = .01


def _soft_max(a, b, e):
    return (a+b+math.sqrt((a-b)*(a-b)+e*e))/2 if e else max(a, b)
