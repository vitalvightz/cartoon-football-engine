"""Take-off and jumps."""
import math
from ctypes import c_double
from dataclasses import dataclass
from utils import GRAVITY
from native import library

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
    return library().movement_push_speed(c_double(capacity),c_double(elevation))


def push_elevation(capacity,vertical):
    """Flattest elevation whose push gives this vertical speed, or None."""
    elevation=library().movement_push_elevation(c_double(capacity),c_double(vertical))
    return elevation if math.isfinite(elevation) else None


def push_reach(facing,direction):
    """Share of the forward horizontal push available in a world direction."""
    return library().movement_push_reach(*map(c_double,(facing,*direction)))


def plan_takeoff(capacity,approach,facing,vertical,wanted,top,foot='two',runup=True):
    """Jump for a planned vertical speed and wanted air velocity (m/s)."""
    if foot not in TAKEOFF: raise KeyError(foot)
    pair=c_double*2
    out=(c_double*3)()
    library().movement_plan_takeoff(c_double(capacity),pair(*approach),c_double(facing),c_double(vertical),
                                   pair(*wanted),c_double(top),tuple(TAKEOFF).index(foot),runup,out)
    return (out[2],tuple(out[:2])) if math.isfinite(out[2]) else None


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


# With its hips this low (m) in a jump the trunk is this far forward (estimate).
JUMP_DIPS=.25,math.radians(30)
SPRUNG=.9       # the share of its take-off speed by which its push along the turf is all given
AIR_FULL=3.1     # m/s up: about as hard as footballers jump (.5 m)
HOP_ARMS=.6     # how far its arms come out as it goes over, or gets set for a hit, 1 as in a fall (estimate)
# A standing player springs so long (s) before it is there at the earliest.
HOP_SPARE=.12


def jump_height(leap, approach, top):
    """V2 jump execution: best from a controlled run-up (40% of top speed), less standing or sprinting."""
    if not top: raise ZeroDivisionError('division by zero')
    return library().movement_jump_height(*map(c_double,(leap['height'],leap['agility'],leap['balance'],approach,top)))
