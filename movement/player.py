"""PhysicalPlayer: its state, and moving it through time. The rest of what it does is in the player_*.py files."""
import math
from body import LEG_FORCE, flight_time, in_flight, rising_speed, spring_carry, turned_over
from dataclasses import dataclass
from utils import GRAVITY, clamp, mix, replace
from .support import GATHERS
from .pose import BodyPose, SPEED_EPSILON, TICK, step_facing
from .jump import Jump
from .dive import Dive
from .stepping import (
    PlayerIntent, _movement_samples, predict_player_movement, step_player_si, step_reacting_player, travel_facing, turning_rate)
from .traits import BRACE, MIND, STEP_TIME, STOPS, STRENGTH, TRACTION, UNEVEN, body_mass
from .hands import Wrist
from .player_awareness import Awareness
from .player_balance import Balance
from .player_footing import Footing
from .player_jumps import Springing
from .player_falls import Falling
from .player_strides import Striding


@dataclass(frozen=True)
class PhysicalPlayer(Awareness, Balance, Footing, Springing, Falling, Striding):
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
    tipping: tuple = (0.,0.)    # (x, y) angular momentum its feet gave it about its centre, over its mass, m^2/s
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
    luck: int = 0           # seed of its next fall or jump (utils.mix); each moves it on

    @property
    def position(self):
        return self.state[:2]

    @classmethod
    def stationary(cls, team, wide, depth, time, height=1.8, gait_style=None, balance=None, strength=None, luck=0):
        direction = 1 if team == 0 else -1
        xy = (105 * (depth if team == 0 else 1-depth), 34+34*direction*wide)
        facing = 0. if team == 0 else math.pi
        return cls((*xy, 0., 0.), facing, PlayerIntent(xy, facing, time, 0.), height=height, gait_style=gait_style, balance=balance, strength=strength, mass=body_mass(height, strength), luck=luck)

    def advance(self, start, end, *, metrics=None, **limits):
        if self.capacity: limits={**limits,**self.capacity}
        if self.gait is not None and self.gait.rise is not None and end-start<=TICK:
            if self.jump is not None and start<=self.jump.launched_at and not (self.gait.hop and len(self.gait.hop)>2): self=self._springing(start,end)
            # Live, the feet push only as hard as they press on the turf; a
            # longer look ahead uses the stride's average, one body weight.
            load=self.gait.rise[2]
            limits.update(load=load,coast=flight_time(math.hypot(*self.state[2:]),self.height,self.gait.style))
            feet=[name for name in ('accel','brake','lateral_accel') if limits.get(name) is not None]
            trusts=self.trusts
            slips=[side for side in self.slipping if start-getattr(self.gait,side).slip[0]>self.latency]
            if slips: trusts=min(trusts,*(self.holds(self.gait,side) for side in slips))
            limits.update({name:min(limits[name],trusts*GRAVITY) for name in feet},stops=min(STOPS,trusts)*GRAVITY)
            # How hard it brakes at any speed is up to its legs and where they stand.
            limits['brake_taper']=None
            if self.swerve is not None and self.swerve[0].arrival and self.swerve[0].ready_at<=start<self.swerve[1]:
                # Going round something it goes no faster than it means to.
                around=math.hypot(*self.swerve[0].arrival)
                limits.update({name:min(limits[name],around) for name in ('top','side_speed','back_speed') if limits.get(name) is not None})
            strides={**limits,'load':1.,'coast':0.}
            if self.sway is not None and math.hypot(*self.sway[4:])>.1:
                # Leaning into a body, the feet push harder than they run.
                limits.update({name:max(limits[name],min(self.bracing,trusts*GRAVITY)) for name in feet})
            if self.dive is None and not self.airborne(start):
                # Its hips knocked low, it slows until its legs can raise them.
                slower=rising_speed(self.gait,self.position,self.state[2:],self.facing,self.height)
                # Coming to a jump too early for its feet, a walker holds back.
                if self._gathers(start)[1]:
                    eased=math.hypot(*self.state[2:])-GATHERS*(end-start); slower=eased if slower is None else min(slower,eased)
                if slower is not None and slower<min(limits['top'],math.hypot(*self.state[2:])):
                    limits.update({name:min(limits[name],slower) for name in ('top','side_speed','back_speed') if limits.get(name) is not None})
            # A leg already giving all it has to hold the body up has nothing
            # left to drive it along with. (Braking and landing legs bear more.)
            if load and feet:
                limits.update(lateral_accel=limits.get('lateral_accel') or limits['accel'],
                              accel=max(1e-9,min(limits['accel'],math.sqrt(max(0.,LEG_FORCE**2-load**2))*GRAVITY/load)))
            after=self._driven(start,end,trusts,metrics,limits) if self.jump is not None and self.gait.hop and len(self.gait.hop)==2 else self._move(start, end, metrics=metrics, **limits)
            wants=None
            if self.dive is None and self.jump is None and end>start:
                # What it means to do by its next step sets where its feet go;
                # where they stand is all the push it has.
                # (An order that comes into force within the tick sets them from the next.)
                intent=self.swerve[0] if self.swerve is not None and self.swerve[0].ready_at<=start<self.swerve[1] else after.active if after.active.ready_at<=start else self.active
                meant,*_=step_reacting_player(self.state,self.facing,intent,None,start,STEP_TIME,**strides)
                wants=tuple((v-u)/STEP_TIME for u,v in zip(self.state[2:],meant[2:]))
                after=self._pushed_off(self._shifted(self._shoving(after,end-start),end-start),end-start)
            heading=None
            if self.dive is None and not self.airborne(start):
                # It turns over its boots, and steps round to where it means to face.
                intent=self.swerve[0] if self.swerve is not None and start<self.swerve[1] else after.active
                heading=intent.facing if intent.watch is None else travel_facing(after.position,after.state[2:],after.facing,intent.target,intent.watch,**limits)
                wanted=after.facing
                turns=wants is not None and self._turns_with_travel(intent,heading,wants)
                if turns: heading=turns[0]
                if (self.side_on or turns) and end>start:
                    heading+=self.side_on
                    wanted=step_facing(self.facing,heading,turning_rate(math.hypot(*self.state[2:]),**limits),end-start)
                after=replace(after,facing=turned_over(self.gait,self.facing,wanted,self.position,self.state[2:],self.height,end-start))
            if self.sway is not None or self.spin: after=self._turned(after, end-start)
            if self.sway is not None: after=self._braced(after, start, end-start)
            slid,after=self._slipped(after, start, end-start)
            after=slid._step_gait(after, start, end, heading, wants)
        else:
            after=self._step_gait(self._move(start, end, metrics=metrics, **limits), start, end)
            if after.gait is not None and after.airborne(end):
                # From the turf it is to leave as it means to; in the air it flies on as it is.
                if self.airborne(start) and self.gait.rise is not None: rise,moving=self.gait.rise[0],end-start
                else: rise,moving=0.,None
                z,v=after.jump.sample(end) if moving is None else (rise+self.gait.rise[1]*moving-GRAVITY*moving**2/2,self.gait.rise[1]-GRAVITY*moving)
                after=replace(after,gait=in_flight(after.gait,(z,v),(after.jump.speed,0.,after.jump.launched_at)))
        # Landed and ready for the next, a jump is over.
        return replace(after,jump=None,luck=mix(after.luck)[1]) if after.jump is not None and end>=after.jump.ready_at else after

    @property
    def stride_velocity(self):
        """The velocity its legs are striding at: its own, unless it is down."""
        return self.state[2:] if self.dive is None or self.gait is None else self.gait.velocity

    @property
    def bracing(self):
        """The hardest it can push along the ground against a body, m/s^2."""
        return self.freshness*(BRACE[0]+BRACE[1]*(STRENGTH if self.strength is None else min(1.,max(0.,self.strength/99))))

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

    def target(self, xy, facing, time, delay=0., *, expected_at=None, arrival=None, watch=None, yields=False):
        old=self.pending or self.active
        if abs(math.remainder(facing-old.facing,math.tau))<=math.radians(.5): facing=old.facing
        intent = PlayerIntent(xy, facing, time, delay, expected_at, arrival, watch, yields)
        if (xy, facing, expected_at, arrival, watch, yields) == (old.target, old.facing, old.expected_at, old.arrival, old.watch, old.yields):
            return self
        return replace(self, pending=intent)
