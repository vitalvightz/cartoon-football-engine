"""Ground, goal frame and touchline crossings (native/ball/bounds.cpp)."""
import ctypes
from native import library

# Provisional circular goal frame: 12 cm diameter, clear opening 7.32 x 2.44 m.
POST_RADIUS=.06
KINDS=('ground','goal_frame','touchline','goal_line','goal','target','player_contact')
SIDES=('x_min','x_max','y_min','y_max',None)


def _bounds(start,end,approaching=True):
    out=(ctypes.c_double*12)(); library().ball_bounds((ctypes.c_double*6)(*start,*end),approaching,out)
    return out


def swept_goal_frame(start,end,approaching_only=False):
    """Earliest swept sphere contact with either goal frame, as (fraction, normal)."""
    share,*normal=_bounds(start,end,approaching_only)[5:9]
    return None if share!=share else (share,tuple(normal))


def earliest_impact(start,end):
    """First approaching solid contact on the predicted segment, as (fraction, normal, surface), or None.
    Exact ties favour ground. Boundary crossings are compared separately against this fraction."""
    share,x,y,z,kind=_bounds(start,end)[:5]
    return None if share!=share else (share,(x,y,z),KINDS[int(kind)])


def earliest_boundary(start,end):
    """First whole-ball exit, as (fraction, kind, side); end lines win exact corner ties."""
    share,kind,side=_bounds(start,end)[9:]
    return None if share!=share else (share,KINDS[int(kind)],SIDES[int(side)])


def goal_crossing(start,end,team):
    """Whether the entire ball crosses the goal line, between posts and bar."""
    return library().ball_scores((ctypes.c_double*6)(*start,*end),team)


def boundary_restart(event, last_touch, direct_goal=True, *, untouched_restart=None):
    """Resolve the restart using the actual exit side and last touching team.

    For a legal restart still untouched by another player, supply its kind.
    A dropped ball needs touches by two distinct players before a goal counts;
    use ``dropped_ball`` after exactly one player has touched it. A ball
    leaving untouched must be dropped again, outside this classifier.
    Otherwise omit this argument. The caller must establish touch history (IFAB Laws 8, 13–17).
    ``direct_goal`` retains the existing caller contract.
    """
    if event['kind']=='touchline': return 'throw_in',1-last_touch
    defending=int(event['side']=='x_max')
    if untouched_restart is not None:
        can_score = ('kick_off','goal_kick','corner','free_kick','direct_free_kick','penalty')
        if untouched_restart not in (*can_score,'indirect_free_kick','throw_in','dropped_ball'):
            raise ValueError(f'Unsupported restart: {untouched_restart}')
        direct_goal = direct_goal and last_touch != defending and untouched_restart in can_score
    if event['kind']=='goal' and direct_goal: return 'kick_off',defending
    if event['kind'] in ('goal_line','goal'):
        return ('corner',1-defending) if last_touch==defending else ('goal_kick',defending)
    raise ValueError("Not a terminal boundary event")
