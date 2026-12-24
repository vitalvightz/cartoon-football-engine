"""A player's collision parts at a moment (body_zones)."""
import ctypes
import math
import zlib
from ball import BALL_RADIUS, BodyControl, MovingContact, along_bone, part_at, standing_contact_zones
from body import BOOT_SOLE, STUD_TIP, bounded_lean, movement_style, steady_gait
from movement import BodyPose, player_row
from native import library
from utils import replace
from . import settings

def foot_points(zones,name='_foot'):
    """The spheres at both ends of every part of the feet (heel, balls, toes, instep) but their studs, which touches are planned from."""
    return [end for z in zones if z.zone.endswith(name) and z.radius!=STUD_TIP for end in ((z,) if z.axis is None else (part_at(z,1.),part_at(z,-1.)))]


def part_near(zone,point,time):
    """The sphere of a sweeping zone nearest to ``point`` at trace ``time``."""
    if zone.axis is None: return zone
    centre,axis=(tuple(p+v*time for p,v in zip(at,rate)) for at,rate in ((zone.centre,zone.velocity),(zone.axis,zone.turn)))
    return part_at(zone,along_bone(point,centre,axis,zone.taper))


def body_parts(player,zones):
    """(what stands firm, limbs that give way) of a body's collision parts:
    trunk, shoulders and the thighs it stands on; head, arms and other legs."""
    firm,limbs=[],[]
    down=player.dive is not None
    for zone in zones:
        side,_,part=zone.zone.partition('_')
        stands=part=='thigh' and getattr(player.gait,side).lift is None
        (firm if zone.zone in ('torso','chest') or stands or down and part in ('foot','shin','thigh') else limbs).append(zone)
    return firm,limbs

# The body is posed in C++ (native/physics/zones.cpp) and its parts come back in one of these orders.
PARTS=('head','neck',*(f'{side}_{part}' for side in ('left','right') for part in (*('foot',)*10,'shin','thigh','arm','arm','hand')),'torso','torso','chest','chest','chest')
SPHERES=('head',*(name for side in ('left','right') for name in (*(f'{side}_{part}' for part in ('foot','foot','shin','shin','thigh','thigh','arm','arm','arm','hand')),'torso','torso','chest')))
LIMBS=('left_foot','right_foot','left_hand','right_hand')
_out=(ctypes.c_double*(8*len(PARTS)+1+3*len(LIMBS)))()
_built={}       # bodies by all that says where they are, so one that has moved or been put right is never taken for another
KEPT=1024


def _within_reach(player,time,command):
    """Raise ValueError if a limb without joints of its own is swept out of reach or into the pitch."""
    amount=1-abs(2*(time-command.ready_at)/command.sweep.duration-1) if command.action in ('hand_save','tackle_contact') else 0.
    z,rises=player.jump.sample(time) if player.jump else (0.,0.); base=player.pose.lean if player.pose else (0.,0.); combined=tuple(a+amount*b for a,b in zip(base,command.lean))
    if settings.CONNECTED_LEG_GEOMETRY: z+=BOOT_SOLE; combined=bounded_lean(combined)
    for sweep in (command.sweep,command.second):
        if sweep is None: continue
        standing_contact_zones('?',(*player.position,z),(*player.state[2:],rises),BodyPose(player.facing,combined,(.2,.25)),player.height,limb=sweep,crouch=amount*command.crouch)


def _person(player,time,acting=True):
    """All of a player that says where its body is at that moment, as numbers (native/physics/person.hpp)."""
    made=ctypes.create_string_buffer(8*library().physics_sizes(0))
    library().physics_person(player_row(player),ctypes.c_double(time),settings.CONNECTED_LEG_GEOMETRY,acting,made)
    return made.raw


def body_zones(key,player,time,*,include_control=True,turned=True):
    """A player's collision parts at that moment, or with ``turned`` off before a dive turns it or a push bends it.
    One in all ways the same as before is the same tuple."""
    command=player.control
    if not include_control or command is None or isinstance(command,BodyControl) or not command.ready_at<=time<command.end_at: command=None
    elif player.gait is None: _within_reach(player,time,command)
    asked=(key,turned,command and command.quality,_person(player,time,include_control)); known=_built.get(asked)
    if known is None:
        if not library().physics_body(asked[3],turned,_out): raise ValueError('Invalid moving contact zone')
        if len(_built)>=KEPT: _built.clear()
        known=_built[asked]=_parts(key,player,command)
    return known


def _parts(key,player,command):
    connected=settings.CONNECTED_LEG_GEOMETRY; names,wide=(PARTS,8) if connected else (SPHERES,4)
    v=_out[:]; still=(0.,0.,0.); out=[]
    every=dict(player=key,centre=None,velocity=(*player.state[2:],v[wide*len(names)]),radius=0.,zone='',active_until=math.inf,swing_velocity=still,active_from=0.,control_quality=None,action=None,
               axis=None,turn=still,swing_turn=still,taper=0.)
    for i,name in zip(range(0,wide*len(names),wide),names):
        # (C++ has checked the numbers: MovingContact's own checks take longer than all of the body.)
        part=object.__new__(MovingContact); fields=part.__dict__; fields.update(every); fields['centre']=(v[i],v[i+1],v[i+2]); fields['zone']=name
        if connected: fields['axis']=(v[i+3],v[i+4],v[i+5]); fields['radius']=v[i+6]; fields['taper']=v[i+7]
        else: fields['radius']=v[i+3]
        out.append(part)
    for sweep in (command.sweep,command.second) if command else ():
        if sweep is None: continue
        n=wide*len(names)+1+3*LIMBS.index(sweep.zone); swing=tuple(v[n:n+3])
        for part in out:
            if part.zone==sweep.zone: part.__dict__.update(swing_velocity=swing,control_quality=command.quality)
    return tuple(out)


def grounded_shift(player,time):
    """Height a dive adds to the standing body: flight, then lying on the turf."""
    return library().physics_grounded_shift(player_row(player),ctypes.c_double(time),settings.CONNECTED_LEG_GEOMETRY)


def lying_leg(player,side,time):
    """Where a fallen body's ankle lies from its hip joint: (ahead, up), m."""
    library().physics_lying_leg(player_row(player),side=='right',ctypes.c_double(time),_out)
    return tuple(_out[:2])


def with_gait(key,player,time):
    """Start a player's gait at a fixed, player-specific point of the stride, and
    its luck from the match's (``player.luck``), who it is and the time (to .1 s)."""
    if player.gait is not None: return player
    phase=zlib.crc32(str(key).encode())/2**32
    luck=zlib.crc32(f'{player.luck}:{key}:{round(time*10)}'.encode())
    return replace(player,luck=luck,gait=steady_gait(player.position,player.state[2:],player.facing,player.height,phase,time,movement_style(key,player.gait_style,player.balance)))


def bending(zone):
    """How far a part goes back as the trunk is bent (PhysicalPlayer.bent), of what the chest does."""
    return {'torso':.5,'neck':1.4,'head':1.8}.get(zone,0. if zone.endswith(('_foot','_shin','_thigh')) else 1.)


def closing_speed(ball, zone):
    """Normal approach speed of a body zone towards the ball (m/s, >0 closes).

    ``zone.velocity`` is the swept surface velocity (body, yaw, jump and limb
    swing already included), so swing is not added again. Uses the same
    contact-point slip as contact_impulse, so a positive value means the
    solver would apply an impulse.
    """
    offset=tuple(b-c for b,c in zip(ball.position,zone.centre))
    distance=math.hypot(*offset)
    if not distance: return 0.
    normal=tuple(o/distance for o in offset)
    surface=zone.velocity
    # Same contact-point slip as contact_impulse, including the spin term, so
    # "closing" here means exactly "the solver would apply an impulse".
    arm=tuple(-BALL_RADIUS*n for n in normal)
    w=ball.spin
    spin=(w[1]*arm[2]-w[2]*arm[1],w[2]*arm[0]-w[0]*arm[2],w[0]*arm[1]-w[1]*arm[0])
    return -sum((v+s-u)*n for v,s,u,n in zip(ball.velocity,spin,surface,normal))
