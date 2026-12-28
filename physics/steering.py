"""Following and steering the ball while running (native/physics/carry.cpp)."""
import ctypes
import math
from ball import BALL_RADIUS, BallState, LimbSweep, PHYSICS_DT, standing_contact_zones
from utils import replace
from movement import BodyPose
from movement.player_row import player_row
from movement.stepping import TROUBLE
from native import library
from . import settings
from .play import Scene

_double=ctypes.c_double
_NONE_ASKED=dict(top=0.,accel=0.,brake=0.)       # following the ball asks only where to be, not how fast one can get there


def _asked(what,player,out,*rest):
    trouble=getattr(library(),'physics_'+what)(player_row(player),*rest,settings.CONNECTED_LEG_GEOMETRY,out)
    if trouble: raise ValueError(TROUBLE[trouble])
    return tuple(out)


def touch_closing_speed(ball_speed, desired_speed, body_mass, restitution):
    """How fast skin that heavy must close on the ball, along the contact normal, to take its speed there from one to the other."""
    return library().physics_touch_speed(_double(desired_speed-ball_speed),_double(body_mass),_double(restitution))


def foot_placement(key,player,now,point,normal,radius,overlap):
    """Body position and heading that put the nearest neutral foot on a contact's approach point: facing the ball it goes to, so
    that it runs there and does not side-step. ``normal`` points from the foot toward the ball."""
    x,y,facing=_asked('foot_placement',player,(_double*3)(),_double(now),(_double*3)(*point),(_double*3)(*normal),_double(radius),_double(overlap))
    return (x,y),facing


def ball_goal(key,player,target,facing,now,near):
    """Where the ball lies at the player's feet once they stand on ``target``: of the two, the one nearer ``near`` (the ball now)."""
    return _asked('ball_goal',player,(_double*2)(),(_double*2)(*target),_double(facing),_double(now),(_double*2)(*near[:2]))


def follow_ball(key,player,ball,until,facing,*,time_origin,surface,start=None):
    """The run that keeps a foot behind ``ball`` at time ``until``, moving with it.

    ``ball`` is the ball as it will leave a touch at ``start`` (or as it is: None). Until then the body keeps the run the touch was
    planned on. It passes the station behind the ball's forecast at the ball's velocity then, so it neither runs past the ball nor away
    from the next touch, and stops behind it when it comes to rest."""
    scene=Scene(ball,{key:player},_NONE_ASKED,time_origin,surface)
    scene.ask('follow_ball',_double(until),_double(facing),_double(math.nan if start is None else start))
    return scene.planned()[key]


def positioned_sweep(key,player,zone,approach,contact,duration,max_speed,lift=None):
    """Three equally timed segments: position, push, return to neutral.

    Offsets are body-local (forward, right, up). The push segment's relative
    velocity is (contact-approach)/segment. The existing LimbSweep speed bound
    and anatomical reach validation apply to every segment; None if invalid.
    """
    try:
        sweep=LimbSweep(zone,(0.,0.,0.),(0.,0.,0.),duration,max_speed,(approach,contact) if lift is None else (lift,approach,contact))
        origin=(*player.position,0.)
        pose=replace(player.pose,facing=player.facing) if player.pose else BodyPose(player.facing,(0.,0.),(.2,.25))
        standing_contact_zones(key,origin,(*player.state[2:],0.),pose,player.height,limb=sweep)
        return sweep
    except ValueError:
        return None


def rolling(position,velocity,elapsed):
    """A ground ball leaving a touch at ``velocity``, rolling without slip."""
    ticks=elapsed/PHYSICS_DT
    whole=math.ceil(ticks-1e-9)
    return BallState((position[0],position[1],max(BALL_RADIUS,position[2])),velocity,
                     (-velocity[1]/BALL_RADIUS,velocity[0]/BALL_RADIUS,0.),
                     ticks=max(1,whole),tick_fraction=min(1.,max(0.,ticks-whole+1)) if whole>=1 else 1.)
