"""A player's collision parts at a moment (body_zones)."""
import ctypes
import math
import struct
import zlib
from ball import BALL_RADIUS, STANDING, BodyControl, FootControl, along_bone, part_at, standing_contact_zones
from body import (
    ANKLE_PLANTARFLEXION, BOOT_SOLE, FOOT, FOREARM, HIP, HIP_JOINT, STUD_TIP, UPPER_ARM, WRIST_OFF, ankle_height, arm_bones, arm_joints, arm_swing, bones,
    bounded_lean, build, connected_arms, connected_leg, current_pelvis, foot_yaw, gait_foot, gait_numbers, in_front, movement_style, pelvis_drop,
    shoulder_joint, shoulders_turn, spine, steady_gait, trunk_tilt, trunk_turn, with_hands)
from movement import BodyPose, ballistic_vertical, body_frame
from utils import clamp, load_c, replace
from . import settings
from .constants import GIVE_SPEED
from .falling import (
    HIP_CENTRE, LEGS_APART, LEGS_CLOSE, SLIDE_ARM, SLIDE_HAND, SLIDE_HIP, SLIDE_HURDLE, SLIDE_TRUNK, SLIDE_TUCK, _from_frame, _in_frame,
    dive_points, fall_arms, fall_frame, fall_shift, limb_sizes, lying_leg, slide_turn, tucked_head)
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

def _upright_body_zones(key, player, time, *, include_control=True):
    stride=1-(player.dive.laid_out(time) if player.dive else 0.)
    z,vz=player.jump.sample(time) if player.jump else (0.,0.)
    if settings.CONNECTED_LEG_GEOMETRY:
        # Boots lift the standing body by their sole; the gait lowers it.
        z+=BOOT_SOLE
        if player.gait is not None:
            if player.gait.hop and len(player.gait.hop)>2: vz=player.gait.rise[1]
            # (easing out: a leg all but straight swings its foot centimetres for millimetres of hip.)
            z-=stride*stride*pelvis_drop(player.gait,player.position,player.stride_velocity,player.facing,player.height,time)
    pose=replace(player.pose,facing=player.facing) if player.pose else player.facing
    if settings.CONNECTED_LEG_GEOMETRY and player.gait is not None:
        # The trunk leans with the gait's push, on top of any chosen lean.
        base=pose if isinstance(pose,BodyPose) else BodyPose(player.facing,(0.,0.),(.2,.25))
        pose=replace(base,lean=trunk_tilt(player.gait))
    if settings.CONNECTED_LEG_GEOMETRY and isinstance(pose,BodyPose):
        pose=replace(pose,lean=bounded_lean(pose.lean))
    origin,velocity=(*player.position,z),(*player.state[2:],vz)
    command=player.control
    crouch=0.
    if include_control and isinstance(command,FootControl) and command.action in ('hand_save','tackle_contact') and command.ready_at<=time<command.end_at:
        fraction=(time-command.ready_at)/command.sweep.duration
        amount=1-abs(2*fraction-1)
        base=pose if isinstance(pose,BodyPose) else BodyPose(player.facing,(0.,0.),(.2,.25))
        combined=tuple(a+amount*b for a,b in zip(base.lean,command.lean))
        pose=replace(base,lean=bounded_lean(combined) if settings.CONNECTED_LEG_GEOMETRY else combined)
        # A connected body crouches with its legs instead (Gait.posture).
        if player.gait is None or command.action=='hand_save': crouch=amount*command.crouch
    neutral=standing_contact_zones(key,origin,velocity,pose,player.height,crouch=crouch)
    if settings.CONNECTED_LEG_GEOMETRY and player.gait is not None:
        # The pelvis turns with the legs: each thigh comes forward with its hip.
        turn,tilt=current_pelvis(player.gait,math.hypot(*player.stride_velocity),player.height)
        forward,left=(math.cos(player.facing),math.sin(player.facing)),(-math.sin(player.facing),math.cos(player.facing))
        look=look_round(player)
        def bend_spine(zones):
            # Laid out, it is as straight as it fell.
            return spine(zones,player.height,player.facing,(stride*turn,stride*tilt),stride*(1-player.squared)*shoulders_turn(player.gait,player.height,look),
                         stride*max(0.,player.gait.posture[0]),(player.facing+stride*look,player.gaze[1] if player.gaze else 0.),stride)
        def turned(z):
            if not z.zone.endswith('_thigh'): return z
            sign=1. if z.zone.startswith('left') else -1.
            ahead,inward=sign*HIP_JOINT*player.height*math.sin(turn),sign*HIP_JOINT*player.height*(1-math.cos(turn))
            rise=sign*HIP_JOINT*player.height*math.sin(tilt)
            return replace(z,centre=(z.centre[0]+ahead*forward[0]-inward*left[0],z.centre[1]+ahead*forward[1]-inward*left[1],z.centre[2]+rise))
        neutral=tuple(map(turned,neutral))
        neutral=bend_spine(neutral)
    if not include_control or command is None or not command.ready_at<=time<command.end_at:
        return neutral
    if isinstance(command,BodyControl):
        lean=command.sample(time)
        if command.zone.endswith('_thigh'):
            return standing_contact_zones(key,origin,velocity,pose,player.height,leg_lean=(command.zone.split('_')[0],lean))
        base=pose if isinstance(pose,BodyPose) else BodyPose(player.facing,(0.,0.),(.2,.25))
        combined=tuple(a+b for a,b in zip(base.lean,lean))
        leant=standing_contact_zones(key,origin,velocity,replace(base,lean=bounded_lean(combined) if settings.CONNECTED_LEG_GEOMETRY else combined),player.height)
        return bend_spine(leant) if settings.CONNECTED_LEG_GEOMETRY and player.gait is not None else leant
    elapsed=min(command.sweep.duration,max(0.,time-command.ready_at))
    sweeps=(command.sweep,) if command.second is None else (command.sweep,command.second)
    endpoints={sweep.zone:iter([zone for zone in standing_contact_zones(
        key,origin,velocity,pose,player.height,limb=sweep,crouch=crouch,bounded=player.gait is None)
        if zone.zone==sweep.zone and zone.active_from<=elapsed
        and (elapsed<zone.active_until or elapsed==sweep.duration==zone.active_until)]) for sweep in sweeps}
    return tuple(replace(zone,centre=tuple(c+v*elapsed for c,v in zip(endpoint.centre,endpoint.swing_velocity)),
                         swing_velocity=endpoint.swing_velocity,control_quality=command.quality)
                 if zone.zone in endpoints and (endpoint:=next(endpoints[zone.zone],None)) is not None
                 else zone for zone in neutral)


def hands_led(player,time,dt):
    """A falling player's hands a tick later (Dive.hands): on their way to
    where each is wanted, round the shoulder, no faster than arms go."""
    out=[]; wanted=_body_zones('faller',player,time,wanted=True)
    for n,side in enumerate(('left','right')):
        shoulder,goal=wanted[side]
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


def grounded_shift(key,player,time,points=None):
    """Height a dive adds to the standing body: flight, then lying on the turf.

    ``points`` are the turned (centre, height it rests at) of the body it lifts clear of
    the ground, by default the standing layout's.
    """
    dive=player.dive
    if dive.fall: return fall_shift(player,time,_upright_body_zones(key,player,time))
    if not dive.ground_decel and time<dive.landing_at: return dive.sample(time)[0]
    if points is None:
        points=dive_points(body_zones(key,player if dive.lead else replace(player,dive=None),time,include_control=False,turned=False)
                           if settings.CONNECTED_LEG_GEOMETRY else
                           standing_contact_zones(key,(*player.position,0.),(0.,0.,0.),
                                                  replace(player.pose,facing=player.facing) if player.pose else player.facing,player.height),player,time)
    ground=max(radius-point[2] for point,radius in points)
    if not dive.lead or ground>=0 or time>=dive.landing_at: return ground
    # In mid-stride, it drops to the turf first.
    t=time-dive.launched_at
    rise=player.gait.rise[1] if player.gait is not None and player.gait.rise is not None else 0.
    return max(ground,min(0.,ballistic_vertical(rise+dive.speed,t)[0]))


def dive_zones(zones,player,time):
    dive=player.dive
    if dive is None or not dive.launched_at<=time<dive.ready_at: return zones
    points=dive_points(zones,player,time)
    shift=fall_shift(player,time,zones) if dive.fall else grounded_shift(zones[0].player,player,time,points if dive.lead else None)
    if settings.CONNECTED_LEG_GEOMETRY:
        # Move the whole body out of the ground, preserving distances between
        # collision zones. Independently clipping spheres folds their limbs.
        shift=max(shift,max(radius-point[2] for point,radius in points))
        ends=iter((*point[:2],point[2]+shift) for point,_ in points); out=[]
        for zone in zones:
            if zone.axis is None: out.append(replace(zone,centre=next(ends))); continue
            (a,b,c),(x,y,z)=next(ends),next(ends)
            out.append(replace(zone,centre=((a+x)/2,(b+y)/2,(c+z)/2),axis=((a-x)/2,(b-y)/2,(c-z)/2)))
        return tuple(out)
    return tuple(replace(zone,centre=(*point[:2],max(zone.radius,point[2]+shift)))
                 for zone,(point,_) in zip(zones,points))


def with_gait(key,player,time):
    """Start a player's gait at a fixed, player-specific point of the stride."""
    if player.gait is not None: return player
    phase=zlib.crc32(str(key).encode())/2**32
    return replace(player,gait=steady_gait(player.position,player.state[2:],player.facing,player.height,phase,time,movement_style(key,player.gait_style,player.balance)))


def gait_feet(zones,player,time,include_control,neutral):
    """Move each foot the gait owns to its gait point. An action's foot goes
    from there to its first point and comes back there from its last, as the
    sweep takes it from the ``neutral`` layout's."""
    command=player.control if include_control else None
    owned,away=set(),{}
    if command is not None and command.ready_at<=time<command.end_at:
        if isinstance(command,FootControl):
            owned={sweep.zone for sweep in (command.sweep,command.second) if sweep is not None}
            for sweep in (command.sweep,command.second):
                if sweep is not None:
                    part=sweep.duration/(len(sweep.waypoints)+1)
                    away[sweep.zone]=min(1.,(time-command.ready_at)/part,(command.end_at-time)/part)
        elif isinstance(command,BodyControl):
            owned={command.zone.split('_')[0]+'_foot'}
    free=[side for side in ('left','right') if side+'_foot' not in owned]
    pitches={}
    laid=player.dive.laid_out(time) if player.dive else 0.
    falling=player.dive if player.dive and player.dive.fall else None
    if falling:
        shift=fall_shift(player,time,zones); frame=fall_frame(player,time,shift); loose=falling.loose(time)
        forward,right,_=body_frame(player.facing)
    drop=(1-laid)**2*pelvis_drop(player.gait,player.position,player.stride_velocity,player.facing,player.height,time) if free or away else 0.
    for side in ('left','right'):
        name=side+'_foot'
        if side not in free and away.get(name,1.)==1.: continue
        feet=[z for z in (zones if side in free else neutral) if z.zone==name]
        middle=tuple(sum(z.centre[i] for z in feet)/len(feet) for i in range(3))
        target,pitch,bent=gait_foot(player.gait,side,player.position,player.stride_velocity,player.facing,player.height,time,drop)
        if falling:
            # Its feet stay on the turf as its hips go down, so its knees
            # bend, until the legs come to lie as the body does.
            # Getting up it sets them a little ahead, under its bent body.
            under=.1*player.height*falling.hips(time)*(time>falling.rising_at)
            # Going down, they are where they were when the legs went.
            if time<falling.rising_at: target=falling.foot(side,player.position,time)
            # As it stands again its heels are up as far as its stance has them.
            high=max(ankle_height(player.height),target[2]) if time<falling.rising_at else ankle_height(player.height)
            high+=falling.up(time,.5,1.)*(target[2]-high)
            planted=frame((target[0]+under*forward[0],target[1]+under*forward[1],high))
            ahead,up=lying_leg(player,side,time); out=(-1 if side=='left' else 1)*HIP_JOINT*player.height
            lies=(*(p+ahead*f+out*r for p,f,r in zip(player.position,forward,right)),HIP*player.height+up)
            gone=player.aside[2 if side=='left' else 3]; gone=_from_frame(player.facing,gone) if gone else (0.,0.,0.)
            shift_=tuple((1-away.get(name,0.))*(a+loose*(b-a)+g-m) for a,b,m,g in zip(planted,lies,middle,gone))
            zones=tuple(replace(z,centre=tuple(c+d for c,d in zip(z.centre,shift_))) if z.zone==name else z for z in zones)
            # Off the turf its boot hangs from the shin it falls with.
            pitches[side]=(pitch,1.) if getattr(player.gait,side).lift is None else (bent,1.,True)
            continue
        # A slide's legs lie out straight, toes pointed; it leads with its ankle locked.
        lead,trail=(player.dive.lead,player.dive.trail) if player.dive else (None,None)
        pitches[side]=pitch-laid*(pitch+ANKLE_PLANTARFLEXION),1-away.get(name,0.)
        if lead and (lead==side or trail!='fold'):
            # The ankle is its own, wherever the leg swings.
            pitches[side]=(1-laid)*pitch-laid*ANKLE_PLANTARFLEXION*(1-player.dive.toes),max(laid,pitches[side][1]),True
        shift=tuple((1-laid)*(1-away.get(name,0.))*(t-m) for t,m in zip(target,middle))
        if lead and lead!=side and trail=='apart':
            _,right,_=body_frame(player.facing)
            open_=LEGS_APART*(1-clamp((time-player.dive.landing_at)/LEGS_CLOSE,0.,1.))
            out,length=(1 if side=='right' else -1)*math.sin(open_)*HIP*player.height,(1-math.cos(open_))*HIP*player.height
            shift=tuple(s+laid*v for s,v in zip(shift,(out*right[0],out*right[1],length)))
        if lead and lead!=side and trail=='fold':
            down,inside,behind=((u+player.dive.tuck*(v-u))*player.height for u,v in zip(SLIDE_TUCK,SLIDE_HURDLE))
            forward,right,_=body_frame(player.facing)
            across=(1 if side=='left' else -1)*(inside-HIP_JOINT*player.height)
            tucked=(*(p-behind*f+across*r for p,f,r in zip(player.position,forward,right)),HIP*player.height-down)
            shift=tuple(s+laid*(t-m) for s,t,m in zip(shift,tucked,middle))
        gone=player.aside[2 if side=='left' else 3]
        if gone:
            # On its way back after getting up.
            shift=tuple(s+(1-away.get(name,0.))*g for s,g in zip(shift,_from_frame(player.facing,gone)))
        zones=tuple(replace(z,centre=tuple(c+d for c,d in zip(z.centre,shift))) if z.zone==name else z for z in zones)
    yaws={side:foot_yaw(player.gait,side,player.facing) for side in free}
    if falling:
        # It keeps its heading until the body has swung a quarter turn from it, then less and less.
        away={side:math.remainder(yaw-player.facing,math.tau) for side,yaw in yaws.items()}
        yaws={side:player.facing+(1-loose)*turn*min(1.,1+math.cos(turn)) for side,turn in away.items()}
    if player.dive and player.dive.turn:
        side=player.dive.lead
        yaws[side]=player.facing+laid*player.dive.turn
    return zones,yaws,pitches


_posed={}


def body_zones(key,player,time,*,include_control=True,turned=True):
    command=player.control
    include_control=include_control and command is not None and command.ready_at<=time<command.end_at
    asked=key,time,include_control,turned,settings.CONNECTED_LEG_GEOMETRY
    known=_posed.get(asked)
    if known is not None and (known[0] is player or known[0]==player): return known[1]
    if len(_posed)>=256: _posed.clear()
    zones=_body_zones(key,player,time,include_control=include_control,turned=turned)
    _posed[asked]=player,zones
    return zones


def arms_alone(key,player,time):
    """(shoulder, elbow, wrist) of the left and right arm of one who is up, just
    as ``body_zones`` has them, without the rest."""
    gait,command=player.gait,player.control
    if (_C and gait.arms and gait.rise and not any(hand is not None for hand in player.hands) and not any(player.aside)
            and (command is None or not command.ready_at<=time<command.end_at)):
        # Swinging at its sides: zones.c.
        style,out=gait.style,ctypes.create_string_buffer(144)
        if _C(gait_numbers(gait,player.position,player.stride_velocity,player.facing,player.height),
              _UPPER.pack(BOOT_SOLE+gait.rise[0],*gait.posture[:2],*gait.chest[:2],*gait.velocity,gait.spin,gait.guard,player.squared,look_round(player),
                          *gait.arms,*gait.thrown,gait.aloft,*(gait.air or (style.air_lift,style.air_uneven,style.air_bend,style.air_ahead)),
                          style.arm_balance,style.arm_width,style.shoulder_width,build(player.height,player.mass,limb_sizes(player))['hand'][0],
                          *(v for wrist in player.wrists for v in (*wrist.bend,wrist.twist,wrist.curl))),out):
            v=_JOINTS.unpack(out.raw)
            return (v[:3],v[3:6],v[6:9]),(v[9:12],v[12:15],v[15:])
    zones=_body_zones(key,player,time,arms_only=True)
    return arm_joints(zones,'left'),arm_joints(zones,'right')


def _body_zones(key,player,time,*,include_control=True,turned=True,wanted=False,arms_only=False):
    # A jump holds the body only while it is in the air; a gait carries that itself.
    if player.jump is not None and (settings.CONNECTED_LEG_GEOMETRY and player.gait is not None or not player.airborne(time)): player=replace(player,jump=None)
    zones = _upright_body_zones(key,player,time,include_control=include_control)
    if settings.CONNECTED_LEG_GEOMETRY:
        command=player.control
        neutral = (_upright_body_zones(key,player,time,include_control=False)
                   if include_control and command is not None and command.ready_at<=time<command.end_at and not arms_only
                   else zones)
        forward,right,_=body_frame(player.facing)
        ground=player.jump.sample(time)[0] if player.jump else 0.
        # Down on the turf no planted boot turns a slider's knees.
        yaws,pitches,knees={},{},dict.fromkeys(('left','right'),forward) if player.dive is not None and player.dive.lead else {}
        propping=player.dive is not None and player.dive.lead and player.dive.trail=='fold'
        if propping:
            # The folded leg lies on its outside, knee out.
            side,out='right' if player.dive.lead=='left' else 'left',player.dive.laid_out(time)
            knees[side]=tuple((1-out)*f+out*(1 if side=='right' else -1)*r for f,r in zip(forward,right))
        if player.gait is not None and not arms_only:
            zones,yaws,pitches = gait_feet(zones,player,time,include_control,neutral)
        # Laid out, the turf is no longer under its soles.
        if player.dive is not None and player.dive.lead: ground-=player.dive.laid_out(time)*FOOT*player.height
        fallen=None
        if player.dive is not None and player.dive.fall and player.gait is not None:
            dive,over=player.dive,player.dive.angle(time)
            held=max(0.,1-5*dive.laid_out(time))
            fallen=over*sum(a*b for a,b in zip(forward,dive.direction)),held,dive.loose(time)
        tilt=current_pelvis(player.gait,math.hypot(*player.stride_velocity),player.height)[1] if player.gait is not None and player.dive is None else 0.
        for side in () if arms_only else ("left", "right"):
            yaw=yaws.get(side)
            zones = connected_leg(zones,neutral,side,forward,ground=ground,
                                  foot_forward=None if yaw is None else (math.cos(yaw),math.sin(yaw),0.),
                                  foot_pitch=pitches.get(side),bend=knees.get(side),fallen=fallen,tilt=tilt)
        # The gait swings the arms unless an action is using the hands.
        swing=(arm_swing(player.gait,player.height)
               if player.gait is not None
               and not (include_control and isinstance(command,FootControl) and command.sweep.zone.endswith('_hand')
                        and command.ready_at<=time<command.end_at) else None)
        # The arms swing the way the trunk is turned into a curve, not as their
        # own swing and a look round turn it.
        upper=(body_frame(player.facing+trunk_turn(player.gait))[0]
               if player.gait is not None else forward)
        reach={side:(tuple(p+v for p,v in zip((*player.position,0.),_from_frame(player.facing,hand.goal))),hand.share)
               for side,hand in zip(('left','right'),player.hands) if hand is not None}
        for side,hand in zip(('left','right'),player.hands):
            if hand is not None and hand.bar: reach[side]=(*reach[side],tuple(tuple(p+v for p,v in zip((*player.position,0.),_from_frame(player.facing,at))) for at in hand.folded),hand.bar)
        if propping and player.dive.laid_out(time)>0.:
            # The hand on that side goes to the turf beside and behind it.
            side,out='right' if player.dive.lead=='left' else 'left',player.dive.laid_out(time)
            hip=(*player.position,HIP_CENTRE*player.height)
            lying=slide_turn(player.dive,tuple(a-b for a,b in zip(shoulder_joint(zones,side,player.height),hip)),time)
            high=(1-out)*HIP_CENTRE+out*SLIDE_HIP
            # Once its shoulder is no higher than its elbow is long, it lies on its forearm.
            over=lying[2]+high*player.height-build(player.height,player.mass,limb_sizes(player))['upper'][0]
            wide=max(SLIDE_HAND,math.sqrt(max(0.,UPPER_ARM**2-(over/player.height)**2))+FOREARM*(over<UPPER_ARM*player.height))*player.height
            beside=[wide*(1 if side=="right" else -1)*r for r in right]
            hand=(lying[0]+beside[0],lying[1]+beside[1],(WRIST_OFF-high)*player.height)
            low,high=SLIDE_TRUNK
            leant=clamp((player.dive.recline-low)/(high-low)+.5,0.,1.)
            for arm in ('left','right'):
                # Out wide for balance, high on the free side.
                away=1 if arm=='right' else -1
                top=next(z.centre for z in zones if z.zone==arm+'_arm')
                wide=[t+player.height*(SLIDE_ARM[0]*away*r+SLIDE_ARM[1]*f) for t,f,r in zip(top,forward,right)]
                wide[2]+=SLIDE_ARM[2]*player.height*(arm!=side)
                down=tuple(a+b for a,b in zip(hip,slide_turn(player.dive,hand,time,True)))
                reach[arm]=(tuple(w+leant*(d-w) for w,d in zip(wide,down)) if arm==side else tuple(wide)),out
        if fallen:
            shift=fall_shift(player,time,zones)
            if wanted: return fall_arms(zones,player,time,fall_frame(player,time,shift),shift,True)
            for side,(point,share) in fall_arms(zones,player,time,fall_frame(player,time,shift),shift).items():
                at,held,*bar=reach.get(side,(point,0.)); total=held+share
                # Folded as a bar, it opens as it goes to the turf.
                if total: reach[side]=(tuple(a+share/total*(b-a) for a,b in zip(at,point)),max(held,share),*(bar and (bar[0],bar[1]*held/total)))
        aside={side:_from_frame(player.facing,v) for side,v in zip(('left','right'),player.aside) if v}
        zones = connected_arms(zones,upper,swing,reach,aside)
        if fallen: zones=tucked_head(zones,player,time)
    if settings.CONNECTED_LEG_GEOMETRY: zones=(arm_bones if arms_only else bones)(zones,player.height,player.mass,limb_sizes(player))
    def handed(zones):
        if not settings.CONNECTED_LEG_GEOMETRY: return zones
        return with_hands(zones,player.height,body_frame(player.facing)[0],player.wrists)
    if arms_only or not turned: return handed(zones)
    zones=dive_zones(zones,player,time)
    if player.bent:
        # Bent at the waist: hips stay, the belly goes half as far as the chest.
        zones=tuple(z if z.zone.endswith(('_foot','_shin','_thigh')) else
                    replace(z,centre=(*(c+b*(.5 if z.zone=='torso' else 1.) for c,b in zip(z.centre,player.bent)),z.centre[2])) for z in zones)
    return handed(zones)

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


# STANDING's trunk and arms, (ahead, left, up, radius).
UPPER_LAYOUT=tuple(row[1:] for row in STANDING if row[0] in ('torso','chest') or row[0].endswith(('_arm','_hand')))
_UPPER,_JOINTS=struct.Struct('34d'),struct.Struct('18d')
# zones.c, arms_alone in C to the last bit; None without a C compiler.
_C,=load_c(__file__,'arms_alone',given=['body','physics'])
if _C: _C.argtypes=(ctypes.c_char_p,)*3
