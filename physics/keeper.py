"""The goalkeeper."""
import math
from ball import BALL_RADIUS, DEFAULT_SURFACE, FootControl, PHYSICS_DT, forecast_ball, in_box, room
from dataclasses import replace
from movement import body_frame, push_reach, push_speed
from .zones import body_zones
from .dives import build_dive, takeoff_jump
from .sweeps import limb_sweep_towards

def plan_keeper(ball,player,key,team,*,limits,time_origin,delay,quality,dive_speed,surface=DEFAULT_SURFACE,max_ticks=960):
    """Select a reachable catch/parry cue using actual movement and body geometry."""
    now=time_origin+ball.elapsed
    if player.dive and now<player.dive.ready_at: return player
    path=forecast_ball(ball,max_ticks,surface=surface)
    duration=.30
    best=None

    def hand_plan(proposed,future,point,at,diving):
        forward,right,_=body_frame(future.facing)
        delta=(point[0]-future.position[0],point[1]-future.position[1],0.)
        crouch=0. if diving else min(.45,max(0.,1.0-point[2]))
        lean=(0.,0.) if diving else tuple(max(-.65,min(.65,sum(a*b for a,b in zip(delta,axis)))) for axis in (forward,right))
        hands=[]
        for side,sign in (('left',-1),('right',1)):
            destination=(point[0]+sign*right[0]*(BALL_RADIUS+.01)-.05*forward[0],
                         point[1]+sign*right[1]*(BALL_RADIUS+.01)-.05*forward[1],point[2])
            sweep=limb_sweep_towards(key,future,destination,side+'_hand',at,duration,
                                     limits['top'],lean=lean,crouch=crouch)
            if sweep is not None: hands.append(sweep)
        if not hands: return None
        command=FootControl(hands[0],at-duration/2,quality,'hand_save',hands[1] if len(hands)==2 else None,lean,crouch)
        candidate=replace(proposed,control=command)
        zones=[z for z in body_zones(key,replace(future,control=command),at) if z.zone.endswith('_hand')]
        gap=min(room(z,point)-BALL_RADIUS for z in zones)
        return gap,candidate

    for tick in range(12,max_ticks+1,12):
        t=ball.elapsed+tick*PHYSICS_DT
        if t>path.end_time: break
        if t-ball.elapsed<delay+duration/2: continue
        point=path.position_at(t)
        if not in_box(point,team): continue
        at=time_origin+t
        facing=math.atan2(ball.position[1]-player.position[1],ball.position[0]-player.position[0])
        target=(min(105,max(0,point[0])),min(68,max(0,point[1])))
        ground=player.target(target,facing,now,delay)
        proposed=ground
        future=ground.advance(now,at,**limits)
        if point[2]>1.7 and dive_speed>0:
            jump=takeoff_jump(ground,now,at,point[2]-1.7,dive_speed,'two',limits)
            if jump and jump.launched_at>=now+delay+player.jump_lead(jump.speed) and (player.jump is None or jump.launched_at>=player.jump.ready_at):
                proposed=replace(proposed,jump=jump);future=proposed.advance(now,at,**limits)
        ordinary=hand_plan(proposed,future,point,at,False)
        if ordinary and (best is None or ordinary[0]<best[0]): best=ordinary
        if best and best[0]<=0: break
        # A dive can extend the body only after a real reaction and ground push.
        # Lower shots favour lateral rotation, higher shots greater vertical speed.
        launch=max(now+delay+.20,at-.35)
        if at-launch<.10 or dive_speed<=0 or player.jump and launch<player.jump.ready_at: continue
        takeoff=ground.advance(now,launch,**limits)
        delta=tuple(b-a for a,b in zip(takeoff.position,point[:2]))
        distance=math.hypot(*delta)
        if not distance: continue
        direction=tuple(x/distance for x in delta)
        height=min(1.,max(0.,point[2]/takeoff.height))
        # The far leg pushes towards the ball: flatter for low balls, steeper
        # for high ones (high dives about 3.1 m/s up and 2.7 m/s sideways,
        # low dives with more sideways and less vertical momentum: Ibrahim
        # et al. 2019). The 27-49 degree elevations are fitted to those.
        elevation=math.radians(27+22*height)
        push=push_speed(dive_speed,elevation)
        across=push*math.cos(elevation)*push_reach(takeoff.facing,direction)
        air=tuple(v+across*d for v,d in zip(takeoff.state[2:],direction))
        if math.hypot(*air)>limits['top']: air=tuple(a*limits['top']/math.hypot(*air) for a in air)
        dive=build_dive(key,takeoff,launch,push*math.sin(elevation),direction,math.pi/(.70+.50*height))
        if dive is None or at>=dive.landing_at: continue
        # The body slides until ground braking has stopped it, then stands.
        dive=replace(dive,push=tuple(a-v for a,v in zip(air,takeoff.state[2:])),
                     recovery=max(dive.recovery,math.hypot(*air)/limits['brake']))
        # The current pitch movement model is bounded. Do not choose a
        # take-off whose momentum would force a boundary clamp on landing.
        flight=dive.landing_at-launch
        slide=min(dive.recovery,math.hypot(*takeoff.state[2:])/limits['brake'])
        velocity=air
        speed=math.hypot(*velocity)
        distance_factor=flight+slide-.5*limits['brake']*slide**2/speed if speed else flight
        rest=tuple(x+v*distance_factor for x,v in zip(takeoff.position,velocity))
        if not (0<=rest[0]<=105 and 0<=rest[1]<=68): continue
        proposed=replace(ground,dive=dive,jump=None)
        future=proposed.advance(now,at,**limits)
        planned=hand_plan(proposed,future,point,at,True)
        if planned and (best is None or planned[0]<best[0]): best=planned
        if best and best[0]<=0: break
    return best[1] if best is not None else player
