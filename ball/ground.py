"""The pitch surface, rolling and ground-pass speeds."""
import math
from dataclasses import dataclass
from utils import GRAVITY, clamp
from .air import (
    BALL_RADIUS, DEFAULT_ATMOSPHERE, DRAG_SCALE, DROP_DRAG, GROUND_REST_SPEED, PHYSICS_DT, ROLLING_SHARE, ROLL_DECEL, WALL_REBOUND,
    air_drag, band_drag, restitution_at)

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

    def rebound(self,speed):
        """Share of a vertical landing speed returned. The ball wastes more of a
        harder hit; below GROUND_REST_SPEED the grass takes a growing share
        (estimate), and a hop shorter than a tick is rest."""
        e=restitution_at(speed,self.restitution_table) if self.restitution_table else self.restitution*restitution_at(speed,WALL_REBOUND)/WALL_REBOUND[0][1]
        e*=min(1.,speed/GROUND_REST_SPEED)
        return e if 2*e*speed>GRAVITY*PHYSICS_DT else 0.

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


def slowed(speed,decel,dt,drag,*,share=1.,surface_speed=None,floor=0.):
    """(speed, distance, time) of a ball slowed by a constant force and the air.

    Ends after ``dt``, at the ``floor`` speed, or when a slide becomes a roll:
    ``surface_speed`` is that of the ball's spin, which the slide speeds up.
    Exact within each band of drag, so any split of ``dt`` gives the same motion.
    """
    density,coefficient=drag
    decel=max(decel,1e-9)
    distance=elapsed=0.
    while speed>floor and elapsed<dt:
        band=0 if coefficient is not None or speed*density<=7 else math.ceil(2*speed)-1
        k=share*band_drag(band,density,coefficient); low=max(floor,band/2)
        c,rate=math.sqrt(decel/k),math.sqrt(decel*k)
        angle=math.atan(speed/c)
        at=lambda t: c*math.tan(angle-rate*t)
        t=(angle-math.atan(low/c))/rate
        end=low
        if t>dt-elapsed: t=dt-elapsed; end=at(t)
        rolls=surface_speed is not None and end<=surface_speed+1.5*decel*t
        if rolls:
            t=(speed-surface_speed)/(2.5*decel)
            for _ in range(6): end=at(t); t+=(end-surface_speed-1.5*decel*t)/(2.5*decel+k*end*end)
            end=at(t)
        elif surface_speed is not None: surface_speed+=1.5*decel*t
        distance+=math.log1p(k*(speed-end)*(speed+end)/(decel+k*end*end))/(2*k)
        speed=max(0.,end); elapsed+=t
        if rolls: break
    return speed,distance,elapsed


def ground_run(position,velocity,spin,dt,surface,flight_time=0.,atmosphere=None,properties=None):
    """Coulomb sliding, then rolling, of a thin-shell ball through the air it flies in.

    Returns position, velocity, spin and the time taken: ``dt``, or less if it
    comes to rest first.
    """
    x,y,_=position
    vx,vy,_=velocity
    sx,sy,sz=spin
    atmosphere=atmosphere or DEFAULT_ATMOSPHERE
    drag=(atmosphere.density_ratio,None if properties is None else properties.drag_coefficient)
    windy=any(atmosphere.wind) or any(atmosphere.gust)
    elapsed=0.
    while elapsed<dt:
        speed=math.hypot(vx,vy)
        ux,uy=vx-BALL_RADIUS*sy,vy+BALL_RADIUS*sx
        slip=math.hypot(ux,uy)
        sliding=surface.sliding and surface.friction>0 and slip>1e-9
        if surface.sliding and not sliding and slip<=1e-9: sx,sy=-vy/BALL_RADIUS,vx/BALL_RADIUS
        if not speed and not sliding and not windy: break
        decel=surface.friction*GRAVITY if sliding else surface.rolling_decel
        along=(ux*vx+uy*vy)/speed if speed else 0.
        if not windy and (not sliding or slip-along<1e-12*slip):
            # In one straight line: the whole span at once.
            end,distance,t=slowed(speed,decel,dt-elapsed,drag,share=1. if sliding else ROLLING_SHARE,
                                  surface_speed=speed-slip if sliding else None)
            x+=vx/speed*distance; y+=vy/speed*distance
            scale=end/speed
            if sliding: sx-=1.5*decel*t*uy/slip/BALL_RADIUS; sy+=1.5*decel*t*ux/slip/BALL_RADIUS
            elif surface.sliding: sx*=scale; sy*=scale
            vx*=scale; vy*=scale
        else:
            t=min(dt-elapsed,PHYSICS_DT,slip/(2.5*decel) if sliding else math.inf)
            wx,wy,_=atmosphere.wind_at(flight_time+elapsed+t/2)
            rx,ry=vx-wx,vy-wy
            k=(1. if sliding else ROLLING_SHARE)*drag[0]*(air_drag(math.hypot(rx,ry)*drag[0]) if drag[1] is None else DRAG_SCALE*drag[1])*math.hypot(rx,ry)
            ax,ay=-k*rx,-k*ry
            if sliding: ax-=decel*ux/slip; ay-=decel*uy/slip
            elif speed: ax-=decel*vx/speed; ay-=decel*vy/speed
            else:
                push=math.hypot(ax,ay)          # the wind moves a resting ball only past its rolling resistance
                hold=max(0.,1-decel/push) if push else 0.
                ax*=hold; ay*=hold
            if not sliding and speed and (vx+ax*t)*vx+(vy+ay*t)*vy<=0: ax,ay=-vx/t,-vy/t     # stops, not reverses
            x+=(vx+ax*t/2)*t; y+=(vy+ay*t/2)*t
            vx+=ax*t; vy+=ay*t
            if sliding: sx-=1.5*decel*t*uy/slip/BALL_RADIUS; sy+=1.5*decel*t*ux/slip/BALL_RADIUS
            elif surface.sliding: sx,sy=-vy/BALL_RADIUS,vx/BALL_RADIUS
        elapsed+=t
        if t<=0: break
    if surface.spin_decay: sz*=math.exp(-surface.spin_decay*dt)
    return (x,y,BALL_RADIUS),(vx,vy,0.),(sx,sy,sz),elapsed


def ground_motion(*args,**options):
    return ground_run(*args,**options)[:3]


def ground_launch_speed(distance, arrival_speed, surface):
    """Invert ground_motion in still air for a straight, initially non-spinning delivery."""
    air=(1.,None)
    def run(launch):
        speed,slid=launch,0.
        if surface.sliding:
            speed,slid,_=slowed(launch,surface.friction*GRAVITY,math.inf,air,surface_speed=0.,floor=arrival_speed)
        return slid+slowed(speed,surface.rolling_decel,math.inf,air,share=ROLLING_SHARE,floor=arrival_speed)[1]
    if distance<=0: return arrival_speed
    low,high=arrival_speed,math.sqrt(arrival_speed**2+2*distance*(surface.rolling_decel+DROP_DRAG*arrival_speed**2))+1.
    short,over=-distance,run(high)-distance
    while over<0: low,short=high,over; high*=1.5; over=run(high)-distance
    # Distance grows with launch speed: false position, kept bracketed.
    last=0.
    for _ in range(60):
        speed=high-over*(high-low)/(over-short)
        miss=run(speed)-distance
        if abs(miss)<1e-10: break
        if miss>0:
            high,over=speed,miss
            if last>0: short/=2
        else:
            low,short=speed,miss
            if last<0: over/=2
        last=miss
    return speed


def striking_speed(power):
    """Existing provisional shot-power mapping, in m/s."""
    return 15+20*clamp(power,1,99)/99


def routine_ground_pass_speed(distance, surface):
    """Provisional playable arrival pace (m/s), increasing with pass length."""
    return ground_launch_speed(distance, 5+.06*distance, surface)


DEFAULT_SURFACE=Surface()
