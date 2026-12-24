"""Player against player: pushes, trips and knocks (press_players)."""
import math
from ball import BALL_RADIUS, EFFECTIVE_MASS_RANGES, FootControl, PHYSICS_DT, along_bone, effective_mass_range, part_at, thick
from body import BONE, FOOT, HIP_JOINT, LEAN_TIME, _settle, firmness, shoulders_turn, steered, swung
from dataclasses import replace
from itertools import combinations
from movement import HURTFUL, HURTS, READY, body_frame
from utils import GRAVITY, clamp
from . import settings
from .constants import (
    BENDS, CAUGHT, CLOTH_GRIP, CONTACT_DAMPING, CONTACT_STIFFNESS, FLESH, GIVE_BACK, LIMB_STIFFNESS, SETTLED_DEPTH, SKIN_GRIP,
    SWEPT_MASS)
from .falling import nursing, on_bone
from .zones import body_parts, body_zones, part_near, with_gait
from .touch import RELEASE_TOLERANCE, swept_bodies
from .arms import SIDE_ON_TIME, leans_in, turns_to_bar, use_arms
from .solid import GOALS, keep_apart, off_feet
from .hands import ON_BALL, fronts, look_round, use_neck, use_wrists

LEG_PARTS=('_foot','_shin','_thigh')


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
        apart=[d+(s*ax[k] if ax else 0.)-(t*bx[k] if bx else 0.) for k,d in enumerate((dx,dy,dz))]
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
    if touch is None or touch[0]<=2*FLESH['chest']: return None
    nx,ny=touch[1]; flat=math.hypot(nx,ny)
    far=min(BENDS[0],touch[0]/2-FLESH['chest'])*flat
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


def body_challenges(before,start,end,limits,ball_position):
    """Bodies and legs that come together during this tick, as evidence for
    the referee in the shape of ``challenge_contact``. The one who brings the
    most speed into it is the ``player``, unless the other had only just
    stepped into the way (``moved_in``), too late to be avoided."""
    if not settings.CONNECTED_LEG_GEOMETRY or end<=start: return ()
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


def swing_back(player,dt):
    """This player with what others pushed aside on its way back."""
    if any(player.aside):
        left=[v and tuple(a*math.exp(-dt/GIVE_BACK) for a in v) for v in player.aside]
        player=replace(player,aside=tuple(v if v and math.hypot(*v)>1e-3 else None for v in left))
    if player.bent:
        left=tuple(a*math.exp(-dt/GIVE_BACK) for a in player.bent)
        player=replace(player,bent=left if math.hypot(*left)>1e-3 else None)
    if player.dive is not None and player.dive.over:
        # Lying on another, it comes down as it is let.
        rate=player.dive.over_rate-GRAVITY*dt
        player=replace(player,dive=replace(player.dive,over=max(0.,player.dive.over+rate*dt),over_rate=rate if player.dive.over+rate*dt>0 else 0.))
    return player


def hurts_like(speed,one,other):
    """The speed (m/s) at which two bodies as firm as most would press as hard
    as these two spots (N/m) do at ``speed``: the push grows with the speed
    and the root of how hard both are."""
    return speed*math.sqrt(one*other/(one+other)/CONTACT_STIFFNESS)


# Below this no two spots hurt: the hardest two press as HURTFUL's slowest at it.
HURTS_AT_LEAST=HURTFUL[0]/hurts_like(1.,BONE,BONE)
HOP_SIGHT=9.   # m; no hop starts further off than this
UNDERFOOT=.25  # m; a foot coming down meets what is lower than this (estimate)


# A push on a twisted trunk meets one shoulder first, some .15 m from the spine.
# Where that turns it back by as much as the waist can hold (N m, estimate) ribs,
# head and arms (.3 kg m^2) go all the way square, by less one part of it, no
# faster than this (s): 3 kN there does 20 degrees in .02.
TWIST_HOLDS,TWIST_GIVES=150.,.02


class Press:
    """One tick of bodies touching: who presses whom, and what it does to them."""

    def __init__(self, players, time, dt, before, limits, ball):
        self.players = players
        self.time = time
        self.dt = dt
        self.before = before
        self.limits = limits
        self.ball = ball
        self.bodies,self.posed,self.pushes,self.caught,self.awaited,self.noticed,self.near,self.bent,self.turned,self.held={},{},{},{},{},{},{},{},{},{}
        self.hard={}
        self.moves={}

    def zones(self, key):
        # What bends out of the way is part of how deep the two are pressed.
        if key not in self.posed: self.posed[key]=body_zones(key,replace(self.players[key],bent=None),self.time)
        return self.posed[key]

    def body(self, key):
        if key not in self.bodies: self.bodies[key]=body_parts(self.players[key],self.zones(key))
        return self.bodies[key]

    def firm(self, key):
        if key not in self.hard: self.hard[key]=firmness(self.zones(key),self.players[key].height,*fronts(self.players[key]))
        return self.hard[key]

    def lifted(self, zone):
        """Whether that leg part is of a leg in the air."""
        gait=self.players[zone.player].gait
        return gait is not None and getattr(gait,zone.zone.partition('_')[0]).lift is not None

    def motion(self, zone,s=0.):
        # The surface's own velocity: body, stride and foot action together.
        key=zone.player
        if key not in self.moves: self.moves[key]=moving(body_zones(key,replace(self.before[key],bent=None),self.time-self.dt),self.zones(key),self.dt)
        return self.moves[key](zone,s)

    def feel(self, key,part,speed):
        # Of two knocks the harder is the one it holds.
        hard=clamp((speed-HURTFUL[0])/(HURTFUL[1]-HURTFUL[0]),0.,1.); was=self.players[key].hurt
        # Holding one hurt already, it does not let go for the next.
        if hard and not nursing(self.players[key],self.time) and (was is None or self.time-was[2]>HURTS or hard>was[1]): self.players[key]=replace(self.players[key],hurt=(part,hard,self.time))

    def turn_in_the_air(self):
        """Falling with no foot down, it has nothing to swing its limbs against but itself."""
        for key,player in self.players.items():
            dive,was=player.dive,self.before[key]
            # Falling with no foot down, it has nothing to swing its limbs against but itself.
            if settings.CONNECTED_LEG_GEOMETRY and dive is not None and dive.feet and was.dive is not None and self.time<dive.landing_at and all(swings for _,swings in dive.feet):
                pose,turn=body_zones(key,was,self.time-self.dt,turned=False),0.
                for _ in range(3):      # hands and feet on their way somewhere move on it again as it turns
                    facing=player.facing+turn
                    turn=swung(pose,body_zones(key,replace(player,facing=facing),self.time,turned=False),player.height,facing-was.facing)
                self.players[key]=replace(player,facing=math.remainder(player.facing+turn,math.tau))

    def reach(self, player):
        return player.height*(1.1 if player.dive is not None else .5)

    def press_pairs(self):
        """Every two bodies: what they see coming, legs caught, and pushes and friction between them."""
        for (a,first),(b,second) in combinations(self.players.items(),2):
            self.watch_out(a, b, first, second)
            first,second=self.players[a],self.players[b]
            if math.dist(first.position,second.position)>self.reach(first)+self.reach(second): continue
            self.near.setdefault(a,[]).append(b); self.near.setdefault(b,[]).append(a)
            (firm_a,limbs_a),(firm_b,limbs_b)=self.body(a),self.body(b)
            driven=bend(self.zones(a),self.zones(b))
            if driven:
                for key,sign in ((a,1),(b,-1)): self.bent[key]=tuple(w+sign*v for w,v in zip(self.bent.get(key,(0.,0.)),driven))
            closing=tuple(v-u for u,v in zip(first.state[2:],second.state[2:]))
            self.catch_legs(a, b, firm_a, firm_b, limbs_a, limbs_b)
            self.push_apart(a, b, closing, firm_a, firm_b, first, limbs_a, limbs_b, second)

    def rub(self, speeds):
        """Friction wherever bodies press, by all that presses them there, no
        more than would stop the two sliding past each other. ``speeds`` are
        as the presses leave them (yield_ground)."""
        for (a,b),held in self.held.items():
            first,second=self.players[a],self.players[b]; total=sum(i for i,*_ in held)
            for pressed,normal,point,height,skin in held if total else ():
                flat=math.hypot(*normal[:2])
                if not flat: continue
                nx,ny=(n/flat for n in normal[:2])
                out=[(point[0]-p.middle[0])*nx+(point[1]-p.middle[1])*ny for p in (first,second)]
                (ax,ay,_,turns_a),(bx,by,_,turns_b)=speeds[a],speeds[b]
                slip=(by-ay)*nx-(bx-ax)*ny+turns_b*out[1]-turns_a*out[0]
                gives=sum((1+o*o/p.turn_inertia)/p.mass for o,p in zip(out,(first,second)))
                wet=(first.wet+second.wet)/2
                rough=sum(share*(dry+(soaked-dry)*wet) for share,(dry,soaked) in ((skin,SKIN_GRIP),(1-skin,CLOTH_GRIP)))
                grip=math.copysign(min(rough*pressed,abs(slip)/gives*pressed/total),slip)
                impulse=(-ny*grip,nx*grip)
                self.pushes.setdefault(a,[]).append((impulse,height,grip*out[0]))
                self.pushes.setdefault(b,[]).append((tuple(-i for i in impulse),height,-grip*out[1]))

    def push_apart(self, a, b, closing, firm_a, firm_b, first, limbs_a, limbs_b, second):
        """Bodies pressed into each other push back."""
        legs=[[z for z in limbs if z.zone.endswith(LEG_PARTS)] for limbs in (limbs_a,limbs_b)]
        upper=[[z for z in limbs if z not in own] for limbs,own in zip((limbs_a,limbs_b),legs)]
        bare={id(z) for zones in upper for z in zones}      # heads, arms and hands
        for stiffness,one,other in ((CONTACT_STIFFNESS,firm_a,firm_b),(LIMB_STIFFNESS,limbs_a,firm_b+upper[1]),(LIMB_STIFFNESS,firm_a,limbs_b),
                                    (LIMB_STIFFNESS,upper[0],legs[1]),(LIMB_STIFFNESS,*legs)):
            touch=pressing(one,other,self.motion if one is legs[0] else None,bare)
            if touch is None: continue
            if one is legs[0] and any(p.dive is not None and p.dive.lead and p.dive.trail!='fold' for p in (first,second)):
                # Straight locked legs do not give: the whole body is behind them.
                stiffness=CONTACT_STIFFNESS
            depth,normal,(*point,height),met,skin,(part,s,rival,t)=touch
            if stiffness==LIMB_STIFFNESS and first.dive is None and second.dive is None:
                # A swinging thigh gives at the hip, and next to that it cannot
                # (give_way: nor can it go round): met there it holds as firm
                # as the trunk, further out as the square of the lever.
                far=[(1-u)/2 for z,u in ((part,s),(rival,t)) if z.zone.endswith('_thigh') and self.lifted(z)]
                if far: stiffness=min(CONTACT_STIFFNESS,LIMB_STIFFNESS/max(min(far),.1)**2)
            self.noticed[a,b]=self.noticed[b,a]=True
            # How far the push passes to the left of each body's long axis.
            arms=[(point[0]-p.middle[0])*normal[1]-(point[1]-p.middle[1])*normal[0] for p in (first,second)]
            # Legs swing far faster than the bodies they belong to.
            speed=met if one is legs[0] else sum(v*n for v,n in zip(closing,normal))+second.spin*arms[1]-first.spin*arms[0]
            # An arm, head or leg strikes as fast as it is itself swung.
            strikes=speed if one is firm_a and other is firm_b else max(speed,sum((v-u)*n for u,v,n in zip(self.motion(part,s),self.motion(rival,t),normal)))
            if strikes>HURTS_AT_LEAST:
                # A sharp elbow or a head hurts where a shoulder would not.
                mine,yours=on_bone(part,s),on_bone(rival,t)
                hurts=hurts_like(strikes,self.firm(a)(part,yours),self.firm(b)(rival,mine))
                self.feel(a,part.zone,hurts); self.feel(b,rival.zone,hurts)
            force=stiffness*max(0.,depth+CONTACT_DAMPING/CONTACT_STIFFNESS*speed*min(1.,depth/SETTLED_DEPTH))
            impulse=tuple(force*n*self.dt for n in normal)
            if one is firm_a and other is firm_b: self.turned[a],self.turned[b]=force*arms[0],-force*arms[1]
            self.pushes.setdefault(a,[]).append((impulse,height,force*self.dt*arms[0]))
            self.pushes.setdefault(b,[]).append((tuple(-i for i in impulse),height,-force*self.dt*arms[1]))
            if one is not legs[0]: self.held.setdefault((a,b),[]).append((force*self.dt,normal,point,height,skin))

    def catch_legs(self, a, b, firm_a, firm_b, limbs_a, limbs_b):
        """Legs caught on the other body."""
        for key,limbs,other,blocks in ((a,limbs_a,b,firm_b+limbs_b),(b,limbs_b,a,firm_a+limbs_a)):
            # A body on the ground can take both legs at once, a leg only one.
            for own in (limbs,) if self.players[other].dive is None else ([z for z in limbs if z.zone.startswith(side)] for side in ('left','right')):
                leg=caught_leg(self.players[key],own,self.players[other],blocks,self.time,self.motion) if key not in self.caught or self.players[other].dive is not None else None
                if leg is None: continue
                side,normal,height,speed,swept,*_=leg
                command=self.players[key].control
                if isinstance(command,FootControl) and command.ready_at<=self.time<command.end_at and command.sweep.zone==side+'_foot':
                    # The action goes no further: the foot is drawn back the way it came.
                    gone=self.time-command.ready_at
                    if 2*gone<command.sweep.duration:
                        self.players={**self.players,key:replace(self.players[key],control=replace(command,ready_at=command.ready_at-(command.sweep.duration-2*gone)))}
                    continue
                self.caught.setdefault(key,[]).append((side,normal,swept))
                if self.players[other].dive is not None: self.feel(key,side+'_shin',speed)
                foot=getattr(self.players[key].gait,side); planted=foot.lift is None
                if self.players[other].dive is not None and foot.caught is None:
                    # A planted leg is swept along by the body that hits it; a
                    # swinging one stops, and its hip takes the jolt.
                    if planted: speed=sum((v-u)*n for u,v,n in zip(self.players[key].state[2:],self.players[other].state[2:],normal))
                    impulse=tuple(SWEPT_MASS*self.players[key].mass*speed*n for n in normal)
                    out=(-1 if side=='left' else 1)*HIP_JOINT*self.players[key].height*(not planted)
                    right=body_frame(self.players[key].facing)[1]
                    self.pushes.setdefault(key,[]).append((impulse,height,out*(right[0]*impulse[1]-right[1]*impulse[0])))
                    self.pushes.setdefault(other,[]).append((tuple(-i for i in impulse),height,0.))

    def watch_out(self, a, b, first, second):
        """What two players see coming of each other: a push to get ready for, a body to go round or over."""
        for key,one,rival,other in ((a,first,b,second),(b,second,a,first)):
            if one.sees(other): self.noticed[key,rival]=True
            push=one.foresees(other,one.sure_of(rival,self.time))
            if push is not None and math.hypot(*push)>math.hypot(*self.awaited.get(key,(0.,0.))): self.awaited[key]=push
            down=other.dive is not None and other.dive.launched_at<=self.time
            if down and one.dive is None and math.dist(one.position,other.position)<HOP_SIGHT:
                # One on the ground in its way it goes round or over, if it saw them in time.
                seen=next((since for k,since,last in one.aware if k==rival and self.time-last<.1),None)
                clear=None if seen is None else one.avoids(other,lambda ahead: [(on_bone(z,s),thick(z,s)) for z in body_zones(rival,self.players[rival],self.time+ahead) for s in ((0.,) if z.axis is None else (-1.,-.5,0.,.5,1.))],max(seen,other.dive.launched_at) if down else seen,self.time,self.limits)
                if clear is not None: self.players[key]=clear

    def go_round(self):
        """Those not out to challenge anyone keep clear of all they have seen on their feet."""
        for key,player in self.players.items():
            if not player.active.yields or player.dive is not None: continue
            others=[self.players[k].state for k,since,last in player.aware if self.time-since>=player.reaction and self.players[k].dive is None and math.dist(player.position,self.players[k].position)<HOP_SIGHT]
            if others: self.players[key]=player.goes_round(others,self.time,self.limits)

    def mind_feet(self):
        """Nobody sets a foot down on a body, a boot or a post they see there, if they can help it."""
        for key,one in self.players.items():
            if one.gait is None or one.dive is not None or one.gait.left.lift is None and one.gait.right.lift is None: continue
            knows=[k for k,since,_ in one.aware if k in self.players and k!=key and one.sure_of(k,self.time)>.5]
            def lies(ahead,at):
                things=[]
                for rival in knows:
                    other=self.players[rival]; way=other.state[2:]
                    if math.dist(at,[p+v*ahead for p,v in zip(other.position,way)])>2.: continue
                    if other.dive is None and other.gait is not None:
                        things+=[other.boot(foot.anchor if foot.lift is None else steered(other.gait,side,foot.aside,other.position,way,other.facing,other.height)[1],foot.yaw if foot.yaw is not None else other.facing)
                                 for side in ('left','right') for foot in (getattr(other.gait,side),)]
                    elif other.dive is not None:
                        gone=[one.reading*v*ahead for v in way]
                        for z in body_zones(rival,other,self.time):
                            ends=[on_bone(z,s) for s in (-1.,1.)]
                            if min(e[2] for e in ends)-z.radius<UNDERFOOT: things.append((*(tuple(p+g for p,g in zip(e,gone)) for e in ends),z.radius))
                if min(at[0],105-at[0])<2.: things+=[(post.centre[:2],post.centre[:2],post.radius) for x in GOALS if abs(at[0]-x)<2. for post in GOALS[x][:2]]
                return things
            self.players[key]=one.steps_clear(lies)

    def use_arms(self):
        """Arms push, pull and bar."""
        hands,given,self.ready=use_arms(self.players,self.time,self.dt,self.zones)
        self.awaited={**self.awaited,**self.ready}
        for key,other,impulse,at in given:
            self.noticed[key,other]=self.noticed[other,key]=True
            for one,sign in ((other,1),(key,-1)):
                i=tuple(sign*v for v in impulse); p=self.players[one].middle
                self.pushes.setdefault(one,[]).append((i,at[2],(at[0]-p[0])*i[1]-(at[1]-p[1])*i[0]))
        self.players={key:replace(player,hands=hands[key]) if key in hands else player for key,player in self.players.items()}

    def turn_side_on(self):
        """Turn waist and hips to bar a body behind."""
        for key,player in self.players.items():
            waist,hips=turns_to_bar(player,self.players)
            if player.gait is not None and (waist or hips or player.side_on or player.gait.guard):
                left,rate=_settle(player.gait.guard-waist,player.gait.guard_rate,self.dt,3.89/SIDE_ON_TIME)
                self.players[key]=replace(player,side_on=hips,gait=replace(player.gait,guard=0. if not waist and abs(left)<1e-4 else waist+left,guard_rate=rate))

    def yield_ground(self):
        """Go no deeper into each other than flesh gives, and wait for one who lies on top."""
        players={key:swing_back(player,self.dt) for key,player in self.players.items()}
        for key,driven in self.bent.items():
            if math.hypot(*driven)>math.hypot(*players[key].bent or (0.,0.)): players[key]=replace(players[key],bent=driven)
        def holds(one,x,other,y):
            # A leg a slide sweeps goes with it (catch_foot).
            for key,part,rival in ((one,x.zone,other),(other,y.zone,one)):
                if part.endswith(('_shin','_foot')) and self.players[rival].dive is not None and self.players[rival].dive.lead and any(leg[0]==part.partition('_')[0] for leg in self.caught.get(key,())): return True
            return False
        speeds={}
        for key,player in players.items():
            given=self.pushes.get(key,())
            speeds[key]=[*(v+sum(i[k] for i,*_ in given)/player.mass for k,v in enumerate(player.state[2:])),player.gait.rise[1] if off_feet(player,self.time) else 0.,(player.dive.turning if player.dive is not None and player.dive.fall else player.spin)+sum(t for *_,t in given)/(player.mass*player.turn_inertia)]
        players,pressed=keep_apart(players,self.before,self.near,self.time,self.dt,speeds,holds)
        for one,other,impulse,at,parts,turns in pressed:
            size=math.hypot(*impulse)
            if other is not None and size and not all(part.endswith(LEG_PARTS) for part in parts):
                bare=[part.endswith(('_arm','_hand','head')) for part in parts]; flip=1 if (one,other) in self.held or (other,one) not in self.held else -1
                self.held.setdefault((one,other)[::flip],[]).append((size,tuple(flip*v/size for v in impulse),at[:2],at[2],float(bare[0]!=bare[1])))
            for key,rival,sign,part,turn in ((one,other,1,parts[0],turns[0]),(other,one,-1,parts[1],turns[1])):
                if key is None: continue
                i=tuple(sign*v for v in impulse)
                self.pushes.setdefault(key,[]).append((i[:2],at[2],turn))
                if not part.endswith(LEG_PARTS): self.turned[key]=self.turned.get(key,0.)+turn/self.dt
                gait=players[key].gait
                # A body that comes down with no foot under it over one on the ground goes over it.
                if (i[2]>0 and part in ('torso','chest') and rival is not None and self.players[rival].dive is not None and self.players[rival].dive.fall and players[key].dive is None
                        and players[key].jump is None and gait is not None and None not in (gait.left.lift,gait.right.lift)): players[key]=players[key]._fall(players[key].state[2:],self.time)
        self.rub(speeds)
        for key,player in players.items():
            # The one underneath gets up when the other is off.
            if player.dive is not None and player.dive.fall and self.time<player.dive.rising_at and any(
                    (rival.dive is not None and rival.dive.fall and rival.dive.over>CAUGHT and (player.dive.launched_at,str(key))<(rival.dive.launched_at,str(k)))
                    for k in self.near.get(key,()) for rival in (players[k],)):
                players[key]=replace(player,dive=replace(player.dive,recovery=player.dive.recovery+self.dt))
        self.players=players

    def take_notice(self):
        """Keep in mind who was seen or felt, and tense for a hit that is coming."""
        for key,rival in self.noticed:
            # Looked at again often enough to stay in mind.
            if not any(k==rival and self.time-last<.1 for k,_,last in self.players[key].aware): self.players[key]=self.players[key].notices(rival,self.time)
        for key,push in self.awaited.items():
            # Touched lightly, it still tenses for the hit it knows is coming.
            sway=self.players[key].sway
            if sway is not None and key not in self.ready and math.hypot(*push)>math.hypot(*sway[4:]): self.players[key]=replace(self.players[key],sway=(*sway[:4],*push))

    def take_pushes(self):
        """Each body answers all its pushes at once."""
        out={}
        for key,player in self.players.items():
            joints=self.zones(key); player=leans_in(key,player,self.players)
            if key in self.pushes or key in self.caught or player.sway is not None: player=replace(player.pushed(self.pushes.get(key,()),self.time,self.dt,self.caught.get(key,())),awaited=self.ready.get(key,(0.,0.)))
            elif key in self.awaited or any(player.awaited): player=replace(player,awaited=self.awaited.get(key,(0.,0.)))
            if key in self.turned or player.squared:
                against=-math.copysign(self.turned.get(key,0.),self.turned.get(key,0.)*shoulders_turn(player.gait,player.height,look_round(player)))
                gives=clamp(against/TWIST_HOLDS,0.,1.)-player.squared
                player=replace(player,squared=player.squared+clamp(gives,-self.dt/LEAN_TIME,self.dt/TWIST_GIVES))
            player=use_neck(player,self.time,self.dt,self.ball)
            out[key]=use_wrists(player,joints,self.time,self.dt,self.ball is not None and math.dist(self.ball[:2],player.position)<ON_BALL)
        return out


def press_players(players, time, dt, before, limits, ball=None):
    """Bodies touching at ``time`` push each other apart for ``dt``, equally
    and oppositely; how far each one gives way follows from its mass, its
    push on the turf and its balance. ``before`` is where they were a tick
    ago, ``ball`` where the ball is."""
    press = Press(players, time, dt, before, limits, ball)
    # Each as its pose weighs up now: what the pushes on it turn and tip.
    press.players={key:player.weighed(press.zones(key)) if settings.CONNECTED_LEG_GEOMETRY and player.gait is not None and (player.dive is None or player.dive.fall) else player for key,player in press.players.items()}
    press.turn_in_the_air()
    press.press_pairs()
    press.go_round()
    if settings.CONNECTED_LEG_GEOMETRY: press.mind_feet()
    press.use_arms()
    press.turn_side_on()
    press.yield_ground()
    press.take_notice()
    return press.take_pushes()
