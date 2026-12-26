"""Who holds the ball, and following play after a contact."""
import ctypes
from ball import DEFAULT_SURFACE, PHYSICS_DT
from utils import replace
from ball.motion import _row, _state
from .play import NAMED, Scene, contact_row

BOUNDS=dict(min_mass=0.,mid_mass=.5,max_mass=1.)        # how far up a body part's range of masses it is taken to be
NO_LIMITS=dict(top=1.,accel=1.,brake=1.)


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


def retains_reach(ball,players,key,zone_name,time,limits):
    """Whether that foot can still reach the ball, on or near the turf, once its player has matched the ball's speed."""
    out=ctypes.c_bool(); scene=Scene(ball,players,limits,time-ball.elapsed)
    scene.ask('retains',scene.keys.index(key),int(NAMED[zone_name]),ctypes.c_double(time),ctypes.byref(out))
    return out.value


def resolve_contact(state,event,mass_bound,surface=DEFAULT_SURFACE,players=None,time=None):
    """The ball as that contact leaves it, off skin as springy as the player is there if ``players`` are given."""
    players=players or {}; time=state.elapsed if time is None else time; out=_row(state)
    Scene(state,players,NO_LIMITS,time-state.elapsed,surface).ask('resolve',contact_row(event,players),ctypes.c_double(BOUNDS[mass_bound]),ctypes.c_double(time),out)
    after=_state(out); return replace(state,velocity=after.velocity,spin=after.spin)


def trace_contact_response(ball, players, contact, *, mass_bound, limits,
                           time_origin=0., exclude=(), max_ticks=120, surface=DEFAULT_SURFACE, keeper_teams=None):
    """Resolve successive touches on one clock at one mass bound.

    Control requires a deliberate settling action; boundary or horizon can
    leave the ball uncontrolled. Caller decides whether to commit the snapshots.
    """
    if contact is None or contact.get('kind')!='player_contact':
        raise ValueError('A player-contact event is required')
    if type(max_ticks) is not int or max_ticks<=0:
        raise ValueError('Contact continuation requires a positive tick limit')
    if mass_bound not in BOUNDS:
        raise ValueError('Unknown contact mass bound')
    scene=Scene(ball,players,limits,time_origin,surface,exclude=exclude); teams=keeper_teams or {}
    scene.ask('contact_response',contact_row(contact,players),ctypes.c_double(BOUNDS[mass_bound]),max_ticks,(ctypes.c_int*len(players))(*(teams.get(key,-1) for key in players)))
    return _ended(scene)


def trace_live_pass(ball, players, *, limits, time_origin, passer=None, max_ticks=1920, stop_at_rest=True, surface=DEFAULT_SURFACE, impacts=None):
    """Advance a launched pass until contact, exit, rest or the safety horizon."""
    scene=Scene(ball,players,limits,time_origin,surface,exclude=() if passer is None else (passer,)); scene.ask('live_pass',max_ticks,stop_at_rest)
    ball,players,terminal,met=_ended(scene)
    if impacts is not None: impacts.extend(met)
    return ball,players,terminal


def _ended(scene):
    """(ball, players, what ended it or None, all that happened)."""
    ball,players,happened=scene.came(); terminal=happened.many()
    return ball,players,terminal[0] if terminal else None,tuple(happened.many())
