"""Weight, balance and how long knocks go unanswered."""
import functools
import math
from body import BALL_BREADTH, FEET_STANDING, FOOT, HIP, TRUNK_BALANCE, footing, weigh
from utils import GRAVITY, replace
from .pose import body_frame
from .jump import JUMP_DIPS
from .traits import (
    AGILITY, BALANCE, BALANCE_DELAY, BALANCE_RANGE, BALANCE_SHARE, CENTRE_OF_MASS, LATENCY, OWN_INERTIA, REACTION, RECOVERY_LEAN,
    STEP_AGILITY, STEP_TIME, STRENGTH, TURN_INERTIA)


class Weight:
    """What a pose weighs up to (body.weigh, its centre from ``position``),
    worked out from its ``zones`` when somebody first asks: few ever are."""

    def __init__(self, zones, position, height):
        self.pose = zones,position,height

    @functools.cached_property
    def known(self):
        zones,(px,py),height=self.pose; self.pose=None
        (x,y,z),turn,level=weigh(zones(),height)
        return (x-px,y-py,z),turn,level

    def __getitem__(self, n): return self.known[n]

    def __repr__(self): return repr(self.known)


class Balance:
    """Part of PhysicalPlayer: weight, balance and how long knocks go unanswered."""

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
        """This player as its pose, whose parts ``zones()`` gives, weighs up. What turns
        it is not lost as its limbs come in or go out: it turns faster or slower."""
        after=replace(self,weight=Weight(zones,self.position,self.height))
        return replace(after,spin=self.spin*self.turn_inertia/after.turn_inertia) if self.spin and self.poised else after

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
            sole=FOOT*math.hypot((.75 if ahead>0 else .25)*ahead,BALL_BREADTH/2*across)
            reach=footing(self.gait,(direction[0]/length,direction[1]/length),self.position,self.facing,self.height,self.offset)*(HIP*self.height+self.lowered)
            limit+=caught*(1-math.exp(-rate*step))*max(0.,reach-(FEET_STANDING*abs(across)+sole)*self.height)
        return self.freshness*limit
