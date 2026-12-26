"""The goalkeeper."""
from ctypes import c_double
from ball import DEFAULT_SURFACE
from ball.ground import world_row
from ball.motion import _row
from movement.player_row import limit_row, results
from native import library
from . import settings


def plan_keeper(ball,player,key,team,*,limits,time_origin,delay,quality,dive_speed,surface=DEFAULT_SURFACE,max_ticks=960):
    """Select a reachable catch/parry cue using actual movement and body geometry."""
    if player.dive and time_origin+ball.elapsed<player.dive.ready_at: return player
    if type(max_ticks) is not int or max_ticks<0: raise ValueError('Prediction steps must be a non-negative integer')
    if not 0<=quality<=1: raise ValueError('Invalid receiving action')
    start=bytes(_row(ball)); world=world_row(surface,None,None)
    shared,own=limit_row(limits,None),limit_row(limits,player.capacity)
    connected=settings.CONNECTED_LEG_GEOMETRY
    return results('keeper',player,(start,world,shared,own,time_origin,delay,quality,dive_speed,team,max_ticks,connected),
                   lambda row,out: library().physics_plan_keeper(
                       row,start,world,own,shared,*map(c_double,(time_origin,delay,quality,dive_speed)),team!=0,max_ticks,connected,out))[0]
