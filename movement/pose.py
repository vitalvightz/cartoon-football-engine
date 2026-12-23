"""Facing, body pose and turning rates."""
import math
from dataclasses import dataclass
from utils import clamp

TICK = 1/240+1e-9  # s; the longest step of the live clock
SPEED_EPSILON = 1e-9  # m/s; less than 5e-12 m per 240 Hz tick


def body_frame(facing):
    """World-space unit axes (forward, right, up); angles are in radians."""
    if not math.isfinite(facing):
        raise ValueError('Invalid facing')
    c,s=math.cos(facing),math.sin(facing)
    return (c,s,0.),(s,-c,0.),(0.,0.,1.)


@dataclass(frozen=True)
class BodyPose:
    """Independent heading, forward/right lean angles, footprint semi-axes (m).

    Lean may rotate existing upper-body zones. The footprint is a separate
    base-of-support ellipse, not a ball collider.

    ``feet`` are where the player means its left and right foot to stand,
    (forward, left) of its hips in m, or None for as they come; ``low`` how
    far below standing it means to carry its hips, m. Both are intentions:
    the connected body steps there and bends its legs as far as they go.
    """
    facing: float
    lean: tuple
    footprint: tuple
    feet: tuple = (None,None)
    low: float = 0.

    def __post_init__(self):
        if not math.isfinite(self.facing) or any(not isinstance(v,tuple) or len(v)!=2 or not all(math.isfinite(x) for x in v) for v in (self.lean,self.footprint)) or math.hypot(*self.lean)>=math.pi/2 or min(self.footprint)<=0 or not 0<=self.low<=1 or len(self.feet)!=2 or any(foot is not None and (len(foot)!=2 or not all(map(math.isfinite,foot))) for foot in self.feet):
            raise ValueError('Invalid body pose')


def yaw_rate_limit(speed):
    # Provisional game-feel rates, not measured human yaw limits.
    return math.radians(360 if speed<1 else 270 if speed<4 else 180)


def step_facing(facing,target,turn_rate,dt):
    """Rotate towards an independently chosen heading at a bounded rad/s."""
    # (A sum is finite only if all its parts are: one check instead of many.)
    if not math.isfinite(facing+target+turn_rate+dt) or turn_rate<0 or dt<=0:
        raise ValueError('Invalid facing or turn rate')
    delta=math.remainder(target-facing,math.tau)
    return math.remainder(facing+clamp(delta,-turn_rate*dt,turn_rate*dt),math.tau)

def ease(x): return x*x*(3-2*x)


def target_facing(position,target,ball_position,fallback):
    x,y=ball_position if ball_position is not None else target
    dx,dy=x-position[0],y-position[1]
    return math.atan2(dy,dx) if math.hypot(dx,dy)>SPEED_EPSILON else fallback
