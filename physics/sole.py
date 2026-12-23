"""Controlling the ball with the sole."""
import math
from ball import BALL_RADIUS, FootControl, PHYSICS_DT, effective_mass_range, forecast_ball, player_contact_restitution, room
from body import ANKLE
from dataclasses import replace
from movement import body_frame
from . import settings
from .zones import body_zones, foot_points
from .possession import trace_live_pass
from .steering import follow_ball, foot_placement, positioned_sweep, rolling

# Planned push of the descending foot past first touch (m). It absorbs the
# forecast's timing error at ball speeds of a few m/s (one tick moves the ball
# 1.2 cm at 3 m/s); it is the deepest the prescribed sole can overlap the ball.
SOLE_OVERLAP=.010
# Candidate sole stroke durations (lift, approach, press, return), shortest
# first. The lift must clear the ball within the swing budget, so very short
# strokes are infeasible; 0.5 s is the stroke the sole benchmark validates.
SOLE_STROKES=()


def sole_stroke(velocity, spin, foot_velocity, wanted, mass, restitution, friction, limit, *, tolerance=.02):
    """Smallest sole stroke that takes the ball's ground velocity to ``wanted``.

    The foot comes down on the ball (press speed ``p``) while sliding along
    the required change of ball velocity (drag speed ``s``). Both are chosen
    by running the same joint solver the contact itself uses (the sole and the
    pitch together), so braking, settling, drag-back and redirect are one
    mechanism. Presses are tried from gentlest upward and the first that can
    deliver the change wins; a request the friction cone or the swing budget
    cannot meet leaves its shortfall as residual ball speed.

    Returns ``(press, drag, direction, outgoing velocity)``.
    """
    from ball import solve_contacts
    ground=dict(normal=(0,0,1),surface_velocity=(0,0,0),restitution=0.,friction=friction,body_mass=math.inf)
    change=(wanted[0]-velocity[0],wanted[1]-velocity[1])
    need=math.hypot(*change)
    direction=(change[0]/need,change[1]/need) if need>1e-9 else (0.,0.)
    def outcome(press,drag):
        surface=(foot_velocity[0]+drag*direction[0],foot_velocity[1]+drag*direction[1],-press)
        sole=dict(normal=(0,0,-1),surface_velocity=surface,restitution=restitution,friction=friction,body_mass=mass)
        # Planning precision: far finer than the 2 cm/s the plan accepts. The
        # contact itself is resolved later by the solver at its full default.
        return solve_contacts(velocity,spin,[sole,ground],tolerance=1e-7)[0]
    def gap(press,drag):
        out=outcome(press,drag)
        return need-((out[0]-velocity[0])*direction[0]+(out[1]-velocity[1])*direction[1])
    best=None
    press=.25
    while press<=limit:
        top=math.sqrt(max(0.,limit*limit-press*press))
        if need<=tolerance or gap(press,0.)<=tolerance:
            return press,0.,direction,outcome(press,0.)
        shortfall=gap(press,top)
        if shortfall<=tolerance:
            # Drag to 0.1 mm/s: its effect on the ball is far inside tolerance.
            lo,hi=0.,top
            while hi-lo>1e-4:
                mid=(lo+hi)/2
                if gap(press,mid)>tolerance: lo=mid
                else: hi=mid
            return press,hi,direction,outcome(press,hi)
        if best is None or shortfall<best[0]: best=(shortfall,press,top)
        press*=1.35
    if best is None: return None
    return best[1],best[2],direction,outcome(best[1],best[2])


def plan_sole_touch(ball,player,key,wanted,*,quality,delay,limits,time_origin,surface,duration,swing_limit,follow=None):
    """Schedule a deliberate sole-of-foot contact on a ground ball.

    ``wanted`` is the ball's intended horizontal velocity after the touch: zero
    to brake or settle, backward for a drag, any other direction to redirect.
    Returns ``(player, placement)`` like ``plan_carry_touch``: ``placement`` is
    the (body position, heading) from which the same contact would be reachable
    when it is not yet reachable, and both are None when no sole contact is
    possible (airborne ball, nothing to meet).

    The foot rises to a point above the ball, comes down onto it through the
    existing planned overlap while sliding along the required change of ball
    velocity, and returns, in three equal segments of the nominal limb duration.
    Press and drag speed are inverted from the joint sole-and-pitch solve
    (``sole_stroke``) at the ball state forecast for the touch, so the gentlest
    press that delivers the change is used; the height the foot starts its
    descent from, press speed times segment time, is the only place that speed
    enters the geometry. The foot meets the ball where the forecast puts it
    when the descending foot reaches its top, so it leads a rolling ball.
    """
    now=time_origin+ball.elapsed
    mass=sum(effective_mass_range('left_foot'))/2
    restitution=player_contact_restitution(dict(action='sole_control',control_quality=quality))
    overlap=SOLE_OVERLAP
    segment=duration/4
    ready=now+delay
    press=.5
    for _ in range(8):
        touch=ready+3*segment-overlap/press
        path=forecast_ball(ball,max(1,math.ceil((touch-now)/PHYSICS_DT)+1),surface=surface)
        point=path.position_at(min(path.end_time,touch-time_origin))
        if point[2]>BALL_RADIUS+1e-8 or path.final.position[2]>BALL_RADIUS+1e-8: return player,None
        future=player.advance(now,ready+2*segment,**limits)
        neutral=body_zones(key,future,ready+2*segment,include_control=False); feet=foot_points(neutral)
        if not feet: return player,None
        foot=min(feet,key=lambda z:math.dist(z.centre,point))
        later=player.advance(now,ready+2*segment+PHYSICS_DT,**limits)
        moved=min(foot_points(body_zones(key,later,ready+2*segment+PHYSICS_DT,include_control=False),foot.zone),key=lambda z:math.dist(z.centre,foot.centre))
        body=tuple((b-a)/PHYSICS_DT for a,b in zip(foot.centre,moved.centre))
        state=path.final
        intended=wanted(point) if callable(wanted) else wanted
        stroke=sole_stroke(state.velocity,state.spin,body,intended,mass,restitution,surface.friction,swing_limit)
        if stroke is None: return player,None
        wanted_press,drag,direction,_=stroke
        if abs(wanted_press-press)<1e-6: break
        press=wanted_press
    else:
        return player,None
    # Its sole comes down on the ball, studs first, whichever part of the foot is over it.
    z_touch=BALL_RADIUS+BALL_RADIUS+foot.centre[2]-min(z.centre[2]-abs(z.axis[2] if z.axis else 0.)-z.radius for z in neutral if z.zone==foot.zone)
    if settings.CONNECTED_LEG_GEOMETRY and future.gait is not None:
        # An action's foot rides with the hips, a little into the turf when they are low.
        z_touch+=(ANKLE-.04)*future.height-future.lowered
    swing=(drag*direction[0],drag*direction[1],-press)
    wait=touch-(ready+2*segment)
    # Where the foot (neutral at the end of positioning) must be at the start
    # of the push: it moves with the body plus the swing until it meets the ball.
    contact_world=(point[0]-(body[0]+swing[0])*wait,point[1]-(body[1]+swing[1])*wait,z_touch+press*wait-press*wait)
    approach_world=(contact_world[0],contact_world[1],z_touch-overlap+press*segment)
    contact_world=(approach_world[0]+swing[0]*segment,approach_world[1]+swing[1]*segment,z_touch-overlap)
    # The foot is on the ball's top when the descent reaches z_touch:
    # shift horizontally so that instant, not the segment end, matches the ball.
    approach_world=tuple(a-c for a,c in zip(approach_world,foot.centre))
    contact_world=tuple(a-c for a,c in zip(contact_world,foot.centre))
    forward,right,_=body_frame(future.facing)
    def local(v): return (sum(a*b for a,b in zip(v,forward)),sum(a*b for a,b in zip(v,right)),v[2])
    # The foot rises to a point above its approach before coming down; the
    # lowest lift that clears the ball on every tick of the approach is used.
    steps=max(1,math.ceil((touch-ready)/PHYSICS_DT))
    # The body's run does not depend on the lift height: predict it once.
    checks=[ready+(touch-ready)*i/steps-(PHYSICS_DT if i==steps else 0.) for i in range(1,steps+1)]
    bodies=None
    sweep=None
    for height in (.10,.20,.30):
        lift_world=tuple(a+(height if i==2 else 0.) for i,a in enumerate(approach_world))
        candidate=positioned_sweep(key,future,foot.zone,local(approach_world),local(contact_world),4*segment,swing_limit,lift=local(lift_world))
        if candidate is None: continue
        command=FootControl(candidate,ready,quality,'sole_control')
        if bodies is None: bodies=player.advance_many(now,checks,**limits)
        clear=True
        for t,body_at in zip(checks,bodies):
            at_ball=path.position_at(min(path.end_time,t-time_origin))
            if any(z.zone==foot.zone and room(z,at_ball)<BALL_RADIUS-1e-9
                   for z in body_zones(key,replace(body_at,control=command),t)):
                clear=False
                break
        if clear:
            sweep=candidate
            break
    if sweep is None:
        return player,foot_placement(key,player,now,point,(0.,0.,-1.),foot.radius,overlap)
    planned=replace(player,control=FootControl(sweep,ready,quality,'sole_control'))
    # The ball must reach this foot's sole first: a shin, the other foot or
    # the body in its path would be struck before the planned touch.
    _,_,first=trace_live_pass(ball,{key:planned},limits=limits,time_origin=time_origin,stop_at_rest=False,surface=surface,
                              max_ticks=max(1,math.ceil((touch-now)/PHYSICS_DT)+2))
    if first is None or first['kind']!='player_contact' or first.get('action')!='sole_control':
        return player,None
    if follow is not None:
        # The stroke carries the body's run: from the touch, follow the ball
        # as the sole means to leave it (facing ``follow``).
        planned=follow_ball(key,planned,rolling(point,(*intended[:2],0.),touch-time_origin),
                            planned.control.end_at,follow,time_origin=time_origin,surface=surface,start=touch)
    return planned,None
