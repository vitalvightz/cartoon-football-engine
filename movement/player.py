"""PhysicalPlayer: its state, and moving it through time (native/movement: player, balance, footing, jumps, falls, strides)."""
import math
import struct
from ctypes import c_double
from dataclasses import dataclass
from body import weigh
from native import library
from utils import replace
from .pose import BodyPose
from .jump import Jump
from .dive import ACHES, HURTS, Dive
from .stepping import PlayerIntent
from .traits import AGILITY, BRACE, CENTRE_OF_MASS, LATENCY, MIND, REACTION, STEP_AGILITY, STRENGTH, TRACTION, TURN_INERTIA, UNEVEN, body_mass
from .hands import Wrist
from .player_awareness import Awareness
from .player_row import asks, limit_row, results


@dataclass(frozen=True)
class PhysicalPlayer(Awareness):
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
    luck: int = 0           # seed of its next fall or jump (native/maths.hpp: mix); each moves it on

    @property
    def position(self):
        return self.state[:2]

    @classmethod
    def stationary(cls, team, wide, depth, time, height=1.8, gait_style=None, balance=None, strength=None, luck=0):
        direction = 1 if team == 0 else -1
        xy = (105 * (depth if team == 0 else 1-depth), 34+34*direction*wide)
        facing = 0. if team == 0 else math.pi
        return cls((*xy, 0., 0.), facing, PlayerIntent(xy, facing, time, 0.), height=height, gait_style=gait_style, balance=balance, strength=strength, mass=body_mass(height, strength), luck=luck)

    def advance(self, start, end, **limits):
        """This player at ``end``. Live, a tick at a time, its feet push only as hard as they press on the turf; a longer look
        ahead uses the stride's average, one body weight."""
        limits=limit_row(limits,self.capacity)
        return results('advance',self,(start,end,limits),lambda row,out: library().movement_advance(row,c_double(start),c_double(end),limits,out))[0]

    def advance_many(self, start, times, **limits):
        """``[self.advance(start, t) for t in times]`` in one pass over the movement grid; ``times`` must be ascending."""
        times=tuple(times); limits=limit_row(limits,self.capacity)
        if not times: return []
        return results('advance_many',self,(start,times,limits),lambda row,out: library().movement_advance_many(row,c_double(start),struct.pack(f'{len(times)}d',*times),len(times),limits,out),len(times))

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
        rows=(b''.join(struct.pack('4d',*impulse[:2],height,turn) for impulse,height,turn in pushes),
              b''.join(struct.pack('4d',side=='right',*way,math.nan if swept is None else swept) for side,way,swept in caught or ()))
        return results('pushed',self,(*rows,time,dt),lambda row,out: library().movement_pushed(row,rows[0],len(pushes),c_double(time),c_double(dt),rows[1],len(caught or ()),out))[0]

    def _fall(self, direction, time, over=0.):
        """Go down ``direction`` (x, y) from now, sliding as fast as it moved, and
        turning ``over`` (rad/s) faster than it needs to."""
        return results('fall',self,(*direction[:2],time,over),lambda row,out: library().movement_fall(row,*map(c_double,(*direction[:2],time,over)),out))[0]

    @property
    def imbalance(self):
        """How far out of balance it is: at 1 its feet can no longer save it."""
        return asks('imbalance',self)

    def balance_limit(self, direction):
        """The sudden velocity (m/s) that direction the feet can still get under."""
        return asks('balance_limit',self,*direction)

    def spring_speed(self, feet):
        """The hardest it can leave the turf, m/s, off one or two feet."""
        return asks('spring_speed',self,feet)

    def jump_lead(self, up):
        """How long (s) before it leaves the turf at ``up`` m/s its legs have
        to start: a dip and a drive, or running a step to come to it."""
        return asks('jump_lead',self,up)

    @property
    def bracing(self):
        """The hardest it can push along the ground against a body, m/s^2."""
        return self.freshness*(BRACE[0]+BRACE[1]*(STRENGTH if self.strength is None else min(1.,max(0.,self.strength/99))))

    @property
    def trusts(self):
        """How hard it dares push along the turf, over the load: it knows how the pitch grips on the whole, and the better its
        decisions the more it keeps in hand for a bad patch."""
        return self.grip*(1-self.turf[0]*self.judgement)

    @property
    def latency(self):
        """How long a knock it did not see coming goes unanswered (s)."""
        return LATENCY*self.reaction/REACTION

    @property
    def step_slowness(self):
        """How long its rescue steps swing, over an average player's."""
        return 1-STEP_AGILITY*((self.leap['agility'] if self.leap else AGILITY)-AGILITY)

    def airborne(self, time):
        """Whether it is in the air of a jump at ``time``."""
        return self.jump is not None and self.jump.launched_at<=time<self.jump.landing_at

    @property
    def aches(self):
        """Seconds it stays down holding what was hit, longer for show."""
        return ACHES*self.hurt[1]*(1+2*self.theatre) if self.hurt and self.dive is not None and self.hurt[2]>self.dive.launched_at-HURTS else 0.

    @property
    def lowered(self):
        """How far its hips are above (below: negative) standing, m."""
        return self.gait.rise[0] if self.gait is not None and self.gait.rise is not None else 0.

    @property
    def poised(self):
        """Whether it is up or falling, and its weight known from its pose."""
        return self.weight is not None and (self.dive is None or self.dive.fall)

    @property
    def centre(self):
        """Height of its centre of mass over the feet, m."""
        return self.weight[0][2] if self.poised else CENTRE_OF_MASS*self.height+self.lowered

    @property
    def offset(self):
        """(x, y) of its centre of mass from its position, if known."""
        return self.weight[0][:2] if self.poised else None

    @property
    def middle(self):
        """(x, y) of its centre of mass."""
        return tuple(p+o for p,o in zip(self.position,self.offset or (0.,0.)))

    @property
    def turn_inertia(self):
        """Its inertia about the upright axis, m^2 (per kg)."""
        return self.weight[1] if self.poised else TURN_INERTIA*self.height**2

    def weighed(self, zones):
        """This player as its pose weighs up. What turns it is not lost as its
        limbs come in or go out: it turns faster or slower."""
        (x,y,z),turn,level=weigh(zones,self.height)
        was=self.turn_inertia
        after=replace(self,weight=((x-self.position[0],y-self.position[1],z),turn,level))
        return replace(after,spin=self.spin*was/after.turn_inertia) if self.spin and self.poised and self.dive is None else after

    def target(self, xy, facing, time, delay=0., *, expected_at=None, arrival=None, watch=None, yields=False):
        old=self.pending or self.active
        if abs(math.remainder(facing-old.facing,math.tau))<=math.radians(.5): facing=old.facing
        intent = PlayerIntent(xy, facing, time, delay, expected_at, arrival, watch, yields)
        if (xy, facing, expected_at, arrival, watch, yields) == (old.target, old.facing, old.expected_at, old.arrival, old.watch, old.yields):
            return self
        return replace(self, pending=intent)
