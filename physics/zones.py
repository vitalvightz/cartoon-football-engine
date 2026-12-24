"""A player's collision parts at a moment (body_zones)."""
import ctypes
import math
import struct
import zlib
from ball import BALL_RADIUS, BodyControl, MovingContact, along_bone, part_at, standing_contact_zones
from body import BOOT_SOLE, STUD_TIP, bounded_lean, gait_row, in_front, movement_style, steady_gait
from movement import BodyPose
from native import library
from utils import clamp, replace
from . import settings
from .constants import GIVE_SPEED
from .falling import _in_frame
from .hands import look_round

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

# The body is posed in C++: native/physics/zones.cpp. A player goes there as a row of numbers in the order of Person
# (native/physics/person.hpp), NaN for whatever is not given, and its parts come back in one of these orders.
PARTS=('head','neck',*(f'{side}_{part}' for side in ('left','right') for part in (*('foot',)*10,'shin','thigh','arm','arm','hand')),'torso','torso','chest','chest','chest')
SPHERES=('head',*(name for side in ('left','right') for name in (*(f'{side}_{part}' for part in ('foot','foot','shin','shin','thigh','thigh','arm','arm','arm','hand')),'torso','torso','chest')))
HURTS={'head':0,'neck':0,'torso':1,'chest':2,'foot':3,'shin':4,'thigh':5,'arm':6,'hand':7}
NONE=math.nan
_pack={n:struct.Struct(f'{n}d').pack for n in (2,3,6,9,11,42,141)}
_no={n:pack(*(NONE,)*n) for n,pack in _pack.items()}
_no_acts=_pack[6](0.,0.,0.,NONE,0.,0.)+_no[6]*2+_pack[2](0.,0.)
_standing=(NONE,)*3
_out=(ctypes.c_double*(8*len(PARTS)+1))()
_built={}       # bodies by all that says where they are, so one that has moved or been put right is never taken for another
KEPT=1024


def _acts(player,time):
    """What a player does with its limbs just now, as Acts has it, and the velocity that swings each of them."""
    command=player.control
    if isinstance(command,BodyControl):
        lean=command.sample(time)
        side,_,thigh=command.zone.partition('_')
        return (_pack[6](0.,0.,0.,float(side=='right'),*lean) if thigh else _pack[6](*lean,0.,NONE,0.,0.))+_no_acts[6*8:],()
    lean,crouch=(0.,0.),0.
    if command.action in ('hand_save','tackle_contact'):
        amount=1-abs(2*(time-command.ready_at)/command.sweep.duration-1)
        lean=tuple(amount*v for v in command.lean)
        # A connected body crouches with its legs instead (Gait.posture).
        if player.gait is None or command.action=='hand_save': crouch=amount*command.crouch
    limbs,away,swings={},[0.,0.],[]
    c,s=math.cos(player.facing),math.sin(player.facing)
    for sweep in (command.sweep,command.second):
        if sweep is None: continue
        points=(sweep.start,*sweep.waypoints,sweep.end); part=sweep.duration/(len(points)-1); elapsed=min(sweep.duration,max(0.,time-command.ready_at))
        i=min(len(points)-2,int(elapsed/part))
        swing=[(b-a)/part for a,b in zip(points[i],points[i+1])]
        ahead,right,up=(a+v*(elapsed-i*part) for a,v in zip(points[i],swing))
        limbs[sweep.zone]=_pack[3](ahead,-right,up)
        swings.append((sweep.zone,(swing[0]*c+swing[1]*s,swing[0]*s-swing[1]*c,swing[2])))
        if sweep.zone.endswith('_foot'): away[sweep.zone=='right_foot']=min(1.,(time-command.ready_at)/part,(command.end_at-time)/part)
        if player.gait is None: _within_reach(player,time,sweep,lean,crouch)
    return b''.join((_pack[6](*lean,crouch,NONE,0.,0.),*(limbs.get(name,_no[3]) for name in ('left_foot','right_foot','left_hand','right_hand')),_pack[2](*away))),tuple(swings)


def _within_reach(player,time,sweep,lean,crouch):
    """Raise ValueError if that sweep takes a limb without joints of its own out of reach or into the pitch."""
    z,rises=player.jump.sample(time) if player.jump else (0.,0.); base=player.pose.lean if player.pose else (0.,0.); combined=tuple(a+b for a,b in zip(base,lean))
    if settings.CONNECTED_LEG_GEOMETRY: z+=BOOT_SOLE; combined=bounded_lean(combined)
    standing_contact_zones('?',(*player.position,z),(*player.state[2:],rises),BodyPose(player.facing,combined,(.2,.25)),player.height,limb=sweep,crouch=crouch)


def _dive_row(dive):
    feet=[v for at,swings in dive.feet or ((_standing,None),)*2 for v in (*at,*(swings or _standing))]
    return _pack[42](dive.launched_at,dive.speed,*dive.direction,dive.rotation_rate,dive.landing_at,dive.recovery,dive.ground_decel,dive.fall,NONE if dive.lead is None else dive.lead=='right',
                     dive.recline,{'fold':0.,'apart':2.}.get(dive.trail,1.),dive.toes,dive.tuck,dive.turn,dive.alert,dive.slow,dive.bent,dive.get_up,dive.front,dive.over,dive.tips,dive.tipped,
                     dive.curl,*feet,*(v for hand in dive.hands or (_standing,)*2 for v in hand))


def _person(player,time,include_control=True):
    """(a player as a row of numbers, how it swings its limbs, how well)."""
    command=player.control; dive=player.dive; hurt=player.aches and player.hurt
    acting=include_control and command is not None and command.ready_at<=time<command.end_at
    acts,swings=_acts(player,time) if acting else (_no_acts,())
    row=[gait_row(player.gait) if player.gait is not None else _no[141],
         _pack[9](*player.state,player.facing,player.height,player.mass,time,float(settings.CONNECTED_LEG_GEOMETRY)),
         _pack[2](*(player.pose.lean if player.pose else (0.,0.))),
         _pack[2](player.jump.launched_at,player.jump.speed) if player.jump else _no[2],
         _dive_row(dive) if dive is not None else _no[42],acts]
    row+=(_no[11] if hand is None else _pack[11](*hand.goal,hand.share,hand.bar,*((v for at in hand.folded for v in at) if hand.bar else (NONE,)*6)) for hand in player.hands)
    row+=(_pack[3](*(aside or none)) for aside,none in zip(player.aside,(_standing,_standing,(0.,0.,0.),(0.,0.,0.))))
    row+=(_pack[2](*(player.bent or (0.,0.))),_pack[2](player.squared,player.spin))
    if hurt: side,_,part=hurt[0].rpartition('_'); row.append(_pack[3](HURTS[part],NONE if not side else float(side=='right'),hurt[2]))
    else: row.append(_no[3])
    row.append(_pack[2](look_round(player),player.gaze[1] if player.gaze else 0.))
    row+=(_pack[2](*wrist.bend)+_pack[2](wrist.twist,wrist.curl) for wrist in player.wrists)
    return b''.join(row),swings,command.quality if swings else None


def body_zones(key,player,time,*,include_control=True,turned=True):
    """A player's collision parts at that moment, or with ``turned`` off before a dive turns it or a push bends it.
    One in all ways the same as before is the same tuple."""
    asked=(key,turned,*_person(player,time,include_control)); known=_built.get(asked)
    if known is None:
        if not library().physics_body(asked[2],turned,_out): raise ValueError('Invalid moving contact zone')
        if len(_built)>=KEPT: _built.clear()
        known=_built[asked]=_parts(key,player,asked[3],asked[4])
    return known


def _parts(key,player,swings,quality):
    connected=settings.CONNECTED_LEG_GEOMETRY; names,wide=(PARTS,8) if connected else (SPHERES,4)
    v=_out[:wide*len(names)+1]; still=(0.,0.,0.); out=[]
    every=dict(player=key,centre=None,velocity=(*player.state[2:],v[-1]),radius=0.,zone='',active_until=math.inf,swing_velocity=still,active_from=0.,control_quality=None,action=None,
               axis=None,turn=still,swing_turn=still,taper=0.)
    for i,name in zip(range(0,wide*len(names),wide),names):
        # (C++ has checked the numbers: MovingContact's own checks take longer than all of the body.)
        part=object.__new__(MovingContact); fields=part.__dict__; fields.update(every); fields['centre']=(v[i],v[i+1],v[i+2]); fields['zone']=name
        if connected: fields['axis']=(v[i+3],v[i+4],v[i+5]); fields['radius']=v[i+6]; fields['taper']=v[i+7]
        else: fields['radius']=v[i+3]
        out.append(part)
    for zone,swing in swings:
        for part in out:
            if part.zone==zone: part.__dict__.update(swing_velocity=swing,control_quality=quality)
    return tuple(out)


def grounded_shift(player,time):
    """Height a dive adds to the standing body: flight, then lying on the turf."""
    return library().physics_grounded_shift(_person(player,time)[0])


def lying_leg(player,side,time):
    """Where a fallen body's ankle lies from its hip joint: (ahead, up), m."""
    library().physics_lying_leg(_person(player,time)[0],side=='right',_out)
    return tuple(_out[:2])


def hands_led(player,time,dt):
    """A falling player's hands a tick later (Dive.hands): on their way to
    where each is wanted, round the shoulder, no faster than arms go."""
    out=[]; library().physics_hands_wanted(_person(player,time)[0],_out)
    for n,side in enumerate(('left','right')):
        shoulder,goal=_out[6*n:6*n+3],_out[6*n+3:6*n+6]
        to=in_front(_in_frame(player.facing,tuple(g-s for g,s in zip(goal,shoulder))),side)
        if player.dive.hands:
            was=player.dive.hands[n]
            near,far=(max(1e-6,math.hypot(*v)) for v in (was,to))
            a,b=[v/near for v in was],[v/far for v in to]
            turn=lambda: math.acos(clamp(sum(u*v for u,v in zip(a,b)),-1.,1.))
            # Right behind where it is, the way round is by the front.
            if turn()>3.: b=[1.,0.,0.]
            angle=turn(); share=min(1.,GIVE_SPEED*dt/max(1e-9,math.hypot(angle*(near+far)/2,far-near)))
            if share<1. and 1e-6<angle<math.pi-1e-6:
                long=near+share*(far-near)
                to=[long*(math.sin((1-share)*angle)*u+math.sin(share*angle)*v)/math.sin(angle) for u,v in zip(a,b)]
        out.append(in_front(to,side))
    return tuple(out)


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
