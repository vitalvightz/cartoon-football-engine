"""Player against player: pushes, trips and knocks (press_players)."""
import ctypes
import math
from ball import BALL_RADIUS, EFFECTIVE_MASS_RANGES, PHYSICS_DT, effective_mass_range, part_at, thick
from movement.player_row import limit_row, player_row, together
from native import library
from utils import replace
from .constants import CLOTH_GRIP, SKIN_GRIP
from .zones import part_near
from .touch import RELEASE_TOLERANCE, swept_bodies

c_double=ctypes.c_double
# For scenes that need it: 1 for each key that gets ready for no hit, 2 for one that gets out of nobody's way, 3 for both.
heedless={}


def touching_companions(event, players, limits, time_origin):
    """Other body zones touching the ball at a contact instant, excluded ones too.

    The contact solver resolves them together with the event's own zone, so a
    ball held between two limbs is not pushed through one by the other. A zone
    counts as touching inside the same tolerance that keeps a resolved contact
    from being rediscovered.
    """
    at=time_origin+event['time']
    found=[]
    for key,player in players.items():
        if math.dist(player.position,event['position'][:2])>4.5: continue
        for zone in swept_bodies({key:player},at,at+PHYSICS_DT,limits,time_origin=time_origin):
            if (zone.player,zone.zone)==(event['player'],event['zone']): continue
            zone=part_near(zone,event['position'],event['time'])
            centre=tuple(c+v*event['time'] for c,v in zip(zone.centre,zone.velocity))
            gap=math.dist(event['position'],centre)
            if not 0<gap<=BALL_RADIUS+zone.radius+RELEASE_TOLERANCE: continue
            found.append(dict(player=zone.player,zone=zone.zone,
                              normal=tuple((p-c)/gap for p,c in zip(event['position'],centre)),
                              surface_velocity=zone.velocity,action=zone.action,control_quality=zone.control_quality,
                              body_mass_range=effective_mass_range(zone.zone) or EFFECTIVE_MASS_RANGES['torso']))
    return tuple(found)


def meeting(a,b,margin=0.):
    """Where two parts are within ``margin`` of touching: [(where on a, where
    on b, apart (dx, dy, dz), distance, how much it counts)], at the ends of
    bones, so that two lying along each other press all along, and where they
    cross, which counts for less the nearer that is to an end."""
    out=(c_double*35)(); one,two=((c_double*8)(*z.centre,*(z.axis or (0.,0.,0.)),z.radius,z.taper) for z in (a,b))
    return [(s,t,(x,y,z),apart,counts) for s,t,x,y,z,apart,counts in (out[7*n:7*n+7] for n in range(library().physics_meeting(one,two,c_double(margin),out)))]


def parts_meet(a,c,b,d):
    """(share of the tick, the spots of ``a`` and ``b`` that touch, the same
    spots at its end) when two parts going to ``c`` and ``d`` first meet, or
    None. Steps on by the gap left over the fastest it can close, as
    ``first_meeting`` (native/ball/contact.cpp) does."""
    fastest=math.dist([x-y for x,y in zip(c.centre,a.centre)],[x-y for x,y in zip(d.centre,b.centre)])+sum(math.dist(u.axis,v.axis) for u,v in ((a,c),(b,d)) if u.axis)
    along=lambda u,v,f: replace(u,centre=tuple(x+f*(y-x) for x,y in zip(u.centre,v.centre)),axis=u.axis and tuple(x+f*(y-x) for x,y in zip(u.axis,v.axis)))
    spot=lambda zone,s: zone if zone.axis is None else part_at(zone,s)
    f=0.
    for _ in range(200):
        where=min(meeting(along(a,c,f),along(b,d,f),math.inf),key=lambda m:m[3]-thick(a,m[0])-thick(b,m[1]),default=None)
        if where is None: return None
        s,t,_,distance,_=where
        left=distance-thick(a,s)-thick(b,t)
        if left<1e-9: return f,(spot(a,s),spot(b,t)),(spot(c,s),spot(d,t))
        if not fastest or f+left/fastest>1.: return None
        f+=left/fastest
    return None


def arm_contacts(players,time,ball_position):
    """What each player's hands have done to another since they touched, as
    evidence for the referee (discipline.arm_challenge): the speed (m/s) they
    gave and took. Nothing here says whether it is a foul."""
    found=[]
    for key,player in players.items():
        for victim in {hand.player for hand in player.hands if hand and hand.held}:
            hands=[hand for hand in player.hands if hand and hand.held and hand.player==victim]
            body=players[victim]
            found.append(dict(kind='arm_contact',time=time,player=key,victim=victim,since=min(h.since for h in hands),
                              pushed_off=sum(h.pushed for h in hands)/body.mass,held_back=sum(h.pulled for h in hands)/body.mass,
                              position=(*body.position,0.),ball_position=ball_position))
    return tuple(found)


def firmness(player,time,bone,point):
    """How hard (N/m) the skin of a player's ``bone``, by its place among ``body_zones``, is to press in nearest to ``point``."""
    return library().physics_firmness(player_row(player),c_double(time),bone,(c_double*3)(*point))


def press_players(players, time, dt, before, limits, ball=None):
    """Bodies touching at ``time`` push each other apart for ``dt``, equally
    and oppositely; how far each one gives way follows from its mass, its
    push on the turf and its balance. ``before`` is where they were a tick
    ago, ``ball`` where the ball is (native/physics/contacts.cpp)."""
    many=len(players); numbers=c_double*many; order={key:n for n,key in enumerate(sorted(players,key=str))}
    own=(ctypes.c_char_p*many)(*(limit_row(limits,player.capacity) for player in players.values()))
    at=(c_double*3)(*((*ball,BALL_RADIUS)[:3] if ball is not None else (math.nan,)*3))
    return together(lambda many,rows,were,who,out: library().physics_press(
        many,rows,were,who,out,own,numbers(*map(order.get,players)),numbers(*(heedless.get(key,0) for key in players)),c_double(time),c_double(dt),at,(c_double*4)(*SKIN_GRIP,*CLOTH_GRIP)),players,before)


def last_pushes(players):
    """What pushed each of them in the last press: {key: [((x, y) N s, how high, about its long axis N m s)]}."""
    room=64*len(players); out=(c_double*(5*room))(); keys=list(players); found={key:[] for key in keys}
    for n in range(min(room,library().physics_pushes(room,out))):
        who,x,y,height,turn=out[5*n:5*n+5]; found[keys[int(who)]].append(((x,y),height,turn))
    return found
