"""Shared ball/player clock and diagnostic post-contact continuation."""
from dataclasses import dataclass
from types import MappingProxyType
from collections.abc import Mapping
import math
from itertools import combinations
from body import swung, FORE_TAPER, TRUNK_ROTATION, LEAN_TIME, bones, firmness, rebound, BONE, with_hands, move_wrist, lay_hand, WRIST_OFF, build, shoulder_joint, movement_style, STYLE, pelvis_turn, current_pelvis, spine, shoulders_turn, trunk_turn, trunk_tilt, NECK_EASY, SPINE_TWIST, EYES, NECK_LOOKS, _unit, bounded_lean, connected_leg, connected_arms, in_front, arm_joints, footing, _settle, UPPER_ARM, FOREARM, arm_swing, foot_point, foot_yaw, pelvis_drop, gait_foot, steady_gait, ankle_height, ANKLE, BOOT_SOLE, STUD_TIP, rests_at, FOOT, HIP, HIP_JOINT, ANKLE_PLANTARFLEXION, THIGH, SHIN, SHOULDER, trunk_axis
import zlib

# Experimental geometry; enable only in isolated validation.
CONNECTED_LEG_GEOMETRY = False
from ball import thick, ROLLING_SHARE, air_drag, BallState, BALL_RADIUS, BALL_MASS, PHYSICS_DT, step_ball_with_events, standing_contact_zones, MovingContact, FootControl, BodyControl, LimbSweep, DEFAULT_SURFACE, player_contact_restitution, player_contact_response, forecast_ball, foot_anchor, effective_mass_range, EFFECTIVE_MASS_RANGES, GROUND_REST_SPEED, ground_launch_speed, ground_run, swept_contact, nearest_part, part_at, along_bone, room, in_box, boundary_restart
from utils import clamp, replace
from movement import _cover_time, PhysicalPlayer, PlayerIntent, Hand, Reach, FALL_DROP, TOPPLED, ease, ARM_PUSH, ARM_PULL, HAND_GRIP, READY, ARM_EFFORT, HURTFUL, HURTS, ARM_SAVE, body_frame, BodyPose, Jump, Dive, GRAVITY, jump_height, ballistic_vertical, resolve_player_normal_contact, TAKEOFF, plan_takeoff, push_speed, push_reach


@dataclass(frozen=True)
class PhysicalFrame:
    """A whole-action snapshot: ball, roster and ownership on one clock.

    No reception placement or legacy outcome is permitted in this frame.
    A loose ball preserves its original clock and momentum for continuation.
    """
    ball: BallState
    players: Mapping[str,PhysicalPlayer]
    time_origin: float
    holder: str | None
    last_touch: str | None
    restart: tuple | None

    @property
    def clock(self):
        return self.time_origin+self.ball.elapsed

    @classmethod
    def from_trace(cls, initial, final, before, after, terminal, *, time_origin, last_touch, teams, direct_goal=True):
        if final.elapsed<initial.elapsed or before.keys()!=after.keys() or set(after)!=set(teams):
            raise ValueError('Physical action must advance the complete roster together')
        if not math.isfinite(time_origin):
            raise ValueError('Invalid physical match clock')
        if last_touch is not None and last_touch not in after:
            raise ValueError('Last touch must be an active player')
        holder=None;restart=None
        if terminal is not None:
            if (not math.isfinite(terminal['time']) or not all(math.isfinite(x) for x in terminal['position'])
                    or abs(terminal['time']-final.elapsed)>1e-8 or math.dist(terminal['position'],final.position)>1e-8):
                raise ValueError('Outcome does not match the physical endpoint')
            if terminal['kind']=='controlled':
                holder=terminal['player']
                if holder not in after or holder!=last_touch:
                    raise ValueError('Control must follow an actual touch')
            elif terminal.get('side') is not None:
                if last_touch is None: raise ValueError('Boundary requires a last touch')
                restart=boundary_restart(terminal,teams[last_touch],direct_goal)
            else:
                raise ValueError('Unresolved contact cannot commit a terminal outcome')
        return cls(final,MappingProxyType(dict(after)),time_origin,holder,last_touch,restart)

    def launch(self,kicker,velocity,spin=(0.,0.,0.)):
        """A controlled player may strike from the actual ball position only."""
        if self.restart is not None or self.holder is None or kicker!=self.holder:
            raise ValueError('Cannot strike without physical control or during a restart')
        return replace(self.ball,velocity=velocity,spin=spin,ticks=0,tick_fraction=1.),self.clock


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


def foot_points(zones,name='_foot'):
    """The spheres at both ends of every part of the feet (heel, balls, toes, instep) but their studs, which touches are planned from."""
    return [end for z in zones if z.zone.endswith(name) and z.radius!=STUD_TIP for end in ((z,) if z.axis is None else (part_at(z,1.),part_at(z,-1.)))]


def part_near(zone,point,time):
    """The sphere of a sweeping zone nearest to ``point`` at trace ``time``."""
    if zone.axis is None: return zone
    centre,axis=(tuple(p+v*time for p,v in zip(at,rate)) for at,rate in ((zone.centre,zone.velocity),(zone.axis,zone.turn)))
    return part_at(zone,along_bone(point,centre,axis,zone.taper))


# Two bodies pressing together: a spring and damper, the damper coming in over
# the first SETTLED_DEPTH so that contact starts from nothing. Fitted to
# instrumented shoulder tackles (Seminati et al. 2016: 50 kg at 3.7 m/s gives
# 2.8 kN and 170 N s over about .1 s); bodies part at a third of the speed
# they meet at.
CONTACT_STIFFNESS, CONTACT_DAMPING, SETTLED_DEPTH = 15e3, 700., .03     # N/m, N s/m, m
# Heads, arms, lower legs and lifted thighs give way at their joints far sooner than trunks do
# (estimate: about 200 N, a fending push, at 10 cm).
LIMB_STIFFNESS = 2e3
# Bodies hold each other sideways by this much of what presses them together,
# dry and soaked. Skin on cloth: .42 dry (Gerhardt et al. 2008); they measured
# .91 soaked at light pressure, but wet skin grips less the harder it is
# pressed (Derler & Gerhardt 2012), so .7 in a duel is an estimate. Cloth on
# cloth grips a little more damp, to a limit (Oglakcioglu & Marmarali 2008);
# both its values, used for skin on skin too, are estimates.
SKIN_GRIP, CLOTH_GRIP = (.42,.7), (.45,.55)
# A swinging foot or shin this deep in a planted leg, or any this deep in a
# body on the ground, is stopped, or swept off the turf, by it; a lighter
# brush slides past (estimate).
CAUGHT = .03
SWEPT_MASS = .06        # of the body's: a leg as felt at its foot (Winter)
# A limb another body is in the way of bends round it: each tick it makes up
# this share of what it is in too deep, its end no faster nor further than
# this, and swings back in about this long.
GIVES, GIVE_SPEED, GIVE_MOST, GIVE_BACK, BRUSH = .4, 6., .2, .15, .01      # -, m/s, of stature, s, m
# Two bodies' flesh is squashed this deep between them (a thigh sat on
# flattens by 36 +- 8 mm, Mischo et al. 2026); past that each trunk bends
# away from the other, at most this far at the chest (estimate).
SQUASH, BENDS = .07, .1     # m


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


def in_reach(parts,others):
    """Those of ``others`` near enough to touch any of ``parts``: the rest lie outside a ball round them all."""
    if not parts: return []
    span=lambda z: z.radius+abs(z.taper)+(math.hypot(*z.axis) if z.axis else 0.)
    middle=tuple(sum(z.centre[k] for z in parts)/len(parts) for k in range(3))
    far=max(math.dist(middle,z.centre)+span(z) for z in parts)
    return [z for z in others if math.dist(middle,z.centre)<far+span(z)]


def meeting(a,b,margin=0.):
    """Where two parts are within ``margin`` of touching: [(where on a, where
    on b, apart (dx, dy, dz), distance, how much it counts)], at the ends of
    bones, so that two lying along each other press all along, and where they
    cross, which counts for less the nearer that is to an end."""
    ax,bx=a.axis,b.axis
    reach=far=a.radius+b.radius+abs(a.taper)+abs(b.taper)+margin
    (x,y,z),(u,v,w)=a.centre,b.centre
    dx,dy,dz=x-u,y-v,z-w
    if ax: far+=math.hypot(*ax)
    if bx: far+=math.hypot(*bx)
    if dx*dx+dy*dy+dz*dz>=far*far: return ()
    if ax is None and bx is None: where=((0.,0.,1.),)
    elif bx is None: where=((along_bone(b.centre,a.centre,ax,a.taper),0.,1.),)
    elif ax is None: where=((0.,along_bone(a.centre,b.centre,bx,b.taper),1.),)
    else:
        where=[(s,along_bone(on_bone(a,s),b.centre,bx,b.taper),1.) for s in (1.,-1.)]+[(along_bone(on_bone(b,s),a.centre,ax,a.taper),s,1.) for s in (1.,-1.)]
        aa,bb,ab=(sum(u*v for u,v in zip(*p)) for p in ((ax,ax),(bx,bx),(ax,bx)))
        square=aa*bb-ab*ab
        if square>1e-9*aa*bb:
            da,db=dx*ax[0]+dy*ax[1]+dz*ax[2],dx*bx[0]+dy*bx[1]+dz*bx[2]
            s,t=(ab*db-bb*da)/square,(aa*db-ab*da)/square
            if -1<s<1 and -1<t<1: where.append((s,t,(1-abs(s))*(1-abs(t))))
    out=[]
    for s,t,counts in where:
        (a0,a1,a2),(b0,b1,b2)=ax or (0.,0.,0.),bx or (0.,0.,0.)
        apart=[dx+s*a0-t*b0,dy+s*a1-t*b1,dz+s*a2-t*b2]
        distance=math.hypot(*apart)
        if 0<distance<(reach if not (a.taper or b.taper) else thick(a,s)+thick(b,t)+margin): out.append((s,t,apart,distance,counts))
    return out


def parts_meet(a,c,b,d):
    """(share of the tick, the spots of ``a`` and ``b`` that touch, the same
    spots at its end) when two parts going to ``c`` and ``d`` first meet, or
    None. Steps on by the gap left over the fastest it can close, as
    ``bone_contact`` does."""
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


def on_bone(zone,s):
    if zone.axis is None: return zone.centre
    (x,y,z),(a,b,c)=zone.centre,zone.axis
    return x+s*a,y+s*b,z+s*c


def pressing(firsts,seconds,motion=None,bare=()):
    """How deep two groups of parts overlap at most, along which horizontal
    direction (from second to first), about which point and, given the
    parts' own ``motion``, how fast they close there, how much of it is skin
    (ids in ``bare``) on cloth, and which two parts meet deepest, where along
    each; or None."""
    deepest,nx,ny,total,point,closing,skin=0.,0.,0.,0.,[0.,0.,0.],[0.,0.],0.
    seconds=in_reach(firsts,seconds); firsts=in_reach(seconds,firsts)
    for a in firsts:
        for b in seconds:
            for s,t,(dx,dy,dz),distance,counts in meeting(a,b):
                depth=thick(a,s)+thick(b,t)-distance
                if depth>deepest: deepest,where=depth,(a,s,b,t)
                depth*=counts
                nx+=depth*dx/distance; ny+=depth*dy/distance; total+=depth
                for k,(u,v) in enumerate(zip(on_bone(a,s),on_bone(b,t))): point[k]+=depth*(u+v)/2
                if (id(a) in bare)!=(id(b) in bare): skin+=depth
                if motion:
                    own,others=motion(a,s),motion(b,t)
                    for k in (0,1): closing[k]+=depth*(others[k]-own[k])
    # The overlaps' mean direction; its length is how much of it is horizontal.
    return (deepest,(nx/total,ny/total),tuple(p/total for p in point),(closing[0]*nx+closing[1]*ny)/total**2,skin/total,where) if total else None


def moving(was,now,dt):
    """What tells how fast the surface of any of ``now``'s parts goes, at ``s`` along its bone."""
    goes={}
    for a,b in zip(was,now):
        goes[id(b)]=(tuple((y-x)/dt for x,y in zip(a.centre,b.centre)),
                     None if b.axis is None else tuple((y-x)/dt for x,y in zip(a.axis,b.axis)))
    def motion(zone,s=0.):
        centre,turn=goes[id(zone)]
        return centre if turn is None else tuple(c+s*t for c,t in zip(centre,turn))
    return motion


def bend(first,second):
    """How far (x, y) ``first``'s chest is driven back where the two trunks
    are deeper in each other than flesh gives; ``second``'s goes as far the
    other way."""
    trunk=[[z for z in zones if z.zone in ('head','chest','torso')] for zones in (first,second)]
    touch=pressing(*trunk)
    if touch is None or touch[0]<=SQUASH: return None
    nx,ny=touch[1]; flat=math.hypot(nx,ny)
    far=min(BENDS,(touch[0]-SQUASH)/2)*flat
    return (far*nx/flat,far*ny/flat) if flat else None


def leg_swings(player,side,time):
    """Whether a leg is in the air: in its stride, or by a foot action."""
    command=player.control
    if isinstance(command,FootControl) and command.ready_at<=time<command.end_at and command.sweep.zone==side+'_foot': return True
    return getattr(player.gait,side).lift is not None


def swept_away(player,speed):
    """Whether a planted foot hit by another's swinging leg at ``speed``
    slides more than half its boot before the turf stops it: the two legs
    share the speed, and only the weight on the foot holds it."""
    feet=sum(getattr(player.gait,side).lift is None for side in ('left','right'))
    holds=player.grip*GRAVITY*player.gait.rise[2]/max(1,feet)/SWEPT_MASS
    return (speed/2)**2>holds*FOOT*player.height


def caught_leg(player,limbs,other,blocks,time,motion):
    """(side, normal, height, closing speed, swept, zone met, where) of an upright player's lower leg that swings
    into ``other``'s planted leg, is kicked from under it by ``other``'s
    swinging one, or that ``other``'s fallen body runs into and, for as
    long as it is in the way, takes along by ``swept``."""
    if player.jump is not None or player.dive is not None: return None
    lower=[z for z in limbs if z.zone.endswith(('_foot','_shin'))]
    blocks=in_reach(lower,blocks)
    for zone in in_reach(blocks,lower):
        side=zone.zone.partition('_')[0]
        for block in blocks:
            s,t,between,distance,_=min(meeting(zone,block,-CAUGHT),key=lambda m:m[3]-thick(zone,m[0])-thick(block,m[1]),default=(0.,0.,(0.,0.),0.,0.))
            apart=math.hypot(*between[:2])
            if not apart: continue
            normal=(between[0]/apart,between[1]/apart)
            closing=sum((v-u)*n for u,v,n in zip(motion(zone,s),motion(block,t),normal))
            if closing<=0: continue
            if other.dive is None:
                blocker,_,part=block.zone.partition('_')
                if part not in ('foot','shin') or other.jump is not None: continue
                swinging,struck=leg_swings(player,side,time),leg_swings(other,blocker,time)
                # Of two swinging legs neither is stopped, of two planted neither moved.
                if swinging==struck: continue
                if struck and not swept_away(player,closing): continue
                # Kicking the other away, a leg keeps half its speed: enough
                # to go on if that still carries it ahead of its own body.
                body=-sum((u-v)*n for u,v,n in zip(player.state[2:],other.state[2:],normal))
                if swinging and closing/2>body and swept_away(other,closing): continue
            swept=None if other.dive is None else min(thick(zone,s)+thick(block,t)-CAUGHT-distance,2*closing*PHYSICS_DT)
            return side,normal,on_bone(zone,s)[2],closing,swept,block.zone,on_bone(block,t)


def _in_frame(facing,v):
    c,s=math.cos(facing),math.sin(facing)
    return (c*v[0]+s*v[1],c*v[1]-s*v[0],v[2])


def _from_frame(facing,v):
    c,s=math.cos(facing),math.sin(facing)
    return (c*v[0]-s*v[1],s*v[0]+c*v[1],v[2])


# A hand presses once within 2 cm of where it goes, and slides off a push
# more than about 40 degrees from square (friction of about .8, estimate).
# Muscle takes about .1 s to give its force, less the faster it shortens
# (none at about 4 m/s) and up to 1.3 times as much giving way (Hill).
TOUCH,SLIP=.02,math.cos(math.radians(40))
FORCE_RATE,ARM_SPEED,YIELDING=10.,4.,1.3
# With a body this near its shoulder (shares of stature) no hand fits between:
# the arm folds, the elbow about square, and the forearm bars it (coaches: "bent
# and firm, never extended"). It opens again once there is room. The elbow is
# this far behind the shoulder and the forearm this much uphill (photos).
BAR_IN,BAR_OUT=.12,.15
BAR_BEHIND=math.cos(math.radians(50))
BAR_LOW=.165
BAR_BACK,BAR_UP=math.radians(20),math.radians(5)
# A shoulder is this far out from the middle; a body within this of its own, or
# that will be in the time a turn takes, it turns side-on to, waist first
# (shares of stature and s, estimates). It does so standing or shoved about,
# not running (m/s).
SHOULDER_OUT,SIDE_ON_NEAR,SIDE_ON_TIME,SIDE_ON_SPEED=.10,.45,.5,3.


def bar_gap(elbow,wrist,trunk,radius):
    """How far a forearm is from touching a body; negative pressed into it."""
    return min(room(z,tuple(e+s*(w-e) for e,w in zip(elbow,wrist)))-radius*(1+FORE_TAPER*(1-2*s)) for z in trunk for s in (.2,.5,.8))


def turns_to_bar(player,players):
    """How far it is to turn (its waist, its hips from its heading; radians,
    + left) for its arm to bar a body behind it: no further than it has to."""
    if player.gait is None or player.dive is not None: return 0.,0.
    heading=player.active.facing if player.active.watch is None else player.facing
    for side,want in zip((1,-1),player.arms):
        other=players.get(want.player) if want and want.push>=0 and not want.grip else None
        if other is None or math.hypot(*player.state[2:])>SIDE_ON_SPEED: continue
        gap=[b-a for a,b in zip(player.position,other.position)]; apart=max(1e-9,math.hypot(*gap))
        coming=max(0.,sum((u-v)*g for u,v,g in zip(player.state[2:],other.state[2:],gap))/apart)
        if apart-coming*SIDE_ON_TIME>SIDE_ON_NEAR*player.height: continue
        wide=side*SHOULDER_OUT*player.height
        for n in range(17):
            f,r,_=body_frame(heading+side*math.radians(5*n)); at=[g+wide*v for g,v in zip(gap,r)]
            if -sum(a*v for a,v in zip(at,f))<=BAR_BEHIND*math.hypot(*at): break
        turn=math.radians(5*n+5) if n else 0.
        return side*min(turn,TRUNK_ROTATION),side*max(0.,turn-TRUNK_ROTATION)
    return 0.,0.


def forearm_bar(player,side,shoulder,spot,trunk):
    """(elbow, wrist) of an arm folded with its forearm on a body whose nearest
    point to the shoulder is ``spot``, and whether that is too far behind it:
    then the arm is as far round as it goes, for the body to turn into it."""
    forward,right,_=body_frame(player.facing+(trunk_turn(player.gait) if player.gait is not None else 0.)); inward=right if side=='left' else tuple(-v for v in right)
    off=[s-c for s,c in zip(shoulder[:2],spot)]; size=math.hypot(*off)
    if not size: return None,True
    off=[v/size for v in off]
    behind=sum(o*f for o,f in zip(off,forward))>BAR_BEHIND
    if behind: off=[BAR_BEHIND*f+math.sqrt(1-BAR_BEHIND**2)*i for f,i in zip(forward,inward)]
    along=[f+i for f,i in zip(forward[:2],inward)]; into=sum(a*o for a,o in zip(along,off))
    along=[a-into*o for a,o in zip(along,off)]; size=math.hypot(*along)
    along=[a/size for a in along]
    h=player.height; upper,fore=UPPER_ARM*h,FOREARM*h
    # Those who hold their arms high in the air hold the bar high too.
    style=player.gait.style if player.gait is not None else STYLE
    back=BAR_BACK+.5*(style.air_lift-STYLE.air_lift)
    depth=0.
    for _ in range(4):      # out, or in, until it touches
        rest=math.sqrt(upper*upper-depth*depth)
        elbow=tuple(s-depth*o-rest*math.sin(back)*a for s,o,a in zip(shoulder,off,along))+(shoulder[2]-rest*math.cos(back),)
        wrist=tuple(e+fore*math.cos(BAR_UP)*a for e,a in zip(elbow,along))+(elbow[2]+fore*math.sin(BAR_UP),)
        depth=max(-.5*upper,min(.7*upper,depth+bar_gap(elbow,wrist,trunk,build(h,player.mass,limb_sizes(player))['fore'][0])))
    return (elbow,wrist),behind


def towards(was,to,most):
    """``to``, or as far on the way there from ``was``, if anywhere, as ``most`` goes."""
    step=math.dist(was,to) if was else 0.
    return tuple(a+(b-a)*most/step for a,b in zip(was,to)) if step>most else to


def holds_off(key,player,players,time):
    """What its arms are meant to do; in the air one free arm also goes to a
    rival beside it that it sees or feels, as hard as it is brave, but gently
    if it thinks of the referee (estimates)."""
    if player.jump is None or player.gait is None or not (player.gait.hop and len(player.gait.hop)>2): return player.arms
    push=.5*player.bravery*(1-.4*player.judgement)
    if push<.05: return player.arms
    forward,right,_=body_frame(player.facing); arms=list(player.arms)
    for other,rival in players.items():
        rival=player.pictures(other,rival,time) if other!=key else None
        if rival is None: continue
        gap=[b-a for a,b in zip(player.position,rival.position)]; apart=math.hypot(*gap)
        if not 0<apart<.55*player.height: continue
        ahead,across=(sum(g*v for g,v in zip(gap,way))/apart for way in (forward,right))
        n=int(across>0)
        if arms[n] is None and abs(across)>.3: arms[n]=Reach(other,push)
    return tuple(arms)


# How far a brave, strong one tips into the rival it jumps beside, and how much
# that varies between the jumps of one with no control (estimates).
LEAN_IN,LEAN_MESS=math.radians(16),math.radians(5)


def leans_in(key,player,players,time):
    """The player tipping, as it springs, into a rival beside it that it sees
    or feels: the braver and stronger the more, the timid a little away.
    Once off the turf it has nothing to change that with."""
    jump,gait=player.jump,player.gait
    if jump is None or gait is None or not gait.hop or len(gait.hop)>2: return player
    tips=(0.,0.)
    near=min(((math.dist(player.position,rival.position),rival.position) for other in players
              if other!=key and (rival:=player.pictures(other,players[other],time)) is not None),default=(math.inf,None))
    if 0<near[0]<.6*player.height:
        strong=.5 if player.strength is None else clamp(player.strength/99,0.,1.)
        steady=(.7 if player.balance is None else clamp(player.balance/99,0.,1.))*player.freshness
        size=LEAN_IN*(1.25*player.bravery-.25)*(.4+.6*strong)*player.freshness+LEAN_MESS*(1.2-steady)*math.sin(97*jump.launched_at)
        tips=tuple(size*(b-a)/near[0] for a,b in zip(player.position,near[1]))
    return replace(player,jump=replace(jump,lean=tips))


def use_arms(players,time,dt,zones):
    """(what every reaching hand does this tick, its pushes on both bodies,
    the push each player gets ready for by meaning to push or pull).

    An arm carries its force along its own line, from shoulder to hand, no
    more than its muscles give and none once it is straight. A closed hand
    also holds back what pulls it straight, until its grip gives. Nobody
    means to push or pull harder than their feet and momentum can hold."""
    hands,pushes,ready={},[],{}
    for key,player in players.items():
        arms=holds_off(key,player,players,time)
        if arms==(None,None)==player.hands: continue
        down=player.dive is not None
        able=player.bracing*player.mass
        using=sum(want is not None for want in arms)
        new=[]
        for side,want,hand in zip(('left','right'),arms,player.hands):
            other=players.get(want.player) if want and not down else None
            if other is None and hand is None: new.append(None); continue
            shoulder,elbow,wrist=arm_joints(zones(key),side)
            full=.999*(UPPER_ARM+FOREARM)*player.height
            palm=WRIST_OFF*player.height
            goal=None
            if other is not None:
                trunk=[z for z in zones(want.player) if z.zone in ('torso','chest')]
                if hand is None or hand.player!=want.player:
                    closest=min(range(len(trunk)),key=lambda n:room(trunk[n],shoulder))
                    hand=Hand(want.player,closest,_in_frame(player.facing,tuple(w-p for w,p in zip(wrist,(*player.position,0.)))))
                zone=trunk[hand.zone]; skin=zone.radius+palm
                # It goes for the part of it nearest the shoulder.
                spot=nearest_part(zone,shoulder).centre
                near=math.dist(shoulder,spot)-zone.radius
                # As a bar it lies lower, on whatever sticks out most there.
                low=(*shoulder[:2],shoulder[2]-BAR_LOW*player.height)
                block=min(trunk,key=lambda z:room(z,low)); at_bar=nearest_part(block,low).centre
                folds=want.push>=0 and not want.grip and near<(BAR_OUT if hand.bar>.5 else BAR_IN)*player.height
                folded,behind=forearm_bar(player,side,shoulder,at_bar,trunk) if folds or hand.bar>.005 else (None,True)
                # Where the forearm no longer gets to it, the hand goes out to it instead.
                fore=build(player.height,player.mass,limb_sizes(player))['fore'][0]
                folds=folds and folded is not None and (behind or bar_gap(*folded,trunk,fore)<TOUCH)
                left,rate=_settle(hand.bar-folds,hand.bar_rate,dt)
                hand=replace(hand,bar=clamp(folds+left,0.,1.),bar_rate=rate,folded=folded and tuple(
                    # It slides along what it bars no faster than an arm moves.
                    towards(was,_in_frame(player.facing,tuple(g-p for g,p in zip(at,(*player.position,0.)))),ARM_SPEED*dt)
                    for at,was in zip(folded,hand.folded or (None,None))))
                if hand.folded is None: hand=replace(hand,bar=0.,bar_rate=0.)
                barred=hand.bar>.5
                rests=barred and bar_gap(elbow,wrist,trunk,fore)<TOUCH
                if barred and not rests: hand=replace(hand,held=None,force=0.)
                # Its feet go where the push it means can come from, already
                # as it reaches: they give no more until they are there.
                gap=[s-c for s,c in zip(player.position,other.position)]; apart=math.hypot(*gap)
                if apart and apart-skin<full+palm:
                    ready[key]=tuple(math.copysign(ARM_EFFORT*player.bracing*min(1.,abs(want.push)),want.push)*v/apart for v in gap)
                if hand.held is None:
                    out=tuple(s-c for s,c in zip(shoulder,spot)); size=math.hypot(*out)
                    # The arm goes out for a body about to come within its reach.
                    coming=sum((v-u)*o for u,v,o in zip(player.state[2:],other.state[2:],out))/size
                    if size-skin<full+palm+max(0.,coming)*READY: goal=tuple(c+skin*o/size for c,o in zip(spot,out))
                    # Met by the body on its way, a hand not too far round it is on it too.
                    lands=tuple(w-c for w,c in zip(wrist,nearest_part(zone,wrist).centre)); far=math.hypot(*lands)
                    if goal and (rests if barred else math.dist(wrist,goal)<=TOUCH or far<=skin and sum(l*o for l,o in zip(lands,out))>SLIP*far*size):
                        hand=replace(hand,held=_in_frame(other.facing,tuple(g-c for g,c in zip(goal,zone.centre))),since=time,force=0.,pushed=0.,pulled=0.)
                if hand.held is not None:
                    if barred:
                        # The forearm rolls round what it bars: it presses where that is nearest.
                        spot,skin=at_bar,block.radius+palm; out=tuple(s-c for s,c in zip(low,spot)); size=math.hypot(*out)
                        hand=replace(hand,held=_in_frame(other.facing,tuple(c+skin*o/size-z for c,o,z in zip(spot,out,zone.centre))))
                    goal=tuple(c+n for c,n in zip(zone.centre,_from_frame(other.facing,hand.held)))
                    normal=tuple(g-c for g,c in zip(goal,nearest_part(zone,goal).centre))
                    line=tuple(g-s for g,s in zip(goal,shoulder)); length=math.hypot(*line)
                    line=tuple(v/length for v in line) if not barred else tuple(-n/math.hypot(*normal) for n in normal)
                    parting=sum((v-u)*n for u,v,n in zip(player.state[2:],other.state[2:],line))
                    if want.push>=0:
                        meant=want.push*ARM_PUSH*min(1.,max(0.,(full-length)/(.05*player.height)))
                        meant*=min(YIELDING,max(0.,1-parting/ARM_SPEED))
                    else:
                        meant=want.push*ARM_PULL*min(1.,max(0.,(length-.4*full)/(.05*player.height)))
                        meant*=min(YIELDING,max(0.,1+parting/ARM_SPEED))
                    meant*=able
                    away=tuple(-math.copysign(v,want.push*v) for v in line[:2]); flat=math.hypot(*away)
                    away=tuple(v/flat for v in away) if flat else (0.,0.)
                    if player.gait is not None and (player.gait.left.lift is None or player.gait.right.lift is None):
                        holds=GRAVITY*min(player.grip,footing(player.gait,away,player.position,player.facing,player.height,player.offset))
                        # Moving into the push, its own momentum gives some of it too.
                        if want.push>0: holds+=max(0.,-parting)/READY
                        holds*=player.mass/using
                        meant=max(-holds,min(holds,meant))
                    force=hand.force+(meant-hand.force)*min(1.,FORCE_RATE*dt)
                    taut=LIMB_STIFFNESS*(length-full) if want.grip and length>full else 0.
                    force=min(force,-taut) if taut else force
                    square=-sum(l*n for l,n in zip(line,normal))/skin
                    if force<-want.grip*HAND_GRIP*able or not want.grip and (length>full or square<SLIP):
                        hand=replace(hand,held=None,force=0.)     # torn loose, or slid off
                    else:
                        impulse=tuple(force*dt*n for n in line[:2]); given=math.hypot(*impulse)
                        hand=replace(hand,force=force,pushed=hand.pushed+(given if force>0 else 0.),pulled=hand.pulled+(given if force<0 else 0.))
                        pushes.append((key,want.player,impulse,goal))
            else: hand=replace(hand,held=None,force=0.)
            if goal and not (hand.bar and folds):
                # No arm goes far round behind: there it stops short, and lets go.
                turn=player.facing+(trunk_turn(player.gait) if player.gait is not None else 0.)
                to=_in_frame(turn,tuple(g-s for g,s in zip(goal,shoulder))); least=in_front(to,side)
                if math.dist(to,least)>1e-9:
                    goal=tuple(s+v for s,v in zip(shoulder,_from_frame(turn,least)))
                    hand=replace(hand,held=None,force=0.)
            aim=1. if goal else 0.
            left,rate=_settle(hand.share-aim,hand.rate,dt)
            hand=replace(hand,share=aim+left,rate=rate)
            if goal:
                # Folding, the hand goes to where the bar has it, not into the gap that closes.
                goal=hand.folded[1] if hand.bar and folds else _in_frame(player.facing,tuple(g-p for g,p in zip(goal,(*player.position,0.))))
                if (hand.held is None or .005<hand.bar<.995) and hand.share>.1:
                    # A hand moves no faster than its arm to a new place.
                    goal=towards(hand.goal,goal,ARM_SPEED*dt)
                hand=replace(hand,goal=goal)
            new.append(None if not goal and hand.share<.005 else hand)
        hands[key]=tuple(new)
    return hands,pushes,ready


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


def body_challenges(before,start,end,limits,ball_position):
    """Bodies and legs that come together during this tick, as evidence for
    the referee in the shape of ``challenge_contact``. The one who brings the
    most speed into it is the ``player``, unless the other had only just
    stepped into the way (``moved_in``), too late to be avoided."""
    if not CONNECTED_LEG_GEOMETRY or end<=start: return ()
    found=[]
    before={key:with_gait(key,player,start) for key,player in before.items()}
    after={key:player.advance(start,end,**limits) for key,player in before.items()}
    for a,b in combinations(after,2):
        pair={a:after[a],b:after[b]}
        if math.dist(pair[a].position,pair[b].position)>pair[a].height+pair[b].height: continue
        zones={key:body_zones(key,player,end) for key,player in pair.items()}
        was={key:body_zones(key,before[key],start) for key in pair}
        moves=moving([*was[a],*was[b]],[*zones[a],*zones[b]],end-start)
        parts={key:body_parts(player,zones[key]) for key,player in pair.items()}
        def record(mover,other,normal,position,zone,moved_in,speed=None,since=start):
            # ``normal`` points from the other body to the mover.
            own=max(0.,-sum(v*n for v,n in zip(pair[mover].state[2:],normal)))
            player,victim=(other,mover) if moved_in else (mover,other)
            found.append(dict(kind='challenge_contact',time=end,player=player,victim=victim,zone=zone,technique='shoulder' if zone=='body' else 'leg',
                              relative_speed=math.dist(pair[a].state[2:],pair[b].state[2:]),closing_speed=own if speed is None else speed,
                              position=position,normal=(*normal,0.),swing_start=since,moved_in=moved_in,ball_position=ball_position,
                              lateral=abs(math.sin(math.atan2(normal[1],normal[0])-pair[other].facing))))
        for key,other in ((a,b),(b,a)):
            leg=caught_leg(pair[key],parts[key][1],pair[other],parts[other][1],end,moves) if pair[other].dive is None else None
            if leg is None: continue
            side,normal,_,swing,_,block,where=leg
            if not leg_swings(pair[key],side,end): continue     # told from the leg that kicked it
            command=pair[key].control
            acts=isinstance(command,FootControl) and command.ready_at<=end<command.end_at and command.sweep.zone==side+'_foot'
            landed=getattr(pair[other].gait,block.split('_')[0]).landed
            record(key,other,normal,where,block,not acts and landed is not None and end-landed<READY,
                   *((swing,command.ready_at) if acts else ()))
        touch=pressing(parts[a][0],parts[b][0])
        if touch and not pressing(body_parts(before[a],was[a])[0],body_parts(before[b],was[b])[0]):
            normal=touch[1]; size=math.hypot(*normal)
            if not size: continue
            normal=tuple(n/size for n in normal)
            mover,other,normal=((a,b,normal) if -sum(v*n for v,n in zip(pair[a].state[2:],normal))>=sum(v*n for v,n in zip(pair[b].state[2:],normal))
                                else (b,a,tuple(-n for n in normal)))
            (vx,vy),gap=pair[mover].state[2:],tuple(p-q for p,q in zip(pair[other].position,pair[mover].position))
            speed=math.hypot(vx,vy)
            # How far off the mover's path the other was a reaction ago.
            off=abs(sum((g-v*READY)*c for g,v,c in zip(gap,pair[other].state[2:],(-vy,vx))))/speed if speed else 0.
            record(mover,other,normal,touch[2],'body',off>math.hypot(*gap))
    return tuple(found)


def give_way(players,near,zones,time,dt):
    """Each player's arms, fallen legs and swinging feet moved out of the
    bodies in ``near`` (key: who is close): a limb is far lighter than the
    body it meets, so it is the limb that goes round. Of two limbs, both do."""
    out={}
    for key,player in players.items():
        if not near.get(key) and not any(player.aside): continue
        fallen=player.dive is not None and player.dive.fall
        def local(v):
            return _in_frame(player.facing,player.dive.rotate(v,time,True) if fallen else
                             slide_turn(player.dive,v,time,True) if player.dive is not None else v)
        aside,gait=[],player.gait
        acts=player.control if player.control is not None and player.control.ready_at<=time<player.control.end_at else None
        for n,(side,limb) in enumerate((s,l) for l in ('arm','leg') for s in ('left','right')):
            given=player.aside[n]
            moved=[v*math.exp(-dt/GIVE_BACK) for v in given] if given else [0.,0.,0.]
            swings=limb=='leg' and player.dive is None and player.jump is None and gait is not None and getattr(gait,side).lift is not None and acts is None
            hand=player.hands[n] if limb=='arm' else None
            if near.get(key) and (limb=='arm' and not (acts and acts.sweep.zone.endswith('_hand')) and not (hand and hand.held) or limb=='leg' and (fallen or swings)):
                parts=[z for z in zones(key) if z.zone in ((side+'_arm',side+'_hand') if limb=='arm' else (side+'_thigh',side+'_shin',side+'_foot'))]
                # Layout order: from the joint out, but the foot first.
                parts=sorted(parts,key=lambda z:('_thigh','_arm','_shin','_hand','_foot').index(z.zone[len(side):]))
                root,end=on_bone(parts[0],1.),parts[-1].centre
                length=math.dist(root,end) or 1.
                worst=None
                for rival in near[key]:
                    for block in in_reach(parts,zones(rival)):
                        for z in parts:
                            # A hand lands on the body it goes for.
                            if hand and rival==hand.player and z.zone.endswith('_hand') and block.zone in ('torso','chest'): continue
                            for s,t,between,apart,_ in meeting(z,block,-BRUSH):
                                # Next to its joint it can't go round: there the body gives.
                                if math.dist(root,on_bone(z,s))<.35*length: continue
                                deep=thick(z,s)+thick(block,t)-apart-BRUSH
                                if block.zone.endswith(('_arm','_hand')): deep/=2
                                if deep>(worst[0] if worst else 0.): worst=deep,on_bone(z,s),between,apart
                if worst:
                    deep,where,between,apart=worst
                    # Pushed in the middle, its end goes further.
                    push=min(GIVE_SPEED*dt,GIVES*deep/min(1.,math.dist(root,where)/length))/apart
                    v=[push*a for a in between]
                    if fallen: v[2]=max(0.,v[2])        # the turf is there
                    if swings:
                        foot=getattr(gait,side)
                        gait=replace(gait,**{side:replace(foot,astray=tuple(a+b for a,b in zip(foot.astray,v)))})
                    else:
                        moved=[a+b for a,b in zip(moved,local(v))]
                        most=GIVE_MOST*player.height/(math.hypot(*moved) or 1.)
                        if most<1.: moved=[most*a for a in moved]
            aside.append(tuple(moved) if math.hypot(*moved)>1e-3 else None)
        out[key]=replace(player,aside=tuple(aside),gait=gait)
        # A body that comes down over one on the ground lies on it, and that
        # one waits for it to be off. With no foot down it goes over it.
        lifted=0.
        for rival in near.get(key,()):
            under=players[rival].dive
            if under is None or not under.fall: continue
            if fallen and (under.launched_at,str(rival))>(player.dive.launched_at,str(key)):
                if under.over>CAUGHT and time<player.dive.rising_at:
                    out[key]=replace(out[key],dive=replace(player.dive,recovery=player.dive.recovery+dt))
                continue
            for z in zones(key):
                if z.zone not in ('torso','chest'): continue        # its limbs go round
                for block in body_parts(players[rival],zones(rival))[0]:
                    for s,t,between,apart,_ in meeting(z,block,-BRUSH): lifted=max(lifted,(thick(z,s)+thick(block,t)-apart-BRUSH)*between[2]/apart)
        if fallen and (lifted or player.dive.over):
            rate=0. if lifted else player.dive.over_rate-GRAVITY*dt
            out[key]=replace(out[key],dive=replace(out[key].dive,over=max(0.,player.dive.over+GIVES*lifted+rate*dt),over_rate=rate))
        elif lifted>CAUGHT and player.dive is None and player.jump is None and gait is not None and None not in (gait.left.lift,gait.right.lift):
            out[key]=out[key]._fall(player.state[2:],time)
    return out


def hurts_like(speed,one,other):
    """The speed (m/s) at which two bodies as firm as most would press as hard
    as these two spots (N/m) do at ``speed``: the push grows with the speed
    and the root of how hard both are."""
    return speed*math.sqrt(one*other/(one+other)/CONTACT_STIFFNESS)


# Below this no two spots hurt: the hardest two press as HURTFUL's slowest at it.
HURTS_AT_LEAST=HURTFUL[0]/hurts_like(1.,BONE,BONE)
HOP_SIGHT=9.   # m; no hop starts further off than this


# A push on a twisted trunk meets one shoulder first, some .15 m from the spine.
# Where that turns it back by as much as the waist can hold (N m, estimate) ribs,
# head and arms (.3 kg m^2) go all the way square, by less one part of it, no
# faster than this (s): 3 kN there does 20 degrees in .02.
TWIST_HOLDS,TWIST_GIVES=150.,.02


def press_players(players, time, dt, before, limits, ball=None):
    """Bodies touching at ``time`` push each other apart for ``dt``, equally
    and oppositely; how far each one gives way follows from its mass, its
    push on the turf and its balance. ``before`` is where they were a tick
    ago, ``ball`` where the ball is."""
    bodies,posed,pushes,caught,awaited,noticed,near,bent,turned={},{},{},{},{},{},{},{},{}
    def zones(key):
        # What bends out of the way is part of how deep the two are pressed.
        if key not in posed: posed[key]=body_zones(key,replace(players[key],bent=None),time)
        return posed[key]
    def body(key):
        if key not in bodies: bodies[key]=body_parts(players[key],zones(key))
        return bodies[key]
    hard={}
    def firm(key):
        if key not in hard: hard[key]=firmness(zones(key),players[key].height,*fronts(players[key]))
        return hard[key]
    moves={}
    def motion(zone,s=0.):
        # The surface's own velocity: body, stride and foot action together.
        key=zone.player
        if key not in moves: moves[key]=moving(body_zones(key,replace(before[key],bent=None),time-dt),zones(key),dt)
        return moves[key](zone,s)
    def feel(key,part,speed):
        # Of two knocks the harder is the one it holds.
        hard=clamp((speed-HURTFUL[0])/(HURTFUL[1]-HURTFUL[0]),0.,1.); was=players[key].hurt
        if hard and (was is None or time-was[2]>HURTS or hard>was[1]): players[key]=replace(players[key],hurt=(part,hard,time))
    # Each as its pose weighs up now: what the pushes on it turn and tip.
    players={key:player.weighed(zones(key)) if CONNECTED_LEG_GEOMETRY and player.gait is not None and player.dive is None else player for key,player in players.items()}
    for key,player in players.items():
        dive,was=player.dive,before[key]
        # Falling with no foot down, it has nothing to swing its limbs against but itself.
        if CONNECTED_LEG_GEOMETRY and dive is not None and dive.feet and was.dive is not None and time<dive.landing_at and all(swings for _,swings in dive.feet):
            pose,turn=body_zones(key,was,time-dt,turned=False),0.
            for _ in range(3):      # hands and feet on their way somewhere move on it again as it turns
                facing=player.facing+turn
                turn=swung(pose,body_zones(key,replace(player,facing=facing),time,turned=False),player.height,facing-was.facing)
            players[key]=replace(player,facing=math.remainder(player.facing+turn,math.tau))
    def reach(player):
        return player.height*(1.1 if player.dive is not None else .5)
    for (a,first),(b,second) in combinations(players.items(),2):
        for key,one,rival,other in ((a,first,b,second),(b,second,a,first)):
            if one.sees(other): noticed[key,rival]=True
            thought=one.pictures(rival,other,time)
            push=thought and one.foresees(thought,one.sure_of(rival,time))
            if push is not None and math.hypot(*push)>math.hypot(*awaited.get(key,(0.,0.))): awaited[key]=push
            if other.dive is not None and other.dive.launched_at<=time and one.dive is None and math.dist(one.position,other.position)<HOP_SIGHT:
                # One on the ground in its way it goes round or over, if it saw them in time.
                seen=next((since for k,since,last,_ in one.aware if k==rival and time-last<.1),None)
                clear=None if seen is None else one.avoids(other,lambda ahead: [(on_bone(z,s),thick(z,s)) for z in body_zones(rival,players[rival],time+ahead) for s in ((0.,) if z.axis is None else (-1.,-.5,0.,.5,1.))],max(seen,other.dive.launched_at),time,limits)
                if clear is not None: players[key]=clear
        first,second=players[a],players[b]
        if math.dist(first.position,second.position)>reach(first)+reach(second): continue
        near.setdefault(a,[]).append(b); near.setdefault(b,[]).append(a)
        (firm_a,limbs_a),(firm_b,limbs_b)=body(a),body(b)
        driven=bend(zones(a),zones(b))
        if driven:
            for key,sign in ((a,1),(b,-1)): bent[key]=tuple(w+sign*v for w,v in zip(bent.get(key,(0.,0.)),driven))
        closing=tuple(v-u for u,v in zip(first.state[2:],second.state[2:]))
        for key,limbs,other,blocks in ((a,limbs_a,b,firm_b+limbs_b),(b,limbs_b,a,firm_a+limbs_a)):
            # A body on the ground can take both legs at once, a leg only one.
            for own in (limbs,) if players[other].dive is None else ([z for z in limbs if z.zone.startswith(side)] for side in ('left','right')):
                leg=caught_leg(players[key],own,players[other],blocks,time,motion) if key not in caught or players[other].dive is not None else None
                if leg is None: continue
                side,normal,height,speed,swept,*_=leg
                command=players[key].control
                if getattr(command,'ready_at',time+1)<=time<command.end_at and command.sweep.zone==side+'_foot':
                    # The action goes no further: the foot is drawn back the way it came.
                    gone=time-command.ready_at
                    if 2*gone<command.sweep.duration:
                        players={**players,key:replace(players[key],control=replace(command,ready_at=command.ready_at-(command.sweep.duration-2*gone)))}
                    continue
                caught.setdefault(key,[]).append((side,normal,swept))
                if players[other].dive is not None: feel(key,side+'_shin',speed)
                foot=getattr(players[key].gait,side); planted=foot.lift is None
                if players[other].dive is not None and foot.caught is None:
                    # A planted leg is swept along by the body that hits it; a
                    # swinging one stops, and its hip takes the jolt.
                    if planted: speed=sum((v-u)*n for u,v,n in zip(players[key].state[2:],players[other].state[2:],normal))
                    impulse=tuple(SWEPT_MASS*players[key].mass*speed*n for n in normal)
                    out=(-1 if side=='left' else 1)*HIP_JOINT*players[key].height*(not planted)
                    right=body_frame(players[key].facing)[1]
                    pushes.setdefault(key,[]).append((impulse,height,out*(right[0]*impulse[1]-right[1]*impulse[0])))
                    pushes.setdefault(other,[]).append((tuple(-i for i in impulse),height,0.))
        legs=[[z for z in limbs if z.zone.endswith(('_foot','_shin','_thigh'))] for limbs in (limbs_a,limbs_b)]
        upper=[[z for z in limbs if z not in own] for limbs,own in zip((limbs_a,limbs_b),legs)]
        held=[]
        bare={id(z) for zones in upper for z in zones}      # heads, arms and hands
        wet=(first.wet+second.wet)/2
        for stiffness,one,other in ((CONTACT_STIFFNESS,firm_a,firm_b),(LIMB_STIFFNESS,limbs_a,firm_b+upper[1]),(LIMB_STIFFNESS,firm_a,limbs_b),
                                    (LIMB_STIFFNESS,upper[0],legs[1]),(LIMB_STIFFNESS,*legs)):
            touch=pressing(one,other,motion if one is legs[0] else None,bare)
            if touch is None: continue
            if one is legs[0] and any(p.dive is not None and p.dive.lead and p.dive.trail!='fold' for p in (first,second)):
                # Straight locked legs do not give: the whole body is behind them.
                stiffness=CONTACT_STIFFNESS
            depth,normal,(*point,height),met,skin,(part,s,rival,t)=touch
            noticed[a,b]=noticed[b,a]=True
            # How far the push passes to the left of each body's long axis.
            arms=[(point[0]-p.middle[0])*normal[1]-(point[1]-p.middle[1])*normal[0] for p in (first,second)]
            # Legs swing far faster than the bodies they belong to.
            speed=met if one is legs[0] else sum(v*n for v,n in zip(closing,normal))+second.spin*arms[1]-first.spin*arms[0]
            # An arm, head or leg strikes as fast as it is itself swung.
            strikes=speed if one is firm_a and other is firm_b else max(speed,sum((v-u)*n for u,v,n in zip(motion(part,s),motion(rival,t),normal)))
            if strikes>HURTS_AT_LEAST:
                # A sharp elbow or a head hurts where a shoulder would not.
                mine,yours=on_bone(part,s),on_bone(rival,t)
                hurts=hurts_like(strikes,firm(a)(part,yours),firm(b)(rival,mine))
                feel(a,part.zone,hurts); feel(b,rival.zone,hurts)
            force=stiffness*max(0.,depth+CONTACT_DAMPING/CONTACT_STIFFNESS*speed*min(1.,depth/SETTLED_DEPTH))
            impulse=tuple(force*n*dt for n in normal)
            if one is firm_a and other is firm_b: turned[a],turned[b]=force*arms[0],-force*arms[1]
            pushes.setdefault(a,[]).append((impulse,height,force*dt*arms[0]))
            pushes.setdefault(b,[]).append((tuple(-i for i in impulse),height,-force*dt*arms[1]))
            if one is not legs[0]:
                rough=sum(share*(dry+(soaked-dry)*wet) for share,(dry,soaked) in ((skin,SKIN_GRIP),(1-skin,CLOTH_GRIP)))
                held.append((force*dt,normal,point,height,rough))
        total=sum(i for i,*_ in held)
        turns=[math.remainder(p.facing-before[key].facing,math.tau)/dt for key,p in ((a,first),(b,second))]
        for pressed,normal,point,height,rough in held if total else ():
            # Friction, no more than would stop the two sliding past each other.
            flat=math.hypot(*normal)
            if not flat: continue
            nx,ny=(n/flat for n in normal)
            out=[(point[0]-p.middle[0])*nx+(point[1]-p.middle[1])*ny for p in (first,second)]
            slip=closing[1]*nx-closing[0]*ny+turns[1]*out[1]-turns[0]*out[0]
            gives=sum((1+o*o/p.turn_inertia)/p.mass for o,p in zip(out,(first,second)))
            grip=math.copysign(min(rough*pressed,abs(slip)/gives*pressed/total),slip)
            impulse=(-ny*grip,nx*grip)
            pushes[a].append((impulse,height,grip*out[0]))
            pushes[b].append((tuple(-i for i in impulse),height,-grip*out[1]))
    hands,given,ready=use_arms(players,time,dt,zones)
    awaited={**awaited,**ready}
    for key,other,impulse,at in given:
        noticed[key,other]=noticed[other,key]=True
        for one,sign in ((other,1),(key,-1)):
            i=tuple(sign*v for v in impulse); p=players[one].middle
            pushes.setdefault(one,[]).append((i,at[2],(at[0]-p[0])*i[1]-(at[1]-p[1])*i[0]))
    players={key:replace(player,hands=hands[key]) if key in hands else player for key,player in players.items()}
    for key,player in players.items():
        waist,hips=turns_to_bar(player,players)
        if player.gait is not None and (waist or hips or player.side_on or player.gait.guard):
            left,rate=_settle(player.gait.guard-waist,player.gait.guard_rate,dt,3.89/SIDE_ON_TIME)
            players[key]=replace(player,side_on=hips,gait=replace(player.gait,guard=0. if not waist and abs(left)<1e-4 else waist+left,guard_rate=rate))
    players.update(give_way(players,near,zones,time,dt))
    for key,player in players.items():
        if key in bent or player.bent: players[key]=replace(player,bent=bent.get(key))
    for key,rival in noticed:
        # Looked at again often enough to stay in mind.
        if not any(k==rival and time-last<.1 for k,_,last,_ in players[key].aware): players[key]=players[key].notices(rival,time,players[rival].state)
    for key,push in awaited.items():
        # Touched lightly, it still tenses for the hit it knows is coming.
        sway=players[key].sway
        if sway is not None and key not in ready and math.hypot(*push)>math.hypot(*sway[4:]): players[key]=replace(players[key],sway=(*sway[:4],*push))
    out={}
    for key,player in players.items():
        joints=zones(key); player=leans_in(key,player,players,time)
        if key in pushes or key in caught or player.sway is not None: player=replace(player.pushed(pushes.get(key,()),time,dt,caught.get(key,())),awaited=ready.get(key,(0.,0.)))
        elif key in awaited or any(player.awaited): player=replace(player,awaited=awaited.get(key,(0.,0.)))
        if key in turned or player.squared:
            against=-math.copysign(turned.get(key,0.),turned.get(key,0.)*shoulders_turn(player.gait,player.height,look_round(player)))
            gives=clamp(against/TWIST_HOLDS,0.,1.)-player.squared
            player=replace(player,squared=player.squared+clamp(gives,-dt/LEAN_TIME,dt/TWIST_GIVES))
        player=use_neck(player,time,dt,ball)
        out[key]=use_wrists(player,joints,time,dt,ball is not None and math.dist(ball[:2],player.position)<ON_BALL)
    return out


# The wrist and fingers (body.Wrist), beside how its style holds them:
# gripping a shirt (as hands grip hardest; O'Driscoll 1992) and behind a ball
# it stops, (back, to the thumb) degrees; how curled the fingers are pressing
# or landing; how low a stance is a braced one, of stature; and,
# within how many metres of the ball, how much more its habit shows: the loose
# go looser, the tight tighter (estimates).
GRIPS,STOPS=((math.radians(b),math.radians(t)) for b,t in ((35,-7),(30,0)))
CURL_FLAT,CURL_GRIP=.1,.95      # a fist round a handful of shirt
BRACED_LOW,ON_BALL,SHOWS=.05,1.5,.6


# A head turns critically damped (rad/s), but no faster than LOOK_FASTEST, 300 degrees
# a second, as in a hurried full turn (Khobkhun et al. 2023). Nobody looks at what is further
# round than eyes, neck and ribs go together (estimate).
LOOK_RATE,LOOK_FASTEST,LOOK_ROUND,LOOK_MOST=12.,math.radians(300),math.radians(130),NECK_EASY+SPINE_TWIST


def use_neck(player,time,dt,ball=None):
    """The player with its head turned further to what it looks at: the ball,
    or, with that behind it or itself going down, the way it is turning."""
    h=player.height; turn=math.remainder(player.gait.aim-player.facing,math.tau) if player.gait is not None and player.gait.aim is not None else 0.; down=0.
    _,pitch,*rates=player.gaze or (player.facing,0.,0.,0.)
    if ball is not None and player.dive is None:
        x,y=(b-p for b,p in zip(ball,player.position)); far=math.hypot(x,y)
        round_=math.remainder(math.atan2(y,x)-player.facing,math.tau)
        if far>.1 and abs(round_)<LOOK_ROUND: turn=math.copysign(max(0.,abs(round_)-EYES),round_)
        drop=math.atan2(.94*h-(*ball,BALL_RADIUS)[2],max(far,.1))
        down=clamp(math.copysign(max(0.,abs(drop)-EYES),drop),*NECK_LOOKS)*(abs(round_)<LOOK_ROUND)
    # From side to side it goes round by the front, and it stays where it looks as the body turns under it.
    turn=clamp(turn,-LOOK_MOST,LOOK_MOST)
    # Far off, it heads for a point as far ahead as gives it its top speed.
    far=2*LOOK_FASTEST/LOOK_RATE; now=look_round(player); turn=clamp(turn,now-far,now+far)
    (off,rates[0]),(over,rates[1])=(_settle(a,r,dt,LOOK_RATE) for a,r in ((now-turn,rates[0]),(pitch-down,rates[1])))
    return replace(player,gaze=(player.facing+turn+off,down+over,*rates))


def look_round(player):
    """How far to the left of its heading its head is turned, as far as its
    neck and ribs let it."""
    return 0. if player.gaze is None else clamp(math.remainder(player.gaze[0]-player.facing,math.tau),-LOOK_MOST,LOOK_MOST)


def fronts(player):
    """Which way its body and its face are to the front."""
    return body_frame(player.facing)[0],body_frame(player.facing+look_round(player))[0]


def use_wrists(player,zones,time,dt,on_ball=False):
    """The player with both its wrists a tick later: loose when its hands do
    nothing, locked as they press, grip, land or stop a ball, and as it braces
    for a hit, shields or fights for its balance."""
    forward,_,_=body_frame(player.facing); up=(0.,0.,1.); down=(0.,0.,-1.)
    dive,command,gait=player.dive,player.control,player.gait
    style=gait.style if gait is not None else STYLE; moves=min(1.,math.hypot(*player.state[2:])/3.)
    tone=clamp(style.hand_tone+on_ball*SHOWS*(style.hand_tone-STYLE.hand_tone),0.,1.)
    # Nobody holds a hand still: each drifts over seconds, in its own time.
    def drifts(n): return sum(math.sin(w*time+1e3*style.hand_brace*(n+1)) for w in (1.1,2.3))/2*style.hand_wander
    braced=max(min(1.,getattr(player.pose,'low',0.)/(BRACED_LOW*player.height)),
               min(1.,2*math.hypot(*player.awaited)/player.bracing),
               min(1.,player.imbalance),min(1.,math.hypot(*gait.thrown)) if gait is not None else 0.)
    # Those who make fists as they brace open their hands less for all else.
    opens=clamp(1.4-.9*style.hand_brace,.5,1.)
    wrists=[]
    for n,(side,wrist,hand,want) in enumerate(zip(('left','right'),player.wrists,player.hands,player.arms)):
        rests=(style.hand_back+2*drifts(n+2),drifts(n+4))
        joints=arm_joints(zones,side); along=tuple(b-a for a,b in zip(*joints[1:]))
        does,twist,bend,curl,spread=0.,0.,rests,CURL_FLAT,.8
        if dive is not None and (dive.fall or dive.lead and dive.trail=='fold' and side!=dive.lead):
            does=dive.saves(time) if dive.fall else dive.laid_out(time)
            twist,bend=lay_hand(joints,side,forward,down,(*dive.direction,0.) if dive.fall else forward)
        elif isinstance(command,FootControl) and command.sweep.zone.endswith('_hand') and command.ready_at<=time<command.end_at:
            does=1.; twist,bend=lay_hand(joints,side,forward,along,up)[0],STOPS
        elif hand is not None:
            does=clamp(hand.share,0.,1.)
            twist,bend=lay_hand(joints,side,forward,(*along[:2],0.),up)
            if want is not None and hand.held is not None:
                # It shuts on what it grabs, as hard as it means to hold it; a
                # flat hand spreads the wider the less it pushes.
                grip=max(want.grip,float(hand.force<0))
                if grip: bend,curl,spread=GRIPS,CURL_FLAT+(CURL_GRIP-CURL_FLAT)*min(1.,.5+grip/2),0.
                else: spread=1-.7*clamp(want.push,0.,1.)
            else: spread=1.     # open wide, to take hold or to keep another off
            if hand.bar:        # Barring with the forearm, the hand is as it braces.
                twist,curl,spread=twist*(1-hand.bar),curl+hand.bar*(style.hand_brace-curl),spread*(1-hand.bar)
                bend=tuple(b+hand.bar*(r-b) for b,r in zip(bend,rests))
        rest=clamp(style.hand_curl+braced*(style.hand_brace-style.hand_curl)+(.5-n)*style.hand_uneven+drifts(n),0.,1.); turn=moves*style.hand_turn
        wrists.append(move_wrist(wrist,joints,side,player.height,forward,
                                 (turn+does*(twist-turn),tuple(r+does*(b-r) for r,b in zip(rests,bend)),rest+does*(curl-rest),max(does,braced,tone*moves),
                                  opens*(does*spread+(1-does)*braced*(1-style.hand_brace))),dt))
    return replace(player,wrists=tuple(wrists))


def advance_tick(ball, players, *, limits, contacts=(), body_contacts=False, exclude=(), exclude_zones=(), time_origin=0., cull=True, **ball_options):
    """Advance immutable snapshots to the same instant, including terminal contacts.

    Optional body sweeps use predicted endpoints on the same tick.
    Ball elapsed time is the authoritative clock.
    """
    start=ball.elapsed
    absolute_start=time_origin+start
    if CONNECTED_LEG_GEOMETRY:
        players={key:with_gait(key,player,absolute_start) for key,player in players.items()}
    if body_contacts:
        end=ball.ticks*PHYSICS_DT if ball.tick_fraction<1 else (ball.ticks+1)*PHYSICS_DT
        fixed=contacts
        available={k:v for k,v in players.items() if k not in exclude}
        cached={}
        def candidates(a,b):
            # Twice nominal stature conservatively encloses every legal limb,
            # lean and dive about the hip, including the zone radius.
            result=list(fixed)
            for key,player in available.items():
                margin=2*player.height+BALL_RADIUS+max((player.capacity or limits)['top'],math.hypot(*player.state[2:]))*(end-start)
                if cull and any(x<min(lo,hi)-margin or x>max(lo,hi)+margin
                                for x,lo,hi in zip(player.position,a,b)):
                    continue
                if key not in cached:
                    cached[key]=tuple(zone for zone in swept_bodies({key:player},absolute_start,time_origin+end,limits,time_origin=time_origin)
                                      if (zone.player,zone.zone) not in exclude_zones)
                result.extend(cached[key])
            return result
        contacts=candidates
    updated,events=step_ball_with_events(ball,players=contacts,**ball_options)
    end=updated.elapsed
    if end<start or end-start>PHYSICS_DT+1e-10:
        raise ValueError('Invalid shared physics interval')
    if body_contacts:
        for event in events:
            if event['kind']=='player_contact':
                companions=touching_companions(event,players,limits,time_origin)
                if companions: event['companions']=companions
    snapshots={key:player.advance(absolute_start,time_origin+end,**limits)
               for key,player in players.items()}
    if CONNECTED_LEG_GEOMETRY and body_contacts and end>start:
        snapshots=press_players(snapshots,time_origin+end,end-start,players,limits,updated.position)
    return updated,snapshots,events

def _upright_body_zones(key, player, time, *, include_control=True):
    stride=1-(player.dive.laid_out(time) if player.dive else 0.)
    z,vz=player.jump.sample(time) if player.jump else (0.,0.)
    if CONNECTED_LEG_GEOMETRY:
        # Boots lift the standing body by their sole; the gait lowers it.
        z+=BOOT_SOLE
        if player.gait is not None:
            if player.gait.hop and len(player.gait.hop)>2: vz=player.gait.rise[1]
            # (easing out: a leg all but straight swings its foot centimetres for millimetres of hip.)
            z-=stride*stride*pelvis_drop(player.gait,player.position,player.stride_velocity,player.facing,player.height,time)
    pose=replace(player.pose,facing=player.facing) if player.pose else player.facing
    if CONNECTED_LEG_GEOMETRY and player.gait is not None:
        # The trunk leans with the gait's push, on top of any chosen lean.
        base=pose if isinstance(pose,BodyPose) else BodyPose(player.facing,(0.,0.),(.2,.25))
        pose=replace(base,lean=trunk_tilt(player.gait))
    if CONNECTED_LEG_GEOMETRY and isinstance(pose,BodyPose):
        pose=replace(pose,lean=bounded_lean(pose.lean))
    origin,velocity=(*player.position,z),(*player.state[2:],vz)
    command=player.control
    crouch=0.
    if include_control and isinstance(command,FootControl) and command.action in ('hand_save','tackle_contact') and command.ready_at<=time<command.end_at:
        fraction=(time-command.ready_at)/command.sweep.duration
        amount=1-abs(2*fraction-1)
        base=pose if isinstance(pose,BodyPose) else BodyPose(player.facing,(0.,0.),(.2,.25))
        combined=tuple(a+amount*b for a,b in zip(base.lean,command.lean))
        pose=replace(base,lean=bounded_lean(combined) if CONNECTED_LEG_GEOMETRY else combined)
        # A connected body crouches with its legs instead (Gait.posture).
        if player.gait is None or command.action=='hand_save': crouch=amount*command.crouch
    neutral=standing_contact_zones(key,origin,velocity,pose,player.height,crouch=crouch)
    if CONNECTED_LEG_GEOMETRY and player.gait is not None:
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
        leant=standing_contact_zones(key,origin,velocity,replace(base,lean=bounded_lean(combined) if CONNECTED_LEG_GEOMETRY else combined),player.height)
        return bend_spine(leant) if CONNECTED_LEG_GEOMETRY and player.gait is not None else leant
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



HIP_CENTRE=.55      # of stature: the point a dive turns about


# Sliding, the trunk lies back 30 degrees when the ball is close and 75 at full
# stretch (read off photos of slide tackles). The other leg is folded under with
# its knee bent about 100 degrees: its ankle is this far below, inside and
# behind the hip (stature). The wait is a stride, for the other leg to lead.
SLIDE_TRUNK,SLIDE_TUCK,SLIDE_WAIT=(30/90,75/90),(.30,.10,.03),.4
# A leg still pushing off behind stays further out and straighter, as far
# towards a hurdler's (photos) as the hip goes without its rotation.
SLIDE_HURDLE=(.36,-.02,.0)
# At full stretch it rolls this far onto the folded leg's side, that hand or
# forearm on the turf (photos); its hips lie this high (stature).
SLIDE_ROLL,SLIDE_HIP,SLIDE_HAND=math.radians(30),.085,.22
# The other arm is thrown out: this far to the side, ahead and up (photos).
SLIDE_ARM=(.24,.08,.06)
# Legs that go in apart start this wide (the hip's own limit) and close in
# this long; a lunge gets one ground contact's push out of the standing leg.
# A trailing foot this far behind the hips (stature) folds like a hurdler's.
HURDLE_FROM=(.1,.45)
# A hook goes there in two of these steps (s), this wide of the ball (m), foot
# turned by hip, shin and the roll of the body together; then draws in this
# far. The ball needs this much room ahead of the hips (stature), and the
# foot's middle stays this far to its player's side of the ball (m).
HOOK_PART,HOOK_WIDE,HOOK_TURN,HOOK_DRAW,HOOK_ROOM,HOOK_SIDE=20*PHYSICS_DT,.34,math.radians(85),.08,.15,.08
LEGS_APART,LEGS_CLOSE,LUNGE_PUSH=math.radians(40),.35,.15


# How a fallen body lies: (thigh, knee) bend of each leg, degrees, on its front,
# on its back and on its side, the leg it bends more first (on its side, the upper one).
LIES=dict(front=((4,12),(0,5)),back=((48,96),(20,45)),side=((55,85),(20,40)))
# Landing on its front the knees are still bent this much more; the shins, or
# on its back the legs, swing on as the body stops turning and drop at about
# the rate of a rod hinged there: 1.5g over its length (rad/s^2).
FALLEN_SHINS=(45,25)
SHIN_DROP,LEG_DROP=1.5*9.81/.5,1.5*9.81/.9
# The neck bends this far to keep the head off the turf, less at rest.
NECK=math.radians(40)
# Where a hand goes to break a fall, from its shoulder (stature): on along the
# fall, out to its own side, and out in front of the chest; no nearer to the
# shoulder than a well bent elbow has it.
SAVES,SAVES_CLEAR=(.07,.05,.10),.17
# Rolling too fast to put a hand down, from the first of these to the second
# (rad/s), it folds its arms to its chest: ahead of the shoulder and in.
TUCKS,TUCKED=(3.,9.),(.14,.05)
# (thigh, knee) bend of the leg it bends more, and the other, curled up.
CURLED=((115,130),(95,115))


# A hurt leg is drawn up this far (thigh, knee) for the hands to hold it (photos).
NURSED=(105,115)


def nursing(player,time):
    """How far (0-1) a fallen player's hands have gone to what hurts."""
    dive=player.dive
    return player.aches and ease(clamp((time-max(dive.settled_at,player.hurt[2]))/(ARM_SAVE*dive.slow),0.,1.))*(1-dive.up(time,0.,.3))


def lying_leg(player,side,time,both=False):
    """Where a fallen body's ankle lies from its hip joint, and ``both`` it
    and its knee: (ahead, up), m."""
    dive=player.dive; dx,dy=dive.direction
    forward,right,_=body_frame(player.facing)
    prone=(forward[0]*dx+forward[1]*dy)*math.cos(dive.tipped)
    sign=1. if side=='left' else -1.
    upper=(1+sign*(right[0]*dx+right[1]*dy)*math.cos(dive.tipped))/2      # 1: this leg's side is up
    more=(1+sign*dive.bent)/2
    def bends(kind,share): return [share*a+(1-share)*b for a,b in zip(*LIES[kind])]
    shares=max(0.,prone)**2,max(0.,-prone)**2,1-prone*prone
    thigh,knee=(math.radians(sum(w*b[i] for w,b in zip(shares,(bends('front',more),bends('back',more),bends('side',upper))))) for i in (0,1))
    t=max(0.,time-dive.landing_at); rate=2*TOPPLED/(dive.landing_at-dive.launched_at)
    bent=math.radians(more*FALLEN_SHINS[0]+(1-more)*FALLEN_SHINS[1])
    knee+=shares[0]*max(0.,bent+rate*t-SHIN_DROP/2*t*t)
    thigh+=shares[1]*max(0.,rate*t-LEG_DROP/2*t*t)
    if player.aches and player.hurt[0].startswith(side) and not player.hurt[0].endswith(('_arm','_hand')):
        # It draws the leg that hurts up to its hands.
        held=nursing(player,time)*(1-.5*shares[0])
        thigh,knee=(a+held*(math.radians(b)-a) for a,b in zip((thigh,knee),NURSED))
    curl=dive.curl*dive.loose(time)*(1-.5*shares[0])     # no further than the turf under it lets the knees
    thigh,knee=(a+curl*(math.radians(more*b+(1-more)*c)-a) for a,b,c in zip((thigh,knee),*CURLED))
    joint=player.height*THIGH*math.sin(thigh),-player.height*THIGH*math.cos(thigh)
    ankle=joint[0]+player.height*SHIN*math.sin(thigh-knee),joint[1]-player.height*SHIN*math.cos(thigh-knee)
    return (joint,ankle) if both else ankle


def fall_shift(player,time,zones):
    """How far a falling body's hips are above (below: negative) standing: its
    legs give way at a steady rate until trunk or hips meet the turf."""
    dive=player.dive; t=time-dive.launched_at; takes=dive.landing_at-dive.launched_at
    rests=max(radius-z for (_,_,z),radius in dive_points([z for z in (zones if any(z.zone=='neck' for z in zones) else bones(zones,player.height,player.mass,limb_sizes(player))) if z.zone in ('head','neck','torso','chest')],player,time))
    if dive.curl:
        # Curled up, it goes over on its knees and feet as well.
        hip=HIP_CENTRE*player.height
        legs=[dive.rotate((*(a*d for d in body_frame(player.facing)[0][:2]),b),time)[2] for side in ('left','right') for a,b in lying_leg(player,side,time,True)]
        rests+=dive.curl*dive.loose(time)*max(0.,.02*player.height-hip-min(legs)-rests)
    rise=player.gait.rise[1] if player.gait is not None and player.gait.rise is not None else 0.
    return max(rests,min(0.,rise*t-FALL_DROP*player.height*(t/takes)**2))*dive.hips(time)+dive.over


def fall_frame(player,time,shift):
    """A world point as it stands to the upright body before it is turned."""
    hip=(*player.position,HIP_CENTRE*player.height)
    def frame(point):
        return tuple(h+v for h,v in zip(hip,player.dive.rotate(tuple(p-h for p,h in zip(point,(*hip[:2],hip[2]+shift))),time,True)))
    return frame


def round_front(shoulder,one,other,share,forward):
    """The point ``share`` of the way from ``one`` to ``other`` for a hand that
    goes round in front of its shoulder: straight through it the elbow would flip over."""
    a,b=(tuple(p-s for p,s in zip(point,shoulder)) for point in (one,other))
    (near,far)=(max(1e-6,math.hypot(*v)) for v in (a,b))
    way=[(1-share)**2*u/near+2*share*(1-share)*f+share**2*v/far for u,f,v in zip(a,forward,b)]
    size=max(1e-6,math.hypot(*way))
    return tuple(s+(near+share*(far-near))*w/size for s,w in zip(shoulder,way))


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


def fall_arms(zones,player,time,frame,shift,wanted=False):
    """Each hand on its way to the turf, where its shoulder comes down, or
    with ``wanted`` (its shoulder, where it should be by now)."""
    dive=player.dive; h=player.height; hip=(*player.position,HIP_CENTRE*h)
    low=(*hip[:2],hip[2]+shift)
    tucks=max(dive.curl*dive.loose(time),ease(clamp((abs(player.spin)-TUCKS[0])/(TUCKS[1]-TUCKS[0]),0.,1.)))
    forward,right,_=body_frame(player.facing)
    out={}
    for side in ('left','right'):
        sign=-1. if side=='left' else 1.
        local=next(z.centre for z in zones if z.zone==side+'_arm')
        turned=lambda v: dive.rotate(v,time)
        shoulder=tuple(a+b for a,b in zip(low,turned(tuple(a-b for a,b in zip(local,hip)))))
        aside,front=turned(tuple(sign*r for r in right)),turned(forward)
        ahead,wide,chest=SAVES
        off=[h*(ahead*dive.direction[k]*math.cos(dive.tipped)*max(.3,.3-front[2])+wide*aside[k]+chest*front[k]) for k in (0,1)]
        far=math.hypot(*off)
        clear=math.sqrt(far*far+max(0.,(SAVES_CLEAR*h)**2-(shoulder[2]-WRIST_OFF*h)**2))/far
        point=[shoulder[k]+clear*off[k] for k in (0,1)]
        # The side that comes down first reaches first.
        late=.06*(1+aside[2])
        fold=[a+h*(TUCKED[0]*f-TUCKED[1]*sign*r) for a,f,r in zip(local,forward,right)]
        turf=frame((*point,WRIST_OFF*h))
        # The turf behind its back is out of reach of an arm it lies on: that one tucks in.
        behind=-sum((p-s)*(sign*r+.5*f) for p,s,r,f in zip(turf,local,right,forward))/max(1e-6,1.12*math.dist(turf,local))
        goal=round_front(local,turf,fold,max(tucks,ease(clamp((behind-.2)/.5,0.,1.))),forward)
        held=nursing(player,time)
        if held and not player.hurt[0].startswith((side+'_arm',side+'_hand')):
            # Both hands go to it, one above the other or one either side (a hurt arm holds nothing).
            sore=[z for z in zones if z.zone==player.hurt[0].replace('neck','head')]; z=sore[0 if side=='left' else -1]
            aim=[a-c+(len(sore)<2)*sign*.1*h*r for a,c,r in zip(local,z.centre,right)]; size=math.hypot(*aim)
            goal=round_front(local,goal,tuple(c+(z.radius+.03*h)*v/size for c,v in zip(z.centre,aim)),held,forward)
        if wanted: out[side]=local,goal; continue
        if dive.hands: goal=tuple(a+b for a,b in zip(local,_from_frame(player.facing,dive.hands[side=='right'])))
        out[side]=(goal,dive.saves(time,late))
    return out


def tucked_head(zones,player,time):
    """The head held off the turf by the neck as the body goes over."""
    dive=player.dive; h=player.height
    angle=NECK*math.sin(dive.angle(time)+dive.tipped)*dive.saves(time)*(1-.6*ease(clamp((time-dive.settled_at)/.4,0.,1.)))
    if not angle: return zones
    chest=[z.centre for z in zones if z.zone=='chest']; up=trunk_axis(zones)
    neck=tuple((a+b)/2+(SHOULDER+.01-.76)*h*u for a,b,u in zip(*chest,up))
    away=[-d-u*sum(-e*v for e,v in zip((*dive.direction,0.),up)) for d,u in zip((*dive.direction,0.),up)]
    size=math.hypot(*away); c,s=math.cos(angle),math.sin(angle)
    def bent(z):
        long=math.dist(z.centre,neck)
        return replace(z,centre=tuple(n+long*d for n,d in zip(neck,_unit(tuple(c*(p-n)/long+s*a/size for p,n,a in zip(z.centre,neck,away))))))
    return tuple(bent(z) if z.zone=='head' else z for z in zones)


def slide_turn(dive,vector,time,inverse=False):
    """Turn a trunk ``vector`` from the hip as a slide lays and rolls it."""
    low,high=SLIDE_TRUNK
    stretch=clamp((dive.recline-low)/(high-low),0.,1.) if dive.trail=='fold' else 0.
    roll=SLIDE_ROLL*stretch*dive.laid_out(time)*(-1 if inverse else 1)
    # Onto the side of the folded leg: its front turns that way.
    side=1 if dive.lead=='left' else -1
    dx,dy=dive.direction; across=(-side*dy,side*dx)
    c,s=math.cos(roll),math.sin(roll)
    def rolled(v):
        out=v[0]*across[0]+v[1]*across[1]
        change=out*(c-1)+v[2]*s
        return v[0]+change*across[0],v[1]+change*across[1],v[2]*c-out*s
    if inverse: return dive.rotate(rolled(vector),time,True,dive.recline)
    return rolled(dive.rotate(vector,time,share=dive.recline))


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
                           if CONNECTED_LEG_GEOMETRY else
                           standing_contact_zones(key,(*player.position,0.),(0.,0.,0.),
                                                  replace(player.pose,facing=player.facing) if player.pose else player.facing,player.height),player,time)
    ground=max(radius-point[2] for point,radius in points)
    if not dive.lead or ground>=0 or time>=dive.landing_at: return ground
    # In mid-stride, it drops to the turf first.
    t=time-dive.launched_at
    rise=player.gait.rise[1] if player.gait is not None and player.gait.rise is not None else 0.
    return max(ground,min(0.,ballistic_vertical(rise+dive.speed,t)[0]))


def dive_points(zones,player,time):
    hip=(*player.position,HIP_CENTRE*player.height)
    # A slide goes on seat and thigh: the trunk bends at the waist.
    def turned(zone,end):
        vector=tuple(a-b for a,b in zip(end,hip))
        if player.dive.lead and not zone.zone.endswith(('_foot','_shin','_thigh')): return slide_turn(player.dive,vector,time)
        return player.dive.rotate(vector,time)
    # A bone turns with its two ends, and lies on whichever is lower.
    return [(tuple(a+v for a,v in zip(hip,turned(zone,on_bone(zone,s)))),rests_at(zone,s)) for zone in zones for s in ((0.,) if zone.axis is None else (1.,-1.))]


def dive_zones(zones,player,time):
    dive=player.dive
    if dive is None or not dive.launched_at<=time<dive.ready_at: return zones
    points=dive_points(zones,player,time)
    shift=fall_shift(player,time,zones) if dive.fall else grounded_shift(zones[0].player,player,time,points if dive.lead else None)
    if CONNECTED_LEG_GEOMETRY:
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


def limb_sizes(player):
    return (STYLE if player.gait is None else player.gait.style).limbs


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


# Bodies already worked out for this instant: the ball's sweep, contact and
# posture each ask for the same one.
_posed={}


def body_zones(key,player,time,*,include_control=True,turned=True):
    command=player.control
    include_control=include_control and command is not None and command.ready_at<=time<command.end_at
    asked=key,time,include_control,turned,CONNECTED_LEG_GEOMETRY
    known=_posed.get(asked)
    if known is not None and (known[0] is player or known[0]==player): return known[1]
    if len(_posed)>=256: _posed.clear()
    zones=_body_zones(key,player,time,include_control=include_control,turned=turned)
    _posed[asked]=player,zones
    return zones


def _body_zones(key,player,time,*,include_control=True,turned=True,wanted=False):
    # A jump holds the body only while it is in the air; a gait carries that itself.
    if player.jump is not None and (CONNECTED_LEG_GEOMETRY and player.gait is not None or not player.airborne(time)): player=replace(player,jump=None)
    zones = _upright_body_zones(key,player,time,include_control=include_control)
    if CONNECTED_LEG_GEOMETRY:
        command=player.control
        neutral = (_upright_body_zones(key,player,time,include_control=False)
                   if include_control and command is not None and command.ready_at<=time<command.end_at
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
        if player.gait is not None:
            zones,yaws,pitches = gait_feet(zones,player,time,include_control,neutral)
        # Laid out, the turf is no longer under its soles.
        if player.dive is not None and player.dive.lead: ground-=player.dive.laid_out(time)*FOOT*player.height
        fallen=None
        if player.dive is not None and player.dive.fall and player.gait is not None:
            dive,over=player.dive,player.dive.angle(time)
            held=max(0.,1-5*dive.laid_out(time))
            fallen=over*sum(a*b for a,b in zip(forward,dive.direction)),held,dive.loose(time)
        tilt=current_pelvis(player.gait,math.hypot(*player.stride_velocity),player.height)[1] if player.gait is not None and player.dive is None else 0.
        for side in ("left", "right"):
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
    if CONNECTED_LEG_GEOMETRY: zones=bones(zones,player.height,player.mass,limb_sizes(player))
    def handed(zones):
        if not CONNECTED_LEG_GEOMETRY: return zones
        return with_hands(zones,player.height,body_frame(player.facing)[0],player.wrists)
    if not turned: return handed(zones)
    zones=dive_zones(zones,player,time)
    if player.bent:
        # Bent at the waist: hips stay, the belly goes half as far as the chest.
        zones=tuple(z if z.zone.endswith(('_foot','_shin','_thigh')) else
                    replace(z,centre=(*(c+b*(.5 if z.zone=='torso' else 1.) for c,b in zip(z.centre,player.bent)),z.centre[2])) for z in zones)
    return handed(zones)


def takeoff_jump(ground,now,at,rise,capacity,foot,limits,runup=True):
    """Take-off for an apex near ``at``, keeping to the ground plan's path.

    The air velocity aims at where the planned ground movement would be at
    ``at``; plan_takeoff decides how much of it the push can give.
    """
    if rise<=0: return None
    base,gain,_=TAKEOFF[foot]
    vertical=min(capacity*(base+(gain if runup else 0.)),math.sqrt(2*GRAVITY*rise))
    if ground.gait is not None:
        # The faster it runs, the less of a contact its leg has to throw it up in.
        from body import running_spring
        vertical=min(vertical,running_spring(math.hypot(*ground.advance(now,at,**limits).state[2:]),ground.height,ground.gait.style))
    start=at-vertical/GRAVITY
    if start<=now: return None
    launch,end=ground.advance(now,start,**limits),ground.advance(now,at,**limits)
    wanted=tuple((b-a)/(at-start) for a,b in zip(launch.position,end.position))
    if ground.gait is not None:
        # Its legs already carry it along as they push off.
        from body import spring_carry
        speed=math.hypot(*launch.state[2:]); rises=at-start
        wanted=tuple(v+(w-v)*rises/(rises+spring_carry(vertical,ground.height,speed,ground.gait.style)) for v,w in zip(launch.state[2:],wanted))
    planned=plan_takeoff(capacity,launch.state[2:],launch.facing,vertical,wanted,limits['top'],foot,runup)
    if planned is None: return None
    vertical,push=planned
    return Jump(start,vertical,.25,push)


def build_dive(key,player,launch,speed,direction,rotation_rate,recovery=.45):
    """Find first landing of the existing rotated body spheres, not a reach radius."""
    neutral=(body_zones(key,replace(player,dive=None),launch,include_control=False)
             if CONNECTED_LEG_GEOMETRY else
             standing_contact_zones(key,(*player.position,0.),(0.,0.,0.),
                                    replace(player.pose,facing=player.facing) if player.pose else player.facing,player.height))
    hip=(*player.position,HIP_CENTRE*player.height)
    relative=[(tuple(a-b for a,b in zip(on_bone(z,s),hip)),rests_at(z,s)) for z in neutral for s in ((0.,) if z.axis is None else (-1.,1.))]
    trial=Dive(launch,speed,direction,rotation_rate,launch+2*speed/GRAVITY+1.,recovery)
    def clearance(dt):
        displacement,_=trial.sample(launch+dt)
        return min(hip[2]+trial.rotate(p,launch+dt)[2]+displacement-radius for p,radius in relative)
    before=0.
    for tick in range(1,math.ceil((trial.landing_at-launch)/PHYSICS_DT)):
        at=tick*PHYSICS_DT
        if clearance(at)<=0:
            lo,hi=before,at
            for _ in range(24):
                mid=(lo+hi)/2
                if clearance(mid)>0: lo=mid
                else: hi=mid
            if hi<=1e-7: return None
            return replace(trial,landing_at=launch+hi)
        before=at
    return None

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


# A 0.1 mm release tolerance prevents grazing swept contacts from
# being rediscovered due to numerical interpolation error.
RELEASE_TOLERANCE=1e-4


def still_touching(ball, players, keys, time, limits):
    """The body zones of ``keys`` that touch the ball, by player: those the
    contact solver sweeps over the next tick, so a turning or swinging limb is
    judged by the surface velocity the solver would use."""
    return {key:[nearest_part(zone,ball.position) for zone in swept_bodies({key:players[key]},time,time+PHYSICS_DT,limits,time_origin=time)
                 if room(zone,ball.position)<=BALL_RADIUS+RELEASE_TOLERANCE] for key in keys if key in players}


def overlapping(ball, players, excluded, time, limits):
    """Players a caller excluded whole (a kicker at launch) whose bodies still overlap the ball."""
    return {key for key,zones in still_touching(ball,players,excluded,time,limits).items() if zones}


def still_struck(ball, players, struck, time, limits):
    """The body parts just hit that still overlap the ball: {(player, zone): when}.

    Skipping them suppresses numerical rediscovery of a contact already
    resolved. The player's other parts meet the ball as ever, and so does this
    one once it closes on the ball faster than the release tolerance per tick,
    but never at the very instant (trace time) it was resolved.
    """
    touching=still_touching(ball,players,{key for key,_ in struck},time,limits)
    kept={}
    for (key,part),at in struck.items():
        zones=[z for z in touching.get(key,()) if z.zone==part]
        if zones and (at==ball.elapsed or not any(closing_speed(ball,z)*PHYSICS_DT>RELEASE_TOLERANCE for z in zones)):
            kept[key,part]=at
    return kept


def consume_deliberate(event, players, consumed):
    """One deliberate impulse per limb command (measured contact ~10 ms).

    Later contacts from the same, already used command are passive collisions:
    the existing restitution and friction resolve them, and they carry no
    control label. This prevents repeated artificial control impulses. The
    command is identified by player, zone and start time, because the swept
    tick can label a contact after the command itself has expired.
    """
    if event.get('kind')!='player_contact' or event.get('action') is None: return event
    key=event['player']
    command=players[key].control if key in players else None
    identity=(event['zone'],command.ready_at if command is not None else None)
    used=consumed.get(key)
    if used is not None and (command is None or identity==used):
        return {k:v for k,v in event.items() if k not in ('action','control_quality')}
    consumed[key]=identity
    return event


def swept_bodies(players,start,end,limits,*,time_origin=0.):
    """Linear body-zone sweeps over one tick, including rotation and jump."""
    dt=end-start
    if dt<=0: return ()
    contacts=[]
    for key,player in players.items():
        cuts=[start,end]
        if player.dive:
            cuts.extend(t for t in (player.dive.launched_at,player.dive.landing_at,player.dive.ready_at) if start<t<end)
            if player.dive.ground_decel and start<player.dive.ready_at-player.dive.rising<end:
                cuts.append(player.dive.ready_at-player.dive.rising)
        command=player.control
        if command is not None:
            segments=2 if isinstance(command,BodyControl) else len(command.sweep.waypoints)+1
            cuts.extend(t for i in range(segments+1)
                        if start<(t:=command.ready_at+i*(command.end_at-command.ready_at)/segments)<end)
        cuts=sorted(set(cuts))
        current=player
        for lo,hi in zip(cuts,cuts[1:]):
            future=current.advance(lo,hi,**limits)
            # Cuts a rounding error apart are one moment: dividing by them gives no speed.
            if hi-lo<1e-9 or hi-time_origin<=lo-time_origin:
                current=future;continue
            active=command is not None and command.ready_at<=(lo+hi)/2<command.end_at
            sliding=player.dive and player.dive.ground_decel and player.dive.launched_at<=(lo+hi)/2<player.dive.ready_at-player.dive.rising and isinstance(command,FootControl) and command.action=='tackle_contact'
            initial_zones=body_zones(key,current,lo)
            final_zones=body_zones(key,future,hi)
            neutral_start=body_zones(key,current,lo,include_control=False) if active else initial_zones
            neutral_end=body_zones(key,future,hi,include_control=False) if active else final_zones
            for a,b,na,nb in zip(initial_zones,final_zones,neutral_start,neutral_end):
                velocity=tuple((y-x)/(hi-lo) for x,y in zip(a.centre,b.centre))
                centre=tuple(x-v*(lo-time_origin) for x,v in zip(a.centre,velocity))
                quality=command.quality if (active or sliding) and a.zone in ((command.zone,) if isinstance(command,BodyControl) else (command.sweep.zone,command.second.zone if command.second else None)) else None
                action=command.action if quality is not None and isinstance(command,FootControl) else None
                turn=(0.,0.,0.) if a.axis is None else tuple((y-x)/(hi-lo) for x,y in zip(a.axis,b.axis))
                axis=a.axis and tuple(x-t*(lo-time_origin) for x,t in zip(a.axis,turn))
                swing=tuple(v-(y-x)/(hi-lo) for v,x,y in zip(velocity,na.centre,nb.centre)) if active else (0.,0.,0.)
                swing_turn=tuple(v-(y-x)/(hi-lo) for v,x,y in zip(turn,na.axis,nb.axis)) if active and a.axis else (0.,0.,0.)
                contacts.append(MovingContact(key,centre,velocity,a.radius,a.zone,hi-time_origin,
                                              swing,lo-time_origin,quality,action,axis,turn,swing_turn,a.taper))
            current=future
    return tuple(contacts)



# A foot receives a rolling ball this far above its middle (m; Liu 2025, 7.1 cm
# for advanced players), or the ball's own spin climbs it. It draws back over
# this much ground (stature; estimated).
TOUCH_ABOVE,TOUCH_GIVE=.07,.11


def foot_out_and_back(key,player,zone,out,home,ready,step,speed,action):
    """A foot that goes ``out``, waits, then draws back ``home``, a ``step`` for
    each; less far where the leg is too short or too slow."""
    for _ in range(16):
        try:
            sweep=LimbSweep(zone,(0.,0.,0.),(0.,0.,0.),4*step,speed,(out,out,home))
            if player.gait is None:
                for at in (ready,ready+2.5*step,ready+4*step):
                    z,vz=player.jump.sample(at) if player.jump else (0.,0.)
                    standing_contact_zones(key,(*player.position,z),(0.,0.,vz),player.facing,player.height,limb=sweep)
            return FootControl(sweep,ready,1.,action)
        except ValueError:
            out,home=(tuple(.8*v for v in vector) for vector in (out,home))
    return None


def plan_receiving_control(ball, player, key, *, limits, time_origin, reaction_delay, miss=(0.,0.,0.,0.), surface=DEFAULT_SURFACE, max_ticks=1920):
    """Meet a ball with a foot, thigh or chest that gives way as it arrives.

    The ball answers as it would to any other surface, so the touch is only as
    good as the movement. ``miss`` is how far that is from the plan
    (ball.touch_spread). Predict only the receiver's potential contact, not the
    result of the actual contested pass. The real shared trace may hit someone
    else or miss the intended zone.
    """
    if player.dive and time_origin+ball.elapsed<player.dive.ready_at: return player
    foresee=lambda ball,players,ticks: trace_live_pass(
        ball,players,limits=limits,time_origin=time_origin,max_ticks=ticks,
        stop_at_rest=any(ball.velocity) or ball.position[2]>BALL_RADIUS,surface=surface)
    jointed=CONNECTED_LEG_GEOMETRY and player.gait is not None
    if not jointed: predicted,players,contact=foresee(ball,{key:player},max_ticks)
    else:
        # It may go between his legs, or on to a shin: then he puts out the foot it comes nearest.
        now,players,contact,nearest=ball,{key:player},None,None
        for _ in range(0,max_ticks,4):
            was=now; now,players,contact=foresee(now,players,4)
            if contact is None and now.elapsed==was.elapsed: break
            if math.dist(now.position[:2],players[key].position)<player.height:
                for zone in body_zones(key,players[key],time_origin+now.elapsed):
                    if zone.zone.endswith('_foot') and (nearest is None or room(zone,now.position)<nearest[0]): nearest=room(zone,now.position),now,players,zone.zone
            if contact is not None: break
        predicted=now
        if (contact is None or contact.get('zone','').endswith('_shin')) and nearest:
            _,predicted,players,zone=nearest
            contact=dict(kind='player_contact',player=key,zone=zone,body_velocity=(*players[key].state[2:],0.),body_mass_range=effective_mass_range(zone))
    if contact is None or contact['kind']!='player_contact' or contact['zone'].split('_')[-1] not in ('foot','thigh','chest','head'):
        return player
    arrival=time_origin+predicted.elapsed
    available=predicted.elapsed-ball.elapsed-reaction_delay
    if available<=0: return player
    late,aside,high,firm=miss
    at_contact,point,body=players[key],predicted.position,contact['body_velocity']
    if at_contact.dive and arrival<at_contact.dive.ready_at: return player      # he will be falling
    foot=contact['zone'].endswith('_foot')
    rolling=foot and point[2]<=BALL_RADIUS and not predicted.velocity[2]
    closing=tuple(v-u for v,u in zip(predicted.velocity,body))
    if rolling: closing=(*closing[:2],0.)
    if not foot:
        # A trunk or thigh leans, so it gives way along the turf only.
        n=contact['normal']; flat=math.hypot(*n[:2])
        if not flat: return player
        pace=-sum(v*x for v,x in zip(closing,n[:2]))/flat
        closing=(-pace*n[0]/flat,-pace*n[1]/flat,0.)
        if pace<=0: return player
    pace=math.hypot(*closing)
    if not pace: return player
    course=tuple(v/pace for v in closing)
    if foot:
        down=TOUCH_ABOVE/BALL_RADIUS if rolling else 0.
        normal=(*(-math.sqrt(1-down*down)*v for v in course[:2]),-down) if rolling else tuple(-v for v in course)
    else: normal=contact['normal']
    # How fast it has to give way for the ball to be left moving with the
    # player: the rebound falls off evenly with that speed.
    def rebound_at(share):
        touch=dict(contact,normal=normal,surface_velocity=tuple(u+share*v for u,v in zip(body,closing)))
        after=resolve_contact(predicted,touch,'mid_mass',surface,players,arrival).velocity
        return -sum((v-u)*c for v,u,c in zip(after,body,course))
    still,half=rebound_at(0.),rebound_at(.5)
    share=clamp(.5*still/(still-half),0.,1.) if still>half else 0.
    swing=tuple(share*(1-firm)*v for v in closing)
    speed=math.hypot(*swing)
    forward,right,_=body_frame(at_contact.facing)
    now=time_origin+ball.elapsed+reaction_delay
    if foot:
        local=lambda v: (sum(a*b for a,b in zip(v,forward)),sum(a*b for a,b in zip(v,right)),v[2])
        flat=math.hypot(*course[:2]) or 1.
        off=(-aside*course[1]/flat,aside*course[0]/flat,high)
        # Out to meet it, a wait there, then back with it: the ball is due half-way back.
        step=min(available/2.5,TOUCH_GIVE*at_contact.height/speed if speed else math.inf)
        ready=arrival-2.5*step; back=tuple(step/2*v for v in swing); ends=[(0.,0.,0.)]*2; command=None
        for left in range(4 if jointed else 1,0,-1):
            # Where the foot has to be for the nearest of it to be squarely behind the ball.
            was=tuple(ends)
            for i,(at,way) in enumerate(((ready+1.5*step,-1),(ready+3*step,1))):
                spot=tuple(b+way*d for b,d in zip(point,back))
                part=min((nearest_part(z,spot) for z in body_zones(key,replace(at_contact,control=command),at) if z.zone==contact['zone'] and z.radius!=STUD_TIP),
                         key=lambda z:math.dist(z.centre,spot)-z.radius)
                ends[i]=tuple(m+d for m,d in zip(ends[i],local(tuple(b-(BALL_RADIUS+part.radius)*n+o-c for b,n,o,c in zip(spot,normal,off,part.centre)))))
            command=foot_out_and_back(key,at_contact,contact['zone'],*ends,ready,step,limits['top'],'ground_receive' if rolling else 'foot_control')
            # A jointed leg that still is not there cannot get there: the ball is past it.
            if command is None or jointed and left==1 and max(map(math.dist,was,ends))>BALL_RADIUS/2: return player
        return replace(player,control=replace(command,ready_at=max(now,ready+late)))
    speed=min(limits['top'],speed)
    zone=min((zone for zone in body_zones(key,at_contact,arrival) if zone.zone==contact['zone']),key=lambda zone:room(zone,point))
    half=min(available/1.5,zone.radius/speed) if speed else available/1.5
    offset=tuple(-speed*half*sum(a*b for a,b in zip(course,axis)) for axis in (forward,right))
    lever=abs(zone.centre[2]-(at_contact.jump.sample(arrival)[0] if at_contact.jump else 0.)-.55*at_contact.height)
    if not lever:
        return player
    # Existing hip-centred geometry turns the linear speed budget into an
    # angular excursion. Thigh rotation moves the whole leg, not one sphere.
    sign=-1 if contact['zone'].endswith('_thigh') else 1
    lean=tuple(sign*v/lever for v in offset)
    base=math.hypot(*at_contact.pose.lean) if at_contact.pose and sign==1 else 0.
    if math.hypot(*lean)>=math.pi/2-base:
        return player
    return replace(player,control=BodyControl(contact['zone'],max(now,arrival-1.5*half+late),2*half,1.,lean))


# Existing callers of foot-only planning share the generalized receiving logic.
plan_foot_control=plan_receiving_control


def stands_at(key, player, point, facing, time):
    """Where it stands for the nearest part it may play a ball with to be at ``point``."""
    still=replace(player,facing=facing,control=None)
    # As he will stand, not as he is in the middle of a stride.
    if player.gait is not None: still=with_gait(key,replace(still,state=(*player.position,0.,0.),gait=None),time)
    zone=min((nearest_part(zone,point) for zone in body_zones(key,still,time)
              if zone.zone.split('_')[-1] in ('foot','thigh','chest','head')),key=lambda zone:math.dist(zone.centre,point))
    x,y=(b-(c-p) for b,c,p in zip(point[:2],zone.centre[:2],player.position))
    return min(105,max(0,x)),min(68,max(0,y))


def leaps(ground, now, at, rise, delay, limits, jump_speed=None):
    """The one- and two-footed jumps, if any, that take its head up by ``rise`` at ``at``,
    left for no sooner than ``delay`` and the time its legs need."""
    recovery,ceiling=.25,jump_speed
    if ground.leap:
        # Capability is set at take-off by the approach speed; momentum carries through.
        ceiling=math.sqrt(2*GRAVITY*max(0.,jump_height(ground.leap,math.hypot(*ground.advance(now,at,**limits).state[2:]),limits['top'])))
        recovery=ground.leap['recovery']
    for foot in TAKEOFF if ceiling else ():
        # A V2 ceiling already includes the approach speed: no second run-up gain.
        jump=takeoff_jump(ground,now,at,rise,ceiling,foot,limits,runup=not ground.leap)
        if jump is not None and jump.launched_at>=now+delay+ground.jump_lead(jump.speed) and not (ground.jump and jump.launched_at<ground.jump.ready_at):
            yield replace(jump,recovery=recovery)


def earliest_reach(ball, path, key, player, delay, *, limits, time_origin, max_ticks=1920, jump_speed=None):
    """Closest legal-zone approach of one player to a forecast ball path: (gap, absolute time, intent).

    gap<=0 means the player's executable movement (and optional jump) can
    touch the path. A coarse 60-tick cue search, without the times the body
    provably cannot reach: the first touch is right, the closest miss is not.
    For weighing up a pass only; who chases a ball decides in ``chase``.
    """
    now=time_origin+ball.elapsed
    if player.capacity: limits={**limits,**player.capacity}
    # Receive facing the incoming delivery rather than running through it.
    facing=math.atan2(ball.position[1]-player.position[1],ball.position[0]-player.position[0])
    def target_at(point):
        return replace(player,control=None).target(stands_at(key,player,point,facing,now),facing,now,delay)
    chosen=player
    # Compare actual predicted body geometry, rather than a virtual interception radius.
    best,at_best=math.inf,now
    end=path.end_time
    times=[ball.elapsed+step*PHYSICS_DT for step in range(60,max_ticks+1,60)
           if ball.elapsed+step*PHYSICS_DT<end]
    if end>ball.elapsed: times.append(end)
    # Coarse samples can step over a body standing on the path: also test the
    # moment the path passes closest to this player (path positions only, cheap).
    fine=[ball.elapsed+step*PHYSICS_DT for step in range(0,max_ticks+1,6) if ball.elapsed+step*PHYSICS_DT<=end]
    if fine:
        nearest=min(fine,key=lambda t:math.dist(path.position_at(t)[:2],player.position))
        if nearest not in times: times=sorted([*times,nearest])
    # step_player_si never exceeds max(top, current speed) nor changes
    # velocity faster than max(accel, brake); 1.5 m encloses every legal
    # zone's horizontal offset (upright lean included) plus ball radius.
    speed=math.hypot(*player.state[2:])
    rate=max(limits['accel'],limits['brake'],limits.get('lateral_accel') or 0.)
    for at in times:
        # Before the cue the body has not reacted, but it still occupies space:
        # the ball can meet it passively on its current motion.
        tau=at-ball.elapsed; passive=tau<delay
        point=path.position_at(at)
        if math.dist(player.position,point[:2])>min(speed*tau+.5*rate*tau*tau,max(limits['top'],speed)*tau)+1.5: continue
        proposed=player if passive else target_at(point)
        future=proposed.advance(now,time_origin+at,**limits)
        def separation(snapshot):
            return min(room(zone,point)-BALL_RADIUS
                       for zone in body_zones(key,snapshot,time_origin+at)
                       if zone.zone.split('_')[-1] in ('foot','thigh','chest','head'))
        gap=separation(future)
        # Choose a reachable jump from the same predicted trajectory.
        # Take-off is a cue; actual contact still uses the shared sweep.
        if gap>0 and not passive and (jump_speed or player.leap):
            head=next(z for z in body_zones(key,future,time_origin+at) if z.zone=='head')
            for jump in leaps(proposed,now,time_origin+at,point[2]-head.centre[2],delay,limits,jump_speed):
                candidate=replace(proposed,jump=jump)
                airborne=separation(candidate.advance(now,time_origin+at,**limits))
                if airborne<gap: proposed,gap=candidate,airborne
        if gap<best:
            chosen,best,at_best=proposed,gap,time_origin+at
        if gap<=0:
            break
    return best,at_best,chosen


# How a player reads a ball nobody has. He expects it to go on as he last saw
# it (Brenner & Smeets 2018; eNeuro 2022: people hardly foresee speeding up or
# slowing), but for what he knows of how passes die: here they lose about .43
# of their pace a second (8-25 m passes on this engine's turf). How much of
# that he allows for is how well he reads the game. He is unsure of the time
# and place of all he foresees by UNSURE of how far ahead it is (estimate),
# and looks no further than LOOKS_AHEAD (s; estimate).
PASSES_DIE,UNSURE,LOOKS_AHEAD=.43,.15,4.
# He takes the ball where it comes within TAKES of him (m), and guides his foot
# to it over the last AIMS seconds (estimates).
TAKES,AIMS=.3,.5
# Beaten to it, he closes the other down if he is there within a second of
# him, standing off that far (m), as the engine's pressing always has.
CLOSE_IN,STANDS_OFF=1.,1.15
# Footballers overrate their own reach (Mastering the moment, 2026): he misses
# this share of how tired his legs are (estimate).
OVERRATES=.25


@dataclass
class Chase:
    """What one player makes of a ball nobody has: his own, shown to no one."""
    delay: float            # his reaction time
    miss: tuple             # how far off his plan this touch will be (ball.touch_spread)
    team: int
    home: tuple | None = None       # where he is to be if he does not go
    crowd: int = 1          # how many of his side he is told to press with
    jump: float | None = None       # the speed he jumps at, without a ``leap``
    look: float = -math.inf         # when he next takes a look; inf: he is busy
    seen: tuple | None = None       # the ball as he last saw it: (when, place, velocity)
    leaves: float | None = None     # by when a mate he leaves it to should have had it
    goes: tuple | None = None       # (where, when, whether to win it) he means to meet it


def wake(minds, time):
    """All who chase see or hear a touch as it happens, and look at once."""
    for mind in minds.values():
        mind.leaves=None
        if mind.look<math.inf: mind.look=time


def ball_ahead(seen, reading, now):
    """Where a player takes the ball to be, as a function of the seconds from ``now``."""
    at,(x,y,z),(vx,vy,vz)=seen; gone,dies=now-at,max(1e-3,PASSES_DIE*reading); high=max(0.,z-BALL_RADIUS)
    # In the air it only falls; that it will bounce on he does not work out.
    lands=(vz+math.sqrt(vz*vz+2*GRAVITY*high))/GRAVITY if high or vz>0 else 0.
    def place(t):
        t+=gone; air=min(t,lands); far=air+(1-math.exp(-dies*(t-air)))/dies
        return x+vx*far,y+vy*far,BALL_RADIUS+(max(0.,high+vz*t-GRAVITY/2*t*t) if t<lands else 0.)
    return place


def comes_nearest(was, then, spot):
    """(when, where) the ball is nearest ``spot`` on its way from one such place to the next."""
    (t,a),(u,b)=was,then; sx,sy=b[0]-a[0],b[1]-a[1]; long=sx*sx+sy*sy
    f=clamp(((spot[0]-a[0])*sx+(spot[1]-a[1])*sy)/long,0.,1.) if long else 1.
    return t+f*(u-t),tuple(p+f*(q-p) for p,q in zip(a,b))


def reckons(way, state, top, accel, brake, reach, delay, within=math.inf, spare=0., stops=False):
    """(in how long, where) a player reckons one at ``state`` meets a ball that
    goes along ``way``, no higher than ``reach``, or None if not ``within`` it:
    at a run, or if he ``stops`` having pulled up, with that share of the time to ``spare``."""
    x,y,vx,vy=state; x,y=x+vx*delay,y+vy*delay; speed=math.hypot(vx,vy); last=None
    stops=brake if stops else None; both=2*accel*brake/(accel+brake)
    def there(t,dx,dy,gap):
        """Whether he is, going all ways as he is now and not only towards the ball."""
        t=t*(1-spare)-delay
        if t<=0 or _cover_time(max(0.,gap-TAKES),top,accel,(vx*dx+vy*dy)/gap,stops)>t: return False
        if stops: return both*t>=speed and math.hypot(dx-vx*t/2,dy-vy*t/2)-TAKES<=(both*both*t*t-speed*speed)/(4*both)
        ex,ey=dx-vx*t,dy-vy*t
        return math.hypot(ex,ey)-TAKES<=(brake if ex*vx+ey*vy<0 else accel)/2*t*t
    for then in way:
        # Of each stretch of it, where it comes nearest him.
        t,point=then if last is None else comes_nearest(last,then,(x,y)); last=then
        if t>within: return None
        dx,dy=point[0]-x,point[1]-y; gap=math.hypot(dx,dy)
        if point[2]<=reach and gap-TAKES<=top*t and (gap<1e-9 and not speed or there(t,dx,dy,gap or 1e-9)): return t,point
    # It has all but stopped by then: he gets there when he gets there.
    if last is not None and last[0]>=LOOKS_AHEAD-1e-9 and last[1][2]<=reach:
        t,point=last; dx,dy=point[0]-x,point[1]-y; gap=math.hypot(dx,dy) or 1e-9
        t=max(t,delay+_cover_time(max(0.,gap-TAKES),top,accel,(vx*dx+vy*dy)/gap,stops))
        if t<=within: return t,point


def chase(ball, key, players, teams, mind, now, *, limits, time_origin, surface):
    """One player's next look at a ball nobody has, and what he does about it.

    He goes by the ball as he last saw it, the others as he ``pictures`` them,
    taken for ordinary runners, and what he thinks his own legs can do; of
    what they mean to do he is given nothing, only their shirts (``teams``). He
    takes the ball if he reckons on being there first of his side and not after
    theirs; closes the other down if beaten to it; else holds his place."""
    player=players[key]; mind.look=now+mind.delay; command=player.control
    if (command is not None and now<command.end_at or player.dive is not None and now<player.dive.ready_at
            or player.jump is not None and now<player.jump.ready_at): return player
    if player.gait is None: player=player.takes_in(key,players,now)
    # He sees a ball his eyes are on; without a neck of its own, a body looks round as far as one could.
    x,y=(b-p for b,p in zip(ball.position,player.position))
    def in_view_of(x,y): return player.gaze is None and abs(math.remainder(math.atan2(y,x)-player.facing,math.tau))<LOOK_ROUND
    in_view=player.sees(ball) or in_view_of(x,y)
    before=mind.seen
    if in_view: mind.seen=now,ball.position,ball.velocity
    elif before is None: mind.seen=now,ball.position,(0.,0.,0.)     # he knows where it was
    place=ball_ahead(mind.seen,player.reading,now)
    if not in_view:
        there=place(0.)
        if in_view_of(*(b-p for b,p in zip(there,player.position))) or player.sees(replace(ball,position=there)):
            # He looks, and it is not there: he turns round to find it.
            mind.goes=None
            return player.target(player.position,math.remainder(player.facing+LOOK_ROUND,math.tau),now,0.)
    # Only what he did not expect takes him his reaction time.
    delay=mind.delay
    if before is not None:
        soon,thought=place(delay),ball_ahead(before,player.reading,now)(delay)
        if math.dist(soon,thought)<=BALL_RADIUS+UNSURE*math.dist(soon,ball.position): delay=0.
    way=[]
    for n in range(round(LOOKS_AHEAD*10)+1):
        point=place(n/10)
        if not (-BALL_RADIUS<=point[0]<=105+BALL_RADIUS and -BALL_RADIUS<=point[1]<=68+BALL_RADIUS): break
        way.append((n/10,point))
    own={**limits,**(player.capacity or {})}; top,push=(own[k]*(1+OVERRATES*(1-player.freshness)) for k in ('top','accel'))
    head=.95*player.height; leap=player.leap['height'] if player.leap else (mind.jump or 0.)**2/(2*GRAVITY)
    # He sets off only after a ball he sees; if it is behind him he looks round first.
    mine=reckons(way,player.state,top,push,own['brake'],head+leap,delay) if in_view or mind.goes else None; goes=None
    if mine is not None:
        t,point=mine; slack=UNSURE*t; ahead,soonest,theirs,known=0,math.inf,math.inf,[]
        for other,team in teams.items():
            who=player.pictures(other,players[other],now) if other!=key else None
            if who is None: continue
            known.append(who.state)
            his=reckons(way,who.state,limits['top'],limits['accel'],limits['brake'],.95*who.height,delay,t-slack if team==mind.team else min(theirs,t+CLOSE_IN))
            if his is None: continue
            if team==mind.team: ahead+=1; soonest=min(soonest,his[0])
            else: theirs=his[0]
        wins=t<=theirs+slack
        # He leaves it to a mate until he should have had it, and no longer.
        if ahead and mind.leaves is None: mind.leaves=now+mind.delay+soonest*(1+UNSURE)
        if ahead and now>mind.leaves: ahead=0
        if wins and not ahead:
            # With time on his hands he lets it come to feet that have stopped,
            # or else gives himself some to spare; only in a race does he cut it fine.
            # What he has set out to do he goes on with while it can still be done.
            # Nor does he let it go by to have it more than a second later.
            soon=theirs-slack; plans=[(way,min(soon,t+CLOSE_IN),UNSURE,stops) for stops in (True,False)]
            if mind.goes and mind.goes[2] and len(way)>1:
                still=min((comes_nearest(a,b,mind.goes[0]) for a,b in zip(way,way[1:])),key=lambda at:math.dist(at[1],mind.goes[0]))
                if math.dist(still[1],mind.goes[0])<=BALL_RADIUS+UNSURE*math.dist(still[1],mind.seen[1]):
                    plans=[*(((still,),soon,0.,stops) for stops in ((True,False) if mind.goes[3] else (False,))),*plans]
            for along,by,spare,stops in plans:
                meets=reckons(along,player.state,top,push,own['brake'],head,delay,by,spare,stops)
                if meets: break
            goes=(meets or mine)[1],now+(meets or mine)[0],True,stops
        elif not wins and ahead<mind.crowd and t<=theirs+CLOSE_IN: goes=point,now+t,False,True
    was,mind.goes=mind.goes,goes; eye=mind.seen[1][:2]
    if goes is None:
        if mind.home is None and in_view: return player
        return player.target(mind.home or player.position,player.facing,now,delay,watch=eye)
    point,at,win,stops=goes
    # He watches it as he runs, then sets his feet for it. He goes on as he
    # was, unless it has moved by more than he is unsure of.
    left=at-now; sets=win and left<=AIMS; unset=(player.pending or player.active).watch is not None
    if not (sets and unset) and was is not None and was[2:]==goes[2:] and math.dist(was[0],point)<=BALL_RADIUS+UNSURE*math.dist(point[:2],eye):
        mind.goes=(was[0],*goes[1:]); goal=player.pending or player.active
        if goal.arrival: player=player.target(goal.target,goal.facing,now,delay,expected_at=max(now,at),arrival=goal.arrival,watch=goal.watch)
    else:
        apart=math.dist(player.position,point[:2])
        facing=math.atan2(eye[1]-player.position[1],eye[0]-player.position[0]) if math.dist(eye,player.position)>.05 else player.facing
        if win:
            spot=stands_at(key,player,point,facing,now)
            # On his own side of whoever he sees heading there: a chest's width (.27 of height) off.
            for x,y,vx,vy in known:
                there=x+vx*left,y+vy*left; clear,apart_now=.27*player.height,math.dist(there,player.position)
                if apart_now and math.dist(there,spot)<clear: spot=tuple(a+(b-a)*clear/apart_now for a,b in zip(there,player.position))
        else: spot=tuple(b+(p-b)*min(1.,STANDS_OFF/apart) for b,p in zip(point,player.position)) if apart else player.position
        # In a race he meets it on the run, at the pace that gets him there.
        run=None if stops or not apart else tuple((b-p)/max(apart,1e-9)*min(top,apart/max(at-now,PHYSICS_DT)) for b,p in zip(point,player.position))
        player=player.target(spot,facing,now,delay,expected_at=max(now,at) if run else None,arrival=run,watch=None if sets else eye if stops else tuple(point[:2]))
    if not win: return player
    if point[2]>head and (own_jump:=next(iter(sorted(leaps(player,now,at,point[2]-head,delay,own,mind.jump),key=lambda j:-j.speed)),None)):
        # He goes up when he has to, not before: until then he can still look again.
        wait=own_jump.launched_at-player.jump_lead(own_jump.speed)-now
        if wait>mind.delay: mind.look=min(mind.look,now+wait-PHYSICS_DT); return player
        player=replace(player,jump=own_jump)
    elif left>AIMS: mind.look=min(mind.look,at-AIMS); return player
    if not in_view: return player
    return plan_receiving_control(ball,player,key,limits=limits,time_origin=time_origin,reaction_delay=delay,miss=mind.miss,
                                  surface=surface,max_ticks=math.ceil((left+AIMS/2)/PHYSICS_DT))


def chases(ball, players, minds, *, limits, time_origin, surface=DEFAULT_SURFACE):
    """The players, each who is due a look having decided for himself. All go by
    the same instant, so nobody knows what another has just made up his mind to."""
    now=time_origin+ball.elapsed
    if all(now<mind.look for mind in minds.values()): return players
    teams={key:mind.team for key,mind in minds.items() if key in players}
    due={key:chase(ball,key,players,teams,mind,now,limits=limits,time_origin=time_origin,surface=surface)
         for key,mind in minds.items() if now>=mind.look and key in players}
    return {**players,**due}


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
    if not CONNECTED_LEG_GEOMETRY or player.gait is None or event['zone'].endswith('_foot'): return None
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


def limb_sweep_towards(key,player,point,zone,at,duration,speed,*,lean=(0.,0.),crouch=0.):
    """Bound a triangular limb movement using existing anatomical reach."""
    if player.dive and player.dive.launched_at<=at<(player.dive.ready_at if player.dive.ground_decel else player.dive.landing_at):
        hip=(*player.position,HIP_CENTRE*player.height)
        shift=grounded_shift(key,player,at)
        local=(point[0]-hip[0],point[1]-hip[1],point[2]-hip[2]-shift)
        point=tuple(a+b for a,b in zip(hip,player.dive.rotate(local,at,True)))
        # A sideways hand offset may have a downward component in upright
        # coordinates; original anatomical reach still limits the swing.
    z,vz=player.jump.sample(at) if player.jump else (0.,0.)
    lowered=CONNECTED_LEG_GEOMETRY and player.gait is not None and player.dive is None and zone.endswith('_foot')
    # A leg reaches further from lower hips.
    if lowered: z,crouch=BOOT_SOLE+player.lowered,0.
    origin=(*player.position,z)
    velocity=(*player.state[2:],vz)
    pose=replace(player.pose,facing=player.facing) if player.pose else BodyPose(player.facing,(0.,0.),(.2,.25))
    posed=replace(pose,lean=tuple(a+b for a,b in zip(pose.lean,lean)))
    zones=standing_contact_zones(key,origin,velocity,posed,player.height,crouch=crouch)
    selected=min((x for x in zones if x.zone==zone),key=lambda x:math.dist(point,x.centre))
    forward,right,_=body_frame(player.facing)
    delta=tuple(b-a for a,b in zip(selected.centre,point))
    offset=(sum(a*b for a,b in zip(delta,forward)),sum(a*b for a,b in zip(delta,right)),delta[2])
    length=math.hypot(*offset)
    if not length: return None
    fraction=min(1.,speed*duration/(2*length))
    # Both ends of the timed triangular sweep and intermediate poses must fit
    # the original limb geometry, never expand a collider.
    fine=lowered or player.dive is not None and player.dive.lead
    for _ in range(64 if fine else 16):
        sweep=LimbSweep(zone,(0.,0.,0.),(0.,0.,0.),duration,speed,(tuple(x*fraction for x in offset),))
        try:
            for f in (0.,.5,1.):
                shape=replace(pose,lean=tuple(a+f*b for a,b in zip(pose.lean,lean)))
                standing_contact_zones(key,origin,(*velocity[:2],0.),shape,player.height,limb=sweep,crouch=f*crouch)
            return sweep
        except ValueError:
            fraction*=.95 if fine else .5
    return None


def round_legs(key,player,others,command,at):
    """The foot action ``command``, routed beside the legs of ``others`` that
    are in the straight way to its point at ``at``, if that leg can go there
    in the time; as it was if nothing is in the way or no way round is."""
    sweep=command.sweep
    legs=[z for name,other in others.items() for z in body_zones(name,other,at) if z.zone.endswith(('_foot','_shin','_thigh'))]
    side=sweep.zone.split('_')[0]
    def clear(path):
        for i in range(1,5):
            t=command.ready_at+i/8*sweep.duration
            own=[z for z in body_zones(key,replace(player,control=replace(command,sweep=path)),t) if z.zone in (side+'_foot',side+'_shin')]
            if any(meeting(a,b) for a in own for b in legs): return False
        return True
    if not legs or clear(sweep): return command
    goal,=sweep.waypoints
    flat=math.hypot(*goal[:2])
    if not flat: return command
    for out in (.1,.2,.3,.4):
        for sign in (1,-1):
            via=(goal[0]/2-sign*out*goal[1]/flat,goal[1]/2+sign*out*goal[0]/flat,goal[2]/2)
            try: path=replace(sweep,waypoints=(via,goal,via))
            except ValueError: continue     # faster than the leg swings
            if clear(path): return replace(command,sweep=path)
    return command


def plan_ground_touch(ball,player,key,direction,*,action,quality,delay,limits,time_origin,surface,technique=None,balance=.5,pace_target=None,others=None,**slide):
    """Present a real foot behind the anticipated ball; swing delivers the
    impulse. Given ``others``, it goes round their legs where it can.
    ``slide`` is how it slides (plan_slide)."""
    if ball.position[2]>BALL_RADIUS+1e-8 or player.dive and time_origin+ball.elapsed<player.dive.ready_at: return player
    now=time_origin+ball.elapsed
    # Technique changes the physical cue, not the chance of success.
    duration={'standing':.24,'poke':.12,'block':.16,'recovery':.26,'sliding':.24}.get(technique,.20)
    crouch={'standing':.14,'block':.20,'recovery':.10}.get(technique,0.)*(.5+.5*balance)
    original=player
    if technique=='sliding' and CONNECTED_LEG_GEOMETRY and player.gait is not None:
        return plan_slide(ball,player,key,direction,action=action,quality=quality,delay=delay,duration=duration,
                          limits=limits,time_origin=time_origin,surface=surface,**slide)
    if technique=='sliding':
        launch=now+delay
        entry=player.advance(now,launch,**limits)
        decel=.5*GRAVITY # provisional player/turf kinetic friction; not ball friction
        lower=.18
        recovery=max(duration,math.hypot(*entry.state[2:])/decel-lower)+.35
        # Feet lead towards the ball; the intended deflection can differ.
        delta=tuple(b-a for a,b in zip(entry.position,ball.position[:2]))
        distance=math.hypot(*delta)
        slide=Dive(launch,0.,tuple(-x/distance for x in delta) if distance else tuple(-x for x in direction),math.pi/(2*lower),
                   launch+lower,recovery,decel)
        player=replace(player,dive=slide,jump=None)
        delay+=lower
    speed=limits['top']*(.4+.6*quality)*({'block':.5,'poke':.75}.get(technique,1.))
    if action=='dribble_touch' and technique is None:
        return plan_carry_touch(ball,player,key,direction,quality=quality,delay=delay,
                                limits=limits,time_origin=time_origin,surface=surface,
                                duration=duration,swing_limit=speed,pace_target=pace_target)[0]
    at=now+delay+duration/2
    path=forecast_ball(ball,max(1,math.ceil((delay+duration/2)/PHYSICS_DT)),surface=surface)
    point=path.position_at(min(path.end_time,at-time_origin))
    future=player.advance(now,at,**limits)
    feet=foot_points(body_zones(key,future,at,include_control=False))
    if not feet or point[2]>BALL_RADIUS+1e-8: return original
    # Pick a face of the ball consistent with the desired touch direction.
    foot=min(feet,key=lambda z:math.dist(z.centre,point))
    target=tuple(b-d*(BALL_RADIUS+foot.radius-.015) for b,d in zip(point,(*direction,0.)))
    sweep=limb_sweep_towards(key,future,target,foot.zone,at,duration,speed,crouch=crouch)
    if sweep is None: return original
    command=FootControl(sweep,now+delay,quality,action,crouch=crouch)
    if CONNECTED_LEG_GEOMETRY and future.gait is not None and technique!='sliding' and crouch:
        # Its hips come down with the action, as far as they get by then.
        future,step=replace(player,control=command),now
        while step<at-1e-9: future,step=future.advance(step,min(at,step+PHYSICS_DT),**limits),min(at,step+PHYSICS_DT)
        sweep=limb_sweep_towards(key,future,target,foot.zone,at,duration,speed) or sweep
        command=replace(command,sweep=sweep)
    if others: command=round_legs(key,future,{k:p.advance(now,at,**limits) for k,p in others.items()},command,at)
    if technique=='sliding':
        zones=body_zones(key,replace(future,control=command),at)
        if not any(z.zone==sweep.zone and room(z,point)<=BALL_RADIUS for z in zones):
            return original
    return replace(player,control=command)


def left_with(ball,key,player,time_origin,limits,surface):
    """How far from a slider the ball is as they start to get up, if nobody
    else comes to it."""
    players,struck,used={key:player},{},{}
    while time_origin+ball.elapsed<player.dive.ready_at-player.dive.rising:
        struck=still_struck(ball,players,struck,time_origin+ball.elapsed,limits)
        ball,players,events=advance_tick(ball,players,limits=limits,body_contacts=True,exclude_zones=struck,time_origin=time_origin,surface=surface)
        for event in events:
            if event['kind']!='player_contact': continue
            ball=resolve_contact(ball,consume_deliberate(event,players,used),'mid_mass',surface,players,time_origin+ball.elapsed)
            struck[key,event['zone']]=ball.elapsed
    return math.dist(ball.position[:2],players[key].position)


def ticks_on(player,start,end,limits):
    """``player`` moved on tick by tick, as the clock would."""
    count=max(1,round((end-start)/PHYSICS_DT))
    for i in range(count): player=player.advance(start+(end-start)*i/count,start+(end-start)*(i+1)/count,**limits)
    return player


def slide_hook(key,player,path,*,now,stop,time_origin,quality,action,speed,limits):
    """``player``, sliding from ``now`` until it stops at ``stop``, with the
    foot action that takes the ball along, or None.

    The foot passes a ball that runs with the slide on its player's side of
    it, turns towards it and stays in front, drawn in a little: the outer leg
    toe first, the near one heel first. Turf slows the slider more than the
    ball, so the ball settles against the foot and stops with them.
    """
    side=player.dive.lead; name=side+'_foot'; boot=.04*player.height
    turn=math.copysign(1,player.dive.turn); step=HOOK_PART/5; track=[player]
    for i in range(math.ceil((stop-now)/step)): track.append(ticks_on(track[-1],now+i*step,now+(i+1)*step,limits))
    where=lambda i: path.position_at(min(path.end_time,now+i*step-time_origin))
    def touches(p,i): return {z.zone for z in body_zones(key,p,now+i*step) if room(z,where(i))<BALL_RADIUS}
    for i in range(10,len(track)-15,2):
        # It starts before anything has touched the ball.
        if touches(track[i-10],i-10): return None
        p,at,point=track[i],now+i*step,where(i)
        pace=math.hypot(*p.state[2:])
        if at-2*HOOK_PART<p.dive.launched_at or point[2]>BALL_RADIUS+1e-8 or pace<.5: continue
        along=tuple(v/pace for v in p.state[2:]); out=(turn*along[1],-turn*along[0])
        ball=tuple((b-a)/step for a,b in zip(point[:2],where(i+1)[:2]))
        (ahead,across),(gap,_)=([sum(v*x for v,x in zip(vector,axis)) for axis in (along,out)] for vector in (ball,tuple(b-q for b,q in zip(point,p.position))))
        # Slower than the slide it falls back towards the body first; there has
        # to be room for that, and for its drift across, before it settles.
        settle=p.dive.ground_decel-DEFAULT_SURFACE.rolling_decel-ROLLING_SHARE*air_drag(ahead)*ahead**2
        if not HOOK_ROOM*p.height<gap-max(0.,pace-ahead)**2/(2*settle)<HIP*p.height or abs(across)*(stop-at)>FOOT*p.height: continue
        place=lambda forth,wide: tuple(c+forth*a+wide*o for c,a,o in zip(point,(*along,0.),(*out,0.)))
        fits=False; goal=place(BALL_RADIUS+boot,HOOK_SIDE)
        def offset(q,when,to):
            sweep=limb_sweep_towards(key,q,to,name,when,1.,99.)
            return sweep and sweep.waypoints[0]
        # Where its foot has to go for the boot to be there.
        for _ in range(6):
            fits,reach=False,offset(p,at,goal)
            if reach is None: break
            try: trial=FootControl(LimbSweep(name,(0.,0.,0.),(0.,0.,0.),4*HOOK_PART,speed,(reach,)),at-2*HOOK_PART,quality,action)
            except ValueError: break
            foot=[z.centre for z in body_zones(key,replace(p,control=trial),at) if z.zone==name]
            # Its forefoot goes in front, the ankle and shin stay beside.
            sides=[(sum((c-b)*o for c,b,o in zip(z,point,out)),sum((c-b)*a for c,b,a in zip(z,point,along))) for z in foot]
            wide=sum(x for x,_ in sides)/len(sides)-HOOK_SIDE
            front=min(y for _,y in sorted(sides,key=lambda x: abs(x[0]))[:3])
            high=sum(z[2] for z in foot)/len(foot)-point[2]
            if fits:=abs(BALL_RADIUS+boot-front)<.02 and abs(wide)<.03 and high<.03: break
            goal=tuple(g+(BALL_RADIUS+boot-front)*a-wide*o-u for g,a,o,u in zip(goal,(*along,0.),(*out,0.),(0.,0.,high)))
        if not fits: continue
        forth=sum((g-c)*a for g,c,a in zip(goal,point,along))
        way=[offset(track[i-5],at-HOOK_PART,place(forth-HOOK_PART*ahead-.1,HOOK_WIDE))]
        for n,q in enumerate(track[i::5]):
            drawn=HOOK_DRAW*p.height*n*5/(len(track)-i)
            way.append(offset(q,at+n*HOOK_PART,(*(g+u-v-drawn*a for g,u,v,a in zip(goal,q.position,p.position,along)),goal[2])))
        if None in way: continue
        way.append(tuple(v/2 for v in way[-1]))
        try: command=FootControl(LimbSweep(name,(0.,0.,0.),(0.,0.,0.),HOOK_PART*(len(way)+1),speed,tuple(way)),at-2*HOOK_PART,quality,action)
        except ValueError: continue
        # Its foot is the first of it to meet the ball, once it is in front.
        first=next(((j,z) for j in range(i-9,len(track)) if (z:=touches(replace(track[j],control=command),j))),None)
        if first and first[0]>=i and first[1]=={name}: return replace(player,control=command)
    return None


def plan_slide(ball,player,key,direction,*,action,quality,delay,duration,limits,time_origin,surface,trail='fold',drive=0.,leap=0.,studs=0.,keep=False):
    """Go down so that a foot meets the ball wherever along the slide it can.

    Either leg leads, from the stride that has it in the air, and the other
    folds; the body lies back as far as the leg has to stretch. The slide
    that gets to the ball first is taken, and none if no foot gets there.

    How rash it is belongs to the player: the other leg may go in ``trail``
    'along' (two-footed) or 'apart' (scissors) instead, and ``drive``, 0 to 1,
    is how hard it throws itself in off the standing leg; ``leap`` (m/s) is how
    much of that goes up, and ``studs``, 0 to 1, how far its toes are up.

    To ``keep`` the ball it hooks a foot round it where it can (slide_hook),
    so that the ball stops where it gets up, and else plays it as it would.
    """
    now=time_origin+ball.elapsed
    decel=.5*GRAVITY # provisional player/turf kinetic friction; not ball friction
    speed=limits['top']*(.4+.6*quality)
    leg=HIP*player.height
    path=forecast_ball(ball,math.ceil((delay+SLIDE_WAIT+1.+math.hypot(*player.state[2:])/decel+duration)/PHYSICS_DT),surface=surface)
    where=lambda at: path.position_at(min(path.end_time,at-time_origin))
    def going_down(entry,launch,away,lead,**pose):
        # The faster it already runs, the less a push still adds.
        push=drive*LUNGE_PUSH*player.grip*GRAVITY*max(0.,1-math.hypot(*entry.state[2:])/limits['top'])
        push=tuple(-push*x for x in away)
        run=math.hypot(*(v+p for v,p in zip(entry.state[2:],push)))
        other=getattr(entry.gait,'left' if lead=='right' else 'right')
        left=sum((p-a)*f for p,a,f in zip(entry.position,other.anchor,body_frame(entry.facing)[0]))/player.height
        down=Dive(launch,leap,away,math.pi/2,launch+1.,1.7,decel,push=push,lead=lead,recline=SLIDE_TRUNK[0],trail=trail,
                  tuck=clamp((left-HURDLE_FROM[0])/(HURDLE_FROM[1]-HURDLE_FROM[0]),0.,1.),**pose)
        # The hips drop to the turf no faster than they would fall, from
        # as fast as the stride was lifting them.
        fall=-grounded_shift(key,replace(entry,dive=down,jump=None),launch+1.)
        up=leap+(entry.gait.rise[1] if entry.gait.rise is not None else 0.)
        lower=(up+math.sqrt(up*up+2*GRAVITY*fall))/GRAVITY
        stops=max(duration,run/decel)
        return replace(player,dive=replace(down,rotation_rate=math.pi/(2*lower),landing_at=launch+lower,recovery=stops+.7),jump=None),launch+lower+stops
    def leading(entry):
        up=[side for side in ('left','right') if getattr(entry.gait,side).lift is not None]
        return up[0] if up else None
    step,launch,entry=PHYSICS_DT,now+delay,ticks_on(player,now,now+delay,limits)
    best,nearest=player,player.height     # a step from where it stands up
    if keep:
        for wait in range(math.ceil(SLIDE_WAIT/HOOK_PART)):
            start=launch+wait*HOOK_PART
            waited=entry if not wait else ticks_on(waited,start-HOOK_PART,start,limits)
            pace,lead=math.hypot(*waited.state[2:]),leading(waited)
            if pace<1. or not lead: continue
            # Its feet go past the ball, not at it, on whichever side it is.
            along=tuple(v/pace for v in waited.state[2:]); point=where(start)
            beside=along[0]*(point[1]-waited.position[1])-along[1]*(point[0]-waited.position[0])
            sliding,stop=going_down(waited,start,tuple(-x for x in along),lead,toes=1.,turn=math.copysign(HOOK_TURN,beside or (1 if lead=='right' else -1)))
            kept=slide_hook(key,sliding,path,now=now,stop=stop,time_origin=time_origin,quality=quality,action=action,speed=speed,limits=limits)
            left=kept and left_with(ball,key,kept,time_origin,limits,surface)
            if kept and left<nearest: best,nearest=kept,left
        if best is not player: return best
    met,tried=math.inf,set()
    while launch<=now+delay+SLIDE_WAIT and launch<met and len(tried)<2:
        lead=leading(entry) or (None if tried else 'right')
        if lead and lead not in tried:
            tried.add(lead)
            delta=tuple(b-a for a,b in zip(entry.position,where(launch)[:2])); distance=math.hypot(*delta)
            away=tuple(-x/distance for x in delta) if distance else tuple(-x for x in direction)
            sliding,stop=going_down(entry,launch,away,lead,toes=studs)
            slide,future,at=sliding.dive,sliding,now
            while at<launch+duration/2: future=future.advance(at,at+step,**limits); at+=step
            while at<min(met,stop):
                point=where(at)
                gap=math.dist(future.position,point[:2])
                if point[2]<=BALL_RADIUS+1e-8 and gap<leg+2*BALL_RADIUS:
                    stretch=min(1.,max(0.,2*gap/leg-1))
                    laid=replace(slide,recline=SLIDE_TRUNK[0]+stretch*(SLIDE_TRUNK[1]-SLIDE_TRUNK[0]))
                    there=replace(future,dive=laid)
                    foot=min(foot_points(body_zones(key,there,at,include_control=False),lead+'_foot'),key=lambda z:math.dist(z.centre,point))
                    target=tuple(b-d*(BALL_RADIUS+foot.radius-.015) for b,d in zip(point,(*direction,0.)))
                    sweep=limb_sweep_towards(key,there,target,foot.zone,at,duration,speed)
                    command=sweep and FootControl(sweep,at-duration/2,quality,action)
                    if command and any(z.zone==sweep.zone and room(z,point)<=BALL_RADIUS
                                       for z in body_zones(key,replace(there,control=command),at)):
                        best,met=replace(sliding,dive=laid,control=command),at
                        break
                for _ in range(4): future=future.advance(at,at+step,**limits); at+=step
        entry=entry.advance(launch,launch+step,**limits); launch+=step
    return best


def plan_keeper(ball,player,key,team,*,limits,time_origin,delay,quality,dive_speed,surface=DEFAULT_SURFACE,max_ticks=960):
    """Select a reachable catch/parry cue using actual movement and body geometry."""
    now=time_origin+ball.elapsed
    if player.dive and now<player.dive.ready_at: return player
    path=forecast_ball(ball,max_ticks,surface=surface)
    duration=.30
    best=None

    def hand_plan(proposed,future,point,at,diving):
        forward,right,_=body_frame(future.facing)
        delta=(point[0]-future.position[0],point[1]-future.position[1],0.)
        crouch=0. if diving else min(.45,max(0.,1.0-point[2]))
        lean=(0.,0.) if diving else tuple(max(-.65,min(.65,sum(a*b for a,b in zip(delta,axis)))) for axis in (forward,right))
        hands=[]
        for side,sign in (('left',-1),('right',1)):
            destination=(point[0]+sign*right[0]*(BALL_RADIUS+.01)-.05*forward[0],
                         point[1]+sign*right[1]*(BALL_RADIUS+.01)-.05*forward[1],point[2])
            sweep=limb_sweep_towards(key,future,destination,side+'_hand',at,duration,
                                     limits['top'],lean=lean,crouch=crouch)
            if sweep is not None: hands.append(sweep)
        if not hands: return None
        command=FootControl(hands[0],at-duration/2,quality,'hand_save',hands[1] if len(hands)==2 else None,lean,crouch)
        candidate=replace(proposed,control=command)
        zones=[z for z in body_zones(key,replace(future,control=command),at) if z.zone.endswith('_hand')]
        gap=min(room(z,point)-BALL_RADIUS for z in zones)
        return gap,candidate

    for tick in range(12,max_ticks+1,12):
        t=ball.elapsed+tick*PHYSICS_DT
        if t>path.end_time: break
        if t-ball.elapsed<delay+duration/2: continue
        point=path.position_at(t)
        if not in_box(point,team): continue
        at=time_origin+t
        facing=math.atan2(ball.position[1]-player.position[1],ball.position[0]-player.position[0])
        target=(min(105,max(0,point[0])),min(68,max(0,point[1])))
        ground=player.target(target,facing,now,delay)
        proposed=ground
        future=ground.advance(now,at,**limits)
        if point[2]>1.7 and dive_speed>0:
            jump=takeoff_jump(ground,now,at,point[2]-1.7,dive_speed,'two',limits)
            if jump and jump.launched_at>=now+delay+player.jump_lead(jump.speed) and (player.jump is None or jump.launched_at>=player.jump.ready_at):
                proposed=replace(proposed,jump=jump);future=proposed.advance(now,at,**limits)
        ordinary=hand_plan(proposed,future,point,at,False)
        if ordinary and (best is None or ordinary[0]<best[0]): best=ordinary
        if best and best[0]<=0: break
        # A dive can extend the body only after a real reaction and ground push.
        # Lower shots favour lateral rotation, higher shots greater vertical speed.
        launch=max(now+delay+.20,at-.35)
        if at-launch<.10 or dive_speed<=0 or player.jump and launch<player.jump.ready_at: continue
        takeoff=ground.advance(now,launch,**limits)
        delta=tuple(b-a for a,b in zip(takeoff.position,point[:2]))
        distance=math.hypot(*delta)
        if not distance: continue
        direction=tuple(x/distance for x in delta)
        height=min(1.,max(0.,point[2]/takeoff.height))
        # The far leg pushes towards the ball: flatter for low balls, steeper
        # for high ones (high dives about 3.1 m/s up and 2.7 m/s sideways,
        # low dives with more sideways and less vertical momentum: Ibrahim
        # et al. 2019). The 27-49 degree elevations are fitted to those.
        elevation=math.radians(27+22*height)
        push=push_speed(dive_speed,elevation)
        across=push*math.cos(elevation)*push_reach(takeoff.facing,direction)
        air=tuple(v+across*d for v,d in zip(takeoff.state[2:],direction))
        if math.hypot(*air)>limits['top']: air=tuple(a*limits['top']/math.hypot(*air) for a in air)
        dive=build_dive(key,takeoff,launch,push*math.sin(elevation),direction,math.pi/(.70+.50*height))
        if dive is None or at>=dive.landing_at: continue
        # The body slides until ground braking has stopped it, then stands.
        dive=replace(dive,push=tuple(a-v for a,v in zip(air,takeoff.state[2:])),
                     recovery=max(dive.recovery,math.hypot(*air)/limits['brake']))
        # The current pitch movement model is bounded. Do not choose a
        # take-off whose momentum would force a boundary clamp on landing.
        flight=dive.landing_at-launch
        slide=min(dive.recovery,math.hypot(*takeoff.state[2:])/limits['brake'])
        velocity=air
        speed=math.hypot(*velocity)
        distance_factor=flight+slide-.5*limits['brake']*slide**2/speed if speed else flight
        rest=tuple(x+v*distance_factor for x,v in zip(takeoff.position,velocity))
        if not (0<=rest[0]<=105 and 0<=rest[1]<=68): continue
        proposed=replace(ground,dive=dive,jump=None)
        future=proposed.advance(now,at,**limits)
        planned=hand_plan(proposed,future,point,at,True)
        if planned and (best is None or planned[0]<best[0]): best=planned
        if best and best[0]<=0: break
    return best[1] if best is not None else player


def touch_closing_speed(ball_speed, desired_speed, body_mass, restitution):
    """Invert the contact_impulse normal response for one deliberate touch.

    Along the contact normal the existing solver gives
    dv = (1+e)*closing*M/(M+m_b). Return the surface closing speed needed to
    change the ball's normal speed from ball_speed to desired_speed.
    """
    return (desired_speed-ball_speed)*(body_mass+BALL_MASS)/((1+restitution)*body_mass)


def positioned_sweep(key,player,zone,approach,contact,duration,max_speed,lift=None):
    """Three equally timed segments: position, push, return to neutral.

    Offsets are body-local (forward, right, up). The push segment's relative
    velocity is (contact-approach)/segment. The existing LimbSweep speed bound
    and anatomical reach validation apply to every segment; None if invalid.
    """
    try:
        sweep=LimbSweep(zone,(0.,0.,0.),(0.,0.,0.),duration,max_speed,(approach,contact) if lift is None else (lift,approach,contact))
        origin=(*player.position,0.)
        pose=replace(player.pose,facing=player.facing) if player.pose else BodyPose(player.facing,(0.,0.),(.2,.25))
        standing_contact_zones(key,origin,(*player.state[2:],0.),pose,player.height,limb=sweep)
        return sweep
    except ValueError:
        return None


def foot_placement(key,player,now,point,normal,radius,overlap):
    """Body position and heading that put the nearest neutral foot on a contact's approach point.

    The body faces the ball it is going to, as ``chase`` does, so the
    approach is a run rather than a side-step or back-pedal. ``normal`` points
    from the foot toward the ball.
    """
    facing=math.atan2(point[1]-player.position[1],point[0]-player.position[0])
    wanted=tuple(p-n*(BALL_RADIUS+radius+overlap) for p,n in zip(point,normal))
    best=None
    for zone in foot_points(body_zones(key,replace(player,facing=facing,control=None),now,include_control=False)):
        offset=tuple(c-p for c,p in zip(zone.centre,player.position))
        spot=tuple(w-o for w,o in zip(wanted,offset))
        if best is None or math.dist(spot,player.position)<math.dist(best,player.position): best=spot
    return None if best is None else ((min(105.,max(0.,best[0])),min(68.,max(0.,best[1]))),facing)


def ground_rest(position,velocity,spin,surface):
    """Where and when (s from now) a free ground ball comes to rest.

    The ground model itself, run to the end: no forecast is needed.
    """
    if not surface.rolling_decel: return None,math.inf
    position,_,_,elapsed=ground_run(position,velocity,spin,math.inf,surface)
    return position,elapsed


def ball_goal(key,player,target,facing,now,near):
    """Where the ball lies at the player's feet once he stands on ``target``.

    The body standing on the target facing its intended direction, each foot's
    contact point on a ball just in front of it (the existing body zones); the
    one nearer ``near`` (the ball now) is the goal for the ball itself.
    """
    standing=replace(player,state=(*target,0.,0.),facing=facing,control=None)
    forward=(math.cos(facing),math.sin(facing))
    return min(((z.centre[0]+forward[0]*(BALL_RADIUS+z.radius),z.centre[1]+forward[1]*(BALL_RADIUS+z.radius))
                for z in foot_points(body_zones(key,standing,now,include_control=False))),
               key=lambda p:math.dist(p,near[:2]))


def rolls_to(ball,goal,surface,height=1.8):
    """Whether a ground ball's own roll passes ``goal`` within the leg's ground reach."""
    speed=math.hypot(*ball.velocity[:2])
    if speed<=1e-9 or ball.position[2]>BALL_RADIUS+1e-8: return False
    rest,_=ground_rest(ball.position,ball.velocity,ball.spin,surface)
    if rest is None: return False
    _,reach=foot_anchor((0.,0.,0.),0.,'left',height)
    stride=math.sqrt(reach*reach-(reach-BALL_RADIUS)**2)
    # Closest approach of the straight roll, from here to rest, to the goal.
    path=(rest[0]-ball.position[0],rest[1]-ball.position[1])
    length=math.hypot(*path)
    along=max(0.,min(length,sum((g-p)*d for g,p,d in zip(goal,ball.position,path))/length))
    return math.dist(goal,(ball.position[0]+path[0]/length*along,ball.position[1]+path[1]/length*along))<=stride


def runs_into(key,player,ball,now,horizon,*,time_origin,surface,limits):
    """Whether ``player``'s planned run meets ``ball`` with its body within ``horizon`` (s).

    The same test the touch planner uses for positioning: predicted body
    zones against the ball's forecast, here at every physics tick.
    """
    ticks=max(1,math.ceil(horizon/PHYSICS_DT))
    path=forecast_ball(ball,ticks,surface=surface)
    times=[now+k*PHYSICS_DT for k in range(1,ticks+1)]
    for t,body in zip(times,player.advance_many(now,times,**limits)):
        at=path.position_at(min(path.end_time,t-time_origin))
        if any(room(z,at)<BALL_RADIUS for z in body_zones(key,body,t,include_control=False)):
            return True
    return False


def carry_velocity(point,incoming,goal,pace,surface,body=None,brake=None,spin=(0.,0.,0.),height=1.8):
    """Ball velocity a carrying touch intends: towards ``goal`` at the carrier's pace.

    The free roll after the touch must end at the goal, the point the player
    is running to (the existing ground-roll inverse), so near the goal the
    same rule asks for a slowing or stopping touch and past it a drag back.
    A ball whose own roll already ends within the leg's ground reach of the
    goal needs no touch: the player absorbs that with his last stride instead
    of correcting a correction.
    """
    _,reach=foot_anchor((0.,0.,0.),0.,'left',height)
    stride=math.sqrt(reach*reach-(reach-BALL_RADIUS)**2)
    speed=math.hypot(*incoming[:2])
    rest,_=ground_rest(point,incoming,spin,surface)
    if rest is not None and math.dist(rest[:2],goal)<=stride: return incoming
    offset=(goal[0]-point[0],goal[1]-point[1])
    distance=math.hypot(*offset)
    if distance<=1e-9: unit=None; speed=0.
    else:
        unit=(offset[0]/distance,offset[1]/distance)
        speed=min(pace,ground_launch_speed(distance,0.,surface))
    if body is not None and speed>1e-9 or body is not None and unit is None:
        # The body must be able to slow with the ball: it may not leave the
        # ball slower than it can itself come down to in the space between
        # them (its braking limit), or it runs into the ball it just braked.
        # Harder stops take several touches as the body slows.
        position,velocity=body
        heading=unit or ((incoming[0]/math.hypot(*incoming[:2]),incoming[1]/math.hypot(*incoming[:2])) if math.hypot(*incoming[:2])>1e-9 else None)
        if heading is not None:
            closing=velocity[0]*heading[0]+velocity[1]*heading[1]
            space=max(0.,(point[0]-position[0])*heading[0]+(point[1]-position[1])*heading[1]-BALL_RADIUS)
            floor=math.sqrt(max(0.,closing*closing-2*brake*space))
            along=incoming[0]*heading[0]+incoming[1]*heading[1]
            if speed<floor: speed=min(floor,max(along,speed))
            unit=heading
    if unit is None: return (0.,0.,0.)
    return (unit[0]*speed,unit[1]*speed,0.)


def follow_ball(key,player,ball,until,facing,*,time_origin,surface,start=None):
    """The run that keeps a foot behind ``ball`` at time ``until``, moving with it.

    ``ball`` is the ball as it will leave a touch (or as it is). From ``start``
    (the contact time; now if None) the body heads for the foot station
    behind the ball's forecast at ``until`` and passes it at the ball's
    velocity then, so it neither runs past the ball nor away from the next
    touch, and stops behind it when it comes to rest. Before ``start`` the
    body keeps the run the touch was planned on.
    """
    now=time_origin+ball.elapsed if start is None else start
    ahead=forecast_ball(ball,max(1,math.ceil((until-now)/PHYSICS_DT)),surface=surface).final
    speed=math.hypot(*ahead.velocity[:2])
    along=(*(x/speed for x in ahead.velocity[:2]),0.) if speed>.05 else (math.cos(facing),math.sin(facing),0.)
    foot=next(z for z in body_zones(key,player,now,include_control=False) if z.zone.endswith('_foot'))
    # Between touches the limb, not the body, reaches the ball: trail it by
    # half the leg's ground reach, so the next touch is in reach either way
    # and a run that lags or overshoots does not put a foot into it.
    _,reach=foot_anchor((0.,0.,0.),0.,'left',player.height)
    station=foot_placement(key,player,now,ahead.position,along,foot.radius,
                           .5*math.sqrt(reach*reach-(reach-BALL_RADIUS)**2))
    if start is None:
        return player.target(station[0],facing,now,0.,expected_at=time_origin+ahead.elapsed,arrival=tuple(ahead.velocity[:2]))
    if player.pending is not None:
        # Only an intent ready when issued can take the active slot; one still
        # waiting out its reaction keeps the pending slot until replanned.
        if player.pending.delay>0: return player
        player=replace(player,active=player.pending,pending=None)
    observed=player.active.observed_at
    return replace(player,pending=PlayerIntent(station[0],facing,observed,start-observed,
                                               time_origin+ahead.elapsed,tuple(ahead.velocity[:2])))


def rolling(position,velocity,elapsed):
    """A ground ball leaving a touch at ``velocity``, rolling without slip."""
    ticks=elapsed/PHYSICS_DT
    whole=math.ceil(ticks-1e-9)
    return BallState((position[0],position[1],max(BALL_RADIUS,position[2])),velocity,
                     (-velocity[1]/BALL_RADIUS,velocity[0]/BALL_RADIUS,0.),
                     ticks=max(1,whole),tick_fraction=min(1.,max(0.,ticks-whole+1)) if whole>=1 else 1.)


def plan_carry_touch(ball,player,key,direction,*,quality,delay,limits,time_origin,surface,duration,swing_limit,pace_target=None):
    """Schedule a carrying touch only when one is needed and physically possible.

    Returns ``(player, placement)``. ``placement`` is None unless no touch is
    achievable on the player's current run; it is then the (body position,
    heading) from
    which the same planned contact would be reachable (the same
    "foot onto the contact point" cue ``stands_at`` gives), so the carrier's
    movement responds to the ball instead of running away from the touch it
    needs to make.

    The desired outgoing ball speed is the carrier's own predicted running
    speed along the route one nominal limb duration after contact, so the ball
    rolls with the player instead of being launched or attached. The impulse
    direction is the required change of ball velocity, so a lateral drift is
    corrected by the same touch. The required surface speed comes from
    inverting the shared contact solver and is bounded by the limb's existing
    swing budget; any shortfall remains as residual ball speed.

    The limb positions just outside the ball, pushes through the existing
    planned overlap at that relative speed, and returns, within the existing
    nominal limb duration, swing-speed bound and leg reach; the push stroke
    length and speed fix the timing. A plan whose positioning would carry the
    limb into the ball early (for example while the body turns) is rejected.
    No touch is scheduled, and no placement requested, when the ball already
    moves at least that fast along the route (carrying touches do not brake)
    or the ball is airborne; the planner re-checks on the next tick, so touch
    timing emerges from geometry rather than a frequency.
    """
    now=time_origin+ball.elapsed
    mass=sum(effective_mass_range('left_foot'))/2
    restitution=player_contact_restitution(dict(action='dribble_touch'))
    aim=(*direction,0.)
    nominal=duration
    runner=player if pace_target is None else player.target(pace_target,math.atan2(direction[1],direction[0]),now,0.)
    overlap=.015
    def place(at,point,normal,foot):
        return foot_placement(key,player,now,point,normal,foot.radius,overlap)
    def evaluate(segment):
        """Plan for a contact at the start of the push segment."""
        at=now+delay+segment
        path=forecast_ball(ball,max(1,math.ceil((delay+segment)/PHYSICS_DT)),surface=surface)
        point=path.position_at(min(path.end_time,at-time_origin))
        if point[2]>BALL_RADIUS+1e-8: return None
        incoming=(*path.final.velocity[:2],0.)
        future=player.advance(now,at,**limits)
        feet=foot_points(body_zones(key,future,at,include_control=False))
        if not feet: return None
        # Fixed horizon: the nominal limb duration after contact, so the
        # target cannot shrink with the trial sweep time.
        after=runner.advance(now,at+nominal,**limits)
        wanted=(*after.state[2:],0.)
        if pace_target is not None:
            wanted=carry_velocity(point,incoming,ball_goal(key,player,pace_target,math.atan2(direction[1],direction[0]),now,point),math.hypot(*wanted[:2]),surface,
                                  body=(future.position,future.state[2:]),brake=limits['brake'],spin=path.final.spin,height=player.height)
        change=tuple(w-v for w,v in zip(wanted,incoming))
        # The touch brings the ball to the runner's predicted velocity
        # (including its turn): a push, a redirection or a brake, according to
        # which way the required change points. Which side of the ball the
        # foot must be on, and whether it can get there, follow from that
        # direction below; nothing here distinguishes "carry" from "brake".
        size=math.hypot(*change)
        if size<.05: return None
        normal=tuple(c/size for c in change)
        foot=min(feet,key=lambda z:math.dist(z.centre,point))
        # The foot must be on the far side of the ball from the push; if not,
        # the body must first move so that one is.
        if sum((p-c)*n for p,c,n in zip(point,foot.centre,normal))<=0:
            return dict(placement=place(at,point,normal,foot),brake=wanted)
        ball_speed=sum(v*n for v,n in zip(incoming,normal))
        # Neutral foot velocity from the movement prediction, including the
        # body's turning (body-local limb offsets rotate with facing).
        later=player.advance(now,at+PHYSICS_DT,**limits)
        moved=min(foot_points(body_zones(key,later,at+PHYSICS_DT,include_control=False),foot.zone),key=lambda z:math.dist(z.centre,foot.centre))
        body=sum((b-a)/PHYSICS_DT*n for a,b,n in zip(foot.centre,moved.centre,normal))
        swing=min(swing_limit,ball_speed+touch_closing_speed(ball_speed,ball_speed+size,mass,restitution)-body)
        if swing<=0:
            # The run alone closes faster than required: present the foot
            # without a swing; the over-push is the passive solver's result.
            return dict(segment=segment,next=segment,point=point,wanted=wanted,
                        sweep=LimbSweep(foot.zone,(0.,0.,0.),(0.,0.,0.),max(at-(now+delay)+nominal/2,PHYSICS_DT),limits['top']))
        # Symmetric push stroke: approach the existing 1.5 cm planned overlap
        # outside the ball, then push the same distance into it, so small
        # prediction differences cannot make the positioning limb strike it.
        depth=2*overlap
        surface_gap=BALL_RADIUS+foot.radius+overlap
        approach_world=tuple(b-n*surface_gap-c for b,n,c in zip(point,normal,foot.centre))
        contact_world=tuple(a+n*depth for a,n in zip(approach_world,normal))
        forward,right,_=body_frame(future.facing)
        def local(v): return (sum(a*b for a,b in zip(v,forward)),sum(a*b for a,b in zip(v,right)),v[2])
        sweep=positioned_sweep(key,future,foot.zone,local(approach_world),local(contact_world),3*segment,swing_limit)
        if sweep is not None:
            # Feasibility: while positioning, the moving and turning body must
            # not carry the limb into the ball before the push begins.
            command=FootControl(sweep,now+delay,quality,'dribble_touch')
            for fraction in (.25,.5,.75,1.):
                t=now+delay+fraction*segment
                moved=replace(player.advance(now,t,**limits),control=command)
                at_ball=path.position_at(min(path.end_time,t-time_origin))
                if any(z.zone==foot.zone and room(z,at_ball)<BALL_RADIUS
                       for z in body_zones(key,moved,t)):
                    sweep=None
                    break
        if sweep is None: return dict(placement=place(at,point,normal,foot))
        # The push segment length fixes its duration at the required speed.
        return dict(segment=segment,next=depth/swing,sweep=sweep,point=point,wanted=wanted)
    plan=None
    segment=nominal/3
    for _ in range(6):
        result=evaluate(segment)
        if result is None: return player,None
        if 'brake' in result and pace_target is not None:
            # No foot can get behind this change (a brake or a drag back):
            # the sole can meet the ball from above with the same intention,
            # over the shortest stroke the swing budget allows.
            for stroke in SOLE_STROKES:
                soled,_=plan_sole_touch(ball,player,key,result['brake'],quality=quality,delay=delay,limits=limits,
                                        time_origin=time_origin,surface=surface,duration=stroke,swing_limit=swing_limit,
                                        follow=math.atan2(direction[1],direction[0]))
                if soled is not player: return soled,None
        if 'placement' in result: return player,result['placement']
        if abs(result['next']-segment)<PHYSICS_DT/4:
            plan=result
            break
        segment=result['next']
        # Slower than one nominal limb duration allows: not feasible yet.
        if 3*segment>nominal: return player,None
    if plan is None: return player,None
    command=FootControl(plan['sweep'],now+delay,quality,'dribble_touch')
    planned=replace(player,control=command)
    if pace_target is not None:
        # The touch carries the body's run: from the contact, follow the ball
        # as this touch means to leave it.
        contact=now+delay+plan['segment']
        planned=follow_ball(key,planned,rolling(plan['point'],plan['wanted'],contact-time_origin),
                            command.end_at,math.atan2(direction[1],direction[0]),
                            time_origin=time_origin,surface=surface,start=contact)
    return planned,None


# Planned push of the descending foot past first touch (m). It absorbs the
# forecast's timing error at ball speeds of a few m/s (one tick moves the ball
# 1.2 cm at 3 m/s); it is the deepest the prescribed sole can overlap the ball.
SOLE_OVERLAP=.010
# Candidate sole stroke durations (lift, approach, press, return), shortest
# first. The lift must clear the ball within the swing budget, so very short
# strokes are infeasible; 0.5 s is the stroke the sole benchmark validates.
SOLE_STROKES=()


def sole_stroke(velocity, spin, foot_velocity, wanted, mass, restitution, friction, limit, *, tolerance=.02):
    """Smallest sole stroke that takes the ball's ground velocity to ``wanted``.

    The foot comes down on the ball (press speed ``p``) while sliding along
    the required change of ball velocity (drag speed ``s``). Both are chosen
    by running the same joint solver the contact itself uses (the sole and the
    pitch together), so braking, settling, drag-back and redirect are one
    mechanism. Presses are tried from gentlest upward and the first that can
    deliver the change wins; a request the friction cone or the swing budget
    cannot meet leaves its shortfall as residual ball speed.

    Returns ``(press, drag, direction, outgoing velocity)``.
    """
    from ball import solve_contacts
    ground=dict(normal=(0,0,1),surface_velocity=(0,0,0),restitution=0.,friction=friction,body_mass=math.inf)
    change=(wanted[0]-velocity[0],wanted[1]-velocity[1])
    need=math.hypot(*change)
    direction=(change[0]/need,change[1]/need) if need>1e-9 else (0.,0.)
    def outcome(press,drag):
        surface=(foot_velocity[0]+drag*direction[0],foot_velocity[1]+drag*direction[1],-press)
        sole=dict(normal=(0,0,-1),surface_velocity=surface,restitution=restitution,friction=friction,body_mass=mass)
        # Planning precision: far finer than the 2 cm/s the plan accepts. The
        # contact itself is resolved later by the solver at its full default.
        return solve_contacts(velocity,spin,[sole,ground],tolerance=1e-7)[0]
    def gap(press,drag):
        out=outcome(press,drag)
        return need-((out[0]-velocity[0])*direction[0]+(out[1]-velocity[1])*direction[1])
    best=None
    press=.25
    while press<=limit:
        top=math.sqrt(max(0.,limit*limit-press*press))
        if need<=tolerance or gap(press,0.)<=tolerance:
            return press,0.,direction,outcome(press,0.)
        shortfall=gap(press,top)
        if shortfall<=tolerance:
            # Drag to 0.1 mm/s: its effect on the ball is far inside tolerance.
            lo,hi=0.,top
            while hi-lo>1e-4:
                mid=(lo+hi)/2
                if gap(press,mid)>tolerance: lo=mid
                else: hi=mid
            return press,hi,direction,outcome(press,hi)
        if best is None or shortfall<best[0]: best=(shortfall,press,top)
        press*=1.35
    if best is None: return None
    return best[1],best[2],direction,outcome(best[1],best[2])


def plan_sole_touch(ball,player,key,wanted,*,quality,delay,limits,time_origin,surface,duration,swing_limit,follow=None):
    """Schedule a deliberate sole-of-foot contact on a ground ball.

    ``wanted`` is the ball's intended horizontal velocity after the touch: zero
    to brake or settle, backward for a drag, any other direction to redirect.
    Returns ``(player, placement)`` like ``plan_carry_touch``: ``placement`` is
    the (body position, heading) from which the same contact would be reachable
    when it is not yet reachable, and both are None when no sole contact is
    possible (airborne ball, nothing to meet).

    The foot rises to a point above the ball, comes down onto it through the
    existing planned overlap while sliding along the required change of ball
    velocity, and returns, in three equal segments of the nominal limb duration.
    Press and drag speed are inverted from the joint sole-and-pitch solve
    (``sole_stroke``) at the ball state forecast for the touch, so the gentlest
    press that delivers the change is used; the height the foot starts its
    descent from, press speed times segment time, is the only place that speed
    enters the geometry. The foot meets the ball where the forecast puts it
    when the descending foot reaches its top, so it leads a rolling ball.
    """
    now=time_origin+ball.elapsed
    mass=sum(effective_mass_range('left_foot'))/2
    restitution=player_contact_restitution(dict(action='sole_control',control_quality=quality))
    overlap=SOLE_OVERLAP
    segment=duration/4
    ready=now+delay
    press=.5
    for _ in range(8):
        touch=ready+3*segment-overlap/press
        path=forecast_ball(ball,max(1,math.ceil((touch-now)/PHYSICS_DT)+1),surface=surface)
        point=path.position_at(min(path.end_time,touch-time_origin))
        if point[2]>BALL_RADIUS+1e-8 or path.final.position[2]>BALL_RADIUS+1e-8: return player,None
        future=player.advance(now,ready+2*segment,**limits)
        neutral=body_zones(key,future,ready+2*segment,include_control=False); feet=foot_points(neutral)
        if not feet: return player,None
        foot=min(feet,key=lambda z:math.dist(z.centre,point))
        later=player.advance(now,ready+2*segment+PHYSICS_DT,**limits)
        moved=min(foot_points(body_zones(key,later,ready+2*segment+PHYSICS_DT,include_control=False),foot.zone),key=lambda z:math.dist(z.centre,foot.centre))
        body=tuple((b-a)/PHYSICS_DT for a,b in zip(foot.centre,moved.centre))
        state=path.final
        intended=wanted(point) if callable(wanted) else wanted
        stroke=sole_stroke(state.velocity,state.spin,body,intended,mass,restitution,surface.friction,swing_limit)
        if stroke is None: return player,None
        wanted_press,drag,direction,_=stroke
        if abs(wanted_press-press)<1e-6: break
        press=wanted_press
    else:
        return player,None
    # Its sole comes down on the ball, studs first, whichever part of the foot is over it.
    z_touch=BALL_RADIUS+BALL_RADIUS+foot.centre[2]-min(z.centre[2]-abs(z.axis[2] if z.axis else 0.)-z.radius for z in neutral if z.zone==foot.zone)
    if CONNECTED_LEG_GEOMETRY and future.gait is not None:
        # An action's foot rides with the hips, a little into the turf when they are low.
        z_touch+=(ANKLE-.04)*future.height-future.lowered
    swing=(drag*direction[0],drag*direction[1],-press)
    wait=touch-(ready+2*segment)
    # Where the foot (neutral at the end of positioning) must be at the start
    # of the push: it moves with the body plus the swing until it meets the ball.
    contact_world=(point[0]-(body[0]+swing[0])*wait,point[1]-(body[1]+swing[1])*wait,z_touch+press*wait-press*wait)
    approach_world=(contact_world[0],contact_world[1],z_touch-overlap+press*segment)
    contact_world=(approach_world[0]+swing[0]*segment,approach_world[1]+swing[1]*segment,z_touch-overlap)
    # The foot is on the ball's top when the descent reaches z_touch:
    # shift horizontally so that instant, not the segment end, matches the ball.
    approach_world=tuple(a-c for a,c in zip(approach_world,foot.centre))
    contact_world=tuple(a-c for a,c in zip(contact_world,foot.centre))
    forward,right,_=body_frame(future.facing)
    def local(v): return (sum(a*b for a,b in zip(v,forward)),sum(a*b for a,b in zip(v,right)),v[2])
    # The foot rises to a point above its approach before coming down; the
    # lowest lift that clears the ball on every tick of the approach is used.
    steps=max(1,math.ceil((touch-ready)/PHYSICS_DT))
    # The body's run does not depend on the lift height: predict it once.
    checks=[ready+(touch-ready)*i/steps-(PHYSICS_DT if i==steps else 0.) for i in range(1,steps+1)]
    bodies=None
    sweep=None
    for height in (.10,.20,.30):
        lift_world=tuple(a+(height if i==2 else 0.) for i,a in enumerate(approach_world))
        candidate=positioned_sweep(key,future,foot.zone,local(approach_world),local(contact_world),4*segment,swing_limit,lift=local(lift_world))
        if candidate is None: continue
        command=FootControl(candidate,ready,quality,'sole_control')
        if bodies is None: bodies=player.advance_many(now,checks,**limits)
        clear=True
        for t,body_at in zip(checks,bodies):
            at_ball=path.position_at(min(path.end_time,t-time_origin))
            if any(z.zone==foot.zone and room(z,at_ball)<BALL_RADIUS-1e-9
                   for z in body_zones(key,replace(body_at,control=command),t)):
                clear=False
                break
        if clear:
            sweep=candidate
            break
    if sweep is None:
        return player,foot_placement(key,player,now,point,(0.,0.,-1.),foot.radius,overlap)
    planned=replace(player,control=FootControl(sweep,ready,quality,'sole_control'))
    # The ball must reach this foot's sole first: a shin, the other foot or
    # the body in its path would be struck before the planned touch.
    _,_,first=trace_live_pass(ball,{key:planned},limits=limits,time_origin=time_origin,stop_at_rest=False,surface=surface,
                              max_ticks=max(1,math.ceil((touch-now)/PHYSICS_DT)+2))
    if first is None or first['kind']!='player_contact' or first.get('action')!='sole_control':
        return player,None
    if follow is not None:
        # The stroke carries the body's run: from the touch, follow the ball
        # as the sole means to leave it (facing ``follow``).
        planned=follow_ball(key,planned,rolling(point,(*intended[:2],0.),touch-time_origin),
                            planned.control.end_at,follow,time_origin=time_origin,surface=surface,start=touch)
    return planned,None


def challenge_contact(tackler,attacker,before,after,start,end,technique=None,*,limits=None):
    """Swept foot-to-leg contact evidence; referee severity remains a separate decision."""
    if end<=start or technique=='contain': return None
    command=before[tackler].control
    shoulder=technique=='shoulder'
    dive=before[tackler].dive
    sliding=technique=='sliding' and dive and dive.ground_decel
    if not shoulder and (not isinstance(command,FootControl) or command.action!='tackle_contact'):
        return None
    ready=dive.launched_at if sliding else command.ready_at if not shoulder else start
    finish=dive.ready_at if sliding else command.end_at if not shoulder else end
    if ready>=end or finish<=start: return None
    if not shoulder and limits is not None:
        lo=max(start,ready);hi=min(end,finish)
        segments=len(command.sweep.waypoints)+1
        cuts=[lo,hi,*(t for i in range(segments+1) if lo<(t:=command.ready_at+i*command.sweep.duration/segments)<hi)]
        if sliding: cuts.extend(t for t in (dive.landing_at,dive.ready_at-dive.rising) if lo<t<hi)
        cuts=sorted(set(cuts))
        if cuts!=[start,end]:
            for a,b in zip(cuts,cuts[1:]):
                first=challenge_contact(tackler,attacker,
                    {k:before[k].advance(start,a,**limits) for k in (tackler,attacker)},
                    {k:before[k].advance(start,b,**limits) for k in (tackler,attacker)},a,b,technique)
                if first: return first
            return None
    a0=body_zones(tackler,before[tackler],start);a1=body_zones(tackler,after[tackler],end)
    b0=body_zones(attacker,before[attacker],start);b1=body_zones(attacker,after[attacker],end)
    first=None
    for a,c in zip(a0,a1):
        if (a.zone not in ('torso','chest') if shoulder else not a.zone.endswith(('_foot','_shin','_thigh')) if sliding else a.zone!=command.sweep.zone): continue
        for b,d in zip(b0,b1):
            if (b.zone not in ('torso','chest') if shoulder else not b.zone.endswith(('_foot','_shin','_thigh'))): continue
            p=tuple(x-y for x,y in zip(a.centre,b.centre));q=tuple(x-y for x,y in zip(c.centre,d.centre))
            if a.axis is not None or b.axis is not None:
                met=parts_meet(a,c,b,d)
                if met is None: continue
                f,(a,b),(c,d)=met
                p=tuple(x-y for x,y in zip(a.centre,b.centre));q=tuple(x-y for x,y in zip(c.centre,d.centre))
            elif sum((y-x)*x for x,y in zip(p,q))>=0: continue
            else: f=swept_contact(p,q,(0,0,0),a.radius+b.radius)
            if f is not None:
                separation=tuple(x+f*(y-x) for x,y in zip(p,q))
                distance=math.hypot(*separation)
                closing=-sum((y-x)*n for x,y,n in zip(p,q,separation))/(end-start)/distance if distance else 0.
                if closing<=0: continue
                position=tuple(x+f*(y-x) for x,y in zip(b.centre,d.centre))
                at=start+f*(end-start)
                if first is None or at<first['time']:
                    first=dict(kind='challenge_contact',time=at,player=tackler,victim=attacker,
                               zone=b.zone,technique=technique,relative_speed=math.dist(p,q)/(end-start),
                               closing_speed=closing,position=position,normal=tuple(n/distance for n in separation),
                               swing_start=ready,
                               lateral=abs(math.sin(math.atan2(separation[1],separation[0])-before[attacker].facing)))
    return first


# Nominal carrying-touch limb duration (s), as the carrier has always used.
CARRY_TOUCH=.20


def trace_ground_duel(ball,players,carrier,defender,*,target,technique,quality,delays,limits,
                      time_origin=0.,mass_bound='max_mass',max_ticks=480,surface=DEFAULT_SURFACE,stability=None,controlled_start=False,arrive=1.,minds=None):
    """Continuous ground contest on the same clock. No attachment or result roll.

    A controlled start ends once the controlling carrier is within ``arrive``
    metres of the target (None: run the whole horizon, so arrival can be held).
    The others, in ``minds`` (Chase), close in or hold as each sees fit."""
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
                                               others={carrier:players[carrier]} if CONNECTED_LEG_GEOMETRY else None)
            planned[key]=len(contacts)
        struck=still_struck(ball,players,struck,now,limits)
        if minds: players=chases(ball,players,minds,limits=limits,time_origin=time_origin,surface=surface)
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
            if technique=='shoulder' and not CONNECTED_LEG_GEOMETRY:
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
                if minds: wake(minds,time_origin+ball.elapsed)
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
