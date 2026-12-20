"""Shared ball/player clock and diagnostic post-contact continuation."""
from dataclasses import replace
import math
from ball import BALL_RADIUS, PHYSICS_DT, contact_impulse, step_ball_with_events, standing_contact_zones, MovingContact, FootControl, LimbSweep, DEFAULT_SURFACE, player_contact_restitution
from movement import body_frame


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
            segments=len(command.sweep.waypoints)+1
            cuts.extend(t for i in range(segments+1)
                        if start<(t:=command.ready_at+i*command.sweep.duration/segments)<end)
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
                quality=command.quality if active and a.zone==command.sweep.zone else None
                swing=tuple(v-(y-x)/(hi-lo) for v,x,y in zip(velocity,na.centre,nb.centre)) if quality is not None else (0.,0.,0.)
                contacts.append(MovingContact(key,centre,velocity,a.radius,a.zone,hi-time_origin,
                                              swing,lo-time_origin,quality))
            current=future
    return tuple(contacts)



def plan_foot_control(ball, player, key, *, limits, time_origin, reaction_delay, quality):
    """Choose a bounded foot sweep from the observed launch and own movement.

    Predict only the receiver's potential contact, not the result of the actual
    contested pass. The real shared trace may hit someone else or miss the foot.
    """
    predicted,players,contact=trace_live_pass(
        ball,{key:player},limits=limits,time_origin=time_origin,
        stop_at_rest=any(ball.velocity) or ball.position[2]>BALL_RADIUS)
    if contact is None or contact['kind']!='player_contact' or not contact['zone'].endswith('_foot'):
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
    sweep=LimbSweep(contact['zone'],(0.,0.,0.),(0.,0.,0.),2*half,speed,(offset,))
    return replace(player,control=FootControl(sweep,arrival-1.5*half,quality))


def pursue_loose_ball(ball, players, candidates, *, limits, time_origin, max_ticks=1920):
    """Give nominated players a delayed movement cue to a settled ball.

    Candidates map player IDs to (reaction delay, cushioning quality).
    The cue aims a real foot at the ball; the shared sweep decides who touches it.
    """
    if any(ball.velocity) or ball.position[2]>BALL_RADIUS or any(ball.spin[:2]):
        raise ValueError('Loose-ball pursuit requires a settled ground ball')
    players=dict(players)
    now=time_origin+ball.elapsed
    for key,(delay,quality) in candidates.items():
        player=players[key]
        facing=math.atan2(ball.position[1]-player.position[1],ball.position[0]-player.position[0])
        oriented=replace(player,facing=facing,control=None)
        foot=min((zone for zone in body_zones(key,oriented,now) if zone.zone.endswith('_foot')),
                 key=lambda zone:math.dist(zone.centre,ball.position))
        target=tuple(b-(c-p) for b,c,p in zip(ball.position[:2],foot.centre[:2],player.position))
        target=(min(105,max(0,target[0])),min(68,max(0,target[1])))
        player=replace(player,control=None).target(target,facing,now,delay)
        players[key]=plan_foot_control(ball,player,key,limits=limits,time_origin=time_origin,
                                       reaction_delay=delay,quality=quality)
    return trace_live_pass(ball,players,limits=limits,time_origin=time_origin,
                           max_ticks=max_ticks,stop_at_rest=False)


def settled_control(ball, players, contact, time):
    """Only a deliberate foot touch with a settled ball at that foot grants control.

    This is deliberately conservative: moving control/dribbling needs a support model.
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
            not any(zone.zone.endswith('_foot') and math.dist(ball.position,zone.centre)<=BALL_RADIUS+zone.radius+1e-9
                    for key,other in players.items() if key!=contact['player']
                    for zone in body_zones(key,other,time)))


def trace_contact_response(ball, players, contact, *, mass_bound, limits,
                           time_origin=0., exclude=(), max_ticks=120):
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
    surface=DEFAULT_SURFACE
    # Contact events can split a tick. Both sensitivity branches must have
    # the same physical horizon, irrespective of how many contacts occur.
    end_tick=ball.ticks+max_ticks-int(ball.tick_fraction<1)
    for _ in range(max_ticks*(len(players)+1)+1):
        excluded=overlapping(state,players,excluded,time_origin+state.elapsed)
        if contact is not None:
            mass=contact['body_mass_range'][mass_bound=='max_mass']
            # Only a deliberate foot action may cushion the impact. The
            # rating controls a provisional restitution coefficient, not a roll.
            if contact.get('action')=='foot_control':
                surface=replace(DEFAULT_SURFACE,sliding=True)
            velocity,spin=contact_impulse(
                state.velocity,state.spin,contact['normal'],contact['surface_velocity'],
                restitution=player_contact_restitution(contact),body_mass=mass)
            last_contact=contact
            state=replace(state,velocity=velocity,spin=spin)
            excluded.add(contact['player'])
            contact=None
        if settled_control(state,players,last_contact,time_origin+state.elapsed):
            terminal=dict(kind='controlled',player=last_contact['player'],
                          position=state.position,time=state.elapsed)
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


def trace_live_pass(ball, players, *, limits, time_origin, passer=None, max_ticks=1920, stop_at_rest=True):
    """Advance a launched pass until contact, exit, rest or the safety horizon."""
    excluded={passer} if passer is not None else set()
    for _ in range(max_ticks):
        if stop_at_rest and not any(ball.velocity) and ball.position[2]<=BALL_RADIUS:
            break
        excluded=overlapping(ball,players,excluded,time_origin+ball.elapsed)
        ball,players,events=advance_tick(ball,players,limits=limits,body_contacts=True,
                                        exclude=excluded,time_origin=time_origin)
        for event in events:
            if event['kind'] not in ('ground','goal_frame'):
                return ball,players,event
    return ball,players,None
