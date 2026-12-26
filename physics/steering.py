"""Following and steering the ball while running."""
import ctypes
import math
from ball import (
    BALL_MASS, BALL_RADIUS, BallState, LimbSweep, PHYSICS_DT, foot_anchor, forecast_ball, ground_launch_speed, ground_run, room,
    standing_contact_zones)
from utils import replace
from movement import BodyPose, PlayerIntent
from movement.player_row import limit_row, player_row
from movement.stepping import TROUBLE
from native import library
from . import settings
from .zones import body_zones, foot_points

def touch_closing_speed(ball_speed, desired_speed, body_mass, restitution):
    """Invert the contact_impulse normal response for one deliberate touch.

    Along the contact normal the existing solver gives
    dv = (1+e)*closing*M/(M+m_b). Return the surface closing speed needed to
    change the ball's normal speed from ball_speed to desired_speed.
    """
    return (desired_speed-ball_speed)*(body_mass+BALL_MASS)/((1+restitution)*body_mass)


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


def foot_placement(key,player,now,point,normal,radius,overlap):
    """Body position and heading that put the nearest neutral foot on a contact's approach point.

    The body faces the ball it is going to, as plan_pursuit does, so the
    approach is a run rather than a side-step or back-pedal. ``normal`` points
    from the foot toward the ball.
    """
    facing=math.atan2(point[1]-player.position[1],point[0]-player.position[0])
    wanted=tuple(p-n*(BALL_RADIUS+radius+overlap) for p,n in zip(point,normal))
    best=None
    for zone in foot_points(body_zones(key,replace(player,facing=facing,control=None),now,include_control=False)):
        offset=tuple(c-p for c,p in zip(zone.centre,player.position))
        spot=tuple(w-o for w,o in zip(wanted,offset))
        if best is None or math.dist(spot,player.position)<math.dist(best,player.position): best=spot
    return None if best is None else ((min(105.,max(0.,best[0])),min(68.,max(0.,best[1]))),facing)


def ground_rest(position,velocity,spin,surface):
    """Where and when (s from now) a free ground ball comes to rest.

    The ground model itself, run to the end: no forecast is needed.
    """
    if not surface.rolling_decel: return None,math.inf
    position,_,_,elapsed=ground_run(position,velocity,spin,math.inf,surface)
    return position,elapsed


def ball_goal(key,player,target,facing,now,near):
    """Where the ball lies at the player's feet once he stands on ``target``.

    The body standing on the target facing its intended direction, each foot's
    contact point on a ball just in front of it (the existing body zones); the
    one nearer ``near`` (the ball now) is the goal for the ball itself.
    """
    standing=replace(player,state=(*target,0.,0.),facing=facing,control=None)
    forward=(math.cos(facing),math.sin(facing))
    return min(((z.centre[0]+forward[0]*(BALL_RADIUS+z.radius),z.centre[1]+forward[1]*(BALL_RADIUS+z.radius))
                for z in foot_points(body_zones(key,standing,now,include_control=False))),
               key=lambda p:math.dist(p,near[:2]))


def rolls_to(ball,goal,surface,height=1.8):
    """Whether a ground ball's own roll passes ``goal`` within the leg's ground reach."""
    speed=math.hypot(*ball.velocity[:2])
    if speed<=1e-9 or ball.position[2]>BALL_RADIUS+1e-8: return False
    rest,_=ground_rest(ball.position,ball.velocity,ball.spin,surface)
    if rest is None: return False
    _,reach=foot_anchor((0.,0.,0.),0.,'left',height)
    stride=math.sqrt(reach*reach-(reach-BALL_RADIUS)**2)
    # Closest approach of the straight roll, from here to rest, to the goal.
    path=(rest[0]-ball.position[0],rest[1]-ball.position[1])
    length=math.hypot(*path)
    along=max(0.,min(length,sum((g-p)*d for g,p,d in zip(goal,ball.position,path))/length))
    return math.dist(goal,(ball.position[0]+path[0]/length*along,ball.position[1]+path[1]/length*along))<=stride


def runs_into(key,player,ball,now,horizon,*,time_origin,surface,limits):
    """Whether ``player``'s planned run meets ``ball`` with its body within ``horizon`` (s).

    The same test the touch planner uses for positioning: predicted body
    zones against the ball's forecast, here at every physics tick.
    """
    ticks=max(1,math.ceil(horizon/PHYSICS_DT))
    path=forecast_ball(ball,ticks,surface=surface)
    times=[now+k*PHYSICS_DT for k in range(1,ticks+1)]
    end=path.end_time
    points=[path.position_at(min(end,t-time_origin)) for t in times]
    hit=ctypes.c_int()
    trouble=library().physics_runs_into(player_row(player),limit_row(limits,player.capacity),ctypes.c_double(now),
        (ctypes.c_double*ticks)(*times),(ctypes.c_double*(3*ticks))(*(v for point in points for v in point)),
        ticks,settings.CONNECTED_LEG_GEOMETRY,ctypes.byref(hit))
    if trouble: raise ValueError(TROUBLE[trouble])
    if hit.value>=0: return bool(hit.value)
    return any(room(zone,point)<BALL_RADIUS
               for t,body,point in zip(times,player.advance_many(now,times,**limits),points)
               for zone in body_zones(key,body,t,include_control=False))


def carry_velocity(point,incoming,goal,pace,surface,body=None,brake=None,spin=(0.,0.,0.),height=1.8):
    """Ball velocity a carrying touch intends: towards ``goal`` at the carrier's pace.

    The free roll after the touch must end at the goal, the point the player
    is running to (the existing ground-roll inverse), so near the goal the
    same rule asks for a slowing or stopping touch and past it a drag back.
    A ball whose own roll already ends within the leg's ground reach of the
    goal needs no touch: the player absorbs that with his last stride instead
    of correcting a correction.
    """
    _,reach=foot_anchor((0.,0.,0.),0.,'left',height)
    stride=math.sqrt(reach*reach-(reach-BALL_RADIUS)**2)
    speed=math.hypot(*incoming[:2])
    rest,_=ground_rest(point,incoming,spin,surface)
    if rest is not None and math.dist(rest[:2],goal)<=stride: return incoming
    offset=(goal[0]-point[0],goal[1]-point[1])
    distance=math.hypot(*offset)
    if distance<=1e-9: unit=None; speed=0.
    else:
        unit=(offset[0]/distance,offset[1]/distance)
        speed=min(pace,ground_launch_speed(distance,0.,surface))
    if body is not None and speed>1e-9 or body is not None and unit is None:
        # The body must be able to slow with the ball: it may not leave the
        # ball slower than it can itself come down to in the space between
        # them (its braking limit), or it runs into the ball it just braked.
        # Harder stops take several touches as the body slows.
        position,velocity=body
        heading=unit or ((incoming[0]/math.hypot(*incoming[:2]),incoming[1]/math.hypot(*incoming[:2])) if math.hypot(*incoming[:2])>1e-9 else None)
        if heading is not None:
            closing=velocity[0]*heading[0]+velocity[1]*heading[1]
            space=max(0.,(point[0]-position[0])*heading[0]+(point[1]-position[1])*heading[1]-BALL_RADIUS)
            floor=math.sqrt(max(0.,closing*closing-2*brake*space))
            along=incoming[0]*heading[0]+incoming[1]*heading[1]
            if speed<floor: speed=min(floor,max(along,speed))
            unit=heading
    if unit is None: return (0.,0.,0.)
    return (unit[0]*speed,unit[1]*speed,0.)


def follow_ball(key,player,ball,until,facing,*,time_origin,surface,start=None):
    """The run that keeps a foot behind ``ball`` at time ``until``, moving with it.

    ``ball`` is the ball as it will leave a touch (or as it is). From ``start``
    (the contact time; now if None) the body heads for the foot station
    behind the ball's forecast at ``until`` and passes it at the ball's
    velocity then, so it neither runs past the ball nor away from the next
    touch, and stops behind it when it comes to rest. Before ``start`` the
    body keeps the run the touch was planned on.
    """
    now=time_origin+ball.elapsed if start is None else start
    ahead=forecast_ball(ball,max(1,math.ceil((until-now)/PHYSICS_DT)),surface=surface).final
    speed=math.hypot(*ahead.velocity[:2])
    along=(*(x/speed for x in ahead.velocity[:2]),0.) if speed>.05 else (math.cos(facing),math.sin(facing),0.)
    foot=next(z for z in body_zones(key,player,now,include_control=False) if z.zone.endswith('_foot'))
    # Between touches the limb, not the body, reaches the ball: trail it by
    # half the leg's ground reach, so the next touch is in reach either way
    # and a run that lags or overshoots does not put a foot into it.
    _,reach=foot_anchor((0.,0.,0.),0.,'left',player.height)
    station=foot_placement(key,player,now,ahead.position,along,foot.radius,
                           .5*math.sqrt(reach*reach-(reach-BALL_RADIUS)**2))
    if start is None:
        return player.target(station[0],facing,now,0.,expected_at=time_origin+ahead.elapsed,arrival=tuple(ahead.velocity[:2]))
    if player.pending is not None:
        # Only an intent ready when issued can take the active slot; one still
        # waiting out its reaction keeps the pending slot until replanned.
        if player.pending.delay>0: return player
        player=replace(player,active=player.pending,pending=None)
    observed=player.active.observed_at
    return replace(player,pending=PlayerIntent(station[0],facing,observed,start-observed,
                                               time_origin+ahead.elapsed,tuple(ahead.velocity[:2])))


def rolling(position,velocity,elapsed):
    """A ground ball leaving a touch at ``velocity``, rolling without slip."""
    ticks=elapsed/PHYSICS_DT
    whole=math.ceil(ticks-1e-9)
    return BallState((position[0],position[1],max(BALL_RADIUS,position[2])),velocity,
                     (-velocity[1]/BALL_RADIUS,velocity[0]/BALL_RADIUS,0.),
                     ticks=max(1,whole),tick_fraction=min(1.,max(0.,ticks-whole+1)) if whole>=1 else 1.)
