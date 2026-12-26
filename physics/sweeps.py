"""Swinging a limb at the ball."""
import math
from ctypes import byref, c_char_p, c_double
from ball import LimbSweep
from movement.player_row import LIMBS, _command, _command_row, _read, limit_row, player_row, results
from movement.stepping import TROUBLE
from native import library
from . import settings
from .play import Scene


def limb_sweep_towards(key,player,point,zone,at,duration,speed,*,lean=(0.,0.),crouch=0.):
    """Bound a triangular limb movement using existing anatomical reach."""
    if zone not in LIMBS: raise ValueError('Invalid limb sweep')
    out=(c_double*3)()
    trouble=library().physics_limb_sweep_towards(
        player_row(player),(c_double*3)(*point),int(LIMBS[zone]),*map(c_double,(at,duration,speed)),
        (c_double*2)(*lean),c_double(crouch),settings.CONNECTED_LEG_GEOMETRY,out)
    if trouble: raise ValueError(TROUBLE[trouble])
    return LimbSweep(zone,(0.,)*3,(0.,)*3,duration,speed,(tuple(out),)) if math.isfinite(out[0]) else None


def round_legs(key,player,others,command,at):
    """Route a foot beside other legs if it can get there in time."""
    if not others: return command
    row=_command_row(command)
    out=(c_double*148)()
    trouble=library().physics_round_legs(player_row(player),(c_char_p*len(others))(*map(player_row,others.values())),
                                        len(others),row,c_double(at),settings.CONNECTED_LEG_GEOMETRY,out)
    if trouble: raise ValueError(TROUBLE[trouble])
    return command if bytes(out)==row else _command(_read['command'].unpack(bytes(out)))


def left_with(ball,key,player,time_origin,limits,surface):
    """How far the ball is from a slider as they start to get up."""
    scene=Scene(ball,{key:player},limits,time_origin,surface)
    out=c_double()
    scene.ask('left_with',c_double(player.dive.ready_at-player.dive.rising),byref(out))
    return out.value


def ticks_on(player,start,end,limits):
    """Move the player tick by tick, as on the shared clock."""
    if not math.isfinite(end-start): raise ValueError('Invalid movement prediction interval')
    own=limit_row(limits,player.capacity)
    return results('ticks_on',player,(start,end,own),
                   lambda row,out: library().physics_ticks_on(row,c_double(start),c_double(end),own,out))[0]
