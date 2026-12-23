"""Who holds the ball, and following play after a contact."""
import math
from ball import (
    BALL_RADIUS, DEFAULT_SURFACE, FootControl, GROUND_REST_SPEED, PHYSICS_DT, foot_anchor, in_box, player_contact_response,
    player_contact_restitution, room)
from body import firmness, rebound
from movement import body_frame
from utils import GRAVITY, replace
from . import settings
from .zones import body_zones
from .touch import consume_deliberate, overlapping, still_struck
from .hands import fronts
from .tick import advance_tick

def contested_contact(ball, players, key, time):
    return any(room(zone,ball.position)<=BALL_RADIUS+1e-9
               for other,p in players.items() if other!=key
               for zone in body_zones(other,p,time)
               if not zone.zone.endswith(('_hand','_arm')))


def moving_retention(ball, players, contact, time, *, limits):
    """After a deliberate foot touch, can the player keep the ball leg-reachable?

    Approximate the relative drift while the player matches the ball's speed
    using the existing acceleration limit. It is a provisional constant-ball-
    velocity estimate, not an attachment or a second collision resolver.
    """
    if contact is None or contact.get('action') not in ('foot_control','sole_control','ground_receive','dribble_touch','tackle_contact'):
        return False
    return retains_reach(ball,players,contact['player'],contact['zone'],time,limits)


def holds_ball(ball, players, control, time, limits):
    """Does the control record's player still reach the ball with a foot?

    A deliberate contact names the foot that touched; the incoming holder's
    record names none, so either foot qualifies.
    """
    if control['zone'] is None:
        return any(retains_reach(ball,players,control['player'],foot,time,limits)
                   for foot in ('left_foot','right_foot'))
    return moving_retention(ball,players,control,time,limits=limits)


class Possession:
    """Who physically controls the ball in a ground contest.

    Control is granted by a deliberate contact whose reach persists for one
    tick, kept only while that player's feet can follow the ball, and cleared
    the moment they cannot. Proximity afterwards never restores it: only a new
    deliberate contact does. A passive contact by the controller changes
    nothing; a contact by anyone else ends it. An incoming holder starts with
    a zone-less record (either foot qualifies) because the previous action
    already established control.
    """
    def __init__(self, holder=None):
        self.owner=holder
        self.control=None if holder is None else dict(player=holder,zone=None,action='ground_receive')
        self.since=None

    def contact(self, event, deliberate):
        player=event['player']
        own=not deliberate and self.control is not None and self.control['player']==player
        if not own and (self.owner!=player or not deliberate):
            self.since=None; self.owner=None
        self.control=event if deliberate else self.control if own else None

    def update(self, ball, players, time, limits):
        if self.control is not None and holds_ball(ball,players,self.control,time,limits):
            if self.since is None: self.since=ball.elapsed
            if self.owner is None and ball.elapsed-self.since>=PHYSICS_DT:
                self.owner=self.control['player']
        else:
            self.since=None; self.owner=None; self.control=None
        return self.owner

    def lose(self):
        self.since=None; self.owner=None; self.control=None


def ground_playable(ball):
    """On the ground, or in a hop too low to matter for control.

    Below this landing speed the grass takes a growing share of the bounce
    (Surface.rebound), so the ball stays under 3 cm up and soon settles.
    """
    height=ball.position[2]-BALL_RADIUS
    vz=ball.velocity[2]
    if height<=0 and not vz: return True
    return vz*vz+2*GRAVITY*max(0.,height)<GROUND_REST_SPEED**2


def retains_reach(ball,players,key,zone_name,time,limits):
    if not ground_playable(ball):
        return False
    player=players[key]
    if (player.dive and player.dive.launched_at<=time<player.dive.ready_at
            or player.jump and player.jump.sample(time)[0]>0):
        return False
    relative=tuple(v-u for v,u in zip(ball.velocity,(*player.state[2:],0.)))
    # Estimated relative drift before matching the velocity. Both
    # endpoints must fit inside the real leg reach, not a reception radius.
    speed=math.hypot(*relative)
    if math.hypot(*ball.velocity[:2])>limits['top'] or speed and limits['accel']<=0:
        return False
    drift=speed/(2*limits['accel']) if speed else 0.
    projected=tuple(x+v*drift for x,v in zip(ball.position,relative))
    hip,reach=foot_anchor((*player.position,0.),player.facing,zone_name.split('_')[0],player.height)
    foot=next(zone for zone in body_zones(key,player,time) if zone.zone==zone_name)
    return (max(math.dist(hip,ball.position),math.dist(hip,projected))<=reach+BALL_RADIUS+foot.radius
            and not contested_contact(ball,players,key,time))


def surface_bounce(state,event,player,time):
    """How springy ``player`` is just where the ball meets them, or None for
    the engine's one value for all; a boot is not skin."""
    if not settings.CONNECTED_LEG_GEOMETRY or player.gait is None or event['zone'].endswith('_foot'): return None
    zones=body_zones(event['player'],player,time)
    zone=min((z for z in zones if z.zone==event['zone']),key=lambda z:room(z,state.position),default=None)
    if zone is None: return None
    passive=player_contact_restitution({})
    return rebound(firmness(zones,player.height,*fronts(player))(zone,state.position))*player_contact_restitution(event)/passive


def resolve_contact(state,event,mass_bound,surface=DEFAULT_SURFACE,players=None,time=None):
    masses=event['body_mass_range']
    mass=sum(masses)/2 if mass_bound=='mid_mass' else masses[mass_bound=='max_mass']
    bounce=surface_bounce(state,event,players[event['player']],time) if players else None
    velocity,spin=player_contact_response(state,event,mass,restitution=bounce,surface=surface)
    return replace(state,velocity=velocity,spin=spin)


def keeper_capture(state,players,event,time,team):
    """Two reachable hands and a bounded residual speed are required to secure the ball."""
    if event.get('action')!='hand_save' or not in_box(state.position,team):
        return None
    player=players[event['player']]
    command=player.control
    if not isinstance(command,FootControl) or command.second is None or not command.ready_at<=time<command.end_at:
        return None
    hands=[z for z in body_zones(event['player'],player,time) if z.zone.endswith('_hand')]
    if len(hands)!=2 or not all(room(z,state.position)<=BALL_RADIUS+1e-8 for z in hands):
        return None
    _,right,_=body_frame(player.facing)
    if player.dive and player.dive.launched_at<=time<player.dive.ready_at: right=player.dive.rotate(right,time)
    sides=[sum((a-b)*d for a,b,d in zip(z.centre,state.position,right)) for z in hands]
    if sides[0]*sides[1]>=0: return None
    velocity=(*player.state[2:],player.dive.sample(time)[1] if player.dive and player.dive.launched_at<=time<player.dive.landing_at else player.jump.sample(time)[1] if player.jump else 0.)
    # Provisional grip capacity compared to actual post-contact translation and spin.
    if math.dist(state.velocity,velocity)+BALL_RADIUS*math.hypot(*state.spin)>command.quality*command.sweep.max_speed:
        return None
    return replace(state,velocity=velocity,spin=(0.,0.,0.))


def wake(minds, time):
    """All who chase see or hear a touch as it happens, and look at once."""
    for mind in minds.values():
        mind.leaves=None
        if mind.look<math.inf: mind.look=time


def chases(ball, players, minds, *, limits, time_origin, surface=DEFAULT_SURFACE):
    """The players, each who is due a look having decided for himself. All go by
    the same instant, so nobody knows what another has just made up his mind to."""
    now=time_origin+ball.elapsed
    if all(now<mind.look for mind in minds.values()): return players
    teams={key:mind.team for key,mind in minds.items() if key in players}
    due={key:mind.chase(ball,key,players,teams,now,limits=limits,time_origin=time_origin,surface=surface)
         for key,mind in minds.items() if now>=mind.look and key in players}
    return {**players,**due}


def trace_contact_response(ball, players, contact, *, mass_bound, limits,
                           time_origin=0., exclude=(), max_ticks=120, surface=DEFAULT_SURFACE, keeper_teams=None, minds=None):
    """Resolve successive touches on one clock at one mass bound.

    Control requires a deliberate settling action; boundary or horizon can
    leave the ball uncontrolled. Caller decides whether to commit the snapshots.
    """
    if contact is None or contact.get('kind')!='player_contact':
        raise ValueError('A player-contact event is required')
    if type(max_ticks) is not int or max_ticks<=0:
        raise ValueError('Contact continuation requires a positive tick limit')
    if mass_bound not in ('min_mass','mid_mass','max_mass'):
        raise ValueError('Unknown contact mass bound')
    excluded=set(exclude)
    consumed={}; struck={}
    contact=consume_deliberate(contact,players,consumed)
    impacts=[]
    state=ball
    last_contact=None
    retained_since=None
    # Contact events can split a tick. Both sensitivity branches must have
    # the same physical horizon, irrespective of how many contacts occur.
    end_tick=ball.ticks+max_ticks-int(ball.tick_fraction<1)
    for _ in range(max_ticks*(len(players)+1)+1):
        excluded=overlapping(state,players,excluded,time_origin+state.elapsed,limits)
        struck=still_struck(state,players,struck,time_origin+state.elapsed,limits)
        if contact is not None:
            # A deliberate cushioning action uses a provisional restitution
            # coefficient, not a roll.
            if contact.get('action') in ('foot_control','sole_control','ground_receive','chest_control','thigh_control','header'):
                surface=replace(surface,sliding=True)
            state=resolve_contact(state,contact,mass_bound,surface,players,time_origin+state.elapsed)
            # A passive rebound off the receiver's own body does not erase
            # their deliberate reception; another player or deliberate action does.
            # A re-strike by an already used command is that same touch whose
            # cushion capacity was exceeded, resolved as a second impulse.
            if (last_contact is None or last_contact.get('action') not in ('foot_control','sole_control','ground_receive','dribble_touch','tackle_contact')
                    or contact.get('action') is not None
                    or contact['player']!=last_contact['player']):
                last_contact=contact
            retained_since=None
            struck[contact['player'],contact['zone']]=state.elapsed
            contact=None
            if minds: wake(minds,time_origin+state.elapsed)
        now=time_origin+state.elapsed
        if last_contact and keeper_teams and last_contact['player'] in keeper_teams:
            key=last_contact['player']
            caught=keeper_capture(state,players,last_contact,now,keeper_teams[key])
            if caught is not None:
                return caught,players,dict(kind='controlled',mode='held',player=key,
                    position=caught.position,time=caught.elapsed),tuple(impacts)
        moving=moving_retention(state,players,last_contact,now,limits=limits)
        retained_since=(state.elapsed if retained_since is None else retained_since) if moving else None
        sustained=moving and state.elapsed-retained_since>=PHYSICS_DT-1e-10
        if sustained:
            terminal=dict(kind='controlled',player=last_contact['player'],
                          position=state.position,time=state.elapsed)
            terminal['mode']='moving' if any(players[last_contact['player']].state[2:]) else 'retained'
            return state,players,terminal,tuple(impacts)
        if (state.ticks>=end_tick and state.tick_fraction==1 or
                not moving and not any(state.velocity) and state.position[2]<=BALL_RADIUS and not any(state.spin[:2])):
            break
        if minds: players=chases(state,players,minds,limits=limits,time_origin=time_origin,surface=surface)
        state,players,tick_events=advance_tick(
            state,players,limits=limits,body_contacts=True,exclude=excluded,exclude_zones=struck,
            time_origin=time_origin,surface=surface)
        impacts.extend(tick_events)
        terminal=next((event for event in tick_events
                       if event['kind'] not in ('ground','goal_frame')),None)
        if terminal is not None:
            if terminal['kind']!='player_contact':
                return state,players,terminal,tuple(impacts)
            contact=consume_deliberate(terminal,players,consumed)
    else:
        raise RuntimeError('Contact continuation exceeded its event budget')
    return state,players,None,tuple(impacts)


def trace_live_pass(ball, players, *, limits, time_origin, passer=None, max_ticks=1920, stop_at_rest=True, surface=DEFAULT_SURFACE, impacts=None, minds=None):
    """Advance a launched pass until contact, exit, rest or the safety horizon,
    with those in ``minds`` (Chase) going for it as each sees fit."""
    excluded={passer} if passer is not None else set()
    for _ in range(max_ticks):
        if stop_at_rest and not any(ball.velocity) and ball.position[2]<=BALL_RADIUS and (not surface.sliding or not any(ball.spin[:2])):
            break
        excluded=overlapping(ball,players,excluded,time_origin+ball.elapsed,limits)
        if minds: players=chases(ball,players,minds,limits=limits,time_origin=time_origin,surface=surface)
        ball,players,events=advance_tick(ball,players,limits=limits,body_contacts=True,
                                        exclude=excluded,time_origin=time_origin,surface=surface)
        if impacts is not None: impacts.extend(events)
        for event in events:
            if event['kind'] not in ('ground','goal_frame'):
                return ball,players,event
    return ball,players,None
