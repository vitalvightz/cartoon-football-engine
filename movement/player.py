"""PhysicalPlayer: one player moving, balancing, falling and getting up."""
import math
import random
from dataclasses import dataclass, replace
from utils import GRAVITY, clamp
from .support import GATHERS
from .pose import BodyPose, SPEED_EPSILON, TICK, body_frame, ease, step_facing
from .jump import AIR_FULL, HOP_ARMS, HOP_SPARE, JUMP_DIPS, Jump, SPRUNG, TAKEOFF, jump_contact, jump_height
from .dive import (
    ACHES, ACTS, ACT_PUSH, ACT_SPIN, ARM_LATENCY, CURLS, DRAGS_ASIDE, Dive, FALL_DROP, GET_UP, GOES_WITH, HOLDS_BACK, HURTS, LEGS_BEAR,
    LIES_ON, LOG, MIDDLE, ON_HEAD, ON_SIDE, OVER, OVER_INERTIA, ROLLS, ROUND, ROUNDER, SHOULDER_UNDER, SLIDE_FRICTION, SPRINT_FALL,
    STRIDE_FADE, SWINGS, TAPER, TWIST, TWIST_LATENCY)
from .stepping import (
    BACK_ACCEL_SHARE, PlayerIntent, _movement_samples, predict_player_movement, step_player_si, step_reacting_player, travel_facing,
    turf_grip, turning_rate)
from .traits import (
    AGILITY, ARMS_LAG, BALANCE, BALANCE_DELAY, BALANCE_RANGE, BALANCE_SHARE, BODY_WIDTH, BRACE, CENTRE_OF_MASS, DREAD, EFFORT,
    FIELD_OF_VIEW, HIP_HEIGHT, HOP_BALANCE, HOP_BERTH, HOP_HEIGHT, HOP_TUCK, LATENCY, LIGHT_TOUCH, LIMB_SUPPORT, MEMORY, MIND,
    OWN_INERTIA, REACTION, READY, RECOVERY_LEAN, SLIP_SPEED, STEP_AGILITY, STEP_TIME, STRENGTH, SWERVES, SWERVE_BERTH, TORN, TRACTION,
    TRUNK_INERTIA, TURNING_GRIP, TURN_INERTIA, UNEVEN, body_mass)

@dataclass(frozen=True)
class Reach:
    """What a player means an arm to do to another body: an intention only.

    ``push`` is the share of its strength it pushes with (negative: pulls),
    ``grip`` how hard the hand closes on what it touches. A hand held out
    pushes a little, a shove pushes hard, a hold only grips, a shirt pull
    does both."""
    player: object
    push: float = .3
    grip: float = 0.


@dataclass(frozen=True)
class Hand:
    """Where a reaching arm is and what it has done since it touched."""
    player: object
    zone: int                       # which of the other's trunk spheres it goes for
    goal: tuple                     # (forward, left, up) of its own body, m
    share: float = 0.               # of the way from the arm's own swing to there
    rate: float = 0.
    held: tuple | None = None       # the point it touches, from that sphere, in the other's frame
    force: float = 0.               # N, pushing; negative pulling
    since: float | None = None      # when it touched
    pushed: float = 0.              # N s given so far, pushing and pulling
    pulled: float = 0.
    # How far the arm is folded into a forearm bar, how fast that changes, and
    # where its elbow and wrist are as one, in its own body's frame, m.
    bar: float = 0.
    bar_rate: float = 0.
    folded: tuple | None = None


@dataclass(frozen=True)
class Wrist:
    """How a hand is held on its forearm (body.move_wrist)."""
    bend: tuple = (math.radians(16),0.)     # (back, to the thumb's side), radians
    twist: float = 0.               # of the forearm from thumb up, + palm down
    curl: float = .5                # of the fingers: 0 straight, .5 at rest, 1 a fist
    spread: float = 0.              # of the fingers: 0 side by side, 1 as wide as they go
    tense: float = 0.               # 0 loose, 1 locked
    # Where the hand points in the world and how fast that turns, where its
    # rest is, and where the wrist was and how fast it went, a tick ago.
    way: tuple | None = None
    rate: tuple = (0.,0.,0.)
    rest: tuple | None = None
    at: tuple | None = None
    goes: tuple = (0.,0.,0.)


@dataclass(frozen=True)
class PhysicalPlayer:
    """Persistent SI snapshot; tactical coordinates are not physical state."""
    state: tuple
    facing: float
    active: PlayerIntent
    pending: PlayerIntent | None = None
    jump: Jump | None = None
    pose: BodyPose | None = None
    control: object | None = None
    dive: Dive | None = None
    # Individual movement limits; they override the caller's shared limits.
    capacity: dict | None = None
    # Individual jump capability: max height (m), recovery (s), agility, balance (0-1).
    leap: dict | None = None
    mass: float = 75.
    height: float = 1.8
    gait: object | None = None  # body.Gait; experimental connected body only
    gait_style: str | None = None  # body.GAIT_STYLES name; None draws from the norm
    balance: float | None = None   # balance attribute (0-99); None: the norm
    strength: float | None = None  # strength attribute (0-99); None: the norm
    # Out of balance after contact, (x, y) pairs: velocity the feet are not yet
    # under, m/s; how much of it is the body turning over them; the push they
    # answer it with, m/s^2. None: balanced.
    sway: tuple | None = None
    # The push (x, y), m/s^2, of a collision it sees coming, and how long it
    # takes to react (s), which sets how early it gets ready for one.
    awaited: tuple = (0.,0.)
    reaction: float = .28
    # Whom it knows to be about: (key, since when, last seen or felt) of each.
    aware: tuple = ()
    upset_at: float = 0.    # when what its sway answers began
    # Anticipation, decisions and bravery (0-1): how well it reads where another
    # body will go, how many ways out it thinks of, what it shies away from.
    reading: float = MIND
    judgement: float = MIND
    bravery: float = MIND
    freshness: float = 1.   # share of its strength and balance left
    wet: float = 0.         # its kit and skin: 0 dry, 1 soaked
    grip: float = TRACTION  # hardest horizontal push of its boots, over their load
    turf: tuple = (UNEVEN,0)    # how uneven the pitch's grip is, and which pitch it is
    hurt: tuple | None = None   # (part hit, how hard 0-1, when) of the last knock worth feeling
    swerve: tuple | None = None     # (PlayerIntent, until when) that takes it round something in its way
    theatre: float = 0.     # how much it makes of a fall: 0 nothing, 1 all it can
    spin: float = 0.        # rad/s to the left, as an off-centre hit turned it
    weight: tuple | None = None     # body.weigh of its pose, the centre from its position; None: not posed yet
    arms: tuple = (None,None)       # Reach meant for the left and right arm
    hands: tuple = (None,None)      # Hand: what each is doing
    side_on: float = 0.             # how far its hips are to turn from its heading to bar a body behind it, + left
    wrists: tuple = (Wrist(),)*2    # left and right
    # Where its head is turned: (heading, down) radians, and how fast each changes.
    gaze: tuple | None = None
    squared: float = 0.     # how far (0-1) a push on its trunk has untwisted its back
    bent: tuple | None = None   # (x, y) m its chest is driven back by a body pressed into it
    aside: tuple = (None,)*4        # (forward, left, up) m another body has pushed each hand and lying foot out of its way

    @property
    def position(self):
        return self.state[:2]

    @classmethod
    def stationary(cls, team, wide, depth, time, height=1.8, gait_style=None, balance=None, strength=None):
        direction = 1 if team == 0 else -1
        xy = (105 * (depth if team == 0 else 1-depth), 34+34*direction*wide)
        facing = 0. if team == 0 else math.pi
        return cls((*xy, 0., 0.), facing, PlayerIntent(xy, facing, time, 0.), height=height, gait_style=gait_style, balance=balance, strength=strength, mass=body_mass(height, strength))


    def advance(self, start, end, *, metrics=None, **limits):
        if self.capacity: limits={**limits,**self.capacity}
        if self.gait is not None and self.gait.rise is not None and end-start<=TICK:
            if self.jump is not None and start<=self.jump.launched_at and not (self.gait.hop and len(self.gait.hop)>2): self=self._springing(start,end)
            # Live, the feet push only as hard as they press on the turf; a
            # longer look ahead uses the stride's average, one body weight.
            from body import flight_time, LEG_FORCE
            load=self.gait.rise[2]
            limits.update(load=load,coast=flight_time(math.hypot(*self.state[2:]),self.height,self.gait.style))
            feet=[name for name in ('accel','brake','lateral_accel') if limits.get(name) is not None]
            trusts=self.trusts
            slips=[side for side in self.slipping if start-getattr(self.gait,side).slip[0]>self.latency]
            if slips: trusts=min(trusts,*(self.holds(self.gait,side) for side in slips))
            limits.update({name:min(limits[name],trusts*GRAVITY) for name in feet})
            if self.sway is not None and math.hypot(*self.sway[4:])>.1:
                # Leaning into a body, the feet push harder than they run.
                limits.update({name:max(limits[name],min(self.bracing,trusts*GRAVITY)) for name in feet})
            if self.dive is None and not self.airborne(start):
                # Its hips knocked low, it slows until its legs can raise them.
                from body import rising_speed
                slower=rising_speed(self.gait,self.position,self.state[2:],self.facing,self.height)
                # Coming to a jump too early for its feet, a walker holds back.
                if self._gathers(start)[1]:
                    eased=math.hypot(*self.state[2:])-GATHERS*(end-start); slower=eased if slower is None else min(slower,eased)
                if slower is not None and slower<min(limits['top'],math.hypot(*self.state[2:])):
                    # It brakes as hard as it could at this speed before.
                    if limits.get('brake_taper'): limits['brake_taper']*=min(1.,math.hypot(*self.state[2:])/limits['top'])**2
                    limits.update({name:min(limits[name],slower) for name in ('top','side_speed','back_speed') if limits.get(name) is not None})
            # A leg already giving all it has to hold the body up has nothing
            # left to drive it along with. (Braking and landing legs bear more.)
            if load and feet:
                limits.update(lateral_accel=limits.get('lateral_accel') or limits['accel'],
                              accel=max(1e-9,min(limits['accel'],math.sqrt(max(0.,LEG_FORCE**2-load**2))*GRAVITY/load)))
            after=self._driven(start,end,trusts,metrics,limits) if self.jump is not None and self.gait.hop and len(self.gait.hop)==2 else self._move(start, end, metrics=metrics, **limits)
            heading=None
            if self.dive is None and not self.airborne(start):
                # It turns over its boots, and steps round to where it means to face.
                from body import turned_over
                intent=self.swerve[0] if self.swerve is not None and start<self.swerve[1] else after.active
                heading=intent.facing if intent.watch is None else travel_facing(after.position,after.state[2:],after.facing,intent.target,intent.watch,**limits)
                wanted=after.facing
                if self.side_on and end>start:
                    heading+=self.side_on
                    wanted=step_facing(self.facing,heading,turning_rate(math.hypot(*self.state[2:]),**limits),end-start)
                after=replace(after,facing=turned_over(self.gait,self.facing,wanted,self.position,self.state[2:],self.height,end-start))
            if self.sway is not None or self.spin: after=self._turned(after, end-start)
            if self.sway is not None: after=self._braced(after, start, end-start)
            slid,after=self._slipped(after, start, end-start)
            after=slid._step_gait(after, start, end, heading)
        else:
            after=self._step_gait(self._move(start, end, metrics=metrics, **limits), start, end)
            if after.gait is not None and after.airborne(end):
                from body import in_flight
                # From the turf it is to leave as it means to; in the air it flies on as it is.
                if self.airborne(start) and self.gait.rise is not None: rise,moving=self.gait.rise[0],end-start
                else: rise,moving=0.,None
                z,v=after.jump.sample(end) if moving is None else (rise+self.gait.rise[1]*moving-GRAVITY*moving**2/2,self.gait.rise[1]-GRAVITY*moving)
                after=replace(after,gait=in_flight(after.gait,(z,v),(after.jump.speed,0.,after.jump.launched_at)))
        # Landed and ready for the next, a jump is over.
        return replace(after,jump=None) if after.jump is not None and end>=after.jump.ready_at else after

    @property
    def stride_velocity(self):
        """The velocity its legs are striding at: its own, unless it is down."""
        return self.state[2:] if self.dive is None or self.gait is None else self.gait.velocity

    @property
    def bracing(self):
        """The hardest it can push along the ground against a body, m/s^2."""
        return self.freshness*(BRACE[0]+BRACE[1]*(STRENGTH if self.strength is None else min(1.,max(0.,self.strength/99))))

    @property
    def _met(self):
        """The lasting push of another body its feet mean to meet, over g:
        the next step goes where that can come from. (A knock is stepped
        under by the stride itself, at the velocity it gave.)"""
        ax,ay=max(self.sway[4:],self.awaited,key=lambda v: math.hypot(*v)) if self.sway else self.awaited
        size=math.hypot(ax,ay)
        ahead=[b-a for a,b in zip(self.position,self.active.target)]
        far=math.hypot(*ahead)
        if self.sway and size>1. and far:
            # Meaning to go through it, the feet go where its hardest push can come from.
            drive=max(0.,-(ahead[0]*ax+ahead[1]*ay)/size/max(far,.3))
            more=max(1.,drive*EFFORT*self.bracing/size)
            ax*=more; ay*=more
        return -ax/GRAVITY,-ay/GRAVITY

    def _answer(self, gait, load):
        """(direction its feet answer its sway in, how hard they mean to,
        how hard they can from where they stand), m/s^2."""
        ux,uy,_,_,ax,ay=self.sway
        rx,ry=ax+2*self.balance_rate*ux,ay+2*self.balance_rate*uy
        size=math.hypot(rx,ry)
        if not size: return (0.,0.),0.,0.
        along=(rx/size,ry/size)
        most=self.bracing*min(1.,load)
        if gait is not None:
            # Each foot pushes as far as it stands out that way, as it grips,
            # and as much of the body's weight as its joints bear so.
            from body import SIDES, foothold, leg_bears
            pose=self.position,self.state[2:],self.facing,self.height
            strong=self.bracing/(BRACE[0]+BRACE[1]*STRENGTH)
            holds=[(min(self.holds(gait,side),foothold(gait,side,along,self.position,self.facing,self.height,self.offset)),side) for side,_ in SIDES]
            most=min(most,GRAVITY*max(hold*min(load,leg_bears(gait,side,along,hold,*pose,strong)) if hold>0 else 0. for hold,side in holds))
        return along,size,most

    def airborne(self, time):
        """Whether it is in the air of a jump at ``time``."""
        return self.jump is not None and self.jump.launched_at<=time<self.jump.landing_at

    def _driven(self, start, end, grips, metrics, limits):
        """Moved a tick as it springs: its legs, driving it up, also give its
        jump's push along the turf, spread over what is left of the drive."""
        jump,load,dt=self.jump,self.gait.rise[2],end-start
        gave=jump.given; left=[p-g for p,g in zip(jump.push,gave[2:])]; size=math.hypot(*left)
        adds=(0.,0.)
        if size and load>1:
            # (It may leave a little sooner than it means to.)
            most=(SPRUNG*self.gait.hop[0]-self.gait.rise[1])/((load-1)*GRAVITY)
            adds=tuple(v*min(1.,dt/max(dt,most),grips*load*GRAVITY*dt/size) for v in left)
        # What it does on the turf goes on as if it had not been pushed.
        after=replace(self,jump=replace(jump,push=(0.,0.),given=(0.,)*4),state=tuple(s-g for s,g in zip(self.state,gave)))._move(start,end,metrics=metrics,**limits)
        gave=(*(g+(v+a/2)*dt for g,v,a in zip(gave[:2],gave[2:],adds)),*(g+a for g,a in zip(gave[2:],adds)))
        return replace(after,state=tuple(s+g for s,g in zip(after.state,gave)),jump=replace(jump,given=gave))

    def _springing(self, start, end):
        """This player as its legs get ready for the jump it means to make,
        which waits until they have pushed it off."""
        from body import STEP_PACE, WALKS_IN, gait_timing, running_spring, spring_time, springs_from, stance_left
        gait,jump=self.gait,self.jump
        down=sum(f.lift is None for f in (gait.left,gait.right)); velocity=self.state[2:]
        if gait.hop is None and down:
            speed=math.hypot(*velocity); step=gait_timing(speed,self.height,gait.style)[1]/2
            left,ready,landed=stance_left(gait,velocity,self.position,self.facing,self.height),True,None
            if left is not None:
                # A leg driving the body up is straight before its stride would have it leave.
                landed=max(f.landed or -math.inf for f in (gait.left,gait.right) if f.lift is None)
                # Only from the start of a contact can it.
                left,ready=jump_contact(left+start-landed)-(start-landed),start-landed<.05
            else:
                # Standing or walking, it dips and springs, as long as that takes.
                left,ready=spring_time(jump.speed,down,self.height,speed),springs_from(gait,self.position,velocity,self.facing,self.height,jump.speed)
                if speed<=WALKS_IN: step=0.
            # It leaves off the step that can have it nearest to as high as it
            # means to be when it means to; standing, just when it means to.
            rises=jump.speed/GRAVITY; most=max(1.,min(self.spring_speed(down),running_spring(speed,self.height,gait.style)))
            def best(flies):
                fast=min(most,jump.speed*rises/2/flies+GRAVITY*flies/2) if flies>0 else 0.
                return fast*flies-GRAVITY*flies**2/2,fast
            flies=jump.launched_at+rises-start-left; up=None
            # A walker can have its next step come sooner or later, or stop.
            then=flies-step if landed is not None else min(flies-min(step/STEP_PACE[1],(speed-WALKS_IN)/GATHERS),rises)
            # It waits on this one for as long as that stays under it.
            holds=landed is None and step and flies>rises and springs_from(gait,tuple(p+v*TICK for p,v in zip(self.position,velocity)),velocity,self.facing,self.height,jump.speed)
            # (Not while the last step still pushes it up: it would never dip.)
            if step and landed is None: ready=ready and not (gait.rise[2]>1.5 and gait.rise[1]>0)
            if ready and not holds and (flies<=rises if not step else best(flies)[0]>=best(then)[0]-1e-6):
                up=jump.speed if not step or flies<rises/2 else min(self.spring_speed(down),jump.speed*rises/2/flies+GRAVITY*flies/2)
            if up: gait=replace(gait,hop=(up,0.))
        if end>jump.launched_at: jump=replace(jump,launched_at=end+TICK)
        return replace(self,gait=gait,jump=jump)

    def _floats(self, start):
        """How much longer than usual a runner's next flight has to be, s, for
        a later contact to end as it means to jump."""
        from body import gait_timing, stance_left
        if self.jump is None or self.gait.hop or start>=self.jump.launched_at: return 0.
        left=stance_left(self.gait,self.state[2:],self.position,self.facing,self.height)
        if left is None: return 0.
        _,period,duty=gait_timing(math.hypot(*self.state[2:]),self.height,self.gait.style); step=period/2
        wait=self.jump.launched_at-start-left-(step-duty*period)-jump_contact(duty*period)
        steps=max(0,round(wait/step))
        return (wait-steps*step)/(steps+1)

    def _gathers(self, start):
        """(how much quicker than usual a walker steps, whether it slows down)
        for a foot to land under it when it means to start its spring."""
        from body import SIDES, STEP_PACE, WALKS_IN, gait_timing, spring_time, springs_from, stance_left, step_pace
        gait,velocity,jump=self.gait,self.state[2:],self.jump; speed=math.hypot(*velocity)
        if gait is None or jump is None or gait.hop or speed<=WALKS_IN or None not in (gait.left.lift,gait.right.lift) or stance_left(gait,velocity,self.position,self.facing,self.height) is not None: return 1.,False
        wait=max(1e-6,jump.launched_at-spring_time(jump.speed,1,self.height,speed)-start); step=gait_timing(speed,self.height,gait.style)[1]/2
        # On a foot it can spring off, it holds itself there.
        if springs_from(gait,self.position,velocity,self.facing,self.height,jump.speed): return 1.,True
        # Its next foot down too late, it stops sooner than that to spring off both.
        due=min((at-gait.phase)%1 for _,at in SIDES)*2*step/STEP_PACE[1]
        if due>wait: return STEP_PACE[1],(speed-WALKS_IN)/GATHERS<due
        pace=step_pace(gait,wait,speed,self.height)
        return max(1.,pace),pace<1.

    def jump_lead(self, up):
        """How long (s) before it leaves the turf at ``up`` m/s its legs have
        to start: a dip and a drive, or running a step to come to it."""
        if self.gait is None: return 0.
        from body import gait_timing, running_spring, spring_time
        speed=math.hypot(*self.state[2:])
        if math.isfinite(running_spring(speed,self.height,self.gait.style)): return gait_timing(speed,self.height,self.gait.style)[1]/2
        return spring_time(up,2,self.height,speed)

    def spring_speed(self, feet):
        """The hardest it can leave the turf, m/s, off one or two feet."""
        leap=self.leap or dict(height=HOP_HEIGHT,agility=AGILITY,balance=BALANCE)
        base,gain,_=TAKEOFF['two' if feet==2 else 'one']; top=self.capacity['top'] if self.capacity else 9.
        return (base+(0. if self.leap else gain))*math.sqrt(2*GRAVITY*jump_height(leap,math.hypot(*self.state[2:]),top))

    def _turned(self, after, dt):
        """``after`` this tick, turning as a hit has it until its boots stop it."""
        if after.dive is not None and after.dive.fall: return after
        if not self.spin or after.dive is not None: return replace(after,spin=0.) if self.spin else after
        load=self.gait.rise[2]
        slowed=math.copysign(max(0.,abs(self.spin)-TURNING_GRIP*GRAVITY*load/self.turn_inertia*dt),self.spin)
        # Turning to bar the one who shoves it, it goes on turning as it is shoved.
        own=after.facing if self.side_on else self.facing
        return replace(after,facing=math.remainder(own+(self.spin+slowed)/2*dt,math.tau),spin=slowed)

    @property
    def trusts(self):
        """How hard it dares push along the turf, over the load: it knows how
        the pitch grips on the whole, and the better its decisions the more it
        keeps in hand for a bad patch."""
        return self.grip*(1-self.turf[0]*self.judgement)

    @property
    def slipping(self):
        """The sides of the feet whose turf has given way under them."""
        return [side for side in ('left','right') if (foot:=getattr(self.gait,side)).slip and foot.lift is None]

    def holds(self, gait, side):
        """The hardest the turf under that foot can be pushed, over its load."""
        foot=getattr(gait,side)
        return turf_grip(foot.anchor,self.grip,self.turf)*(TORN if foot.slip else 1.)

    def _slipped(self, after, start, dt):
        """This body and ``after`` this tick once its feet have pushed no
        harder than the turf holds them. A foot asked for more slides away
        the way it pushes; the body gets only what is left of the push it was
        leaning on, and topples over the foot that went."""
        gait=self.gait; feet={side:foot for side in ('left','right') if (foot:=getattr(gait,side)).lift is None}
        load=gait.rise[2]
        if after.dive is not None or not feet or load<=0 or dt<1e-12: return self,after
        push=[v-u for u,v in zip(self.state[2:],after.state[2:])]; size=math.hypot(*push); full=GRAVITY*load*dt
        want=size/full; sliding=self.slipping
        # No turf holds less than this, so most steps need no look at it.
        if not sliding and want<self.grip*(1-self.turf[0]/.3035): return self,after
        holds={side:self.holds(gait,side) for side in feet}
        have=sum(holds.values())/len(holds)
        if not sliding and want<=have*(1+1e-9): return self,after
        from physics import SWEPT_MASS
        way=[p/size for p in push] if size else [0.,0.]; moved={}; gone=0.
        for side,foot in feet.items():
            since,vx,vy,far=foot.slip or (start,0.,0.,0.)
            speed=math.hypot(vx,vy); hold=holds[side]
            if not speed and want<=(hold if foot.slip else max(hold,have)): continue
            # The leg drives it one way and the turf drags on it the other.
            drives=want*max(0.,1-max(0.,-(vx*way[0]+vy*way[1]))/SLIP_SPEED)*full/len(feet)/SWEPT_MASS
            drags=hold*full/len(feet)/SWEPT_MASS
            vx-=way[0]*drives; vy-=way[1]*drives; quick=math.hypot(vx,vy)
            left=max(0.,1-drags/quick) if quick else 0.
            vx*=left; vy*=left; step=math.hypot(vx,vy)*dt
            far+=step
            if left: gone+=far/len(feet)
            moved[side]=replace(foot,slip=(since,vx,vy,far),anchor=(foot.anchor[0]+vx*dt,foot.anchor[1]+vy*dt))
        slid=replace(self,gait=replace(gait,**moved))
        short=max(0.,want-have)*full
        if short:
            x,y,vx,vy=after.state; dx,dy=(-short*w for w in way)
            after=replace(after,state=(x+dx*dt/2,y+dy*dt/2,vx+dx,vy+dy))
        tip=short+GRAVITY*gone/self.centre*dt
        if tip and any(way):
            ux,uy,wx,wy,*answer=after.sway or (0.,0.,0.,0.,*self.awaited)
            after=replace(after,sway=(ux+tip*way[0],uy+tip*way[1],wx+tip*way[0],wy+tip*way[1],*answer),
                          upset_at=after.upset_at if after.sway else start)
            # The trunk goes over with the rest of the body.
            slid=replace(slid,gait=replace(slid.gait,lean_rate=tuple(r+tip/self.centre*(way[0]*a[0]+way[1]*a[1])
                                                                     for r,a in zip(slid.gait.lean_rate,body_frame(self.facing)))))
        return slid,after

    def _braced(self, after, time, dt):
        """``after`` this tick's own movement, with no more push against its
        sway than its feet can give."""
        if after.dive is not None or self.airborne(time): return after
        load=self.gait.rise[2]
        along,wanted,most=self._answer(self.gait,load)
        over=max(0.,-sum((v-u)*a for u,v,a in zip(self.state[2:],after.state[2:],along))-most*dt)
        dx,dy=(over*a for a in along)
        ux,uy,wx,wy,*push=after.sway or self.sway
        turning=math.hypot(wx,wy)
        if wanted>most and turning and not self.slipping:
            # Overpowered, it gives ground: what its legs have left drives it
            # the way it topples, back under its trunk, and it topples that
            # much less. (A leg that is all taken up with holding it up has none.)
            from body import LEG_FORCE
            left=min(load*min(self.bracing,GRAVITY*self.grip),GRAVITY*math.sqrt(max(0.,LEG_FORCE**2-load**2)))
            goes=min(turning,max(0.,left-most)*dt)/turning
            dx+=wx*goes; dy+=wy*goes
            after=replace(after,sway=(ux,uy,wx*(1-goes),wy*(1-goes),*push))
        if not (dx or dy): return after
        x,y,vx,vy=after.state
        return replace(after,state=(x+dx*dt/2,y+dy*dt/2,vx+dx,vy+dy))

    @property
    def imbalance(self):
        """How far out of balance it is: at 1 its feet can no longer save it.

        A body goes over only as fast as it moves or turns that way: one
        stopped in its tracks has lost its stride, not its balance.
        """
        if self.sway is None: return 0.
        ux,uy,wx,wy,*_=self.sway
        size=math.hypot(ux,uy)
        if not size: return 0.
        moving=max(0.,(self.state[2]*ux+self.state[3]*uy)/size)+max(0.,(wx*ux+wy*uy)/size)
        return min(size,moving)/self.balance_limit((ux,uy))

    @property
    def lowered(self):
        """How far its hips are above (below: negative) standing, m."""
        return self.gait.rise[0] if self.gait is not None and self.gait.rise is not None else 0.

    @property
    def centre(self):
        """Height of its centre of mass over the feet, m."""
        return self.weight[0][2] if self.poised else CENTRE_OF_MASS*self.height+self.lowered

    @property
    def poised(self):
        """Whether it is up, and its weight known from its pose."""
        return self.weight is not None and self.dive is None

    @property
    def middle(self):
        """(x, y) of its centre of mass."""
        return tuple(p+o for p,o in zip(self.position,self.offset or (0.,0.)))

    @property
    def offset(self):
        """(x, y) of its centre of mass from its position, if known."""
        return self.weight[0][:2] if self.poised else None

    @property
    def turn_inertia(self):
        """Its inertia about its long axis, m^2 (per kg)."""
        return self.weight[1] if self.poised else TURN_INERTIA*self.height**2

    @property
    def tip_inertia(self):
        """Its inertia about a level axis, m^2 (per kg)."""
        return self.weight[2] if self.poised else OWN_INERTIA*self.height**2

    def weighed(self, zones):
        """This player as its pose weighs up. What turns it is not lost as its
        limbs come in or go out: it turns faster or slower."""
        from body import weigh
        (x,y,z),turn,level=weigh(zones,self.height)
        was=self.turn_inertia
        after=replace(self,weight=((x-self.position[0],y-self.position[1],z),turn,level))
        return replace(after,spin=self.spin*was/after.turn_inertia) if self.spin and self.poised else after

    @property
    def latency(self):
        """How long a knock it did not see coming goes unanswered (s)."""
        return LATENCY*self.reaction/REACTION

    @property
    def balance_rate(self):
        return 1/(BALANCE_DELAY-LATENCY+self.latency)

    @property
    def step_slowness(self):
        """How long its rescue steps swing, over an average player's."""
        return 1-STEP_AGILITY*((self.leap['agility'] if self.leap else AGILITY)-AGILITY)

    @property
    def topples(self):
        """How fast it topples (1/s), and the knock (m/s) whose tipping a foot
        set 1 m further out would catch."""
        length=self.centre+self.tip_inertia/self.centre
        return math.sqrt(GRAVITY/length),math.sqrt(GRAVITY*length)/self.centre

    def _posture(self,time):
        """The posture it means to hold at ``time``, as body.Gait keeps it."""
        # A foot action goes down with its hips, from when it is meant.
        down=self.control.crouch if getattr(self.control,'action',None)=='tackle_contact' and time<self.control.end_at else 0.
        if self.pose is None:
            # Dipping to jump and taking the landing, the trunk leans over the knees.
            dips=min(1.,max(0.,-self.gait.rise[0]/JUMP_DIPS[0])) if self.jump is not None and self.gait.rise is not None and self.gait.rise[1]<.5 else 0.
            tips=self.jump.lean if self.jump is not None else (0.,0.); ahead,right=(tips[0]*a[0]+tips[1]*a[1] for a in body_frame(self.facing)[:2])
            return (JUMP_DIPS[1]*dips+ahead,right,*(0.,)*4,down)
        from body import FEET_STANDING, TRUNK_BALANCE
        ahead,right=self.pose.lean
        # The feet stand under the centre of mass, which a leaning trunk moves.
        under=TRUNK_BALANCE*self.height*math.sin(ahead),-TRUNK_BALANCE*self.height*math.sin(right)
        feet=[u if foot is None else foot[k]-(0.,sign*FEET_STANDING*self.height)[k]
              for sign,foot in zip((1,-1),self.pose.feet) for k,u in enumerate(under)]
        return (ahead,right,*feet,max(down,self.pose.low))

    def balance_limit(self, direction):
        """The sudden velocity (m/s) that direction the feet can still get under."""
        length=math.hypot(*direction)
        forward,right,_=body_frame(self.facing)
        ahead,across=((direction[0]*a[0]+direction[1]*a[1])/length if length else 0. for a in (forward,right))
        lean=1/math.hypot(ahead/math.tan(RECOVERY_LEAN['front' if ahead>=0 else 'back']),across/math.tan(RECOVERY_LEAN['side'])) if length else 1.
        balance,strength=(norm if rated is None else min(1.,max(0.,rated/99)) for norm,rated in ((BALANCE,self.balance),(STRENGTH,self.strength)))
        rating=BALANCE_SHARE*balance+(1-BALANCE_SHARE)*strength
        # A step reaches as far from lowered hips, which topple over it faster.
        rate,caught=self.topples
        # One that comes later, for slower reactions or legs, catches less.
        step=STEP_TIME+self.latency-LATENCY+(self.step_slowness-1)*(STEP_TIME-LATENCY)
        limit=math.exp(rate*(STEP_TIME-step))*lean*CENTRE_OF_MASS*self.height*caught*(BALANCE_RANGE[0]+(BALANCE_RANGE[1]-BALANCE_RANGE[0])*rating)
        if length and self.gait is not None:
            # That is from an ordinary stance. Over a foot already set further
            # out that way it topples later, by the time the step takes.
            from body import footing, FEET_STANDING, FOOT, BALL_BREADTH, HIP
            sole=FOOT*math.hypot((.75 if ahead>0 else .25)*ahead,BALL_BREADTH/2*across)
            reach=footing(self.gait,(direction[0]/length,direction[1]/length),self.position,self.facing,self.height,self.offset)*(HIP*self.height+self.lowered)
            limit+=caught*(1-math.exp(-rate*step))*max(0.,reach-(FEET_STANDING*abs(across)+sole)*self.height)
        return self.freshness*limit

    def sees(self, other):
        ahead=[b-a for a,b in zip(self.position,other.position)]
        return ahead[0]*math.cos(self.facing)+ahead[1]*math.sin(self.facing)>math.hypot(*ahead)*math.cos(FIELD_OF_VIEW)

    def notices(self, key, time):
        """This player, having seen or felt ``key`` at ``time``."""
        since=next((s for k,s,last in self.aware if k==key and time-last<MEMORY),time)
        return replace(self,aware=(*(a for a in self.aware if a[0]!=key and time-a[2]<MEMORY),(key,since,time)))

    def sure_of(self, key, time):
        """How surely (0-1) it knows, unseen, where ``key`` is: what it saw or
        felt takes its reaction time to tell it anything, and fades."""
        return next((max(0.,1-(time-last)/MEMORY) for k,since,last in self.aware if k==key and time-since>=self.reaction),0.)

    def foresees(self, other, sure=0.):
        """The push it gets ready for from ``other`` if it sees them about to
        collide (Santos et al. 2010), or is ``sure`` of them unseen, or None."""
        gap=[b-a for a,b in zip(self.position,other.position)]
        travel=[b-a for a,b in zip(self.state[2:],other.state[2:])]
        apart,speed=math.hypot(*gap),math.hypot(*travel)
        if self.sway is not None and math.hypot(*self.sway[:2])>LIGHT_TOUCH or self.dive is not None or not apart or not speed: return None
        until=-(gap[0]*travel[0]+gap[1]*travel[1])/speed**2
        miss=abs(gap[0]*travel[1]-gap[1]*travel[0])/speed
        if until<=0 or miss>=BODY_WIDTH: return None
        until-=math.sqrt(BODY_WIDTH**2-miss**2)/speed
        if self.sees(other): sure=1.
        if not sure or until>READY+.28-self.reaction: return None
        # Along the line between them when they meet.
        meet=[-(g+t*max(0.,until)) for g,t in zip(gap,travel)]
        size=math.hypot(*meet)
        closing=sum(m*t for m,t in zip(meet,travel))/size
        # Standing off its feet by v*sqrt(l/g), it would be balanced once the
        # hit has changed its speed by v: what a lasting v*sqrt(g/l) asks.
        knock=closing*other.mass/(self.mass+other.mass)
        push=sure*min(self.bracing,knock*math.sqrt(GRAVITY/self.centre))
        return tuple(m/size*push for m in meet)

    def avoids(self, other, parts, since, time, limits):
        """This player, set to keep clear of ``other``, who lies or slides in
        its way and whom it has seen there ``since`` then, or None.

        ``parts`` gives the (centre, radius) of ``other``'s body as it will be
        laid out so long from now. It goes round, speeds up, holds back or
        hops over: whichever changes its velocity least of those it thinks of
        and that the foot it is on and the time left allow. If that is more
        than its bravery grants the hit it sees coming, it takes the hit.
        """
        gait,(x,y),(vx,vy)=self.gait,self.position,self.state[2:]
        if gait is None or gait.rise is None or gait.hop or self.dive is not None or self.jump is not None or self.control is not None: return None
        if time-since<self.reaction or self.imbalance>HOP_BALANCE or self.swerve is not None and time<self.swerve[1]: return None
        (ux,uy),decel=other.state[2:],other.dive.ground_decel; pace=math.hypot(ux,uy)
        # Read badly, a slide goes on as it is now: as fast and no more laid out.
        shapes=[parts(self.reading*t) for t in (.1,.3,.6)]
        def under(t,berth=HOP_BERTH,off=(0.,0.)):
            # How high what lies under it then is.
            gone=t-self.reading*(t-min(t,pace/decel)+decel*min(t,pace/decel)**2/2/pace) if pace and decel else t
            at=(x+vx*t+off[0]-ux*gone,y+vy*t+off[1]-uy*gone)
            return max((c[2]+r for c,r in shapes[(t>.2)+(t>.45)] if math.dist(at,c[:2])<r+berth*self.height),default=0.)
        times=[n*.02 for n in range(1,41)]; high=[under(t) for t in times]
        way=[t for t,h in zip(times,high) if h]
        if not way: return None
        slows=max(0.,1-self.reading*(decel or 0.)*way[0]/pace) if pace else 0.
        hit=math.hypot(vx-ux*slows,vy-uy*slows)
        most=hit*(DREAD[0]+(DREAD[1]-DREAD[0])*self.bravery)
        up,clears,over=self._over(times,high,way)
        around=self._round(under,times,way,time,{**limits,**(self.capacity or {})},min(most,up) if clears else most)
        if around is not None: return replace(self,swerve=around)
        return over if up<=most else None

    def _round(self, under, times, way, time, limits, most):
        """(intent, until when) of the least change of velocity that keeps it
        clear of what is ``under`` its path, no more than ``most``, or None."""
        from body import SIDES, gait_timing
        gait,(x,y),(vx,vy)=self.gait,self.position,self.state[2:]; speed=math.hypot(vx,vy)
        _,period,duty=gait_timing(speed,self.height,gait.style)
        def pushes(side):
            # When that foot can next push: a step is steered as it lands.
            foot=getattr(gait,side); down=foot.lift is None
            if not speed: return 0.
            if down and ((dict(SIDES)[side]+duty-gait.phase)%1)>duty/2: return 0.
            land=foot.land if not down else dict(SIDES)[side]+math.ceil(gait.phase-dict(SIDES)[side])
            return max(0.,land-gait.phase)*period
        when={side:pushes(side) for side,_ in SIDES}
        (fx,fy),(rx,ry)=(a[:2] for a in body_frame(self.facing)[:2])
        # On and back come to mind first, then to the side it can go sooner.
        thinks=((0,4,2,6,1,3,7,5) if when['left']<=when['right'] else (0,4,6,2,7,5,1,3))[:2+round(6*self.judgement)]
        for change in SWERVES:
            if change>most: break
            best=None
            for n in thinks:
                ahead,right=math.cos(n*math.pi/4),math.sin(n*math.pi/4)
                # Holding back it stops at the most, unless it stood already.
                along=vx*fx+vy*fy; size=min(change,along) if n==4 and along>1. else change
                wx,wy=vx+size*(ahead*fx+right*rx),vy+size*(ahead*fy+right*ry); goes=math.hypot(wx,wy)
                if goes>limits['top']: continue
                # Off the right foot to the left, off the left foot to the right.
                delay=when['left'] if right>.1 else when['right'] if right<-.1 else min(when.values())
                if delay>=way[0]: continue
                brake=limits['brake']*(1-(limits.get('brake_taper') or 0.)*min(1.,speed/limits['top'])**2)
                drive=limits['accel']*max(.05,1-(speed/limits['top'])**(limits.get('falloff') or 2.))
                back=brake if along>-size*ahead-1e-9 else limits['accel']*BACK_ACCEL_SHARE
                hard=1/math.hypot(ahead/(drive if ahead>0 else back),right/min(limits['accel'],limits.get('lateral_accel') or limits['accel']))
                def off(t,delay=delay,hard=hard,size=size,ahead=ahead,right=right):
                    gone=max(0.,t-delay); took=min(gone,size/hard); far=hard*took*took/2+size*(gone-took)
                    return far*(ahead*fx+right*rx),far*(ahead*fy+right*ry)
                if any(under(t,SWERVE_BERTH,off(t)) for t in times): continue
                # Of those that do, the soonest begun.
                if best is None or delay<best[0]: best=delay,(wx,wy),goes
            if best is not None:
                delay,went,goes=best
                target=(x+went[0]*2,y+went[1]*2) if goes>.3 else (x,y)
                return PlayerIntent(target,self.facing,time,delay,arrival=went if goes>.3 else None),time+way[-1]+.02
        return None

    def _over(self, times, high, way):
        """(the speed it must leave the turf with to go over what is ``high``
        in its ``way``, whether that clears it, this player set to, or None if
        it is not time yet)."""
        no=math.inf,False,None
        gait,(x,y),(vx,vy)=self.gait,self.position,self.state[2:]
        from body import HIP, SHIN, KNEE_FLEXION, LEG_FORCE, gait_timing, hop_share, meeting_rise, spring_time, stance_left
        down=sum(f.lift is None for f in (gait.left,gait.right))
        if not down: return no
        left=leaves=stance_left(gait,(vx,vy),(x,y),self.facing,self.height); springs=leaves is None
        if springs:
            # Standing or walking, it dips and springs, as long as that takes.
            takes=lambda up: spring_time(up,down,self.height,math.hypot(vx,vy))
        elif way[0]<=leaves: return no
        _,period,_=gait_timing(math.hypot(vx,vy),self.height,gait.style)
        # There is another step to take first.
        waits=not springs and leaves+period/2<way[0]-.06
        # That one leaves the turf last before it.
        if waits: left=leaves=leaves+math.floor((way[0]-.02-leaves)/(period/2))*period/2
        most=self.spring_speed(down)
        # What its leg can still give before that foot leaves (a half sine's mean).
        if not springs: most=min(most,gait.rise[1]+(LEG_FORCE*2/math.pi-1)*GRAVITY*leaves)
        if most<=.3: return no
        end=next((t for t,h in zip(times,high) if t>way[0] and not h),way[-1]); tall=max(high)+.03
        fold=(HIP-SHIN*math.sin(KNEE_FLEXION))*self.height
        up,clear,over=most,fold,False; meets=meeting_rise(gait,'left',(x,y),(vx,vy),self.facing,self.height)-gait.rise[0]
        def raised(t,rises):
            # How far its feet are up then.
            leaves=takes(rises*GRAVITY) if springs else left
            flight=rises+math.sqrt(2*max(0.,GRAVITY*rises**2/2-meets)/GRAVITY)
            return hop_share(t-leaves,leaves+flight-t)
        for n in range(4,int(most*10)+1):
            rises=n/10/GRAVITY; share=min(raised(t,rises) for t in (way[0],end))
            # As low as it can, its feet drawn up no more than is easy.
            if share>0 and tall/share<=HOP_TUCK*self.height+n*n/200/GRAVITY: up,clear,over=n/10,tall/share,True; break
        if springs:
            if takes(up)>=way[0]: return no
            waits=takes(up)<way[0]-HOP_SPARE
        # One that will not clear it is a last resort.
        return up,over,None if waits else replace(self,gait=replace(gait,hop=(up,clear)))

    def pushed(self, pushes, time, dt, caught=()):
        """This body after ``pushes`` ((impulse N s, height m, angular impulse
        about its long axis N m s), ...) over ``dt``.

        They change its velocity by impulse/mass. Its feet answer after a
        delay, as in balance experiments, so a brief knock is carried until
        they get under it, a steady push is leant into, and one harder than
        the player can push back at throws it further and further off, until
        it falls. ``caught`` has (side, direction from the obstacle, how far
        it was taken along) of each leg something stopped in its swing, or
        swept off the turf.
        """
        x=sum(i[0] for i,_,_ in pushes)/self.mass; y=sum(i[1] for i,_,_ in pushes)/self.mass
        centre=self.centre
        ux,uy,wx,wy,ax,ay=self.sway or (0.,0.,0.,0.,*self.awaited)
        # One it was ready for, it answers at once.
        since=self.upset_at if self.sway else time-(self.latency if any(self.awaited) else 0.)
        size=math.hypot(x,y)
        if self.gait is not None and size:
            # As far as it leans into the push, its weight already meets it.
            forward,right,_=body_frame(self.facing)
            along=(x/size,y/size)
            lean=-sum((self.gait.lean[0]*f+self.gait.lean[1]*r)*a for f,r,a in zip(forward,right,along))
            more=GRAVITY*math.tan(max(0.,lean))-(ax*along[0]+ay*along[1])
            if more>0: ax+=more*along[0]; ay+=more*along[1]
        gait=self.gait
        if caught and gait is not None:
            from body import catch_foot
            for leg in caught: gait=catch_foot(gait,*leg[:2],self.position,self.state[2:],self.facing,self.height,time,swept=leg[2])
        vx,vy=self.state[2]+x,self.state[3]+y
        down=self.dive is not None and self.dive.launched_at<=time<self.dive.ready_at
        if gait is not None and not down:
            # Its feet are already on their way for a push it feels coming on
            # and for what it does itself: only the rest takes them unawares.
            from body import knocked
            gait=knocked(gait,self.position,(self.state[2]+ax*dt,self.state[3]+ay*dt),(vx,vy),self.facing,self.height)
        load=gait.rise[2] if gait is not None and gait.rise is not None else 1.
        if self.jump is not None and time<self.jump.landing_at: load=0.
        # About the foot it stands or next lands on, a push above the centre of
        # mass tips the body more, and one below it less.
        # With no foot down, one below it turns the body over its legs instead.
        stands=gait is None or self.jump is not None or any(f.lift is None and f.caught is None for f in (gait.left,gait.right))
        def tips(h): return h/centre if stands or h>=centre else 1+(h-centre)*centre/self.tip_inertia
        tip=[sum(i[k]*tips(h) for i,h,_ in pushes)/self.mass for k in (0,1)]
        if gait is not None and size and not down:
            # The arms stay behind as the body is knocked from under them.
            forward,right,_=body_frame(self.facing); jolt=(x-ax*dt,y-ay*dt)
            gait=replace(gait,thrown_rate=tuple(r+ARMS_LAG*(jolt[0]*a[0]+jolt[1]*a[1]) for r,a in zip(gait.thrown_rate,(forward,right))))
        # It meets the push it feels, up to what it can give, and what is left over.
        felt=min(1.,self.bracing*dt/max(1e-9,math.hypot(x,y)))/dt
        ax+=(x*felt-ax)*self.balance_rate*dt; ay+=(y*felt-ay)*self.balance_rate*dt
        along,wanted,most=replace(self,sway=(ux,uy,wx,wy,ax,ay))._answer(gait,load)
        rx,ry=(min(wanted,most)*a for a in along)
        ux+=tip[0]; uy+=tip[1]; wx+=tip[0]-x; wy+=tip[1]-y
        before=math.hypot(ux,uy)
        ux-=rx*dt; uy-=ry*dt
        if before:
            left=min(1.,math.hypot(ux,uy)/before); wx*=left; wy*=left
        sway=(ux,uy,wx,wy,ax,ay)
        if not pushes and math.hypot(ux,uy)<1e-3 and math.hypot(ax,ay)<1e-2: sway=None
        if gait is not None and pushes and not down:
            # The ground did not give this push, so the trunk does not line up
            # with it; it is turned by it, about the hips.
            forward,right,_=body_frame(self.facing)
            turn=[sum(i[k]*(h-HIP_HEIGHT*self.height-self.lowered) for i,h,_ in pushes)/(TRUNK_INERTIA*self.mass*self.height**2) for k in (0,1)]
            gait=replace(gait,velocity=(gait.velocity[0]+x,gait.velocity[1]+y),
                         lean_rate=tuple(r+turn[0]*a[0]+turn[1]*a[1] for r,a in zip(gait.lean_rate,(forward,right))))
        after=replace(self,state=(*self.state[:2],vx,vy),gait=gait,sway=None if down else sway,upset_at=since,awaited=(0.,0.),
                      spin=(self.spin if self.dive.fall else 0.) if down else self.spin+sum(t for _,_,t in pushes)/(self.turn_inertia*self.mass))
        if after.imbalance<=1 or self.jump is not None and time<self.jump.landing_at: return after
        return after._fall((ux,uy),time,math.hypot(ux,uy)*(1-1/after.imbalance)/centre)

    @property
    def aches(self):
        """Seconds it stays down holding what was hit, longer for show."""
        return ACHES*self.hurt[1]*(1+2*self.theatre) if self.hurt and self.dive is not None and self.hurt[2]>self.dive.launched_at-HURTS else 0.

    def _fall(self,direction,time,over=0.):
        """Go down ``direction`` (x, y) from now, sliding as fast as it moved, and
        turning ``over`` (rad/s) faster than it needs to."""
        length=math.hypot(*direction)
        unit=tuple(d/length for d in direction) if length else (math.cos(self.facing),math.sin(self.facing))
        decel,speed=SLIDE_FRICTION*GRAVITY,math.hypot(*self.state[2:])
        # With a foot still down its legs give way under it; with none it drops.
        gait=self.gait
        stands=gait is None or any(foot.lift is None and foot.caught is None for foot in (gait.left,gait.right))
        bears=LEGS_BEAR*min(1.5,self.bracing/(BRACE[0]+BRACE[1]*STRENGTH)) if stands else 0.
        takes=math.sqrt(2*FALL_DROP*self.height/GRAVITY/(1-bears))
        slow=self.step_slowness/self.freshness
        feet=()
        if gait is not None:
            from body import _rate, gait_foot, left_at, pelvis_drop
            body=self.position,self.stride_velocity,self.facing,self.height,time
            # A foot the body has already left out of reach has come along.
            gait=replace(gait,**{side:replace(getattr(gait,side),anchor=left_at(gait,side,*body)) for side in ('left','right') if getattr(gait,side).lift is None})
            def ankle(side,gait): return gait_foot(gait,side,*body,pelvis_drop(gait,*body))[0]
            for side in ('left','right'):
                at,swings=ankle(side,gait),None
                if getattr(gait,side).lift is not None:
                    rate=_rate(gait,math.hypot(*self.stride_velocity),self.height,side)
                    before=ankle(side,replace(gait,phase=gait.phase-.004))
                    swings=tuple((a-b)/.004*rate for a,b in zip(at,before))
                    at=(at[0]-self.position[0],at[1]-self.position[1],at[2])
                feet+=((at,swings),)
        fall=Dive(time,0.,unit,math.pi/2/takes,time+takes,takes/2+speed/decel+GET_UP*slow,decel,fall=True,
                  alert=max(time,self.upset_at+ARM_LATENCY*self.reaction/REACTION),slow=slow,
                  tip_rate=over,acts=math.tau*(ACTS*self.theatre*min(1.,speed/SPRINT_FALL)+GOES_WITH*clamp((speed-ROLLS[1])/(SPRINT_FALL-ROLLS[1]),0.,1.))*random.Random(repr((time,self.state))).uniform(.5,1.5),get_up=GET_UP*slow,
                  bent=1. if gait is not None and gait.left.lift is not None else -1.,feet=feet)
        control=self.control if self.control is not None and self.control.ready_at<=time else None
        return replace(self,sway=None,dive=fall,control=control,gait=gait)

    def _tumble(self, start, end):
        """A falling body's own way from ``start`` to ``end``: over the turf,
        then down on it, sliding, swinging round and rolling as its momentum
        has it, until it gets up. Rolling is turning about its long axis."""
        dive=self.dive
        x,y,vx,vy=self.state
        facing,spin=self.facing,self.spin
        (ux,uy),turning=dive.direction,dive.turning
        steps=max(1,math.ceil((end-start)*120-1e-6)); dt=(end-start)/steps
        tipped,tip_rate,curl,acts=dive.tipped,dive.tip_rate,dive.curl,dive.acts
        impact=2*FALL_DROP*self.height/(dive.landing_at-dive.launched_at)/GRAVITY/(dive.settled_at-dive.landing_at)
        for n in range(steps):
            now=start+(n+.5)*dt
            roll=math.remainder(facing-math.atan2(uy,ux),math.tau)
            thick,head,middle,end_over=((a+(b-a)*curl)*self.height for a,b in (OVER,ON_HEAD,MIDDLE,OVER_INERTIA))
            inertia,radius=TURN_INERTIA*self.height**2*(ROUND[0]+(ROUND[1]-ROUND[0])*curl),LOG*self.height+(thick-LOG*self.height)*curl
            end_over*=self.height
            hurry=max(math.hypot(vx,vy),radius*abs(spin),thick*abs(tip_rate))
            fast=ease(clamp((hurry-ROLLS[0])/(ROLLS[1]-ROLLS[0]),0.,1.)) if now>dive.alert and now<dive.rising_at else 0.
            # It does not open up on its way over its head, nor before it has slowed.
            stays=max(min(1.,2*abs(math.sin(tipped))),clamp(hurry/ROLLS[0]-.5,0.,1.)*(now<dive.rising_at))
            curl+=clamp(max(fast,curl*stays)-curl,-dt/CURLS/dive.slow,dt/CURLS/dive.slow)
            # The way it already turns, or over the leg that was left behind.
            # Stood on its head it cannot roll like a log (level: 1 lying, 0 on its head).
            across,level=vy*ux-vx*uy,math.cos(tipped)
            over=math.copysign(1.,-across*level if abs(across*level)>.5 and now>=dive.landing_at else spin if abs(spin)>.5 else math.sin(roll) if abs(math.sin(roll))>.05 else dive.bent)
            if now<dive.landing_at:
                # It turns to meet the turf with its front, or its back if that is nearer.
                if now>dive.alert+(TWIST_LATENCY-ARM_LATENCY)*self.reaction/REACTION:
                    aim=over*fast*SHOULDER_UNDER if abs(roll)<=math.radians(100) else math.copysign(math.pi,roll)
                    wanted=clamp((aim-roll)*8,-TWIST/dive.slow,TWIST/dive.slow)
                    spin+=clamp(wanted-spin,-30*dt,30*dt)
            else:
                along=vx*ux+vy*uy
                slip=across+spin*radius*level
                # It comes down with more than its weight on the turf.
                load=1+impact*(now<dive.settled_at)
                skid=along-thick*tip_rate
                size=math.hypot(skid,slip)
                if size:
                    # Friction works against the way its surface slides, no
                    # further than to a stop, or to rolling without sliding.
                    drag=load*dive.ground_decel*dt/size
                    a=-skid*min(drag,1/(1+thick*thick/end_over)); b=-slip*min(drag,1/(1+(radius*level)**2/inertia))
                    vx+=a*ux-b*uy; vy+=a*uy+b*ux; spin+=b*radius*level/inertia
                    tip_rate-=a*thick/end_over
                    turning+=a*DRAGS_ASIDE*self.height*math.sin(roll)*level/(OVER_INERTIA[0]*self.height**2)
                # Lying on its side it is higher than on its front or back.
                spin-=GRAVITY*ON_SIDE*(ROUNDER[0]+(ROUNDER[1]-ROUNDER[0])*curl)*self.height*level**2*math.sin(2*roll)/inertia*dt
                if acts and hurry<ROLLS[1] and abs(level)>.5 and now>dive.settled_at:
                    if over*math.sin(2*roll)>=0:
                        # Slowing down, it swings itself up onto its side and lets
                        # go over it, more lazily the nearer it is to done.
                        aim=ACT_SPIN*min(1.,.5+acts/math.tau/2)/dive.slow
                        spin+=over*clamp(aim-over*spin,0.,ACT_PUSH/dive.slow*dt)
                    acts=max(0.,acts-abs(spin)*dt)
                # Knees and elbows make it no rounder a drum curled up.
                holds=HOLDS_BACK*radius/LOG*GRAVITY*dt
                spin-=clamp(spin,-holds/inertia,holds/inertia)
                # It lies on its length, less of it curled up, and must be
                # lifted over the end of that: dragging on the turf does not
                # do it, only a hit that sent it over hard enough.
                flat=GRAVITY*(LIES_ON[0]+(LIES_ON[1]-LIES_ON[0])*curl)*self.height*abs(level)*dt
                # Curled up it still has to be lifted to come up over its feet.
                if tipped<0: head=ON_HEAD[0]*self.height
                tip_rate-=(GRAVITY*head*math.sin(2*tipped)*dt+math.copysign(flat,tipped)*(tipped!=0))/end_over
                holds=(2*holds*abs(level)+flat*(tipped==0))/end_over
                tip_rate-=clamp(tip_rate,-holds,holds)
                was,tipped=tipped,tipped+tip_rate*dt
                if was*tipped<0: tip_rate*=curl; tipped*=curl>.5
                # Its middle goes on, and the hips go round that.
                x+=middle*math.sin(tipped)*tip_rate*dt*ux; y+=middle*math.sin(tipped)*tip_rate*dt*uy
                if abs(tipped)>math.radians(135):
                    # The same body, told from its other end.
                    ux,uy=-ux,-uy; tipped=math.copysign(math.pi,tipped)-tipped; tip_rate=-tip_rate
                # What drags sideways ahead of its middle swings it round; once it
                # rolls nothing does.
                if size: turning-=slip/size*SWINGS*load*min(1.,size)*dt
                # Friction along a sliding rod slows its turning at decel/speed,
                # sooner once it rolls, down to the curve it rolls round.
                curve=-spin*TAPER*(1-curl)*level
                turning=curve+(turning-curve)*math.exp(-dive.ground_decel/max(size,abs(turning)*self.height/3,.05)*dt)
                c,s=math.cos(turning*dt),math.sin(turning*dt)
                ux,uy=c*ux-s*uy,s*ux+c*uy
                facing+=turning*dt
            facing+=spin*dt
            x,y=clamp(x+vx*dt,0,105),clamp(y+vy*dt,0,68)
        size=math.hypot(ux,uy)
        return replace(self,state=(x,y,vx,vy),facing=math.remainder(facing,math.tau),spin=spin,
                       dive=replace(dive,direction=(ux/size,uy/size),turning=turning,tipped=tipped,tip_rate=tip_rate,curl=curl,acts=acts))

    def _step_gait(self, after, start, end, heading=None):
        """Carry the gait, if any, with the movement model's own state."""
        if after.gait is None or end-start < 1e-12:     # nothing but rounding left
            return after
        after=self._gait_stepped(after,start,end,heading)
        for side in ('left','right'):
            # A swinging boot comes round with the body, the way that turned.
            foot=getattr(after.gait,side)
            if foot.lift is None or foot.yaw is None: continue
            behind=math.remainder(foot.yaw-after.facing,math.tau)
            if abs(behind)>math.pi/2: after=replace(after,gait=replace(after.gait,**{side:replace(foot,yaw=after.facing+math.copysign(math.pi/2,behind))}))
        if after.dive is not None and after.dive.fall:
            from physics import hands_led
            after=replace(after,dive=replace(after.dive,hands=hands_led(after,end,end-start)))
        return replace(after,gait=self._throw_arms(after.gait,start,end))

    def _throw_arms(self, gait, start, end):
        """``gait`` with its arms answering how far the body is off balance."""
        wanted=(0.,0.)
        falling=self.dive if self.dive is not None and self.dive.fall else None
        if falling is not None: off,size=falling.direction,float(end<falling.landing_at)
        elif self.sway is not None:
            off,size=self.sway[:2],min(1.,self.imbalance)
            tripped=[side for side in ('left','right') if getattr(gait,side).caught is not None or getattr(gait,side).slip]
            if tripped and any(off):
                # A leg taken from it, or sliding away, brings the arms out however little it
                # tips, the one on the other side most (Pijnappels et al. 2010).
                size=max(size,HOP_ARMS)
                if len(tripped)==1:
                    right=body_frame(self.facing)[1]; lost=(.5 if tripped[0]=='right' else -.5)*math.hypot(*off)
                    off=[o+lost*r for o,r in zip(off,right)]
            elif gait.hop:
                # Knocked in the air, its arms stay up, and answer the knock as far as it tips.
                tips=size/(math.hypot(*off) or 1.)
                off,size=[(1-size)*f+tips*o for f,o in zip(body_frame(self.facing)[0],off)],1. if self.jump else HOP_ARMS
        elif gait.hop:
            # Jumping it swings them back as it dips, then up.
            off,size=body_frame(self.facing)[0][:2],HOP_ARMS if self.jump is None else 1.
            if len(gait.hop)==2 and gait.rise is not None and gait.rise[1]<=0 and math.hypot(*self.state[2:])<2.: off=[-o for o in off]
        elif any(self.awaited): off,size=[-a for a in self.awaited],HOP_ARMS*min(1.,math.hypot(*self.awaited)/self.bracing)
        else: size=0.
        if size and (gait.hop or end-self.upset_at>=ARM_LATENCY*self.reaction/REACTION):
            forward,right,_=body_frame(self.facing); length=math.hypot(*off)
            wanted=tuple(size*(off[0]*a[0]+off[1]*a[1])/length for a in (forward,right))
        was=self.gait
        # From a jump's arms to a fall's and back in about .1 s.
        aloft=was.aloft+(bool(gait.hop)-was.aloft)*min(1.,(end-start)/.1)
        if not (any(wanted) or any(was.thrown) or any(was.thrown_rate)): return replace(gait,aloft=0.,air=None) if gait.aloft or gait.air else gait
        from body import _settle, jump_arms
        air=was.air
        if self.jump is not None and air is None:
            # Steady, fresh and well within itself it holds them as it likes to.
            most=math.sqrt(2*GRAVITY*self.leap['height']) if self.leap else AIR_FULL
            air=jump_arms(was.style,self.jump.launched_at,(self.balance/99 if self.balance is not None else .7)*self.freshness*(1-.2*min(1.,self.jump.speed/most)))
        moved=[_settle(t-w,r,end-start) for t,w,r in zip(was.thrown,wanted,was.thrown_rate)]
        thrown,rate=tuple(w+o for w,(o,_) in zip(wanted,moved)),tuple(r for _,r in moved)
        if not any(wanted) and math.hypot(*thrown)<1e-3 and math.hypot(*rate)<1e-2: thrown=rate=(0.,0.)
        return replace(gait,thrown=thrown,thrown_rate=rate,aloft=aloft,air=air)

    def _gait_stepped(self, after, start, end, heading=None):
        dive=self.dive
        if dive is not None and end>dive.launched_at and start<dive.ready_at:
            # Off its feet, the body comes to carry its legs along; the
            # stride they were in runs on as it dies away.
            from body import _rate, foot_point, pelvis_drop, within_reach
            free=math.exp(-max(0.,(start+end)/2-dive.launched_at)/STRIDE_FADE)
            moved=tuple((1-free)*(b-a) for a,b in zip(self.position,after.position))
            phase=self.gait.phase+free*_rate(self.gait,math.hypot(*self.state[2:]),self.height)*(end-start)
            phase=min([phase,*(foot.land for foot in (self.gait.left,self.gait.right) if foot.lift is not None)])
            feet={side:replace(foot,anchor=tuple(a+m for a,m in zip(foot.anchor,moved)))
                  for side in ('left','right') for foot in (getattr(self.gait,side),)}
            pose=self.gait.velocity,after.facing,after.height
            drop=pelvis_drop(self.gait,after.position,*pose,end)
            for side,foot in feet.items():
                # A foot left behind is dragged once its leg is straight.
                if foot.lift is None or foot.caught is not None:
                    high=foot_point(self.gait,side,after.position,*pose,0.,end)[2]
                    feet[side]=replace(foot,anchor=within_reach(self.gait,side,foot.anchor,after.position,*pose,drop+high))
            falling=dive.fall and after.dive is not None
            if falling and dive.settled_at<end<dive.rising_at and (math.hypot(*after.state[2:])>.3 or max(abs(after.spin),abs(after.dive.tip_rate))>1. or after.dive.curl>.05 or end<dive.settled_at+self.aches):
                # It does not get up before it has come to rest.
                after=replace(after,dive=replace(after.dive,recovery=max(after.dive.recovery,end+.05+dive.get_up-dive.landing_at)))
            rises=falling and start<after.dive.rising_at<=end
            if rises:
                roll=after.facing-math.atan2(after.dive.direction[1],after.dive.direction[0])
                after=replace(after,dive=replace(after.dive,front=math.cos(roll)))
            if (dive.fall or dive.lead) and start<dive.settled_at<=end or rises:
                # Laid out on the turf its legs are straight whatever the
                # stride was, and it gets up onto both feet from there.
                from body import steady_gait
                standing=steady_gait(after.position,(0.,0.),after.facing,after.height,self.gait.phase,end,self.gait.style)
                return replace(after,gait=replace(standing,arms=self.gait.arms,pelvis=self.gait.pelvis,
                                               arm_rate=(0.,)*4,pelvis_rate=(0.,)*2))
            fade=((1-dive.laid_out(end))/max(1e-9,1-dive.laid_out(start)) if (dive.fall or dive.lead) and end<dive.settled_at
                  else math.exp(-(end-start)/STRIDE_FADE))
            gait=replace(self.gait,phase=phase,velocity=tuple(v*fade for v in self.gait.velocity),**feet)
            if dive.fall or dive.lead:
                # Trunk and arms come to lie along the body too.
                gait=replace(gait,lean=tuple(x*fade for x in gait.lean),chest=tuple(x*fade for x in gait.chest),arms=gait.arms and tuple(x*fade for x in gait.arms),
                             posture=tuple(x*fade for x in gait.posture),brace=tuple(x*fade for x in gait.brace))
            return replace(after, gait=gait)
        from body import step_gait, landed_short, THIGH
        pose=after.position,after.state[2:],after.facing,after.height
        was=self.gait
        # It steps as fast against a body it feels or sees coming as to save itself.
        startled=self.sway is not None and end-self.upset_at<self.latency
        gait=step_gait(was, *pose, start, end, self._met, self._posture(end), 1. if any(self.awaited) or self.sway is not None and not startled else 0.,
                       pressed=self.sway is not None, startled=startled, slow=self.step_slowness, heading=heading,
                       turning=math.remainder(after.facing-self.facing,math.tau)/(end-start),
                       floats=self._floats(start),pace=self._gathers(start)[0])
        after=replace(after, gait=gait)
        if after.jump is not None and start<after.jump.launched_at and was.hop and len(was.hop)==2 and (gait.hop is None or len(gait.hop)>2):
            # Its feet are off the turf: the jump is what they gave it.
            after=replace(after,jump=replace(after.jump,launched_at=end,speed=gait.rise[1],push=(0.,0.),given=(0.,)*4) if gait.hop else None)
        _,rate=self.topples
        tripped=any(getattr(was,side).caught is not None and getattr(gait,side).lift is None for side in ('left','right'))
        short=landed_short(was,gait,*pose,end,rate) if tripped or after.sway is not None else None
        if tripped:
            # Landing short of where it was to hold the body up is so much
            # velocity still to get under (XcoM, Hof 2005).
            rest=after.sway[2:] if after.sway is not None else (0.,)*4
            after=replace(after,sway=(*(w+s*rate for w,s in zip(rest,short)),*rest))
            # With both legs taken from under it, the hips drop meanwhile, and
            # that and its balance decide together whether the step holds it.
            dropping=0.
            if was.rise is not None and was.left.caught is not None and was.right.caught is not None:
                dropping=max(0.,-was.rise[1])/math.sqrt(GRAVITY*self.height)/((HIP_HEIGHT*self.height+was.rise[0])/self.height)/LIMB_SUPPORT
            if after.imbalance+dropping>1: return after._fall(after.sway[:2],end)
        elif short is not None:
            # A step taken for the velocity a knock gave puts the feet back
            # under it, but for what the trunk still turns and as far as the
            # leg could not go where it was needed (Hof et al. 2010).
            ux,uy,*rest=after.sway
            size=math.hypot(ux,uy)
            if size:
                left=max(0.,sum((w+s*rate)*u for w,s,u in zip(rest,short,(ux,uy)))/size**2)
                if after.imbalance>1: return after._fall((ux,uy),end)
                if left<1: after=replace(after,sway=(ux*left,uy*left,*rest))
        if after.jump is None and gait.rise is not None and gait.rise[1]<0 and gait.rise[0]<-THIGH*after.height:
            # Its hips sinking past its knees (stumbling over someone, say),
            # it has fallen: a foot put down by then finds the knee on the turf.
            # The way it was being turned over, if it was.
            turned=after.sway[:2] if after.sway is not None and math.hypot(*after.sway[:2])>.3 else after.state[2:]
            return after._fall(turned,end)
        return after

    def _move(self, start, end, *, metrics=None, **limits):
        dive=self.dive
        if dive and start<dive.ready_at and end>dive.launched_at:
            current=self
            if start<dive.launched_at:
                current=replace(self,dive=None)._move(start,dive.launched_at,metrics=metrics,**limits)
                current=replace(current,dive=dive)
                start=dive.launched_at
            if dive.fall:
                current=current._tumble(start,min(end,dive.ready_at))
                if end<dive.ready_at: return current
                current=replace(current,dive=None,spin=0.)
                return current._move(dive.ready_at,end,metrics=metrics,**limits) if end>dive.ready_at else current
            x,y,vx,vy=current.state
            if start<=dive.launched_at: vx+=dive.push[0]; vy+=dive.push[1]
            grounded=dive.ground_decel and not (dive.fall or dive.lead)
            flight=0. if grounded else max(0.,min(end,dive.landing_at)-start)
            x+=vx*flight; y+=vy*flight
            recovery=max(0.,min(end,dive.ready_at)-max(start,dive.launched_at if grounded else dive.landing_at))
            if recovery and math.hypot(vx,vy)>SPEED_EPSILON:
                # Use the same ground braking law for the landing slide without
                # allowing a new target to accelerate a grounded keeper.
                decel=dive.ground_decel or limits['brake']
                braking=min(recovery,math.hypot(vx,vy)/decel)
                x,y,vx,vy=step_player_si(x,y,vx,vy,x,y,limits['top'],limits['accel'],decel,braking)
            current=replace(current,state=(x,y,vx,vy))
            if end>dive.ready_at:
                return replace(current,dive=None)._move(dive.ready_at,end,metrics=metrics,**limits)
            return current
        jump=self.jump
        if jump and start<jump.landing_at and end>jump.launched_at:
            # Ground movement up to take-off, then free flight: the push is
            # added once, and no cue can change horizontal velocity in the air.
            current=self; gave=jump.given[2:]; wait=max(0.,jump.launched_at-start)
            if wait:
                current=replace(self,jump=None,state=(*self.position,*(v-g for v,g in zip(self.state[2:],gave))))._move(start,jump.launched_at,metrics=metrics,**limits)
                current=replace(current,jump=jump); start=jump.launched_at
            x,y,vx,vy=current.state
            if start<=jump.launched_at:
                if self.gait is not None:
                    # Its legs move it along already as they give the push.
                    from body import spring_carry
                    carry=min(wait/(2 if any(gave) else 1),spring_carry(jump.speed,self.height,math.hypot(vx,vy),self.gait.style))
                    x,y=(q+g*wait+carry*(p-g) for q,g,p in zip((x,y),gave,jump.push))
                vx+=jump.push[0]; vy+=jump.push[1]
            flight=min(end,jump.landing_at)-start
            x,y=clamp(x+vx*flight,0,105),clamp(y+vy*flight,0,68)
            if x in (0,105): vx=0.
            if y in (0,68): vy=0.
            current=replace(current,state=(x,y,vx,vy))
            if end>jump.landing_at:
                return current._move(jump.landing_at,end,metrics=metrics,**limits)
            return current
        if self.swerve is not None and start<self.swerve[1]:
            # Out of something's way first; what it was about waits.
            intent,_=self.swerve; intent=intent if intent.ready_at<=start else self.active
            state,facing,_=predict_player_movement(self.state,self.facing,intent,None,start,end,**limits)
            late=self.pending is not None and self.pending.ready_at<=end
            return replace(self,state=state,facing=facing,active=self.pending if late else self.active,pending=None if late else self.pending)
        if metrics is None:
            state, facing, active = predict_player_movement(
                self.state, self.facing, self.active, self.pending, start, end, **limits)
        else:
            previous=self.state; heading=self.facing; before=start
            for at,state,facing,active in _movement_samples(self.state,self.facing,self.active,self.pending,start,end,**limits):
                dt=at-before
                if dt>0:
                    speed=math.hypot(*state[2:])
                    metrics['ticks']+=1
                    metrics['max_speed_ms']=max(metrics['max_speed_ms'],speed)
                    metrics['max_acceleration_ms2']=max(metrics['max_acceleration_ms2'],math.dist(previous[2:],state[2:])/dt)
                    metrics['max_turn_rate']=max(metrics['max_turn_rate'],abs(math.remainder(facing-heading,math.tau))/dt)
                    # Momentum above a (fatigued) top speed is braked, so bound by the entry speed too.
                    excess=math.dist(previous[:2],state[:2])-max(limits['top'],math.hypot(*previous[2:]))*dt
                    metrics['max_displacement_excess_m']=max(metrics['max_displacement_excess_m'],excess)
                    if excess>1e-8: raise AssertionError('Physical player displacement exceeded speed limit')
                    if self.pending is not None and at<self.pending.ready_at: metrics['waiting_ticks']+=1
                previous,heading,before=state,facing,at
        return replace(self, state=state, facing=facing, active=active,
                       pending=None if active == self.pending else self.pending)

    def advance_many(self, start, times, *, dt=1/240, **limits):
        """``[self.advance(start, t) for t in times]`` in one pass over the movement grid.

        ``advance`` integrates whole grid ticks and then one partial tick up to
        its end time, so every result is the grid state before ``t`` plus that
        same partial tick: identical arithmetic, without re-simulating from
        ``start`` for each time. ``times`` must be ascending.
        """
        if self.dive is not None or self.jump is not None or self.swerve is not None:
            return [self.advance(start, t, **limits) for t in times]
        first = math.floor(start/dt)
        grid = [(start, self.state, self.facing, self.active, self.pending)]
        out = []
        for t in times:
            k = max(0, math.ceil(t/dt)-first-1)
            while len(grid) <= k:
                at, state, facing, active, pending = grid[-1]
                end = max(start, (first+len(grid))*dt)
                if end > at:
                    state, facing, active = step_reacting_player(state, facing, active, pending, at, end-at, **limits)
                    if active == pending: pending = None
                grid.append((end, state, facing, active, pending))
            at, state, facing, active, pending = grid[k]
            if t > at:
                state, facing, active = step_reacting_player(state, facing, active, pending, at, t-at, **limits)
            out.append(self._step_gait(replace(self, state=state, facing=facing, active=active,
                               pending=None if active == self.pending else self.pending), start, t))
        return out

    def target(self, xy, facing, time, delay=0., *, expected_at=None, arrival=None, watch=None):
        old=self.pending or self.active
        if abs(math.remainder(facing-old.facing,math.tau))<=math.radians(.5): facing=old.facing
        intent = PlayerIntent(xy, facing, time, delay, expected_at, arrival, watch)
        if (xy, facing, expected_at, arrival, watch) == (old.target, old.facing, old.expected_at, old.arrival, old.watch):
            return self
        return replace(self, pending=intent)
