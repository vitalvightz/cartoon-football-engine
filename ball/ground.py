"""The pitch surface, rolling and ground-pass speeds (native/ball/ground.cpp)."""
import ctypes
import math
import struct
from dataclasses import dataclass
from functools import lru_cache
from native import library
from utils import clamp
from .air import DEFAULT_ATMOSPHERE, DROP_DRAG, PHYSICS_DT, ROLLING_SHARE, ROLL_DECEL, restitution_at

ANCHORS=16      # of a table of restitutions, at the most

GROUND_RESTITUTION=math.sqrt(math.expm1(2*DROP_DRAG*.8)/(-math.expm1(-4*DROP_DRAG)))

@dataclass(frozen=True)
class Surface:
    """Effective coefficients; default rebound targets 0.8 m from a 2 m drop.
    Grip is the friction of a bounce: at 50 km/h and 15 degrees a ball keeps 56-69% of
    its speed on dry natural grass (Univ. of Tennessee 2024). Spin decay affects vertical spin only."""
    rolling_decel: float=ROLL_DECEL
    restitution: float=GROUND_RESTITUTION
    friction: float=.2
    grip: float=.8
    sliding: bool=False
    spin_decay: float=0.
    restitution_table: tuple=()

    def __post_init__(self):
        if not all(math.isfinite(v) and v>=0 for v in (self.rolling_decel,self.restitution,self.friction,self.grip,self.spin_decay)) or self.restitution>1:
            raise ValueError("Invalid surface coefficients")
        if self.restitution_table:
            restitution_at(0,self.restitution_table)
            if len(self.restitution_table)>ANCHORS: raise ValueError(f"A surface has at most {ANCHORS} restitution anchors")

    def rebound(self,speed):
        """Share of a vertical landing speed returned."""
        return library().ball_rebound(world_row(self),ctypes.c_double(speed))

    @classmethod
    def from_pitch_tests(cls, roll_speed_mps, roll_distance_m, rebound_height_m, *,
                         friction=.2, spin_decay=0.):
        """Fit effective coefficients to measured rolling speed/distance and a 2 m drop.
        FIFA NPS Test Method 01; PL Pitch Standards 2025 (4–10 m roll, 0.60–1 m rebound).
        Friction and spin decay remain provisional unless measured independently.
        """
        if not all(math.isfinite(v) for v in (roll_speed_mps,roll_distance_m,rebound_height_m)) or not (
            0<roll_speed_mps<=7 and roll_distance_m>0 and 0<=rebound_height_m<=2):
            raise ValueError("Invalid pitch test measurements")
        # Rolling resistance beside the air's (constant below 7 m/s); invert the vertical quadratic drag model.
        air=ROLLING_SHARE*DROP_DRAG
        e=math.sqrt(math.expm1(2*DROP_DRAG*rebound_height_m)/(-math.expm1(-4*DROP_DRAG)))
        if e>1:
            raise ValueError("Rebound exceeds passive model limit")
        return cls(rolling_decel=air*roll_speed_mps**2/math.expm1(2*air*roll_distance_m),
                   restitution=e,friction=friction,sliding=True,spin_decay=spin_decay)


def estimate_pitch_roll(dry_roll_m, *, mowing_change_mm=0., irrigated_turf=None):
    """Estimate a change from a measured dry roll under the same test protocol.
    Do not combine independent studies or extrapolate to standing water.
    """
    if not math.isfinite(dry_roll_m) or dry_roll_m<=0 or not math.isfinite(mowing_change_mm):
        raise ValueError("Invalid reference roll or mowing change")
    if abs(mowing_change_mm)>6 or (mowing_change_mm and irrigated_turf is not None):
        raise ValueError("Use one measured condition change; mowing estimate limited to 6 mm")
    # UCR Soccer Fieldgauge study: +1 m roll per 6 mm reduction in cut height.
    # https://turfgrass.ucr.edu/sites/default/files/2023-08/ctc45_34.pdf
    if irrigated_turf is None:
        distance=dry_roll_m-mowing_change_mm/6
    else:
        # Penn State, Effect of Irrigation on Synthetic Turf Characteristics, Table 2.
        # Same-day wet/dry measurements, not a soil moisture or rainfall model.
        ratios={'ryegrass':4.9/4.5,'bluegrass':5.6/5.3,'fieldturf_revolution':6.5/6.2}
        if irrigated_turf not in ratios:
            raise ValueError("No irrigation data for this turf")
        distance=dry_roll_m*ratios[irrigated_turf]
    if distance<=0:
        raise ValueError("Estimated roll must remain positive")
    return distance


def world_row(surface=None,atmosphere=None,properties=None):
    """What the ball moves through and lands on, as the numbers its C++ takes (native/ball/ball.hpp: World)."""
    return _world_row(surface or DEFAULT_SURFACE,atmosphere or DEFAULT_ATMOSPHERE,properties,PHYSICS_DT)


@lru_cache(64)
def _world_row(surface,atmosphere,properties,tick):
    anchors=[v for anchor in surface.restitution_table for v in anchor]; own=properties and properties.drag_coefficient
    return struct.pack('50d',*atmosphere.wind,*atmosphere.gust,atmosphere.gust_period,atmosphere.density_ratio,
                       surface.rolling_decel,surface.restitution,surface.friction,surface.grip,surface.sliding,surface.spin_decay,len(anchors)//2,*anchors,*(0.,)*(2*ANCHORS-len(anchors)),
                       math.nan if own is None else own,1. if properties is None else properties.rebound_ratio(atmosphere),tick)


BALL=struct.Struct('11d')


def ground_run(position,velocity,spin,dt,surface,flight_time=0.,atmosphere=None,properties=None):
    """Coulomb sliding, then rolling, of a thin-shell ball through the air it flies in.

    Returns position, velocity, spin and the time taken: ``dt``, or less if it
    comes to rest first.
    """
    row=ctypes.create_string_buffer(BALL.pack(*position,*velocity,*spin,0.,1.),BALL.size)
    took=library().ball_roll(row,world_row(surface,atmosphere,properties),ctypes.c_double(dt),ctypes.c_double(flight_time))
    v=BALL.unpack(row); return v[:3],v[3:6],v[6:9],took


def ground_motion(*args,**options):
    return ground_run(*args,**options)[:3]


def ground_launch_speed(distance, arrival_speed, surface):
    """Invert ground_motion in still air for a straight, initially non-spinning delivery."""
    return library().ball_launch_speed(world_row(surface),ctypes.c_double(distance),ctypes.c_double(arrival_speed))


def striking_speed(power):
    """Existing provisional shot-power mapping, in m/s."""
    return 15+20*clamp(power,1,99)/99


def routine_ground_pass_speed(distance, surface):
    """Provisional playable arrival pace (m/s), increasing with pass length."""
    return ground_launch_speed(distance, 5+.06*distance, surface)


DEFAULT_SURFACE=Surface()
