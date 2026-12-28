"""Planning touches on the ball while carrying it."""
import ctypes
import math
from ball import BALL_RADIUS, FootControl, PHYSICS_DT, forecast_ball, room
from movement import Dive
from utils import GRAVITY, replace
from . import settings
from .zones import body_zones, foot_points
from .sweeps import limb_sweep_towards, round_legs
from .tackles import plan_slide
from .play import Scene

# Nominal carrying-touch limb duration (s).
CARRY_TOUCH=.20
_double=ctypes.c_double


def plan_ground_touch(ball,player,key,direction,*,action,quality,delay,limits,time_origin,surface,technique=None,balance=.5,pace_target=None,others=None,**slide):
    """Present a real foot behind the anticipated ball; swing delivers the
    impulse. Given ``others``, it goes round their legs where it can.
    ``slide`` is how it slides (plan_slide)."""
    if ball.position[2]>BALL_RADIUS+1e-8 or player.dive and time_origin+ball.elapsed<player.dive.ready_at: return player
    now=time_origin+ball.elapsed
    # Technique changes the physical cue, not the chance of success.
    duration={'standing':.24,'poke':.12,'block':.16,'recovery':.26,'sliding':.24}.get(technique,.20)
    crouch={'standing':.14,'block':.20,'recovery':.10}.get(technique,0.)*(.5+.5*balance)
    original=player
    if technique=='sliding' and settings.CONNECTED_LEG_GEOMETRY and player.gait is not None:
        return plan_slide(ball,player,key,direction,action=action,quality=quality,delay=delay,duration=duration,
                          limits=limits,time_origin=time_origin,surface=surface,**slide)
    if technique=='sliding':
        launch=now+delay
        entry=player.advance(now,launch,**limits)
        decel=.5*GRAVITY # provisional player/turf kinetic friction; not ball friction
        lower=.18
        recovery=max(duration,math.hypot(*entry.state[2:])/decel-lower)+.35
        # Feet lead towards the ball; the intended deflection can differ.
        delta=tuple(b-a for a,b in zip(entry.position,ball.position[:2]))
        distance=math.hypot(*delta)
        slide=Dive(launch,0.,tuple(-x/distance for x in delta) if distance else tuple(-x for x in direction),math.pi/(2*lower),
                   launch+lower,recovery,decel)
        player=replace(player,dive=slide,jump=None)
        delay+=lower
    speed=limits['top']*(.4+.6*quality)*({'block':.5,'poke':.75}.get(technique,1.))
    if action=='dribble_touch' and technique is None:
        return plan_carry_touch(ball,player,key,direction,quality=quality,delay=delay,
                                limits=limits,time_origin=time_origin,surface=surface,
                                duration=duration,swing_limit=speed,pace_target=pace_target)[0]
    at=now+delay+duration/2
    path=forecast_ball(ball,max(1,math.ceil((delay+duration/2)/PHYSICS_DT)),surface=surface)
    point=path.position_at(min(path.end_time,at-time_origin))
    future=player.advance(now,at,**limits)
    feet=foot_points(body_zones(key,future,at,include_control=False))
    if not feet or point[2]>BALL_RADIUS+1e-8: return original
    # Pick a face of the ball consistent with the desired touch direction.
    foot=min(feet,key=lambda z:math.dist(z.centre,point))
    target=tuple(b-d*(BALL_RADIUS+foot.radius-.015) for b,d in zip(point,(*direction,0.)))
    sweep=limb_sweep_towards(key,future,target,foot.zone,at,duration,speed,crouch=crouch)
    if sweep is None: return original
    command=FootControl(sweep,now+delay,quality,action,crouch=crouch)
    if settings.CONNECTED_LEG_GEOMETRY and future.gait is not None and technique!='sliding' and crouch:
        # Its hips come down with the action, as far as they get by then.
        future,step=replace(player,control=command),now
        while step<at-1e-9: future,step=future.advance(step,min(at,step+PHYSICS_DT),**limits),min(at,step+PHYSICS_DT)
        sweep=limb_sweep_towards(key,future,target,foot.zone,at,duration,speed) or sweep
        command=replace(command,sweep=sweep)
    if others: command=round_legs(key,future,{k:p.advance(now,at,**limits) for k,p in others.items()},command,at)
    if technique=='sliding':
        zones=body_zones(key,replace(future,control=command),at)
        if not any(z.zone==sweep.zone and room(z,point)<=BALL_RADIUS for z in zones):
            return original
    return replace(player,control=command)


def plan_carry_touch(ball,player,key,direction,*,quality,delay,limits,time_origin,surface,duration,swing_limit,pace_target=None):
    """Schedule a carrying touch only when one is needed and physically possible (native/physics/carry.cpp).

    Returns ``(player, placement)``. ``placement`` is None unless no touch can be made on the player's current run; it is then the
    (body position, heading) from which the same contact could be, so that the carrier moves to the ball and not away from the touch.

    The ball is to leave at the carrier's own predicted speed along the route one nominal limb duration on, so it rolls with the player
    and is not launched or attached; ``pace_target`` is where the two are going. The planner looks again on the next tick, so when touches
    come follows from geometry, not from a frequency."""
    scene=Scene(ball,{key:player},limits,time_origin,surface); place=(_double*3)()
    scene.ask('carry_touch',(_double*2)(*direction),_double(quality),_double(delay),_double(duration),_double(swing_limit),
              None if pace_target is None else (_double*2)(*pace_target),place)
    x,y,facing=place
    return scene.planned()[key],None if x!=x else ((x,y),facing)


def carry_on(ball,player,key,direction,target,*,quality,delay,limits,time_origin,surface,running):
    """What a carrier does next: ``running`` with the ball, or towards one they have lost, with a touch if one is needed and possible."""
    scene=Scene(ball,{key:player},limits,time_origin,surface)
    scene.ask('carry_on',(_double*2)(*direction),(_double*2)(*target),_double(quality),_double(delay),_double(CARRY_TOUCH),running)
    return scene.planned()[key]
