"""Ball constants, drag, lift, weather and ball properties."""
import math
from dataclasses import dataclass
from utils import clamp

# SI units; coefficients are provisional until calibrated.
BALL_MASS=.43
BALL_RADIUS=.11
DRAG_SCALE=.5*101325/(287.05*288.15)*math.pi*BALL_RADIUS**2/BALL_MASS

# Goff, Asai & Hong (2014), Eq. 4, Brazuca non-spin wind-tunnel fit: least and extra drag coefficient, the
# speed it drops at and how sharply; and the measured range (m/s), kept to.
# https://doi.org/10.1177/1754337114526173
DRAG_FIT=(.188995,.275177,12.8644,.60823,7,35)

def air_drag(speed):
    least,extra,middle,width,slow,fast=DRAG_FIT
    return DRAG_SCALE*(least+extra/(1+math.exp((clamp(speed,slow,fast)-middle)/width)))

DROP_DRAG=air_drag(7)
AIR_DRAG=air_drag(20)  # Supercritical reference for approximate launch aiming.

ROLL_DECEL=.8
# A push at the centre of a rolling thin shell also has to turn it.
ROLLING_SHARE=3/5
# Ball off a rigid wall, speed in (m/s) and share kept (Iga et al.).
WALL_REBOUND=((9.05,.797),(11.36,.783),(13.68,.772),(16.27,.753),(19.46,.740))
PHYSICS_DT=1/240  # Numerical resolution; convergence must be validated.

@dataclass(frozen=True)
class Atmosphere:
    """SI units; dry-air ideal gas law (R = 287.05 J/kg/K). Wind is in pitch coordinates."""
    wind: tuple=(0.,0.,0.)
    temperature_c: float=15.
    pressure_pa: float=101325.
    gust: tuple=(0.,0.,0.)
    gust_period: float=5.
    rain: float=0.    # mm/h: wets the players, not yet the ball or the pitch

    def __post_init__(self):
        if any(not isinstance(v,tuple) or len(v)!=3 or not all(math.isfinite(x) for x in v) for v in (self.wind,self.gust)) or not all(math.isfinite(v) for v in (self.temperature_c,self.pressure_pa,self.gust_period,self.rain)) or self.rain<0 or self.temperature_c<=-273.15 or self.pressure_pa<=0 or self.gust_period<=0:
            raise ValueError('Invalid atmosphere')

    @property
    def density_ratio(self):
        return self.pressure_pa/101325*288.15/(self.temperature_c+273.15)

    def wind_at(self,t):
        return tuple(w+g*math.sin(2*math.pi*t/self.gust_period) for w,g in zip(self.wind,self.gust))

DEFAULT_ATMOSPHERE=Atmosphere()


@dataclass(frozen=True)
class BallProperties:
    """Opt-in size-5 properties. Gauge and ambient pressures in Pa; temperatures in C.
    A sealed, approximately constant-volume ball uses absolute pressure / kelvin.
    Pressure rebound anchors are first-bounce measurements, not a universal material law.
    """
    fill_gauge_pa: float=70000.
    fill_temperature_c: float=20.
    temperature_c: float=20.
    fill_ambient_pa: float=101325.
    drag_coefficient: float | None=None

    def __post_init__(self):
        if not all(math.isfinite(v) for v in (self.fill_gauge_pa,self.fill_temperature_c,self.temperature_c,self.fill_ambient_pa)) or not (
            60000<=self.fill_gauge_pa<=110000 and self.fill_ambient_pa>0 and
            self.fill_temperature_c>-273.15 and self.temperature_c>-273.15):
            raise ValueError("Invalid ball inflation or temperature")
        if self.drag_coefficient is not None and not (math.isfinite(self.drag_coefficient) and 0<=self.drag_coefficient<=1):
            raise ValueError("Invalid ball drag coefficient")

    def gauge_pressure(self, atmosphere=DEFAULT_ATMOSPHERE):
        return (self.fill_gauge_pa+self.fill_ambient_pa)*(self.temperature_c+273.15)/(self.fill_temperature_c+273.15)-atmosphere.pressure_pa

    def rebound_ratio(self, atmosphere=DEFAULT_ATMOSPHERE):
        # Bjelica et al. (2016), Table 5, first rebound, relative to 0.700 bar.
        # https://doi.org/10.7752/jpes.2016.02069
        # Clamp outside observed 0.600–0.700 bar rather than inventing extrapolation.
        pressure=self.gauge_pressure(atmosphere)
        if pressure<=0:
            raise ValueError("Ball must remain inflated")
        return restitution_at(pressure,((60000,.64),(63200,.65),(66500,.65),(70000,.66)))/.66

    @property
    def drag(self):
        # NASA drag equation: a = rho * Cd * frontal area * speed² / (2m).
        # Density is applied separately by Atmosphere. None uses the low-speed reference.
        return DROP_DRAG if self.drag_coefficient is None else DRAG_SCALE*self.drag_coefficient

def restitution_at(speed,table):
    """Interpolate normal impact restitution; clamp outside supplied anchors."""
    if not table or not math.isfinite(speed) or speed<0:
        raise ValueError("Invalid restitution table or impact speed")
    previous=-math.inf
    for s,e in table:
        if not math.isfinite(s) or s<0 or s<=previous or not 0<=e<=1:
            raise ValueError("Invalid restitution anchor")
        previous=s
    if speed<=table[0][0]: return table[0][1]
    for (s0,e0),(s1,e1) in zip(table,table[1:]):
        if speed<=s1: return e0+(e1-e0)*(speed-s0)/(s1-s0)
    return table[-1][1]

# Below this landing speed (m/s) a bounce fades out (native/ball/ground.cpp).
GROUND_REST_SPEED=.8
