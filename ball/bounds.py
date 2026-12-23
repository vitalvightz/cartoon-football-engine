"""Ground, goal frame and touchline crossings."""
import math
from utils import clamp
from .air import BALL_RADIUS
from .contact import swept_contact

def swept_plane(start,end,axis,plane,direction):
    """First crossing fraction in the specified direction (+1 or -1)."""
    delta=end[axis]-start[axis]
    if delta*direction<=0: return None
    t=(plane-start[axis])/delta
    return t if 0<=t<=1 else None

def swept_ground(start,end):
    return swept_plane(start,end,2,BALL_RADIUS,-1)


# Provisional circular goal frame: 12 cm diameter, clear opening 7.32 x 2.44 m.
POST_RADIUS=.06

def swept_goal_frame(start,end,approaching_only=False):
    """Earliest swept sphere contact with either goal frame, as (fraction, normal)."""
    hits=[]
    delta=tuple(b-a for a,b in zip(start,end))
    radius=BALL_RADIUS+POST_RADIUS
    for x in (-POST_RADIUS,105+POST_RADIUS):
        if min(start[0],end[0])>x+radius or max(start[0],end[0])<x-radius: continue
        for axis,centre,lo,hi in (
            (2,(x,34-3.66-POST_RADIUS,0),0,2.44+POST_RADIUS),
            (2,(x,34+3.66+POST_RADIUS,0),0,2.44+POST_RADIUS),
            (1,(x,0,2.44+POST_RADIUS),34-3.66-POST_RADIUS,34+3.66+POST_RADIUS),
        ):
            a=tuple(v for k,v in enumerate(start) if k!=axis)
            b=tuple(v for k,v in enumerate(end) if k!=axis)
            c=tuple(v for k,v in enumerate(centre) if k!=axis)
            t=swept_contact(a,b,c,radius)
            candidates=[]
            if t is not None and lo<=start[axis]+t*(end[axis]-start[axis])<=hi:
                candidates.append(t)
            for cap in (lo,hi):
                point=tuple(cap if k==axis else v for k,v in enumerate(centre))
                t=swept_contact(start,end,point,radius)
                if t is not None: candidates.append(t)
            for t in candidates:
                p=tuple(a+t*(b-a) for a,b in zip(start,end))
                nearest=tuple(clamp(p[k],lo,hi) if k==axis else v for k,v in enumerate(centre))
                offset=tuple(a-b for a,b in zip(p,nearest))
                length=math.hypot(*offset)
                if length:
                    normal=tuple(v/length for v in offset)
                    if not approaching_only or sum(d*n for d,n in zip(delta,normal)) < -1e-12:
                        hits.append((t,normal))
    return min(hits,key=lambda hit:hit[0]) if hits else None

def earliest_impact(start,end):
    """First approaching solid contact on the predicted segment.
    Return (fraction, normal, surface), or None. Exact ties favour ground.
    Boundary crossings are compared separately against this fraction.
    """
    ground=swept_ground(start,end)
    frame=swept_goal_frame(start,end,approaching_only=True)
    if ground is not None and (frame is None or ground<=frame[0]):
        return ground,(0,0,1),'ground'
    if frame is not None:
        return frame[0],frame[1],'goal_frame'
    return None

def earliest_boundary(start,end):
    """First whole-ball exit, as (fraction, kind, side); end lines win exact corner ties."""
    if -BALL_RADIUS<end[0]<105+BALL_RADIUS and -BALL_RADIUS<end[1]<68+BALL_RADIUS: return None
    exits=[]
    for axis,plane,direction,side in (
        (0,-BALL_RADIUS,-1,'x_min'), (0,105+BALL_RADIUS,1,'x_max'),
        (1,-BALL_RADIUS,-1,'y_min'), (1,68+BALL_RADIUS,1,'y_max'),
    ):
        fraction=swept_plane(start,end,axis,plane,direction)
        if fraction is not None:
            kind='touchline' if axis else 'goal' if goal_crossing(start,end,int(direction<0)) else 'goal_line'
            exits.append((fraction,kind,side))
    return min(exits,key=lambda exit:exit[0]) if exits else None


def goal_crossing(start,end,team):
    # The entire ball must cross the goal line and fit between posts and bar.
    plane=105+BALL_RADIUS if team==0 else -BALL_RADIUS
    t=swept_plane(start,end,0,plane,1 if team==0 else -1)
    if t is None: return False
    y=start[1]+t*(end[1]-start[1])
    z=start[2]+t*(end[2]-start[2])
    return abs(y-34)<=3.66-BALL_RADIUS and BALL_RADIUS<=z<=2.44-BALL_RADIUS


def boundary_restart(event, last_touch, direct_goal=True):
    """Resolve the restart using the actual exit side and last touching team."""
    if event['kind']=='touchline': return 'throw_in',1-last_touch
    defending=int(event['side']=='x_max')
    if event['kind']=='goal' and direct_goal: return 'kick_off',defending
    if event['kind'] in ('goal_line','goal'):
        return ('corner',1-defending) if last_touch==defending else ('goal_kick',defending)
    raise ValueError("Not a terminal boundary event")
