"""Planning touches on the ball while carrying it."""
import math
from ball import BALL_RADIUS, FootControl, LimbSweep, PHYSICS_DT, effective_mass_range, forecast_ball, player_contact_restitution, room
from dataclasses import replace
from movement import Dive, body_frame
from utils import GRAVITY
from . import settings
from .zones import body_zones, foot_points
from .sweeps import limb_sweep_towards, round_legs
from .tackles import plan_slide
from .steering import ball_goal, carry_velocity, follow_ball, foot_placement, positioned_sweep, rolling, touch_closing_speed
from .sole import SOLE_STROKES, plan_sole_touch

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


class CarryTouch:
    """What a carrying touch has to fit: the ball, the run and the limb."""

    def __init__(self, ball, player, key, direction, quality, delay, limits, time_origin, surface, swing_limit, pace_target):
        self.ball = ball
        self.player = player
        self.key = key
        self.direction = direction
        self.quality = quality
        self.delay = delay
        self.limits = limits
        self.time_origin = time_origin
        self.surface = surface
        self.swing_limit = swing_limit
        self.pace_target = pace_target

    def place(self, at,point,normal,foot):
        return foot_placement(self.key,self.player,self.now,point,normal,foot.radius,self.overlap)

    def evaluate(self, segment):
        """Plan for a contact at the start of the push segment."""
        at=self.now+self.delay+segment
        path=forecast_ball(self.ball,max(1,math.ceil((self.delay+segment)/PHYSICS_DT)),surface=self.surface)
        point=path.position_at(min(path.end_time,at-self.time_origin))
        if point[2]>BALL_RADIUS+1e-8: return None
        incoming=(*path.final.velocity[:2],0.)
        future=self.player.advance(self.now,at,**self.limits)
        feet=foot_points(body_zones(self.key,future,at,include_control=False))
        if not feet: return None
        # Fixed horizon: the nominal limb duration after contact, so the
        # target cannot shrink with the trial sweep time.
        after=self.runner.advance(self.now,at+self.nominal,**self.limits)
        wanted=(*after.state[2:],0.)
        if self.pace_target is not None:
            wanted=carry_velocity(point,incoming,ball_goal(self.key,self.player,self.pace_target,math.atan2(self.direction[1],self.direction[0]),self.now,point),math.hypot(*wanted[:2]),self.surface,
                                  body=(future.position,future.state[2:]),brake=self.limits['brake'],spin=path.final.spin,height=self.player.height)
        change=tuple(w-v for w,v in zip(wanted,incoming))
        # The touch brings the ball to the runner's predicted velocity
        # (including its turn): a push, a redirection or a brake, according to
        # which way the required change points. Which side of the ball the
        # foot must be on, and whether it can get there, follow from that
        # direction below; nothing here distinguishes "carry" from "brake".
        size=math.hypot(*change)
        if size<.05: return None
        normal=tuple(c/size for c in change)
        foot=min(feet,key=lambda z:math.dist(z.centre,point))
        # The foot must be on the far side of the ball from the push; if not,
        # the body must first move so that one is.
        if sum((p-c)*n for p,c,n in zip(point,foot.centre,normal))<=0:
            return dict(placement=self.place(at,point,normal,foot),brake=wanted)
        ball_speed=sum(v*n for v,n in zip(incoming,normal))
        # Neutral foot velocity from the movement prediction, including the
        # body's turning (body-local limb offsets rotate with facing).
        later=self.player.advance(self.now,at+PHYSICS_DT,**self.limits)
        moved=min(foot_points(body_zones(self.key,later,at+PHYSICS_DT,include_control=False),foot.zone),key=lambda z:math.dist(z.centre,foot.centre))
        body=sum((b-a)/PHYSICS_DT*n for a,b,n in zip(foot.centre,moved.centre,normal))
        swing=min(self.swing_limit,ball_speed+touch_closing_speed(ball_speed,ball_speed+size,self.mass,self.restitution)-body)
        if swing<=0:
            # The run alone closes faster than required: present the foot
            # without a swing; the over-push is the passive solver's result.
            return dict(segment=segment,next=segment,point=point,wanted=wanted,
                        sweep=LimbSweep(foot.zone,(0.,0.,0.),(0.,0.,0.),max(at-(self.now+self.delay)+self.nominal/2,PHYSICS_DT),self.limits['top']))
        # Symmetric push stroke: approach the existing 1.5 cm planned overlap
        # outside the ball, then push the same distance into it, so small
        # prediction differences cannot make the positioning limb strike it.
        depth=2*self.overlap
        surface_gap=BALL_RADIUS+foot.radius+self.overlap
        approach_world=tuple(b-n*surface_gap-c for b,n,c in zip(point,normal,foot.centre))
        contact_world=tuple(a+n*depth for a,n in zip(approach_world,normal))
        forward,right,_=body_frame(future.facing)
        def local(v): return (sum(a*b for a,b in zip(v,forward)),sum(a*b for a,b in zip(v,right)),v[2])
        sweep=positioned_sweep(self.key,future,foot.zone,local(approach_world),local(contact_world),3*segment,self.swing_limit)
        if sweep is not None:
            # Feasibility: while positioning, the moving and turning body must
            # not carry the limb into the ball before the push begins.
            command=FootControl(sweep,self.now+self.delay,self.quality,'dribble_touch')
            for fraction in (.25,.5,.75,1.):
                t=self.now+self.delay+fraction*segment
                moved=replace(self.player.advance(self.now,t,**self.limits),control=command)
                at_ball=path.position_at(min(path.end_time,t-self.time_origin))
                if any(z.zone==foot.zone and room(z,at_ball)<BALL_RADIUS
                       for z in body_zones(self.key,moved,t)):
                    sweep=None
                    break
        if sweep is None: return dict(placement=self.place(at,point,normal,foot))
        # The push segment length fixes its duration at the required speed.
        return dict(segment=segment,next=depth/swing,sweep=sweep,point=point,wanted=wanted)


def plan_carry_touch(ball,player,key,direction,*,quality,delay,limits,time_origin,surface,duration,swing_limit,pace_target=None):
    """Schedule a carrying touch only when one is needed and physically possible.

    Returns ``(player, placement)``. ``placement`` is None unless no touch is
    achievable on the player's current run; it is then the (body position,
    heading) from
    which the same planned contact would be reachable (the same
    "foot onto the contact point" cue plan_pursuit uses), so the carrier's
    movement responds to the ball instead of running away from the touch it
    needs to make.

    The desired outgoing ball speed is the carrier's own predicted running
    speed along the route one nominal limb duration after contact, so the ball
    rolls with the player instead of being launched or attached. The impulse
    direction is the required change of ball velocity, so a lateral drift is
    corrected by the same touch. The required surface speed comes from
    inverting the shared contact solver and is bounded by the limb's existing
    swing budget; any shortfall remains as residual ball speed.

    The limb positions just outside the ball, pushes through the existing
    planned overlap at that relative speed, and returns, within the existing
    nominal limb duration, swing-speed bound and leg reach; the push stroke
    length and speed fix the timing. A plan whose positioning would carry the
    limb into the ball early (for example while the body turns) is rejected.
    No touch is scheduled, and no placement requested, when the ball already
    moves at least that fast along the route (carrying touches do not brake)
    or the ball is airborne; the planner re-checks on the next tick, so touch
    timing emerges from geometry rather than a frequency.
    """
    touch = CarryTouch(ball, player, key, direction, quality, delay, limits, time_origin, surface, swing_limit, pace_target)
    touch.now=time_origin+ball.elapsed
    touch.mass=sum(effective_mass_range('left_foot'))/2
    touch.restitution=player_contact_restitution(dict(action='dribble_touch'))
    aim=(*direction,0.)
    touch.nominal=duration
    touch.runner=player if pace_target is None else player.target(pace_target,math.atan2(direction[1],direction[0]),touch.now,0.)
    touch.overlap=.015
    plan=None
    segment=touch.nominal/3
    for _ in range(6):
        result=touch.evaluate(segment)
        if result is None: return player,None
        if 'brake' in result and pace_target is not None:
            # No foot can get behind this change (a brake or a drag back):
            # the sole can meet the ball from above with the same intention,
            # over the shortest stroke the swing budget allows.
            for stroke in SOLE_STROKES:
                soled,_=plan_sole_touch(ball,player,key,result['brake'],quality=quality,delay=delay,limits=limits,
                                        time_origin=time_origin,surface=surface,duration=stroke,swing_limit=swing_limit,
                                        follow=math.atan2(direction[1],direction[0]))
                if soled is not player: return soled,None
        if 'placement' in result: return player,result['placement']
        if abs(result['next']-segment)<PHYSICS_DT/4:
            plan=result
            break
        segment=result['next']
        # Slower than one nominal limb duration allows: not feasible yet.
        if 3*segment>touch.nominal: return player,None
    if plan is None: return player,None
    command=FootControl(plan['sweep'],touch.now+delay,quality,'dribble_touch')
    planned=replace(player,control=command)
    if pace_target is not None:
        # The touch carries the body's run: from the contact, follow the ball
        # as this touch means to leave it.
        contact=touch.now+delay+plan['segment']
        planned=follow_ball(key,planned,rolling(plan['point'],plan['wanted'],contact-time_origin),
                            command.end_at,math.atan2(direction[1],direction[0]),
                            time_origin=time_origin,surface=surface,start=contact)
    return planned,None
