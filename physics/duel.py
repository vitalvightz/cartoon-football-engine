"""A ground duel from start to finish."""
import math
from ball import DEFAULT_SURFACE
from dataclasses import replace
from movement import resolve_player_normal_contact
from . import settings
from .zones import body_zones
from .touch import consume_deliberate, still_struck
from .tick import advance_tick
from .possession import Possession, resolve_contact
from .tackles import challenge_contact
from .steering import ball_goal, follow_ball, rolls_to, runs_into
from .carry import plan_carry_touch, plan_ground_touch

# Nominal carrying-touch limb duration (s), as the carrier has always used.
CARRY_TOUCH=.20


def trace_ground_duel(ball,players,carrier,defender,*,target,technique,quality,delays,limits,
                      time_origin=0.,mass_bound='max_mass',max_ticks=480,surface=DEFAULT_SURFACE,stability=None,controlled_start=False,arrive=1.):
    """Continuous ground contest on the same clock. No attachment or result roll.

    A controlled start ends once the controlling carrier is within ``arrive``
    metres of the target (None: run the whole horizon, so arrival can be held)."""
    players=dict(players)
    stability=stability or {}
    now=time_origin+ball.elapsed
    initial=players[carrier].position
    direction=(target[0]-initial[0],target[1]-initial[1])
    length=math.hypot(*direction)
    direction=tuple(x/length for x in direction) if length else (math.cos(players[carrier].facing),math.sin(players[carrier].facing))
    struck={}; contacts=[]; incidents=[]; possession=[]; last=None; terminal=None
    control=Possession(carrier if controlled_start else None)
    consumed={}; planned={}
    if controlled_start:
        # The previous action already resolved contact with the holder.
        # Re-enable each part as soon as the existing release test clears it,
        # and, as for any contact resolved in this trace, as soon as it closes on the ball (a stroke carried over from the
        # previous action must collide, not pass through).
        struck={(carrier,z.zone):None for z in body_zones(carrier,players[carrier],now)}
    previous_owner=control.owner; tackle_contacts=[]
    samples=[]
    deadline=ball.ticks+max_ticks
    for _ in range(max_ticks*(len(players)+1)+1):
        now=time_origin+ball.elapsed
        if ball.ticks>=deadline and ball.tick_fraction==1: break
        for key,action in ((carrier,'dribble_touch'),(defender,'tackle_contact')):
            if key==defender and technique in ('contain','shoulder'):
                player=players[key]
                target_point=tuple(b+d*(.8 if technique=='contain' else .4) for b,d in zip(ball.position[:2],direction))
                facing=math.atan2(ball.position[1]-player.position[1],ball.position[0]-player.position[0])
                if player.pending is None and (ball.ticks%24==0):
                    players[key]=player.target(target_point,facing,now,delays[key])
                continue
            player=players[key]
            # Revalidate a committed but unstarted touch: between contacts the
            # ball forecast is deterministic, so a plan is stale only if a
            # contact changed the ball after it was made. A limb already in
            # motion is not cancelled (that would teleport it).
            if (player.control is not None and now<player.control.ready_at
                    and planned.get(key,0)<len(contacts)):
                player=replace(player,control=None)
            if (player.control is not None and now<player.control.end_at or
                    player.dive and now<player.dive.ready_at):
                if False and (key==carrier and player.dive is None and planned.get(key,0)<len(contacts)
                        and contacts[-1]['player']==key):
                    # The stroke's contact has happened: the limb finishes its
                    # path, but the run responds to the ball as it actually
                    # left the foot, not as the touch intended to leave it.
                    players[key]=follow_ball(key,player,ball,now+CARRY_TOUCH,math.atan2(direction[1],direction[0]),
                                             time_origin=time_origin,surface=surface)
                continue
            # Move towards the loose ball until control, then keep tactical intent.
            if key==carrier and control.owner==carrier:
                aim=direction
                destination=None
            else:
                aim=direction if key==carrier else tuple(-x for x in direction)
                destination=tuple(b-.12*d for b,d in zip(ball.position[:2],aim))
            # Reaction delay models response to an external change. A holder
            # executing their own carry is not reacting, so their run and
            # touch start together; delay applies once control is lost.
            delay=0. if (key==carrier and control.owner==carrier) or contacts else delays[key]
            if destination is None:
                # In control, run with the ball, not past it: a foot behind
                # where it will be one touch duration ahead.
                player=follow_ball(key,player,ball,now+CARRY_TOUCH,math.atan2(aim[1],aim[0]),
                                   time_origin=time_origin,surface=surface)
            else:
                player=player.target(destination,math.atan2(aim[1],aim[0]),now,delay)
            if key==carrier:
                touched,placement=plan_carry_touch(
                    ball,player,key,aim,quality=quality[key],delay=delay,limits=limits,
                    time_origin=time_origin,surface=surface,duration=CARRY_TOUCH,
                    swing_limit=limits['top']*(.4+.6*quality[key]),pace_target=target)
                # No touch is achievable on the current run: move to where the
                # planned contact is reachable instead of running away from it,
                # unless the ball's own roll already ends at the goal: then its
                # deceleration is the brake, and the run stays with it rather
                # than going through it to reach the far side.
                if placement is not None:
                    placed=player.target(placement[0],placement[1],now,delay)
                    if (rolls_to(ball,ball_goal(key,player,target,math.atan2(aim[1],aim[0]),now,ball.position),surface,player.height)
                            or runs_into(key,placed,ball,now,CARRY_TOUCH,time_origin=time_origin,surface=surface,limits=limits)):
                        placement=None
                players[key]=placed if placement is not None else touched
            else:
                players[key]=plan_ground_touch(ball,player,key,aim,action=action,quality=quality[key],
                                               delay=delay,limits=limits,time_origin=time_origin,surface=surface,
                                               technique=technique,balance=stability.get(key,.5),
                                               others={carrier:players[carrier]} if settings.CONNECTED_LEG_GEOMETRY else None)
            planned[key]=len(contacts)
        struck=still_struck(ball,players,struck,now,limits)
        before=players;previous_ball=ball
        ball,players,events=advance_tick(ball,players,limits=limits,time_origin=time_origin,
                                        body_contacts=True,exclude_zones=struck,surface=surface)
        time=time_origin+ball.elapsed
        incident=challenge_contact(defender,carrier,before,players,now,time,technique,limits=limits)
        if incident:
            # Interpolate the actual ball segment containing the challenge.
            a=(previous_ball.elapsed,previous_ball.position)
            for b in [(event['time'],event['position']) for event in events]+[(ball.elapsed,ball.position)]:
                at=incident['time']-time_origin
                if at<=b[0]+1e-10:
                    f=min(1.,max(0.,(at-a[0])/(b[0]-a[0]))) if b[0]>a[0] else 0.
                    incident['ball_position']=tuple(x+f*(y-x) for x,y in zip(a[1],b[1]))
                    break
                a=b
            incidents.append(incident)
            if technique=='shoulder' and not settings.CONNECTED_LEG_GEOMETRY:
                # Effective resistance from strength and balance.
                ma=.75+.5*stability.get(defender,.5)
                mb=.75+.5*stability.get(carrier,.5)
                players[defender],players[carrier]=resolve_player_normal_contact(
                    players[defender],players[carrier],incident['normal'][:2],ma,mb)
        for event in events:
            event=consume_deliberate(event,players,consumed)
            if event['kind']=='player_contact':
                if event.get('action')=='tackle_contact' and event['player']==defender and control.owner==carrier:
                    tackle_contacts.append(event)
                # As in trace_contact_response, only a deliberate action
                # confers control; reach alone decides whether it continues.
                control.contact(event,event.get('action') in ('dribble_touch','foot_control','sole_control','ground_receive','tackle_contact'))
                contacts.append(event);last=event
                ball=resolve_contact(ball,event,mass_bound,surface,players,time_origin+ball.elapsed)
                struck[event['player'],event['zone']]=ball.elapsed
            elif event['kind'] not in ('ground','goal_frame'):
                terminal=event
                break
        if terminal:
            control.lose()
            break
        owner=control.update(ball,players,time,limits)
        if owner!=previous_owner:
            possession.append(dict(time=ball.elapsed,player=owner));previous_owner=owner
        if controlled_start:
            # One sample per physical segment, including fractional contact ticks.
            samples.append((time-now,math.dist(before[carrier].position,players[carrier].position),
                            math.hypot(*players[carrier].state[2:]),owner,
                            math.dist(players[carrier].position,ball.position[:2]),
                            math.dist(players[defender].position,ball.position[:2])))
            if owner and (owner!=carrier or arrive is not None and math.dist(players[carrier].position,target)<arrive): break
    else:
        raise RuntimeError('Ground contest exceeded its event budget')
    return ball,players,dict(terminal=terminal,controlled_by=control.owner,contacts=tuple(contacts),
                             samples=samples,incidents=tuple(incidents),possession=tuple(possession),tackle_contacts=tuple(tackle_contacts),last_touch=last['player'] if last else None)
