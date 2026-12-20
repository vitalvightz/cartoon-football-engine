"""Shared ball/player clock and diagnostic post-contact continuation."""
from dataclasses import replace
import math
from ball import BALL_RADIUS, PHYSICS_DT, contact_impulse, step_ball_with_events, standing_contact_zones, MovingContact, FootControl, BodyControl, LimbSweep, DEFAULT_SURFACE, player_contact_restitution, forecast_ball, foot_anchor
from movement import body_frame, BodyPose, Jump, GRAVITY


def advance_tick(ball, players, *, limits, contacts=(), body_contacts=False, exclude=(), time_origin=0., **ball_options):
    """Advance immutable snapshots to the same instant, including terminal contacts.

    Optional body sweeps use predicted endpoints on the same tick.
    Ball elapsed time is the authoritative clock.
    """
    start=ball.elapsed
    absolute_start=time_origin+start
    if body_contacts:
        end=ball.ticks*PHYSICS_DT if ball.tick_fraction<1 else (ball.ticks+1)*PHYSICS_DT
        contacts=(*contacts,*swept_bodies({k:v for k,v in players.items() if k not in exclude},absolute_start,time_origin+end,limits,time_origin=time_origin))
    updated,events=step_ball_with_events(ball,players=contacts,**ball_options)
    end=updated.elapsed
    if end<start or end-start>PHYSICS_DT+1e-10:
        raise ValueError('Invalid shared physics interval')
    return updated,{key:player.advance(absolute_start,time_origin+end,**limits) for key,player in players.items()},events

def body_zones(key, player, time, *, include_control=True):
    z,vz=player.jump.sample(time) if player.jump else (0.,0.)
    pose=replace(player.pose,facing=player.facing) if player.pose else player.facing
    origin,velocity=(*player.position,z),(*player.state[2:],vz)
    neutral=standing_contact_zones(key,origin,velocity,pose)
    command=player.control
    if not include_control or command is None or not command.ready_at<=time<command.end_at:
        return neutral
    if isinstance(command,BodyControl):
        lean=command.sample(time)
        if command.zone.endswith('_thigh'):
            return standing_contact_zones(key,origin,velocity,pose,leg_lean=(command.zone.split('_')[0],lean))
        base=pose if isinstance(pose,BodyPose) else BodyPose(player.facing,(0.,0.),(.2,.25))
        combined=tuple(a+b for a,b in zip(base.lean,lean))
        return standing_contact_zones(key,origin,velocity,replace(base,lean=combined))
    elapsed=min(command.sweep.duration,max(0.,time-command.ready_at))
    endpoints=iter(zone for zone in standing_contact_zones(
        key,origin,velocity,pose,limb=command.sweep)
        if zone.zone==command.sweep.zone and zone.active_from<=elapsed
        and (elapsed<zone.active_until or elapsed==command.sweep.duration==zone.active_until))
    return tuple(replace(zone,centre=tuple(c+v*elapsed for c,v in zip(endpoint.centre,endpoint.swing_velocity)),
                         swing_velocity=endpoint.swing_velocity,control_quality=command.quality)
                 if zone.zone==command.sweep.zone and (endpoint:=next(endpoints,None)) is not None
                 else zone for zone in neutral)


def overlapping(ball, players, excluded, time):
    return {key for key in excluded if key in players and
            any(math.dist(ball.position,zone.centre)<=BALL_RADIUS+zone.radius+1e-9
                for zone in body_zones(key,players[key],time))}


def swept_bodies(players,start,end,limits,*,time_origin=0.):
    """Linear body-zone sweeps over one tick, including rotation and jump."""
    dt=end-start
    if dt<=0: return ()
    contacts=[]
    for key,player in players.items():
        cuts=[start,end]
        command=player.control
        if command is not None:
            segments=2 if isinstance(command,BodyControl) else len(command.sweep.waypoints)+1
            cuts.extend(t for i in range(segments+1)
                        if start<(t:=command.ready_at+i*(command.end_at-command.ready_at)/segments)<end)
        cuts=sorted(set(cuts))
        current=player
        for lo,hi in zip(cuts,cuts[1:]):
            future=current.advance(lo,hi,**limits)
            active=command is not None and command.ready_at<=(lo+hi)/2<command.end_at
            initial_zones=body_zones(key,current,lo)
            final_zones=body_zones(key,future,hi)
            neutral_start=body_zones(key,current,lo,include_control=False) if active else initial_zones
            neutral_end=body_zones(key,future,hi,include_control=False) if active else final_zones
            for a,b,na,nb in zip(initial_zones,final_zones,neutral_start,neutral_end):
                velocity=tuple((y-x)/(hi-lo) for x,y in zip(a.centre,b.centre))
                centre=tuple(x-v*(lo-time_origin) for x,v in zip(a.centre,velocity))
                quality=command.quality if active and a.zone==(command.zone if isinstance(command,BodyControl) else command.sweep.zone) else None
                swing=tuple(v-(y-x)/(hi-lo) for v,x,y in zip(velocity,na.centre,nb.centre)) if active else (0.,0.,0.)
                contacts.append(MovingContact(key,centre,velocity,a.radius,a.zone,hi-time_origin,
                                              swing,lo-time_origin,quality))
            current=future
    return tuple(contacts)



def plan_receiving_control(ball, player, key, *, limits, time_origin, reaction_delay, quality, surface=DEFAULT_SURFACE):
    """Choose a bounded receiving action from the observed launch and own movement.

    Predict only the receiver's potential contact, not the result of the actual
    contested pass. The real shared trace may hit someone else or miss the intended zone.
    """
    predicted,players,contact=trace_live_pass(
        ball,{key:player},limits=limits,time_origin=time_origin,
        stop_at_rest=any(ball.velocity) or ball.position[2]>BALL_RADIUS,surface=surface)
    if contact is None or contact['kind']!='player_contact' or contact['zone'].split('_')[-1] not in ('foot','thigh','chest','head'):
        return player
    arrival=time_origin+predicted.elapsed
    available=predicted.elapsed-ball.elapsed-reaction_delay
    if available<=0 or quality<=0:
        return player
    at_contact=players[key]
    zone=next(zone for zone in body_zones(key,at_contact,arrival) if zone.zone==contact['zone'])
    forward,right,_=body_frame(at_contact.facing)
    normal=contact['normal']
    direction=(sum(a*b for a,b in zip(normal,forward)),sum(a*b for a,b in zip(normal,right)),0.)
    if not math.hypot(*direction):
        return player
    # Use the existing proxy radius and a provisional swing-speed budget
    # bounded by the movement capability; no invisible receiving radius.
    approach=max(0.,sum((u-v)*n for u,v,n in zip(
        contact['surface_velocity'],predicted.velocity,normal)))
    if not approach:
        return player
    # Present the foot early and withdraw with the incoming ball. The
    # provisional speed budget is a fraction of approach speed, not a kick.
    speed=min(limits['top'],approach/4)*quality
    half=min(available/1.5,zone.radius/speed)
    offset=tuple(v*speed*half/math.hypot(*direction) for v in direction)
    if contact['zone'].endswith('_foot'):
        sweep=LimbSweep(contact['zone'],(0.,0.,0.),(0.,0.,0.),2*half,speed,(offset,))
        return replace(player,control=FootControl(sweep,arrival-1.5*half,quality))
    lever=abs(zone.centre[2]-(at_contact.jump.sample(arrival)[0] if at_contact.jump else 0.)-.55*1.8)
    if not lever:
        return player
    # Existing hip-centred geometry turns the linear speed budget into an
    # angular excursion. Thigh rotation moves the whole leg, not one sphere.
    sign=-1 if contact['zone'].endswith('_thigh') else 1
    lean=tuple(sign*v/lever for v in offset[:2])
    base=math.hypot(*at_contact.pose.lean) if at_contact.pose and sign==1 else 0.
    amplitude=math.hypot(*lean)
    if amplitude>=math.pi/2-base:
        return player
    return replace(player,control=BodyControl(contact['zone'],arrival-1.5*half,2*half,quality,lean))


# Existing callers of foot-only planning share the generalized receiving logic.
plan_foot_control=plan_receiving_control


def plan_pursuit(ball, players, candidates, *, limits, time_origin, max_ticks=1920, surface=DEFAULT_SURFACE, jump_speeds=None):
    """Give nominated players a delayed cue to a forecast intercept point.

    Candidates map IDs to (reaction delay, cushioning quality). Planning uses
    spaced forecasts, but the shared 240 Hz sweep resolves the actual first touch.
    """
    players=dict(players)
    jump_speeds=jump_speeds or {}
    now=time_origin+ball.elapsed
    moving=any(ball.velocity) or ball.position[2]>BALL_RADIUS or any(ball.spin[:2])
    path=forecast_ball(ball,max_ticks,surface=surface) if moving else None

    def target_at(key,player,point,delay):
        facing=math.atan2(point[1]-player.position[1],point[0]-player.position[0])
        oriented=replace(player,facing=facing,control=None)
        zones=body_zones(key,oriented,now)
        legal=[zone for zone in zones if zone.zone.split('_')[-1] in ('foot','thigh','chest','head')]
        zone=min(legal,key=lambda zone:math.dist(zone.centre,point))
        target=tuple(b-(c-p) for b,c,p in zip(point[:2],zone.centre[:2],player.position))
        target=(min(105,max(0,target[0])),min(68,max(0,target[1])))
        return replace(player,control=None).target(target,facing,now,delay)

    for key,(delay,quality) in candidates.items():
        player=players[key]
        chosen=target_at(key,player,ball.position,delay)
        if path is not None:
            # A coarse cue search does not decide contact. Compare actual
            # predicted body geometry, rather than a virtual interception radius.
            best=math.inf
            end=path.end_time
            times=[ball.elapsed+step*PHYSICS_DT for step in range(60,max_ticks+1,60)
                   if ball.elapsed+step*PHYSICS_DT<end]
            if end>ball.elapsed: times.append(end)
            for at in times:
                if at-ball.elapsed<delay:
                    continue
                point=path.position_at(at)
                proposed=target_at(key,player,point,delay)
                future=proposed.advance(now,time_origin+at,**limits)
                def separation(snapshot):
                    return min(math.dist(point,zone.centre)-BALL_RADIUS-zone.radius
                               for zone in body_zones(key,snapshot,time_origin+at)
                               if zone.zone.split('_')[-1] in ('foot','thigh','chest','head'))
                gap=separation(future)
                # Choose a reachable jump from the same predicted trajectory.
                # Take-off is a cue; actual contact still uses the shared sweep.
                if gap>0 and key in jump_speeds:
                    head=next(z for z in body_zones(key,future,time_origin+at) if z.zone=='head')
                    rise=point[2]-head.centre[2]
                    speed=min(jump_speeds[key],math.sqrt(2*GRAVITY*max(0.,rise)))
                    start=time_origin+at-speed/GRAVITY
                    if speed>0 and start>=now+delay and (player.jump is None or start>=player.jump.ready_at):
                        jump=Jump(start,speed,.25)
                        airborne=separation(replace(future,jump=jump))
                        if airborne<gap:
                            proposed=replace(proposed,jump=jump)
                            gap=airborne
                if gap<best:
                    chosen,best=proposed,gap
                if gap<=0:
                    break
        players[key]=plan_receiving_control(ball,chosen,key,limits=limits,time_origin=time_origin,
                                             reaction_delay=delay,quality=quality,surface=surface)
    return players


def pursue_loose_ball(ball, players, candidates, *, limits, time_origin, max_ticks=1920, surface=DEFAULT_SURFACE, jump_speeds=None):
    players=plan_pursuit(ball,players,candidates,limits=limits,time_origin=time_origin,
                         max_ticks=max_ticks,surface=surface,jump_speeds=jump_speeds)
    return trace_live_pass(ball,players,limits=limits,time_origin=time_origin,
                           max_ticks=max_ticks,stop_at_rest=False,surface=surface)


def contested_contact(ball, players, key, time):
    return any(math.dist(ball.position,zone.centre)<=BALL_RADIUS+zone.radius+1e-9
               for other,p in players.items() if other!=key
               for zone in body_zones(other,p,time)
               if not zone.zone.endswith(('_hand','_arm')))


def settled_control(ball, players, contact, time):
    """Only a deliberate foot touch with a settled ball at that foot grants control.

    Moving retention is checked separately on the same clock.
    No possession is assigned based on proximity alone or a rating roll.
    """
    if (contact is None or contact.get('action')!='foot_control' or any(ball.velocity)
            or any(ball.spin[:2]) or ball.position[2]>BALL_RADIUS):
        return False
    player=players[contact['player']]
    if any(player.state[2:]):
        return False
    return (any(zone.zone==contact['zone'] and math.dist(ball.position,zone.centre)<=BALL_RADIUS+zone.radius+1e-9
                for zone in body_zones(contact['player'],player,time)) and
            not contested_contact(ball,players,contact['player'],time))


def moving_retention(ball, players, contact, time):
    """Ground ball retained within actual leg reach at compatible relative speed.

    A moving reception must sustain this condition on the shared clock before
    possession is recognised. This is a provisional reach/speed constraint,
    not a dribble attachment; the ball remains free and can be challenged.
    """
    if contact is None or contact.get('action')!='foot_control' or ball.position[2]>BALL_RADIUS or ball.velocity[2]:
        return False
    key=contact['player']
    player=players[key]
    command=player.control
    if (not isinstance(command,FootControl) or not any(player.state[2:])
            or player.jump and player.jump.sample(time)[0]>0):
        return False
    relative=math.dist(ball.velocity,(*player.state[2:],0.))
    if relative>command.sweep.max_speed:
        return False
    hip,reach=foot_anchor((*player.position,0.),player.facing,contact['zone'].split('_')[0])
    foot=next(zone for zone in body_zones(key,player,time) if zone.zone==contact['zone'])
    return (math.dist(hip,ball.position)<=reach+BALL_RADIUS+foot.radius
            and not contested_contact(ball,players,key,time))


def trace_contact_response(ball, players, contact, *, mass_bound, limits,
                           time_origin=0., exclude=(), max_ticks=120, surface=DEFAULT_SURFACE):
    """Resolve successive touches on one clock at one mass bound.

    Control requires a deliberate settling action; boundary or horizon can
    leave the ball uncontrolled. Caller decides whether to commit the snapshots.
    """
    if contact is None or contact.get('kind')!='player_contact':
        raise ValueError('A player-contact event is required')
    if type(max_ticks) is not int or max_ticks<=0:
        raise ValueError('Contact continuation requires a positive tick limit')
    if mass_bound not in ('min_mass','max_mass'):
        raise ValueError('Unknown contact mass bound')
    excluded=set(exclude)
    impacts=[]
    state=ball
    last_contact=None
    retained_since=None
    # Contact events can split a tick. Both sensitivity branches must have
    # the same physical horizon, irrespective of how many contacts occur.
    end_tick=ball.ticks+max_ticks-int(ball.tick_fraction<1)
    for _ in range(max_ticks*(len(players)+1)+1):
        excluded=overlapping(state,players,excluded,time_origin+state.elapsed)
        if contact is not None:
            mass=contact['body_mass_range'][mass_bound=='max_mass']
            # A deliberate cushioning action uses a provisional restitution
            # coefficient, not a roll.
            if contact.get('action') in ('foot_control','chest_control','thigh_control','header'):
                surface=replace(surface,sliding=True)
            velocity,spin=contact_impulse(
                state.velocity,state.spin,contact['normal'],contact['surface_velocity'],
                restitution=player_contact_restitution(contact),body_mass=mass)
            last_contact=contact
            retained_since=None
            state=replace(state,velocity=velocity,spin=spin)
            excluded.add(contact['player'])
            contact=None
        now=time_origin+state.elapsed
        moving=moving_retention(state,players,last_contact,now)
        retained_since=(state.elapsed if retained_since is None else retained_since) if moving else None
        sustained=moving and state.elapsed-retained_since>=max(
            PHYSICS_DT,players[last_contact['player']].control.sweep.duration/2)
        if settled_control(state,players,last_contact,now) or sustained:
            terminal=dict(kind='controlled',player=last_contact['player'],
                          position=state.position,time=state.elapsed)
            if sustained: terminal['mode']='moving'
            return state,players,terminal,tuple(impacts)
        if (state.ticks>=end_tick and state.tick_fraction==1 or
                not any(state.velocity) and state.position[2]<=BALL_RADIUS and not any(state.spin[:2])):
            break
        state,players,tick_events=advance_tick(
            state,players,limits=limits,body_contacts=True,exclude=excluded,
            time_origin=time_origin,surface=surface)
        impacts.extend(tick_events)
        terminal=next((event for event in tick_events
                       if event['kind'] not in ('ground','goal_frame')),None)
        if terminal is not None:
            if terminal['kind']!='player_contact':
                return state,players,terminal,tuple(impacts)
            contact=terminal
    else:
        raise RuntimeError('Contact continuation exceeded its event budget')
    return state,players,None,tuple(impacts)


def trace_live_pass(ball, players, *, limits, time_origin, passer=None, max_ticks=1920, stop_at_rest=True, surface=DEFAULT_SURFACE, impacts=None):
    """Advance a launched pass until contact, exit, rest or the safety horizon."""
    excluded={passer} if passer is not None else set()
    for _ in range(max_ticks):
        if stop_at_rest and not any(ball.velocity) and ball.position[2]<=BALL_RADIUS and (not surface.sliding or not any(ball.spin[:2])):
            break
        excluded=overlapping(ball,players,excluded,time_origin+ball.elapsed)
        ball,players,events=advance_tick(ball,players,limits=limits,body_contacts=True,
                                        exclude=excluded,time_origin=time_origin,surface=surface)
        if impacts is not None: impacts.extend(events)
        for event in events:
            if event['kind'] not in ('ground','goal_frame'):
                return ball,players,event
    return ball,players,None
