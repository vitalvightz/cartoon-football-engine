"""Take-off and jumps."""
import math
from dataclasses import dataclass
from utils import GRAVITY
from .pose import SPEED_EPSILON, body_frame

def ballistic_vertical(speed,time):
    """Vertical displacement and velocity under the shared gravity constant."""
    return speed*time-.5*GRAVITY*time*time,speed-GRAVITY*time


# Take-off. The legs give one push: the attribute sets its vertical speed V,
# and a flatter push is faster, V*(1+PUSH_FLAT*cos(elevation)). PUSH_FLAT is
# fitted to two sources: elite keepers' far-leg push of 2.7 m/s sideways and
# 3.1 m/s up (Ibrahim et al. 2019), and standing long jumps leaving at about
# 35 degrees faster than a vertical jump (Wakai & Linthorne 2005).
PUSH_FLAT=.3
# Backward pushes are weaker than forward or sideways ones (estimate).
PUSH_BACK=.5
# (vertical capacity standing, extra with a full run-up, share of the run-up
# kept in the air). One foot alone gives about .77 of a two-foot jump's speed
# (unipodal 20-21 cm against CMJ 34 cm); with a run-up the two styles reach
# about as high (J Appl Biomech 1996), one foot keeping more of its speed.
# The run-up gain and kept shares are estimates.
TAKEOFF={'two':(1.,.08,.5),'one':(.77,.18,.8)}
RUNUP=3.  # m/s of approach that gives the whole run-up gain (estimate)


def push_speed(capacity,elevation):
    """Push speed (m/s) at an elevation angle (rad) for vertical capacity V."""
    return capacity*(1+PUSH_FLAT*math.cos(elevation))


def push_elevation(capacity,vertical):
    """Flattest elevation whose push still gives this vertical speed, or None."""
    top=math.radians(82)  # push_speed*sin peaks here for PUSH_FLAT .3
    if vertical>push_speed(capacity,top)*math.sin(top): return None
    low,high=0.,top
    for _ in range(40):
        mid=(low+high)/2
        if push_speed(capacity,mid)*math.sin(mid)<vertical: low=mid
        else: high=mid
    return high


def push_reach(facing,direction):
    """Share of the forward horizontal push available in a world direction."""
    f,r,_=body_frame(facing)
    forward=direction[0]*f[0]+direction[1]*f[1]
    side=direction[0]*r[0]+direction[1]*r[1]
    return 1/math.hypot(forward/(1 if forward>=0 else PUSH_BACK),side)


def plan_takeoff(capacity,approach,facing,vertical,wanted,top,foot='two',runup=True):
    """Jump for a planned vertical speed and wanted air velocity (m/s).

    The run-up is braked to the style's kept share; the rest of the push is
    shared between height and the horizontal change still wanted. Returns
    (Jump fields: vertical speed, horizontal push) or None if out of reach.
    ``runup`` False means the capacity already includes the approach speed
    (V2 jump_height), so the run-up gain is not applied a second time.
    """
    base,gain,kept=TAKEOFF[foot]
    capacity*=base+(gain*min(1.,math.hypot(*approach)/RUNUP) if runup else 0.)
    vertical=min(vertical,capacity)
    elevation=push_elevation(capacity,vertical)
    if elevation is None or vertical<=0: return None
    carried=tuple(kept*v for v in approach)
    change=tuple(w-c for w,c in zip(wanted,carried))
    size=math.hypot(*change)
    if size>SPEED_EPSILON:
        most=push_speed(capacity,elevation)*math.cos(elevation)*push_reach(facing,tuple(c/size for c in change))
        change=tuple(c*min(1.,most/size) for c in change)
    # The legs cannot throw the body faster than the player can run.
    air=tuple(c+d for c,d in zip(carried,change))
    if math.hypot(*air)>top:
        air=tuple(a*top/math.hypot(*air) for a in air)
    return vertical,tuple(a-v for a,v in zip(air,approach))


@dataclass(frozen=True)
class Jump:
    """Ballistic COM flight after take-off, with landing recovery.

    ``push`` is the horizontal velocity change at take-off. In the air the
    body keeps its horizontal velocity: a new cue cannot steer it.
    A connected body's legs give it as they drive: ``given`` is where, and how
    much faster, that has taken it so far. ``lean`` is how far it means to tip
    its trunk (x, y rad) into who is beside it.
    """
    launched_at: float
    speed: float
    recovery: float
    push: tuple = (0.,0.)
    given: tuple = (0.,)*4
    lean: tuple = (0.,0.)

    def __post_init__(self):
        if (not all(math.isfinite(v) for v in (self.launched_at,self.speed,self.recovery,*self.push))
                or len(self.push)!=2 or self.speed<=0 or self.recovery<=0):
            raise ValueError('Invalid jump')

    @property
    def landing_at(self):
        return self.launched_at+2*self.speed/GRAVITY

    @property
    def ready_at(self):
        return self.landing_at+self.recovery

    def sample(self,time):
        if not math.isfinite(time): raise ValueError('Invalid jump time')
        if time<self.launched_at or time>=self.landing_at: return 0.,0.
        t=time-self.launched_at
        z,vz=ballistic_vertical(self.speed,t)
        return max(0,z),vz

    def relaunch(self,time,speed,recovery,push=(0.,0.)):
        if time<self.ready_at: raise ValueError('Jump still airborne or recovering')
        return Jump(time,speed,recovery,push)


def jump_contact(contact):
    """Seconds a runner's foot is down to jump off it: a leg driving the body
    up is straight sooner than its stride, ``contact`` s, would have it leave
    (as this gait has it at 3-7 m/s)."""
    return min(.75*contact,.17)


# With its hips this low (m) in a jump the trunk is this far forward (estimate).
JUMP_DIPS=.25,math.radians(30)
SPRUNG=.9       # the share of its take-off speed by which its push along the turf is all given
AIR_FULL=3.1     # m/s up: about as hard as footballers jump (.5 m)
HOP_ARMS=.6     # how far its arms come out as it goes over, or gets set for a hit, 1 as in a fall (estimate)
# A standing player springs so long (s) before it is there at the earliest.
HOP_SPARE=.12


def jump_height(leap, approach, top):
    """V2 jump execution: best from a controlled run-up (40% of top speed), less standing or sprinting."""
    s=min(1.,max(0.,approach/top))
    return leap['height']*(1-.20*max(0.,1-s/.4)**2
                           -(.40-.15*leap['agility']-.10*leap['balance'])*max(0.,(s-.4)/.6)**2)
