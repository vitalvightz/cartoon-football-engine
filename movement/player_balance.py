"""Weight, balance and how long knocks go unanswered."""
import math
from body import BALL_BREADTH, FEET_STANDING, FOOT, HIP, HIP_FLEXION, JOG_SPEED, PLACE_ACCELERATING, SIDES, TRUNK_BALANCE, _on_the_spot, foothold, footing, weigh
from dataclasses import replace
from utils import GRAVITY
from .pose import body_frame
from .jump import JUMP_DIPS
from .traits import (
    AGILITY, BALANCE, BALANCE_DELAY, BALANCE_RANGE, BALANCE_SHARE, CENTRE_OF_MASS, LATENCY, OWN_INERTIA, REACTION, RECOVERY_LEAN,
    SET_KNEES, SET_LOWEST, SET_WIDE, STAGGER, STEP_AGILITY, STEP_TIME, STRENGTH, TURN_INERTIA)


class Balance:
    """Part of PhysicalPlayer: weight, balance and how long knocks go unanswered."""

    @property
    def imbalance(self):
        """How far out of balance it is: at 1 its feet can no longer save it.

        A body goes over only as fast as it moves or turns that way: one
        stopped in its tracks has lost its stride, not its balance.
        """
        if self.sway is None:
            own=self.teeters
            return math.hypot(*own)/self.balance_limit(own) if any(own) else 0.
        ux,uy,wx,wy,*_=self.sway
        size=math.hypot(ux,uy)
        if not size: return 0.
        moving=max(0.,(self.state[2]*ux+self.state[3]*uy)/size)+max(0.,(wx*ux+wy*uy)/size)
        return min(size,moving)/self.balance_limit((ux,uy))

    @property
    def teeters(self):
        """How fast its own weight and speed take it past its planted feet, (x, y)
        m/s: how far its extrapolated centre of mass is beyond them (Hof et al.
        2005). A runner's always is, and its next step is already on its way."""
        if not self.poised or self.gait is None: return 0.,0.
        stood=_on_the_spot(math.hypot(*self.state[2:]))
        if not stood or all(getattr(self.gait,side).lift is not None for side,_ in SIDES): return 0.,0.
        rate=self.topples[0]; hips=HIP*self.height+self.lowered
        to=tuple(o+v/rate for o,v in zip(self.offset,self.state[2:])); past=[0.,0.]
        for x,y,_ in body_frame(self.facing)[:2]:
            for way in ((x,y),(-x,-y)):
                over=-max(foothold(self.gait,side,way,self.position,self.facing,self.height,to) for side,_ in SIDES)*hips*rate*stood
                if over>0: past=[p+over*w for p,w in zip(past,way)]
        return tuple(past)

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
        """Whether it is up or falling, and its weight known from its pose."""
        return self.weight is not None and (self.dive is None or self.dive.fall)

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
        """Its inertia about the upright axis, m^2 (per kg)."""
        return self.weight[1] if self.poised else TURN_INERTIA*self.height**2

    @property
    def tip_inertia(self):
        """Its inertia about a level axis, m^2 (per kg)."""
        return self.weight[2] if self.poised else OWN_INERTIA*self.height**2

    def weighed(self, zones):
        """This player as its pose weighs up. What turns it is not lost as its
        limbs come in or go out: it turns faster or slower."""
        (x,y,z),turn,level=weigh(zones,self.height)
        was=self.turn_inertia
        after=replace(self,weight=((x-self.position[0],y-self.position[1],z),turn,level))
        return replace(after,spin=self.spin*was/after.turn_inertia) if self.spin and self.poised and self.dive is None else after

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
        set_=self._set_for_it()
        if self.pose is None:
            # Dipping to jump and taking the landing, the trunk leans over the knees.
            dips=min(1.,max(0.,-self.gait.rise[0]/JUMP_DIPS[0])) if self.jump is not None and self.gait.rise is not None and self.gait.rise[1]<.5 else 0.
            tips=self.jump.lean if self.jump is not None else (0.,0.); ahead,right=(tips[0]*a[0]+tips[1]*a[1] for a in body_frame(self.facing)[:2])
            return (JUMP_DIPS[1]*dips+ahead+set_[0],right,*set_[1:5],max(down,set_[5]))
        ahead,right=self.pose.lean
        # One that says where both its feet go has chosen its stance itself.
        if None not in self.pose.feet: set_=(0.,)*6
        # The feet stand under the centre of mass, which a leaning trunk moves.
        under=TRUNK_BALANCE*self.height*math.sin(ahead),-TRUNK_BALANCE*self.height*math.sin(right)
        feet=[u+s if foot is None else foot[k]-(0.,sign*FEET_STANDING*self.height)[k]
              for sign,foot,own in zip((1,-1),self.pose.feet,(set_[1:3],set_[3:5])) for k,(u,s) in enumerate(zip(under,own))]
        return (ahead,right,*feet,max(down,self.pose.low or set_[5]))

    def _set_for_it(self):
        """How it sets itself for a push it feels or sees coming, the more the
        harder: (trunk lean, left foot forward and left, right foot forward
        and left, how much lower its hips), beyond where ``_met`` has its feet."""
        ax,ay=self._met; push=math.hypot(ax,ay)
        if not push or self.jump is not None or self.dive is not None or self.gait is None: return (0.,)*6
        forward,right,_=body_frame(self.facing)
        x,y=(ax*forward[0]+ay*forward[1],-(ax*right[0]+ay*right[1]))
        # Only as far as the push comes from its side: against one from in front
        # or behind, its planted feet give more from where its step puts them.
        side=(y/push)**2
        speed=math.hypot(*self.state[2:]); size=self.height*HIP
        bend=SET_KNEES*min(1.,push*GRAVITY/self.bracing)
        # As low as knees bent so far, on legs slanting against it, carry the
        # hips; .3 of that running: ball carriers drop from 49.1% of stature to
        # 44.6 as they are tackled (Wheeler & Sayers 2011).
        low=size*(1-max(math.cos(SET_LOWEST/2),math.cos(bend/2)/math.hypot(1.,push)))*(1-.7*min(1.,speed/JOG_SPEED))
        # Its stride, once it has one, places its feet. Going over, it is as
        # low as it had got, and steps to save itself, not to set itself.
        still=max(0.,1-speed/JOG_SPEED); steady=max(0.,1-2*self.imbalance)*side; sets=still*steady
        has=self.gait.posture
        # It leans over its knees, but not the way a push from behind sends it.
        lean=bend/2*still*min(1.,1+x/push)
        lean,low=max(steady*lean,min(lean,has[0])),max(steady*low,min(low,has[6]))
        def back(foot): return -sum((a-p)*v for a,p,v in zip(foot.anchor,self.position,(ax,ay)))
        first=1 if back(self.gait.left)>=back(self.gait.right) else -1
        under=TRUNK_BALANCE*self.height*math.sin(lean); apart=STAGGER*size
        wide=SET_WIDE*self.height*bend/SET_KNEES
        # Its far foot goes no further than its leg reaches from hips so low,
        # nor behind them than the hip lets it; the other keeps its distance.
        reach=math.sqrt(size**2-(size-low)**2)
        if x>0: reach=min(reach,(size-low)*math.tan(-HIP_FLEXION[0])*push/x)
        pair=max(0.,((1-PLACE_ACCELERATING)*size+apart)*push-under*x/push-reach)/push
        far,near=pair-apart,pair+apart
        left,right=(far,near) if first>0 else (near,far)
        return (lean,*(sets*v for v in (under+left*x,wide+left*y,under+right*x,right*y-wide)),low)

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
