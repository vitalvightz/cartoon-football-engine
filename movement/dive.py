"""Dives, slides and falls as a motion."""
import math
from dataclasses import dataclass
from utils import GRAVITY, clamp
from .pose import ease
from .jump import ballistic_vertical

# A falling body's legs still bear about half its weight, so its hips come down
# this far (stature) in about .55 s and meet the turf at 2.5-3 m/s, not at 4
# (pelvis at 2.45-2.95 m/s, Robinovitch et al. 2003; .72 s after the push,
# Hsiao & Robinovitch 1998). The trunk is then this far over and lies down in
# half that time again. An athlete is up from the ground in about a second
# (estimate). It slides on kit and skin with about half its weight.
FALL_DROP,LEGS_BEAR,TOPPLED=.42,.5,math.radians(60)
GET_UP,SLIDE_FRICTION=1.,.5
# Falling, the arms set off about .15 s after the push (muscles by .1-.2 s,
# Pijnappels et al. 2010, Borrelli et al. 2019) and take about .3 s to the turf
# (Robinovitch et al. 2005). The body turns to land on its front or its back
# from .23 s on at about this rate (Shankar 2006: some 55 degrees by landing).
ARM_LATENCY,ARM_SAVE,TWIST_LATENCY,TWIST=.15,.3,.23,2.6
# Off its back it sits up and bows this far over its feet to stand (estimate).
BOW=math.radians(40)
# A body on the turf rolls about its long axis like a log this thick: (its
# radius, how much higher it lies on its side than on its front, and how far
# ahead of the middle the turf holds it back), of stature (estimates). It is no
# round log: each side it lands on takes a share of its spin, this much a radian,
# as a hexagonal prism loses (it keeps 11/17 at each edge; eight sides, .29).
LOG,ON_SIDE,HOLDS_BACK,THUMPS=.1,.04,.012,.4
# Going down fast (from the first of these to the second, m/s) it turns a
# shoulder under and curls up, knees to chest, to roll the speed off as sliding
# tackles' victims do, as soon as its limbs can (s), and opens as it slows.
ROLLS,CURLS_UP=(2.,5.),.3
# A hit this fast begins to hurt and one this fast hurts most (m/s); it is still
# felt this long after (s), and keeps a player down up to this long (estimates).
# From this far between them on (25 km/h; the hardest third of the knocks in falls
# and slides) its hands go to it, sooner for one who makes the most of it.
HURTFUL,HURTS,ACHES,CLUTCHES=(3.,9.),1.5,2.,.65
SPRINT_FALL=8.  # m/s; as fast as a sprint's fall gets
SHOULDER_UNDER=math.radians(60)
# Stretched out and curled up: how thick it rolls end over end, how much higher
# it is on its head than lying, how far its middle is from its hips, and its
# inertia about that (stature, stature^2; estimates); how much more about its
# long axis, and how much less it rises on its side.
OVER,ON_HEAD,MIDDLE,OVER_INERTIA,ROUND,ROUNDER=(.1,.17),(.3,.2),(0.,.12),(.06,.03),(1.,2.2),(1.,.4)
# How far to its lower side of its long axis the turf drags it, on the hand and
# shoulder that came down first (stature).
DRAGS_ASIDE=.2
# How far ahead of its middle it still lies on the turf, stretched out and
# curled up (stature, estimates).
LIES_ON=(.3,.15)
# Braced on hands and shoulders, it drags most ahead of its middle, so it
# swings round across the way it slides: rad/s^2 square to it (estimate).
SWINGS=3.4
# Wider at the shoulders than at the ankles by this much over its length, a body
# stretched out rolls round a curve like a cone (estimate).
TAPER=.06
# Rolls a full actor adds of his own to a sprint's fall, how fast (rad/s; that
# roll's four turns in 3.5 s, or a little less) and how hard he pushes
# himself round (rad/s^2, estimate).
# How many differs by half from one fall to the next (estimate).
ACTS,ACT_SPIN,ACT_PUSH=2.,6.,70.
STRIDE_FADE=.25  # s; how fast the legs of a body on the ground stop striding (estimate)


# A swinging leg goes on swinging about this long (s) once its body falls (estimate).
SWINGS_ON=.05


@dataclass(frozen=True)
class Dive:
    """Whole-body take-off, ballistic flight and grounded recovery.

    Ground push-off uses the normal movement integrator before launched_at.
    In the air horizontal momentum is conserved; landing time is supplied by
    the existing body geometry's first contact with the ground.
    """
    launched_at: float
    speed: float
    direction: tuple
    rotation_rate: float
    landing_at: float
    recovery: float
    ground_decel: float = 0.
    # Horizontal velocity change from the leg push at take-off.
    push: tuple = (0.,0.)
    # Tipped over, not a chosen slide: it gathers speed on the way down, only
    # slides once it is down, and getting up takes GET_UP seconds.
    fall: bool = False
    # A slide leads with this leg ('left' or 'right') and folds the other.
    lead: str | None = None
    # How far back its trunk lies: 0 upright, 1 flat along the turf.
    recline: float = 1.
    # What its other leg does: 'fold' under, go in 'along' with the lead, or
    # 'apart' from it to close on whatever is between them.
    trail: str = 'fold'
    # Its feet: 0 toes pointed, 1 pulled up square to the shin, studs first.
    toes: float = 0.
    # Where the folded leg went, from the stride it left: 0 under the seat,
    # 1 out to the side, straighter.
    tuck: float = 0.
    # How far its leading foot is turned round the ball, left positive (rad).
    turn: float = 0.
    # A fall: when its arms start to save it, how long its limbs take over an
    # average player's, how fast its lying body swings round (rad/s), which leg
    # it bends more (left 1, right -1), how long it takes to get up, and
    # whether it gets up from its front (1) or its back (-1).
    alert: float = 0.
    slow: float = 1.
    turning: float = 0.
    bent: float = 1.
    get_up: float = GET_UP
    front: float = 1.
    # How far a body under it holds a fallen one up, and how fast that changes.
    over: float = 0.
    over_rate: float = 0.
    # How fast its trunk was already going over as it fell, rad/s.
    tips: float = 0.
    # How far a fallen body has gone on over its head (rad), how fast, and how
    # far it is curled up (0-1).
    tipped: float = 0.
    tip_rate: float = 0.
    curl: float = 0.
    # How far (rad) it still means to roll on by itself, for show.
    acts: float = 0.
    # Where its feet were as its legs went, left and right: (ankle, how fast it
    # was swinging), from the body, or the turf (no speed) for one on it.
    feet: tuple = ()
    # Where a fall's hands are going, left and right: (forward, left, up) m from the shoulder.
    hands: tuple = ()

    def __post_init__(self):
        if (len(self.direction)!=2 or len(self.push)!=2 or not all(math.isfinite(x) for x in
                (self.launched_at,self.speed,*self.direction,self.rotation_rate,self.landing_at,self.recovery,self.ground_decel,*self.push))
                or self.ground_decel<0 or self.speed<0 or (not self.ground_decel and not self.speed) or self.rotation_rate<=0 or self.landing_at<=self.launched_at
                or self.recovery<=0 or abs(math.hypot(*self.direction)-1)>1e-8):
            raise ValueError('Invalid dive')

    @property
    def ready_at(self): return self.landing_at+self.recovery

    def foot(self, side, position, time):
        """Where a falling body's ankle would be if only its leg held it: on
        the turf where it stood, or swinging on and dropping there."""
        at,swings=self.feet[side=='right']
        if swings is None: return at
        t=time-self.launched_at; on=SWINGS_ON*(1-math.exp(-t/SWINGS_ON))
        x,y,z=(a+v*on for a,v in zip(at,swings))
        return x+position[0],y+position[1],z-GRAVITY*t*t/2

    @property
    def rising(self):
        """Seconds it takes to get up. A slide does off the folded leg and a hand,
        its hips slower than a jump's (estimate)."""
        return .7 if self.lead else self.get_up if self.fall else .35

    @property
    def settled_at(self):
        """When a fallen body lies flat: its trunk goes down after its hips."""
        return self.landing_at+(self.landing_at-self.launched_at)/2 if self.fall else self.landing_at

    @property
    def rising_at(self): return self.ready_at-self.rising

    def up(self,time,start=0.,end=1.):
        """How far (0-1) a fallen body is through that part of getting up."""
        return ease(clamp(((time-self.rising_at)/self.rising-start)/(end-start),0.,1.))

    def hips(self,time):
        """1 while a fallen body's hips are down, 0 once it stands: off its
        front they come up before its trunk, off its back after it."""
        if self.lead: return 1-self.up(time,.25,1.)
        back=(1-self.front)/2
        return 1-self.up(time,.3*back,.75+.25*back)

    def loose(self,time):
        """How far its legs have left the turf it stood on to lie as they fall."""
        down=self.settled_at-self.landing_at
        return ease(clamp((time-self.landing_at+down/2)/(1.5*down),0.,1.))*(1-self.up(time,0.,.45))

    def saves(self,time,late=0.):
        """How far (0-1) an arm is on its way to the turf to break the fall."""
        return ease(clamp((time-self.alert-late)/(ARM_SAVE*self.slow),0.,1.))*(1-self.up(time,.35,.8))

    def angle(self,time):
        if self.fall:
            down=(time-self.launched_at)/(self.landing_at-self.launched_at)
            tips=min(self.tips*(self.landing_at-self.launched_at),2*TOPPLED)
            over=tips*max(0.,down)+(TOPPLED-tips)*max(0.,down)**2 if down<1 else math.pi/2-(math.pi/2-TOPPLED)*max(0.,1-(down-1)*2)**2
            back=(1-self.front)/2
            return over*(1-self.up(time,.25*(1-back),1-.5*back))-back*BOW*self.up(time,.2,.6)*(1-self.up(time,.6,1.))
        flight=min(max(0.,time-self.launched_at),self.landing_at-self.launched_at)
        over=min(math.pi/2,flight*self.rotation_rate)
        if self.lead: return over*(1-self.up(time,.35,1.))
        rise=min(self.recovery,self.rising) if self.ground_decel else self.recovery
        return over*clamp((self.ready_at-time)/rise,0.,1.)

    def sample(self,time):
        if self.ground_decel or time<self.launched_at or time>=self.landing_at: return 0.,0.
        t=time-self.launched_at
        return ballistic_vertical(self.speed,t)

    def rotate(self,vector,time,inverse=False,share=1.):
        """Rotate around the hip in the world-space dive plane."""
        angle=(self.angle(time)+self.tipped*(1-self.up(time,0.,.4)))*(-share if inverse else share)
        c,s=math.cos(angle),math.sin(angle)
        dx,dy=self.direction
        x,y,z=vector; along=x*dx+y*dy
        change=along*(c-1)+z*s
        return x+change*dx,y+change*dy,z*c-along*s
