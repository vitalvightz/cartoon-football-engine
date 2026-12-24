"""One tick of the shared clock (advance_tick)."""
import ctypes
from ball.motion import zone_rows
from .play import NAMED, NONE, Scene

NO_TARGET=(NONE,)*3


def advance_tick(ball, players, *, limits, contacts=(), body_contacts=False, exclude=(), exclude_zones=(), time_origin=0., cull=True, target=None, landing=False, **ball_options):
    """Advance immutable snapshots to the same instant, including terminal contacts.

    Optional body sweeps use predicted endpoints on the same tick.
    Ball elapsed time is the authoritative clock.
    """
    scene=Scene(ball,players,limits,time_origin,exclude=exclude,**ball_options); more=tuple(contacts); order={key:n for n,key in enumerate(players)}
    struck=[v for key,zone in exclude_zones if key in order for v in (order[key],NAMED[zone],NONE)]
    scene.ask('tick',body_contacts,cull,landing,(ctypes.c_double*3)(*(target or NO_TARGET)),(ctypes.c_double*max(1,len(struck)))(*struck),len(struck)//3,zone_rows(more),len(more))
    ball,players,happened=scene.came()
    return ball,players,happened.many(more)
