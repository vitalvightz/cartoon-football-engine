"""Starting jumps and dives."""
import math
from ctypes import c_double
from movement import Dive, Jump, TAKEOFF
from movement.player_row import limit_row, player_row, _dive
from movement.stepping import TROUBLE
from native import library
from utils import GRAVITY
from . import settings


def takeoff_jump(ground,now,at,rise,capacity,foot,limits,runup=True):
    """Take-off for an apex near ``at``, keeping to the ground plan's path."""
    if rise<=0: return None
    if foot not in TAKEOFF: raise KeyError(foot)
    out=(c_double*11)()
    trouble=library().physics_takeoff_jump(player_row(ground),*map(c_double,(now,at,rise,capacity)),
                                          tuple(TAKEOFF).index(foot),limit_row(limits,ground.capacity),c_double(limits['top']),runup,out)
    if trouble: raise ValueError(TROUBLE[trouble])
    return Jump(*out[:3],tuple(out[3:5])) if math.isfinite(out[0]) else None


def build_dive(key,player,launch,speed,direction,rotation_rate,recovery=.45):
    """Find first landing of the existing rotated body, using its contact parts."""
    Dive(launch,speed,direction,rotation_rate,launch+2*speed/GRAVITY+1.,recovery)
    out=(c_double*48)()
    trouble=library().physics_build_dive(player_row(player),c_double(launch),c_double(speed),(c_double*2)(*direction),
                                        c_double(rotation_rate),c_double(recovery),settings.CONNECTED_LEG_GEOMETRY,out)
    if trouble: raise ValueError(TROUBLE[trouble])
    return _dive(tuple(out)) if math.isfinite(out[0]) else None
