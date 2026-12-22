import math
from dataclasses import dataclass, replace
from functools import lru_cache
from utils import GRAVITY, clamp, mean
from movement import BodyPose, body_frame

def locate(ball, team,depth,wide):
    ball[:]=[105*depth if team==0 else 105*(1-depth),34*(1+wide if team==0 else 1-wide)]

def ball_path(ball, ball_events, minute, sides, award, team, dx, dy, reason):
    # Coordinates are relative to the last touching team's attacking direction.
    # Resolve the first boundary crossed, including diagonal deflections.
    start=ball.copy()
    sign=1 if team==0 else -1
    x=start[0]/105 if team==0 else 1-start[0]/105
    y=sign*(start[1]-34)/34
    edges=[]
    if dx>0: edges.append(((1-x)/dx,'far'))
    elif dx<0: edges.append((-x/dx,'near'))
    if dy>0: edges.append(((1-y)/dy,'side'))
    elif dy<0: edges.append(((-1-y)/dy,'side'))
    hits=[(t,edge) for t,edge in edges if 0<=t<=1]
    fraction,edge=min(hits) if hits else (1,None)
    ball[:]=[clamp(start[0]+sign*105*dx*fraction,0,105),clamp(start[1]+sign*34*dy*fraction,0,68)]
    ball_events.append(dict(minute=minute,reason=reason,start=start,end=ball.copy(),last_touch=sides[team],boundary=edge))
    if edge is None: return False
    kind='throw_in' if edge=='side' else 'goal_kick' if edge=='far' else 'corner'
    award(kind,1-team,reason)
    return True

def inaccurate_path(ball, restart_rng, ball_path, team,depth,wide,reason,skill,pressure,spread):
    sign=1 if team==0 else -1
    dx=105*depth-(ball[0] if team==0 else 105-ball[0])
    dy=34*wide-sign*(ball[1]-34)
    distance=math.hypot(dx,dy)
    error=spread*(1.5-skill/100)*(1+.35*clamp(pressure,0,1))
    angle=math.atan2(dy,dx)+clamp(restart_rng.gauss(0,error),-1.2,1.2)
    length=max(.5,distance*(1+clamp(restart_rng.gauss(0,error),-.65,.85)))
    return ball_path(team,length*math.cos(angle)/105,length*math.sin(angle)/34,reason)

def deflect_path(restart_rng, ball_path, team,reason,incoming,force,angle,skill,proximity=1):
    # Equivalent travel distances, not measured velocities. Combine incoming and contact vectors.
    contact=angle+restart_rng.uniform(-math.pi,math.pi)*(1-.45*skill/100)
    retained=incoming*restart_rng.uniform(.15,.85)*(.6+.4*proximity)
    impulse=force*restart_rng.uniform(.15,1.25)
    return ball_path(team,(retained*math.cos(angle)+impulse*math.cos(contact))/105,(retained*math.sin(angle)+impulse*math.sin(contact))/34,reason)

def tackle_path(eff, deflect_path, team,kind,defender,attacker,contested=False):
    force={'sliding':24,'recovery':18,'standing':8,'poke':10,'shoulder':9,'block':14}[kind]
    return deflect_path(team,'tackle deflection',3+eff(attacker,'pace')/10,force*(.5+eff(defender,'strength')/100)*(1.4 if contested else 1),math.pi,eff(defender,'defend'))

def in_box(ball, team):
    return (ball[0] if team==0 else 105-ball[0])<=16.5 and abs(ball[1]-34)<=20.16

# SI units; coefficients are provisional until calibrated.
BALL_MASS=.43
BALL_RADIUS=.11
DRAG_SCALE=.5*101325/(287.05*288.15)*math.pi*BALL_RADIUS**2/BALL_MASS

def air_drag(speed):
    # Goff, Asai & Hong (2014), Eq. 4, Brazuca non-spin wind-tunnel fit.
    # https://doi.org/10.1177/1754337114526173
    # Clamp to the measured 7–35 m/s range.
    return DRAG_SCALE*(.188995+.275177/(1+math.exp((clamp(speed,7,35)-12.8644)/.60823)))

DROP_DRAG=air_drag(7)
AIR_DRAG=air_drag(20)  # Supercritical reference for approximate launch aiming.

@lru_cache(None)
def band_drag(band,density,coefficient):
    """Air drag (per metre) in one half-metre-per-second band of ball speed."""
    return max(1e-9,density*(air_drag((band+.5)/2*density) if coefficient is None else DRAG_SCALE*coefficient))

def air_lift(speed,spin_rate):
    """Sideways acceleration per unit of spin x velocity (both in SI units).

    Lift coefficient against spin ratio: .20 to .29 at .14 to .34 in the wind
    tunnel (Asai et al. 2007) and in tracked kicks; within 7% of each point.
    """
    if not speed or not spin_rate: return 0.
    return DRAG_SCALE*speed/spin_rate*.32*-math.expm1(-BALL_RADIUS*spin_rate/speed/.15)

ROLL_DECEL=.8
# A push at the centre of a rolling thin shell also has to turn it.
ROLLING_SHARE=3/5
# Ball off a rigid wall, speed in (m/s) and share kept (Iga et al.).
WALL_REBOUND=((9.05,.797),(11.36,.783),(13.68,.772),(16.27,.753),(19.46,.740))
GROUND_RESTITUTION=math.sqrt(math.expm1(2*DROP_DRAG*.8)/(-math.expm1(-4*DROP_DRAG)))
PHYSICS_DT=1/240  # Numerical resolution; convergence must be validated.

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

@dataclass(frozen=True)
class BallState:
    """Right-handed XYZ, Z up; for +X travel, +Y spin dips and -Y lifts."""
    position: tuple[float,float,float]=(52.5,34.,BALL_RADIUS)  # metres
    velocity: tuple[float,float,float]=(0.,0.,0.)  # metres/second
    spin: tuple[float,float,float]=(0.,0.,0.)  # radians/second
    ticks: int=0
    tick_fraction: float=1.0  # Fraction of the current tick consumed; 1 means complete.

    def __post_init__(self):
        for vector in (self.position,self.velocity,self.spin):
            if not isinstance(vector,tuple) or len(vector)!=3 or not all(math.isfinite(v) for v in vector):
                raise ValueError("BallState requires finite immutable 3D vectors")
        if self.position[2]<BALL_RADIUS-1e-9:
            raise ValueError("Ball centre cannot penetrate the pitch")
        if type(self.ticks) is not int or self.ticks<0:
            raise ValueError("Ball ticks must be a non-negative integer")
        if not math.isfinite(self.tick_fraction) or not 0<=self.tick_fraction<=1 or not self.ticks and self.tick_fraction!=1:
            raise ValueError("Invalid fractional tick")

    @property
    def elapsed(self):
        return (self.ticks-1+self.tick_fraction)*PHYSICS_DT

    def snapshot(self):
        return dict(position=self.position,velocity=self.velocity,spin=self.spin,ticks=self.ticks,tick_fraction=self.tick_fraction)

    @classmethod
    def from_snapshot(cls, data):
        return cls(tuple(data['position']),tuple(data['velocity']),tuple(data['spin']),data['ticks'],data['tick_fraction'])

    def step(self, phase=0, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, properties=None):
        return step_ball_with_contacts(self,phase,surface=surface,atmosphere=atmosphere,properties=properties)

def advance_ball(position,velocity,spin,dt,flight_time=0,phase=0,atmosphere=DEFAULT_ATMOSPHERE,properties=None):
    """Advance motion without resolving airborne impacts."""
    if position[2]<=BALL_RADIUS and velocity[2]<=0:
        return ground_motion(position,velocity,spin,dt,DEFAULT_SURFACE,flight_time,atmosphere,properties)[:2]
    sx,sy,sz=spin  # radians per second
    density=atmosphere.density_ratio
    spin_rate=math.sqrt(sx*sx+sy*sy+sz*sz)
    def acceleration(velocity,t):
        ux,uy,uz=(v-w for v,w in zip(velocity,atmosphere.wind_at(t))) if atmosphere!=DEFAULT_ATMOSPHERE else velocity
        speed=math.sqrt(ux*ux+uy*uy+uz*uz)
        # Density scales Reynolds number approximately (viscosity held constant).
        drag=air_drag(speed*density) if properties is None or properties.drag_coefficient is None else properties.drag
        lift=air_lift(speed,spin_rate)
        ax=density*(-drag*speed*ux+lift*(sy*uz-sz*uy))
        ay=density*(-drag*speed*uy+lift*(sz*ux-sx*uz))
        az=-GRAVITY-density*drag*speed*uz+density*lift*(sx*uy-sy*ux)
        # Low-spin wake instability: bounded, time-varying transverse force.
        wake=density*.002*speed*speed*math.exp(-(spin_rate/5)**2)
        horizontal=math.hypot(ux,uy)
        if horizontal:
            lateral=wake*(.65*math.sin(11*t+phase)+.35*math.sin(19*t+2*phase))
            ax-=lateral*uy/horizontal
            ay+=lateral*ux/horizontal
            az+=.5*wake*math.sin(13*t+phase)
        return ax,ay,az

    # Second-order midpoint integration of both velocity and position.
    middle=tuple(v+a*dt/2 for v,a in zip(velocity,acceleration(velocity,flight_time)))
    return (tuple(p+v*dt for p,v in zip(position,middle)),
            tuple(v+a*dt for v,a in zip(velocity,acceleration(middle,flight_time+dt/2))))

# Relative speed, elevation (degrees), sidespin and topspin (rev/s).
STRIKES={
    'knuckleball':(.95,12,0,0), 'finesse':(.72,12,7,2),
    'power':(1,10,0,2), 'topspin':(.85,18,0,8),
    'chip':(.48,45,0,-5), 'trivela':(.78,15,-7,1),
    'driven':(.95,5,0,1), 'dipping':(.85,20,2,8),
    'backspin':(.65,30,0,-7), 'volley':(.95,12,1,3),
    'half_volley':(.9,10,1,3),
    'placed':(.74,8,2,1), 'curl':(.75,14,7,2),
    'tap_in':(.40,3,0,0), 'backheel':(.44,5,0,1),
    'header':(.60,5,0,1), 'diving_header':(.65,3,0,1),
    'overhead_kick':(.82,10,0,3), 'panenka':(.42,40,0,-6)
}

def strike_error(technique,placement,balance,composure,pressure):
    """Strike execution spread: direction (rad) and elevation (deg) standard deviations."""
    error=1-clamp(technique,1,99)/100
    stability=1-clamp(balance,1,99)/100
    stress=clamp(pressure,0,1)*(1-clamp(composure,1,99)/100)
    return (.01+.08*(1-clamp(placement,1,99)/100)+.04*error+.04*stability+.08*stress,
            1+5*error+3*stability+4*stress)


def strike_velocity(kind,direction,shot_power,technique,rng,foot=1,placement=70,composure=70,balance=70,pressure=0,incoming=(0,0,0),aim_elevation=None):
    speed,elevation,side,top=STRIKES[kind]
    error=1-clamp(technique,1,99)/100
    direction_sd,elevation_sd=strike_error(technique,placement,balance,composure,pressure)
    direction+=rng.gauss(0,direction_sd)
    elevation=math.radians((elevation if aim_elevation is None else aim_elevation)+rng.gauss(0,elevation_sd))
    speed*=striking_speed(shot_power)*max(.5,1+rng.gauss(0,.03+.12*error))
    side=2*math.pi*(foot*side+rng.gauss(0,.15+2*error))
    top=2*math.pi*(top+rng.gauss(0,.15+2*error))
    c,s=math.cos(direction),math.sin(direction)
    horizontal=speed*math.cos(elevation)
    velocity=(horizontal*c,horizontal*s,speed*math.sin(elevation))
    if kind in ('volley','half_volley','header','diving_header','overhead_kick'):
        transfer=.30 if kind in ('header','diving_header') else .15
        velocity=tuple(v+transfer*u for v,u in zip(velocity,incoming))
    return velocity,(-top*s,top*c,side)

def swept_contact(start,end,centre,radius):
    """First contact fraction along a segment against a sphere."""
    delta=tuple(b-a for a,b in zip(start,end))
    offset=tuple(a-b for a,b in zip(start,centre))
    c=sum(v*v for v in offset)-radius*radius
    if c<=0: return 0.0
    a=sum(v*v for v in delta)
    if not a: return None
    b=sum(u*v for u,v in zip(offset,delta))
    disc=b*b-a*c
    if disc<0: return None
    t=(-b-math.sqrt(disc))/a
    return t if 0<=t<=1 else None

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

def contact_impulse(velocity,spin,normal,surface_velocity=(0,0,0),restitution=.55,friction=.2,tangential_restitution=0.,body_mass=math.inf,restitution_table=None):
    """Rigid thin-shell sphere, Coulomb-limited tangential impulse.
    Unit normal points from surface toward ball. Coefficients provisional.
    Body mass is translational effective mass; infinity represents a fixed surface.
    Tangential restitution is opt-in pending surface measurements.
    """
    if not (0<=restitution<=1 and 0<=tangential_restitution<=1 and math.isfinite(friction) and friction>=0 and body_mass>0):
        raise ValueError("Invalid contact coefficients or body mass")
    if any(len(v)!=3 or not all(math.isfinite(x) for x in v) for v in (velocity,spin,normal,surface_velocity)) or not math.isclose(math.hypot(*normal),1,rel_tol=0,abs_tol=1e-9):
        raise ValueError("Contact requires finite 3D vectors and a unit normal")
    def cross(a,b):
        return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
    arm=tuple(-BALL_RADIUS*n for n in normal)
    slip=tuple(v+w-u for v,w,u in zip(velocity,cross(spin,arm),surface_velocity))
    inward=sum(v*n for v,n in zip(slip,normal))
    if inward>=0: return velocity,spin
    inertia=2*BALL_MASS*BALL_RADIUS**2/3
    if restitution_table is not None:
        restitution=restitution_at(-inward,restitution_table)
    inverse_mass=1/BALL_MASS+1/body_mass
    normal_impulse=-(1+restitution)*inward/inverse_mass
    tangent=tuple(v-inward*n for v,n in zip(slip,normal))
    speed=math.hypot(*tangent)
    tangent_mass=1/(inverse_mass+BALL_RADIUS**2/inertia)
    magnitude=min(friction*normal_impulse,(1+tangential_restitution)*speed*tangent_mass)
    impulse=tuple(normal_impulse*n-magnitude*t/speed if speed else normal_impulse*n for n,t in zip(normal,tangent))
    return (tuple(v+j/BALL_MASS for v,j in zip(velocity,impulse)),
            tuple(w+j/inertia for w,j in zip(spin,cross(arm,impulse))))

def solve_contacts(velocity,spin,contacts,*,tolerance=1e-12,max_iterations=1000):
    """Resolve every simultaneous ball contact together (projected Gauss-Seidel).

    ``contacts`` are mappings with the arguments ``contact_impulse`` takes:
    ``normal`` (unit, surface toward ball), ``surface_velocity``,
    ``restitution``, ``friction`` and ``body_mass`` (infinity is a fixed
    surface). Each surface is a free body of its effective mass during the
    solve, exactly as in ``contact_impulse``; its prescribed velocity is not
    changed afterwards. A surface the ball merely touches (not approaching)
    takes part with zero rebound, so a limb can press the ball into the pitch
    and the pitch pushes back in the same solve. Normal impulses are
    non-negative and the Coulomb cone limits the tangential impulse against
    the accumulated normal impulse, including the spin the friction changes.

    One approaching contact reproduces ``contact_impulse``. Returns
    ``(velocity, spin, info)``; ``info`` reports iterations, convergence and
    the accumulated impulses so callers can audit momentum and energy.
    """
    if not contacts: return velocity,spin,dict(iterations=0,converged=True,normal=(),tangent=(),residual=0.)
    def cross(a,b):
        return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
    inertia=2*BALL_MASS*BALL_RADIUS**2/3
    rows=[]
    for c in contacts:
        normal=tuple(c['normal']); surface=tuple(c.get('surface_velocity',(0,0,0)))
        e=c.get('restitution',.55); f=c.get('friction',.2); mass=c.get('body_mass',math.inf)
        if c.get('tangential_restitution',0.):
            raise ValueError("Joint contacts support no tangential restitution")
        if not (0<=e<=1 and math.isfinite(f) and f>=0 and mass>0):
            raise ValueError("Invalid contact coefficients or body mass")
        if any(len(x)!=3 or not all(math.isfinite(y) for y in x) for x in (velocity,spin,normal,surface)) or not math.isclose(math.hypot(*normal),1,rel_tol=0,abs_tol=1e-9):
            raise ValueError("Contact requires finite 3D vectors and a unit normal")
        rows.append(dict(n=normal,u=surface,e=e,f=f,inv=0. if mass==math.inf else 1/mass,arm=tuple(-BALL_RADIUS*x for x in normal)))
    def run(scale):
        v=list(velocity); w=list(spin)
        def slip(r,body):
            s=cross(w,r['arm'])
            return tuple(v[i]+s[i]-r['u'][i]-body[i] for i in range(3))
        for r in rows:
            r['body']=[0.,0.,0.]; r['jn']=0.; r['jt']=[0.,0.,0.]
            inward=sum(a*b for a,b in zip(slip(r,r['body']),r['n']))
            r['target']=-scale*r['e']*inward if inward<0 else 0.
        def push(r,impulse):
            for i in range(3):
                v[i]+=impulse[i]/BALL_MASS; r['body'][i]-=impulse[i]*r['inv']
            spun=cross(r['arm'],impulse)
            for i in range(3): w[i]+=spun[i]/inertia
        converged=False; residual=math.inf
        for iteration in range(1,max_iterations+1):
            change=0.
            for r in rows:
                n=r['n']; kn=1/BALL_MASS+r['inv']
                vn=sum(a*b for a,b in zip(slip(r,r['body']),n))
                new=max(0.,r['jn']+(r['target']-vn)/kn); dj=new-r['jn']; r['jn']=new
                if dj: push(r,tuple(dj*x for x in n)); change=max(change,abs(dj)/BALL_MASS)
                s=slip(r,r['body']); inward=sum(a*b for a,b in zip(s,n))
                tangent=tuple(a-inward*b for a,b in zip(s,n))
                kt=1/(1/BALL_MASS+r['inv']+BALL_RADIUS**2/inertia)
                wanted=tuple(j-kt*x for j,x in zip(r['jt'],tangent))
                length=math.hypot(*wanted); limit=r['f']*r['jn']
                if length>limit: wanted=tuple(x*limit/length for x in wanted) if length else wanted
                dp=tuple(a-b for a,b in zip(wanted,r['jt'])); r['jt']=list(wanted)
                if any(dp): push(r,dp); change=max(change,math.hypot(*dp)/BALL_MASS)
            residual=change
            if change<=tolerance: converged=True; break
        return v,w,iteration,converged,residual
    def energy_change(v,w):
        """Ball plus every finite surface as a free body of its effective mass."""
        gain=.5*BALL_MASS*(sum(x*x for x in v)-sum(x*x for x in velocity))+.5*inertia*(sum(x*x for x in w)-sum(x*x for x in spin))
        for r in rows:
            if r['inv']:
                d=[-(r['jn']*n+t)*r['inv'] for n,t in zip(r['n'],r['jt'])]
                gain+=sum(.5*(x*x)/r['inv']+u*x/r['inv'] for x,u in zip(d,r['u']))
        return gain
    scale=1.
    v,w,iterations,converged,residual=run(scale)
    # Newton restitution applied at several contacts at once can return more
    # energy than went in (a ball squeezed between two rebounding surfaces).
    # Restitution coefficients are upper bounds: take the largest common scale
    # that does not create energy. One contact never needs it.
    budget=1e-9*(1+.5*BALL_MASS*sum(x*x for x in velocity)+.5*inertia*sum(x*x for x in spin))
    if len(rows)>1 and energy_change(v,w)>budget:
        lo,hi=0.,1.
        for _ in range(40):
            mid=(lo+hi)/2
            out=run(mid)
            if energy_change(out[0],out[1])>budget: hi=mid
            else: lo=mid
        scale=lo
        v,w,iterations,converged,residual=run(scale)
    return (tuple(v),tuple(w),dict(iterations=iterations,converged=converged,residual=residual,restitution_scale=scale,
            normal=tuple(r['jn'] for r in rows),tangent=tuple(tuple(r['jt']) for r in rows)))

# Below this landing speed (m/s) a bounce fades out (Surface.rebound).
GROUND_REST_SPEED=.8


def player_contact_restitution(event):
    # Provisional cushioning coefficient; only a deliberate cushioning
    # action can modify passive restitution. This is not a success probability.
    return .55*(1-event['control_quality']) if event.get('action') in ('foot_control','sole_control','ground_receive','thigh_control','chest_control','hand_save') else .55


def _slip_normal(velocity,spin,normal,surface_velocity):
    arm=tuple(-BALL_RADIUS*n for n in normal)
    w=spin
    s=(w[1]*arm[2]-w[2]*arm[1],w[2]*arm[0]-w[0]*arm[2],w[0]*arm[1]-w[1]*arm[0])
    return sum((v+x-u)*n for v,x,u,n in zip(velocity,s,surface_velocity,normal))


def player_contact_response(state,event,body_mass,*,restitution=None,friction=.2,surface=None):
    """Resolve an actual contact; routine ground receiving is an active technical touch.

    Other surfaces touching the ball at that instant (the pitch under a ball
    on the ground, and any limb the event lists as a companion) are resolved
    in the same solve. When the primary contact alone already leaves the ball
    moving off every one of them, the joint solution is that single result.
    """
    if event.get('action')=='ground_receive' and state.position[2]<=BALL_RADIUS and not state.velocity[2]:
        # Provisional capacity: up to 12 m/s of relative ball-speed change,
        # scaled by technique. Not a measured human limit or a success roll.
        relative=tuple(v-u for v,u in zip(state.velocity,event['surface_velocity']))
        speed=math.hypot(*relative)
        fraction=min(1.,12.*event['control_quality']/speed) if speed else 1.
        return (tuple(v-fraction*r for v,r in zip(state.velocity,relative)),
                tuple(w*(1-fraction) for w in state.spin))
    primary=dict(normal=event['normal'],surface_velocity=event['surface_velocity'],
                 restitution=player_contact_restitution(event) if restitution is None else restitution,
                 friction=friction,body_mass=body_mass)
    velocity,spin=contact_impulse(state.velocity,state.spin,primary['normal'],primary['surface_velocity'],
                                  restitution=primary['restitution'],friction=friction,body_mass=body_mass)
    others=[]
    masses=event.get('body_mass_range')
    share=0. if not masses or masses[1]==masses[0] else (body_mass-masses[0])/(masses[1]-masses[0])
    for other in event.get('companions',()):
        lo,hi=other['body_mass_range']
        others.append(dict(normal=other['normal'],surface_velocity=other['surface_velocity'],
                           restitution=player_contact_restitution(other) if restitution is None else restitution,
                           friction=friction,body_mass=lo+share*(hi-lo)))
    surface=surface or DEFAULT_SURFACE
    if state.position[2]<=BALL_RADIUS+1e-9 and state.velocity[2]<=0:
        others.append(dict(normal=(0,0,1),surface_velocity=(0,0,0),restitution=surface.rebound(abs(state.velocity[2])),friction=surface.friction,body_mass=math.inf))
    if all(_slip_normal(velocity,spin,o['normal'],o['surface_velocity'])>=-1e-12 for o in others):
        return velocity,spin
    velocity,spin,_=solve_contacts(state.velocity,state.spin,[primary]+others,tolerance=1e-10)
    return velocity,spin


def contact_impulse_envelope(state,event,*,restitution=None,friction=.2):
    """Return a deterministic impulse sensitivity envelope for a player contact.

    The player's provisional effective-mass interval is evaluated at both bounds.
    Ground receiving uses the same mass-independent active touch at either bound.
    This is diagnostic shadow data: it does not mutate the player or claim control.
    """
    if event is None or event.get('kind')!='player_contact':
        raise ValueError("A player-contact event is required")
    if restitution is None:
        restitution=player_contact_restitution(event)
    mass_range=event.get('body_mass_range')
    if (not isinstance(mass_range,tuple) or len(mass_range)!=2
            or not all(math.isfinite(m) and m>0 for m in mass_range)
            or mass_range[0]>mass_range[1]):
        raise ValueError("Player contact requires a valid effective-mass interval")
    normal=event.get('normal')
    surface_velocity=event.get('surface_velocity')
    if normal is None or surface_velocity is None:
        raise ValueError("Player contact requires a normal and surface velocity")
    results=[]
    for mass in mass_range:
        velocity,spin=player_contact_response(state,event,mass,restitution=restitution,friction=friction)
        results.append(dict(body_mass=mass,velocity=velocity,spin=spin))
    return dict(min_mass=results[0],max_mass=results[1],
                mass_range=mass_range,model='provisional_ground_receive' if event.get('action')=='ground_receive' and state.position[2]<=BALL_RADIUS and not state.velocity[2] else 'provisional_effective_mass_bounds')



def first_touch_assessment(state,event,first_touch):
    """Measure receiving mechanics at both effective-mass bounds.

    No rating-to-mass or rating-to-restitution conversion is assumed. The
    first-touch rating is recorded alongside measurable incoming approach and
    post-contact rebound quantities for later calibration.
    """
    if not isinstance(first_touch,(int,float)) or not math.isfinite(first_touch) or not 1<=first_touch<=99:
        raise ValueError("First-touch rating must be finite and between 1 and 99")
    envelope=contact_impulse_envelope(state,event)
    body_velocity=event.get('body_velocity',event.get('surface_velocity'))
    surface_velocity=event.get('surface_velocity')
    swing_velocity=event.get('swing_velocity',(0.,0.,0.))
    normal=event.get('normal')
    if (body_velocity is None or surface_velocity is None or normal is None
            or any(len(v)!=3 or not all(math.isfinite(x) for x in v)
                   for v in (body_velocity,surface_velocity,swing_velocity,normal))):
        raise ValueError("First-touch assessment requires finite contact velocities and normal")
    incoming=tuple(v-u for v,u in zip(state.velocity,surface_velocity))
    incoming_normal=sum(v*n for v,n in zip(incoming,normal))
    body_approach=max(0.,sum(v*n for v,n in zip(body_velocity,normal)))
    limb_approach=max(0.,sum(v*n for v,n in zip(swing_velocity,normal)))
    responses={}
    for label in ('min_mass','max_mass'):
        result=envelope[label]
        relative=tuple(v-u for v,u in zip(result['velocity'],surface_velocity))
        normal_component=sum(v*n for v,n in zip(relative,normal))
        tangent=tuple(v-normal_component*n for v,n in zip(relative,normal))
        responses[label]=dict(
            body_mass=result['body_mass'],
            velocity=result['velocity'],
            spin=result['spin'],
            relative_speed=math.hypot(*relative),
            horizontal_relative_speed=math.hypot(*relative[:2]),
            upward_relative_speed=max(0.,relative[2]),
            normal_rebound_speed=max(0.,normal_component),
            tangential_speed=math.hypot(*tangent))
    return dict(first_touch_rating=float(first_touch),contact_zone=event.get('zone'),
                incoming_normal_speed=max(0.,-incoming_normal),
                body_approach_speed=body_approach,limb_approach_speed=limb_approach,
                responses=responses,mass_range=envelope['mass_range'],
                model='diagnostic_first_touch_demand')

def contact_velocity(velocity,normal,surface_velocity=(0,0,0),restitution=.55,friction=.2):
    """Reflect relative normal velocity and reduce tangential velocity."""
    relative=tuple(v-u for v,u in zip(velocity,surface_velocity))
    inward=sum(v*n for v,n in zip(relative,normal))
    if inward>=0: return velocity
    return tuple(u+(v-inward*n)*(1-friction)-restitution*inward*n
                 for u,v,n in zip(surface_velocity,relative,normal))

def swept_plane(start,end,axis,plane,direction):
    """First crossing fraction in the specified direction (+1 or -1)."""
    delta=end[axis]-start[axis]
    if delta*direction<=0: return None
    t=(plane-start[axis])/delta
    return t if 0<=t<=1 else None

def swept_ground(start,end):
    return swept_plane(start,end,2,BALL_RADIUS,-1)


# Provisional circular goal frame: 12 cm diameter, clear opening 7.32 x 2.44 m.
POST_RADIUS=.06

def swept_goal_frame(start,end,approaching_only=False):
    """Earliest swept sphere contact with either goal frame, as (fraction, normal)."""
    hits=[]
    delta=tuple(b-a for a,b in zip(start,end))
    radius=BALL_RADIUS+POST_RADIUS
    for x in (-POST_RADIUS,105+POST_RADIUS):
        if min(start[0],end[0])>x+radius or max(start[0],end[0])<x-radius: continue
        for axis,centre,lo,hi in (
            (2,(x,34-3.66-POST_RADIUS,0),0,2.44+POST_RADIUS),
            (2,(x,34+3.66+POST_RADIUS,0),0,2.44+POST_RADIUS),
            (1,(x,0,2.44+POST_RADIUS),34-3.66-POST_RADIUS,34+3.66+POST_RADIUS),
        ):
            a=tuple(v for k,v in enumerate(start) if k!=axis)
            b=tuple(v for k,v in enumerate(end) if k!=axis)
            c=tuple(v for k,v in enumerate(centre) if k!=axis)
            t=swept_contact(a,b,c,radius)
            candidates=[]
            if t is not None and lo<=start[axis]+t*(end[axis]-start[axis])<=hi:
                candidates.append(t)
            for cap in (lo,hi):
                point=tuple(cap if k==axis else v for k,v in enumerate(centre))
                t=swept_contact(start,end,point,radius)
                if t is not None: candidates.append(t)
            for t in candidates:
                p=tuple(a+t*(b-a) for a,b in zip(start,end))
                nearest=tuple(clamp(p[k],lo,hi) if k==axis else v for k,v in enumerate(centre))
                offset=tuple(a-b for a,b in zip(p,nearest))
                length=math.hypot(*offset)
                if length:
                    normal=tuple(v/length for v in offset)
                    if not approaching_only or sum(d*n for d,n in zip(delta,normal)) < -1e-12:
                        hits.append((t,normal))
    return min(hits,key=lambda hit:hit[0]) if hits else None

def earliest_impact(start,end):
    """First approaching solid contact on the predicted segment.
    Return (fraction, normal, surface), or None. Exact ties favour ground.
    Boundary crossings are compared separately against this fraction.
    """
    ground=swept_ground(start,end)
    frame=swept_goal_frame(start,end,approaching_only=True)
    if ground is not None and (frame is None or ground<=frame[0]):
        return ground,(0,0,1),'ground'
    if frame is not None:
        return frame[0],frame[1],'goal_frame'
    return None

def earliest_boundary(start,end):
    """First whole-ball exit, as (fraction, kind, side); end lines win exact corner ties."""
    if -BALL_RADIUS<end[0]<105+BALL_RADIUS and -BALL_RADIUS<end[1]<68+BALL_RADIUS: return None
    exits=[]
    for axis,plane,direction,side in (
        (0,-BALL_RADIUS,-1,'x_min'), (0,105+BALL_RADIUS,1,'x_max'),
        (1,-BALL_RADIUS,-1,'y_min'), (1,68+BALL_RADIUS,1,'y_max'),
    ):
        fraction=swept_plane(start,end,axis,plane,direction)
        if fraction is not None:
            kind='touchline' if axis else 'goal' if goal_crossing(start,end,int(direction<0)) else 'goal_line'
            exits.append((fraction,kind,side))
    return min(exits,key=lambda exit:exit[0]) if exits else None

@dataclass(frozen=True)
class MovingContact:
    """Opt-in contact zone, moving linearly from trace time zero: a sphere, or
    with an ``axis`` a capsule round the bone from ``centre-axis`` to
    ``centre+axis`` (its joint nearer the trunk), which changes by ``turn`` a second.
    Radius is body-zone radius, not including the ball. No reach or skill model.
    """
    player: str
    centre: tuple
    velocity: tuple
    radius: float
    zone: str = 'body'
    active_until: float = math.inf
    swing_velocity: tuple = (0.,0.,0.)
    active_from: float = 0.
    control_quality: float | None = None
    action: str | None = None
    axis: tuple | None = None
    turn: tuple = (0.,0.,0.)
    swing_turn: tuple = (0.,0.,0.)     # and of that, by its own swing
    taper: float = 0.   # how much thicker than ``radius`` a bone is at its ``axis`` end, and thinner at its other

    def __post_init__(self):
        vectors=(self.centre,self.velocity,self.swing_velocity) if self.axis is None else (self.centre,self.velocity,self.swing_velocity,self.axis,self.turn,self.swing_turn)
        # A sum of three finite floats is finite; any NaN or infinity propagates.
        if not self.player or not isinstance(self.zone,str) or not self.zone or not math.isfinite(self.radius) or self.radius<=0 or not math.isfinite(self.active_from) or not 0<=self.active_from<self.active_until or any(
            not isinstance(v,tuple) or len(v)!=3 or not math.isfinite(v[0]+v[1]+v[2]) for v in vectors):
            raise ValueError("Invalid moving contact zone")
        if self.control_quality is not None and (self.zone.split('_')[-1] not in ('foot','thigh','chest','head','hand') or
                not math.isfinite(self.control_quality) or not 0<=self.control_quality<=1):
            raise ValueError("Invalid deliberate receiving contact")
        if self.action is not None and (self.control_quality is None or CONTACT_ACTION_ZONES.get(self.action)!=self.zone.split('_')[-1]):
            raise ValueError("Invalid contact action")


def along_bone(point,centre,axis,taper=0.):
    """Where on a bone ``point`` is nearest its surface, from -1 to 1 (its ``axis`` end)."""
    x,y,z=axis; dx,dy,dz=point[0]-centre[0],point[1]-centre[1],point[2]-centre[2]; square=x*x+y*y+z*z
    s=(dx*x+dy*y+dz*z)/square
    # A sloping side is met square to it, so nearer the thick end.
    if taper: s+=taper*math.sqrt(max(0.,dx*dx+dy*dy+dz*dz-s*s*square)/(square*(square-taper*taper)))
    return min(1.,max(-1.,s))


def thick(zone,s):
    """A zone's radius at ``s`` along its bone."""
    return zone.radius+s*zone.taper


def part_at(zone,s):
    """The sphere of a capsule at ``s`` along its bone, moving as it does there."""
    return replace(zone,centre=tuple(c+s*a for c,a in zip(zone.centre,zone.axis)),radius=thick(zone,s),taper=0.,
                   velocity=tuple(v+s*t for v,t in zip(zone.velocity,zone.turn)),
                   swing_velocity=tuple(v+s*t for v,t in zip(zone.swing_velocity,zone.swing_turn)),axis=None,turn=(0.,0.,0.),swing_turn=(0.,0.,0.))


def nearest_part(zone,point):
    """The sphere of a zone nearest to ``point``: itself, unless it is a capsule."""
    return zone if zone.axis is None else part_at(zone,along_bone(point,zone.centre,zone.axis,zone.taper))


def room(zone,point):
    """How far ``point`` is from a zone's surface; negative inside it."""
    if zone.axis is None: return math.dist(point,zone.centre)-zone.radius
    s=along_bone(point,zone.centre,zone.axis,zone.taper)
    return math.dist(point,tuple(c+s*a for c,a in zip(zone.centre,zone.axis)))-thick(zone,s)


# Provisional effective collision masses (kg), not anatomical segment masses.
# Foot and head are informed by kick/heading studies; others are sensitivity ranges.
EFFECTIVE_MASS_RANGES={'foot':(1.,5.),'shin':(2.,6.),'thigh':(3.,12.),'head':(8.,12.),
                       'neck':(4.,6.),'hand':(.5,3.),'arm':(1.,5.),'torso':(25.,40.),'chest':(10.,25.)}
CONTACT_ACTION_ZONES={'kick':'foot','foot_control':'foot','sole_control':'foot','ground_receive':'foot','shin_block':'shin','thigh_control':'thigh',
                      'dribble_touch':'foot','tackle_contact':'foot','header':'head','braced_header':'head','hand_save':'hand','arm_block':'arm',
                      'chest_control':'chest','chest_block':'chest','body_block':'torso'}


def effective_mass_range(zone,action=None):
    """Provisional bounds by struck anatomy and optional compatible action.

    A header's measured mass (about 10 kg, Kristensen) exceeds the head's own: the neck
    and trunk are behind it.
    """
    part=zone.split('_')[-1]
    if action is not None and CONTACT_ACTION_ZONES.get(action)!=part:
        raise ValueError('Contact action does not match body zone')
    return EFFECTIVE_MASS_RANGES.get(part)


@dataclass(frozen=True)
class LimbSweep:
    """One explicit foot/hand path: local forward/right/up offsets (m).

    Offsets are relative to the neutral limb pose. Duration limits its sweep;
    max_speed bounds swing relative to body velocity, not world velocity.
    Waypoints are equally timed samples of a curved path; each segment has its own velocity.
    """
    zone: str
    start: tuple
    end: tuple
    duration: float
    max_speed: float
    waypoints: tuple = ()

    def __post_init__(self):
        if self.zone not in ('left_foot','right_foot','left_hand','right_hand') or not isinstance(self.waypoints,tuple) or any(not isinstance(v,tuple) or len(v)!=3 or not all(math.isfinite(x) for x in v) for v in (self.start,*self.waypoints,self.end)) or not all(math.isfinite(v) and v>0 for v in (self.duration,self.max_speed)):
            raise ValueError('Invalid limb sweep')
        points=(self.start,*self.waypoints,self.end)
        if any(math.dist(a,b)>self.max_speed*self.duration/(len(points)-1)+1e-12 for a,b in zip(points,points[1:])):
            raise ValueError('Limb path exceeds swing-speed limit')

    @classmethod
    def curved(cls,zone,start,control,end,duration,max_speed,segments=8):
        """Sample a quadratic swing curve; contact is swept over every segment."""
        if not isinstance(segments,int) or segments<2 or any(not isinstance(v,tuple) or len(v)!=3 or not all(math.isfinite(x) for x in v) for v in (start,control,end)) or not all(math.isfinite(v) and v>0 for v in (duration,max_speed)) or 2*max(math.dist(start,control),math.dist(control,end))>max_speed*duration+1e-12:
            raise ValueError('Invalid curved limb path or speed')
        points=tuple(tuple((1-t)**2*a+2*(1-t)*t*b+t*t*c for a,b,c in zip(start,control,end))
                     for t in (i/segments for i in range(1,segments)))
        return cls(zone,start,end,duration,max_speed,points)


@dataclass(frozen=True)
class FootControl:
    """A timed foot or hand action, not a guaranteed reception.

    Quality is a provisional contact capability (0–1), not a success chance.
    Every sweep begins and ends in the neutral pose so activation cannot teleport a limb.
    """
    sweep: LimbSweep
    ready_at: float
    quality: float
    action: str = 'foot_control'
    second: LimbSweep | None = None
    lean: tuple = (0.,0.)
    crouch: float = 0.

    def __post_init__(self):
        if (CONTACT_ACTION_ZONES.get(self.action)!=self.sweep.zone.split('_')[-1] or self.sweep.start!=(0,0,0)
                or self.sweep.end!=(0,0,0) or not math.isfinite(self.ready_at)
                or not math.isfinite(self.quality) or not 0<=self.quality<=1):
            raise ValueError("Invalid receiving action")
        if self.second is not None and (self.action!='hand_save' or self.second.zone==self.sweep.zone or not self.second.zone.endswith('_hand') or self.second.duration!=self.sweep.duration or self.second.start!=(0,0,0) or self.second.end!=(0,0,0) or len(self.second.waypoints)!=len(self.sweep.waypoints)):
            raise ValueError("Invalid paired hand sweep")
        if len(self.lean)!=2 or not all(math.isfinite(x) for x in self.lean) or math.hypot(*self.lean)>=math.pi/2 or not 0<=self.crouch<=.45 or (self.action not in ('hand_save','tackle_contact') and (any(self.lean) or self.crouch)):
            raise ValueError("Invalid keeper stance")

    @property
    def end_at(self):
        return self.ready_at+self.sweep.duration


@dataclass(frozen=True)
class BodyControl:
    """Timed lean of the upper body or one leg, around the hip.

    The triangular angle cue returns to the neutral pose. It is a provisional
    kinematic model, not a separate collider or a guaranteed reception.
    """
    zone: str
    ready_at: float
    duration: float
    quality: float
    lean: tuple

    def __post_init__(self):
        if (self.zone not in ('chest','head','left_thigh','right_thigh') or
                not all(math.isfinite(v) for v in (self.ready_at,self.duration,self.quality,*self.lean))
                or len(self.lean)!=2 or not 0<self.duration or not 0<=self.quality<=1
                or math.hypot(*self.lean)>=math.pi/2):
            raise ValueError("Invalid body receiving action")

    @property
    def end_at(self):
        return self.ready_at+self.duration

    def sample(self,time):
        fraction=clamp((time-self.ready_at)/self.duration,0,1)
        return tuple(v*(1-abs(2*fraction-1)) for v in self.lean)


def foot_anchor(origin,facing,side,height=1.8):
    """Hip joint and maximum leg reach shared by foot actions and retention."""
    _,right,_=body_frame(facing)
    lateral=(-1 if side=='left' else 1)*.095*height
    x,y,z=origin
    return (x+lateral*right[0],y+lateral*right[1],z+.55*height),.55*height


def limb_anchor(zones, origin, facing, zone, height=1.8):
    side,part=zone.split('_')
    return foot_anchor(origin,facing,side,height) if part=='foot' else (
        next(z.centre for z in zones if z.zone==side+'_arm'),.40*height)


def standing_contact_zones(player, origin, velocity, facing, height=1.8,*,limb=None,leg_lean=None,crouch=0.,bounded=True):
    """Approximate upright body as moving spheres; origin is the sole midpoint.

    Facing is in radians or a BodyPose; geometry scales with height (metres). The nominal
    proportions are anthropometric approximations, not fitted collision radii.
    Callers can supply individual MovingContact zones for other limb poses.
    An optional LimbSweep replaces only the named endpoint for its duration;
    callers must refresh that endpoint at the next segment, not trace it forever.
    It must stay within reach unless ``bounded`` is off, for a connected body,
    whose own joints limit it.
    Supply jump displacement and vertical velocity in origin/velocity.
    Hands/arms exist for every player; legality is a separate decision.
    """
    pose=facing if isinstance(facing,BodyPose) else None
    if pose is not None: facing=pose.facing
    if len(origin)!=3 or not all(math.isfinite(x) for x in (*origin,facing,height)) or height<=0:
        raise ValueError("Invalid body pose")
    forward,right,_=body_frame(facing)
    # (zone, forward offset, lateral offset, vertical offset, radius), in stature units.
    layout=[('head',0,0,.94,.06)]
    for sign,side in ((1,'left'),(-1,'right')):
        layout.extend((f'{side}_{zone}',forward,sign*lateral,z,radius) for zone,forward,lateral,z,radius in (
            ('foot',-.02,.095,.04,.04),('foot',.05,.095,.04,.04),
            ('shin',0,.095,.13,.048),('shin',0,.095,.24,.048),
            ('thigh',0,.095,.34,.065),('thigh',0,.095,.45,.065),
            ('arm',0,.135,.77,.045),('arm',0,.16,.66,.04),('arm',0,.16,.59,.037),
            ('hand',0,.16,.51,.04)))
        layout.extend((zone,0,sign*.045,z,radius) for zone,z,radius in (
            ('torso',.55,.085),('torso',.65,.085),('chest',.76,.09)))
    x,y,z=origin
    # Existing layout uses positive-left offsets; right is positive in the body frame.
    def rotate(lean, predicate, lateral=0.):
        angle=math.hypot(*lean)
        if not angle:
            return
        a,b=lean[0]/angle,-lean[1]/angle
        c,s=math.cos(angle),math.sin(angle)
        for i,(zone,u,v,w,r) in enumerate(layout):
            if predicate(zone):
                along=u*a+(v-lateral)*b
                delta=along*(c-1)+(w-.55)*s
                layout[i]=(zone,u+a*delta,v+b*delta,max(r,.55+(w-.55)*c-along*s) if zone.endswith('_foot') else .55+(w-.55)*c-along*s,r)
    if pose is not None:
        rotate(pose.lean,lambda zone:zone in ('head','torso','chest') or zone.endswith(('_arm','_hand')))
    if leg_lean is not None:
        side,lean=leg_lean
        rotate(lean,lambda zone:zone.startswith(side+'_') and zone.endswith(('_foot','_shin','_thigh')),
               .095 if side=='left' else -.095)
    if crouch:
        layout=[(zone,u,v,w-min(1,max(0,(w-.04)/.51))*crouch/height,r) for zone,u,v,w,r in layout]
    # A body lowered below standing bends its knees: the feet stay on the turf.
    zones=tuple(MovingContact(player,(x+height*(u*forward[0]-v*right[0]),y+height*(u*forward[1]-v*right[1]),
                                      max(height*r,z+height*w) if zone.endswith('_foot') else z+height*w),
                               velocity,height*r,zone) for zone,u,v,w,r in layout)
    if limb is None: return zones
    # Replace the existing endpoint spheres; do not add an invisible reach collider.
    anchor,reach=limb_anchor(zones,origin,facing,limb.zone,height)
    def world(offset):
        return (offset[0]*forward[0]+offset[1]*right[0],offset[0]*forward[1]+offset[1]*right[1],offset[2])
    points=tuple(map(world,(limb.start,*limb.waypoints,limb.end)))
    dt=limb.duration/(len(points)-1)
    out=[]
    for zone in zones:
        if zone.zone==limb.zone:
            for i,(start,end) in enumerate(zip(points,points[1:])):
                t0,t1=i*dt,(i+1)*dt
                a=tuple(p+d for p,d in zip(zone.centre,start))
                b=tuple(p+d for p,d in zip(zone.centre,end))
                if bounded and (max(math.dist(a,anchor),math.dist(b,anchor))>reach+1e-12 or min(a[2]+velocity[2]*t0,b[2]+velocity[2]*t1)<zone.radius-1e-12):
                    raise ValueError('Limb outside reach or below pitch')
                swing=tuple((b-a)/dt for a,b in zip(start,end))
                centre=tuple(p-s*t0 for p,s in zip(a,swing))
                out.append(MovingContact(player,centre,tuple(v+s for v,s in zip(velocity,swing)),zone.radius,zone.zone,t1,swing,t0))
        else: out.append(zone)
    return tuple(out)


def bone_contact(start,end,elapsed,dt,lo,hi,bone):
    """(time, sphere it meets) at which a ball first touches a moving capsule, or None.

    It steps on by the gap that is left over the fastest it can close, so it
    never steps past the first touch."""
    flight=tuple((b-a)/dt for a,b in zip(start,end))
    fastest=math.dist(flight,bone.velocity)+math.hypot(*bone.turn)
    t=lo
    for _ in range(200):
        point=tuple(a+v*(t-elapsed) for a,v in zip(start,flight))
        centre=tuple(c+v*t for c,v in zip(bone.centre,bone.velocity))
        axis=tuple(a+v*t for a,v in zip(bone.axis,bone.turn))
        s=along_bone(point,centre,axis,bone.taper)
        left=math.dist(point,tuple(c+s*a for c,a in zip(centre,axis)))-BALL_RADIUS-thick(bone,s)
        if left<1e-10: return t,part_at(bone,s)
        if not fastest: return None
        t+=left/fastest
        if t>hi: return None
    return None     # grazing past


def earliest_player_contact(start,end,elapsed,dt,players,*,cull=True):
    """Sweep in the player's moving reference frame, returning first approaching contact."""
    first=None
    for player in players:
        lo=max(elapsed,player.active_from)
        hi=min(elapsed+dt,player.active_until)
        if hi<=lo: continue
        lower,upper=(lo-elapsed)/dt,(hi-elapsed)/dt
        a=tuple(p+(q-p)*lower-c-v*lo for p,q,c,v in zip(start,end,player.centre,player.velocity))
        b=tuple(p+(q-p)*upper-c-v*hi for p,q,c,v in zip(start,end,player.centre,player.velocity))
        radius=BALL_RADIUS+player.radius
        if player.axis is not None:
            far=radius+abs(player.taper)+max(math.hypot(*(a+v*t for a,v in zip(player.axis,player.turn))) for t in (lo,hi))
            if cull and any(min(x,y)>far or max(x,y)<-far for x,y in zip(a,b)): continue
            hit=bone_contact(start,end,elapsed,dt,lo,hi,player)
            if hit is None: continue
            at,player=hit
            offset=tuple(p+(q-p)*(at-elapsed)/dt-c-v*at for p,q,c,v in zip(start,end,player.centre,player.velocity))
            length=math.hypot(*offset)
            if not length or sum(((q-p)/dt-v)*n for p,q,v,n in zip(start,end,player.velocity,offset))>=0: continue
            if first is None or (at-elapsed)/dt<first[0]: first=((at-elapsed)/dt,player,tuple(n/length for n in offset))
            continue
        # A relative swept segment entirely outside any slab cannot hit the sphere.
        if cull and any(min(x,y)>radius or max(x,y)<-radius for x,y in zip(a,b)):
            continue
        fraction=swept_contact(a,b,(0,0,0),radius)
        if fraction is None: continue
        offset=tuple(x+fraction*(y-x) for x,y in zip(a,b))
        length=math.hypot(*offset)
        if not length or sum((y-x)*n for x,y,n in zip(a,b,offset))>=0: continue
        fraction=lower+fraction*(upper-lower)
        if first is None or fraction<first[0]:
            first=(fraction,player,tuple(n/length for n in offset))
    return first


def step_ball_with_events(state, phase=0, target=None, landing=False, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, players=(), properties=None):
    """Return (state, chronological events). Stop at a boundary, target or requested landing.

    Event time is in seconds; terminal positions are interpolated within the tick.
    Ties favour solid impacts, then boundaries/targets, then player contact.
    A boundary state must not be stepped again before the restart.
    """
    events=[]
    return step_ball_with_contacts(state,phase,events,target,landing,surface,atmosphere,players,properties),events

def step_ball_with_contacts(state, phase=0, events=None, target=None, landing=False, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, players=(), properties=None, *, segments=None):
    """Authoritative fixed tick: sweep, resolve impulse, advance remaining time.

    Impact time is interpolated along the swept segment. Providing an
    event list also enables terminal pitch boundaries, target crossings and landings.
    Moving player contacts terminate at contact so the caller can resolve control or rebound.
    """
    position,velocity,spin=state.position,state.velocity,state.spin
    tick=state.ticks+1 if state.tick_fraction==1 else state.ticks
    remaining=PHYSICS_DT if state.tick_fraction==1 else PHYSICS_DT*(1-state.tick_fraction)
    for _ in range(8):
        end_spin=spin
        if position[2]<=BALL_RADIUS and abs(velocity[2])<1e-6:
            velocity=velocity[:2]+(0.,)
        if position[2]<=BALL_RADIUS and velocity[2]<0:
            # Do not let the legacy rolling branch swallow a downward impact.
            end,end_velocity=position,velocity
            hit=(0.,(0,0,1),'ground')
        else:
            if position[2]<=BALL_RADIUS and velocity[2]==0:
                end,end_velocity,end_spin=ground_motion(position,velocity,spin,remaining,surface,
                    tick*PHYSICS_DT-remaining,atmosphere,properties)
            else:
                end,end_velocity=advance_ball(position,velocity,spin,remaining,
                    tick*PHYSICS_DT-remaining,phase,atmosphere,properties)
            hit=earliest_impact(position,end)
            # A tiny launch can rise and land inside the same tick. The chord
            # alone would report a false ground impact at the launch instant.
            if position[2]==BALL_RADIUS and velocity[2]>0 and end[2]<=BALL_RADIUS:
                fraction=clamp(2*velocity[2]/(velocity[2]-end_velocity[2]),0,1)
                frame=swept_goal_frame(position,end,approaching_only=True)
                hit=(fraction,(0,0,1),'ground') if frame is None or fraction<=frame[0] else (frame[0],frame[1],'goal_frame')
        terminal=earliest_boundary(position,end) if events is not None else None
        if target is not None and events is not None:
            ux,uy,plane=target
            end_projection=ux*end[0]+uy*end[1]
            if end_projection>=plane:
                fraction=swept_plane((ux*position[0]+uy*position[1],),(end_projection,),0,plane,1)
                if fraction is not None and (terminal is None or fraction<terminal[0]):
                    terminal=(fraction,'target',None)
        candidates=players(position,end) if callable(players) else players
        player_hit=earliest_player_contact(position,end,tick*PHYSICS_DT-remaining,remaining,candidates) if events is not None and candidates else None
        if player_hit is not None and (terminal is None or player_hit[0]<terminal[0]):
            terminal=(player_hit[0],'player_contact',None)
        if segments is not None:
            fraction = min(1., hit[0] if hit else 1., terminal[0] if terminal else 1.)
            start_time = tick*PHYSICS_DT-remaining
            segments.append((start_time, start_time+remaining*fraction, position,
                             tuple(a+fraction*(b-a) for a,b in zip(position,end))))
        if terminal is not None and (hit is None or terminal[0]<hit[0]):
            fraction,kind,side=terminal
            position=tuple(a+fraction*(b-a) for a,b in zip(position,end))
            # The chord of a hop that starts and lands within this tick can
            # dip below the pitch (error <= g*dt^2/8); the ball cannot.
            if position[2]<BALL_RADIUS: position=position[:2]+(BALL_RADIUS,)
            velocity=tuple(a+fraction*(b-a) for a,b in zip(velocity,end_velocity))
            spin=tuple(a+fraction*(b-a) for a,b in zip(spin,end_spin))
            events.append(dict(kind=kind,side=side,position=position,
                               time=tick*PHYSICS_DT-remaining*(1-fraction)))
            if kind=='player_contact':
                _,player,normal=player_hit
                events[-1].update(player=player.player,zone=player.zone,normal=normal,surface_velocity=player.velocity,
                                  swing_velocity=player.swing_velocity,body_velocity=tuple(v-s for v,s in zip(player.velocity,player.swing_velocity)),
                                  body_mass_range=(effective_mass_range(player.zone) or EFFECTIVE_MASS_RANGES['torso'] if player.zone=='body' else effective_mass_range(player.zone)))
                if player.control_quality is not None:
                    part=player.zone.split('_')[-1]
                    events[-1].update(action=player.action or ('header' if part=='head' else part+'_control'),control_quality=player.control_quality)
            return BallState(position,velocity,spin,tick,clamp(1-remaining*(1-fraction)/PHYSICS_DT,0,1))
        if hit is None:
            return BallState(end,end_velocity,end_spin,tick)
        fraction,normal,contact_surface=hit
        position=tuple(a+fraction*(b-a) for a,b in zip(position,end))
        velocity=tuple(a+fraction*(b-a) for a,b in zip(velocity,end_velocity))
        spin=tuple(a+fraction*(b-a) for a,b in zip(spin,end_spin))
        if contact_surface=='ground':
            restitution=surface.rebound(abs(velocity[2]))
            position=position[:2]+(BALL_RADIUS,)
        else:
            # A post or bar, taken as the rigid wall of WALL_REBOUND.
            restitution=restitution_at(-sum(v*n for v,n in zip(velocity,normal)),WALL_REBOUND)
        if properties is not None:
            restitution*=properties.rebound_ratio(atmosphere)
        velocity,spin=contact_impulse(velocity,spin,normal,restitution=restitution,friction=surface.grip if contact_surface=='ground' else .2)
        if contact_surface=='ground' and restitution==0.:
            velocity=velocity[:2]+(0.,)
        remaining*=1-fraction
        if events is not None:
            events.append(dict(kind=contact_surface,position=position,
                               time=tick*PHYSICS_DT-remaining))
        if remaining<=1e-12 or landing and contact_surface=='ground':
            return BallState(position,velocity,spin,tick,1.0 if remaining<=1e-12 else clamp(1-remaining/PHYSICS_DT,0,1))
    raise RuntimeError("Too many ball contacts in one physics tick")


def goal_crossing(start,end,team):
    # The entire ball must cross the goal line and fit between posts and bar.
    plane=105+BALL_RADIUS if team==0 else -BALL_RADIUS
    t=swept_plane(start,end,0,plane,1 if team==0 else -1)
    if t is None: return False
    y=start[1]+t*(end[1]-start[1])
    z=start[2]+t*(end[2]-start[2])
    return abs(y-34)<=3.66-BALL_RADIUS and BALL_RADIUS<=z<=2.44-BALL_RADIUS

def predict_trajectory(state, steps, *, phase=0, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, properties=None, segments=None):
    """Yield future states and events using live physics, without speculative player contacts.

    Steps count physics ticks (including any unfinished initial tick).
    Times remain on the original ball clock. Stop at rest or a terminal boundary.
    Optional segments collect (start time, end time, start XYZ, end XYZ) for
    continuous swept queries, split at every physical impact.
    """
    if type(steps) is not int or steps < 0:
        raise ValueError("Prediction steps must be a non-negative integer")
    for _ in range(steps):
        if (state.position[2] <= BALL_RADIUS and not any(state.velocity)
                and (not surface.sliding or not surface.friction or not any(state.spin[:2]))):
            break
        events = []
        state = step_ball_with_contacts(state, phase, events, surface=surface,
                                        atmosphere=atmosphere, properties=properties, segments=segments)
        yield state, events
        if any(event['kind'] not in ('ground', 'goal_frame') for event in events):
            break


@dataclass(frozen=True)
class BallPath:
    initial: BallState
    final: BallState
    segments: tuple
    events: tuple

    @property
    def end_time(self):
        return self.segments[-1][1] if self.segments else self.final.elapsed

    def position_at(self, time):
        if not self.initial.elapsed <= time <= self.end_time:
            raise ValueError('Time outside forecast')
        if time >= self.final.elapsed:
            return self.final.position
        for start,end,a,b in self.segments:
            if start <= time <= end and end > start:
                f=(time-start)/(end-start)
                return tuple(x+f*(y-x) for x,y in zip(a,b))
        return self.initial.position


def forecast_ball(state, steps, **options):
    segments,events=[],[]
    initial=state
    for state, impacts in predict_trajectory(state,steps,segments=segments,**options):
        events.extend(impacts)
    end=(initial.ticks+steps)*PHYSICS_DT
    if state.elapsed<end and state.position[2]<=BALL_RADIUS and not any(state.velocity) and not any(state.spin[:2]) and not any(e['kind'] not in ('ground','goal_frame') for e in events):
        segments.append((state.elapsed,end,state.position,state.position))
    return BallPath(initial,state,tuple(segments),tuple(events))


@dataclass(frozen=True)
class Interception:
    time: float
    ball_position: tuple
    player_state: tuple
    facing: float
    body_part: str
    contact_point: tuple
    jump: object = None


def find_interception(player, state, facing, active, pending, path, horizon, *,
                      height=1.8, jump=None, limb=None, **limits):
    """Earliest swept contact for one supplied movement/jump plan, not optimal pursuit.
    Reaction timing belongs to the supplied intents. No live state is mutated.
    """
    from movement import _movement_samples
    start=path.initial.elapsed
    end=min(horizon,path.end_time)
    if end<=start:
        return None
    samples=iter(_movement_samples(state,facing,active,pending,start,end,**limits))
    previous=next(samples)
    index=0
    for current in samples:
        t0,p0,f0,_=previous
        t1,p1,f1,_=current
        z0,v0=jump.sample(t0) if jump else (0.,0.)
        z1,v1=jump.sample(t1) if jump else (0.,0.)
        def zones(p,z,v,f,at):
            origin=(*p[:2],z)
            velocity=(*p[2:],v)
            neutral=standing_contact_zones(player,origin,velocity,f,height)
            if limb is None: return neutral
            elapsed=min(limb.duration,max(0.,at-start))
            swept=standing_contact_zones(player,origin,velocity,f,height,limb=limb)
            endpoints=[zone for zone in swept if zone.zone==limb.zone and zone.active_from<=elapsed and (elapsed<zone.active_until or elapsed==limb.duration==zone.active_until)]
            if not endpoints: return neutral
            from dataclasses import replace
            iterator=iter(endpoints)
            return tuple(replace(zone,centre=tuple(c+s*elapsed for c,s in zip(endpoint.centre,endpoint.swing_velocity)))
                         if zone.zone==limb.zone and (endpoint:=next(iterator,None)) is not None else zone
                         for zone in neutral)
        zones0=zones(p0,z0,v0,f0,t0)
        zones1=zones(p1,z1,v1,f1,t1)
        best=None
        while index<len(path.segments):
            s,e,a,b=path.segments[index]
            if s>=t1: break
            lo,hi=max(s,t0),min(e,t1)
            if hi>lo:
                def lerp(a,b,f):
                    return tuple(x+f*(y-x) for x,y in zip(a,b))
                ba,bb=lerp(a,b,(lo-s)/(e-s)),lerp(a,b,(hi-s)/(e-s))
                for u,v in zip(zones0,zones1):
                    ca,cb=lerp(u.centre,v.centre,(lo-t0)/(t1-t0)),lerp(u.centre,v.centre,(hi-t0)/(t1-t0))
                    fraction=swept_contact(tuple(x-y for x,y in zip(ba,ca)),tuple(x-y for x,y in zip(bb,cb)),(0,0,0),BALL_RADIUS+u.radius)
                    if fraction is None: continue
                    at=lo+fraction*(hi-lo)
                    if best is not None and at>=best.time: continue
                    bp,centre=lerp(ba,bb,fraction),lerp(ca,cb,fraction)
                    distance=math.dist(bp,centre)
                    point=lerp(bp,centre,min(1.,BALL_RADIUS/distance)) if distance else bp
                    f=(at-t0)/(t1-t0)
                    angle=math.atan2(math.sin(f1-f0),math.cos(f1-f0))
                    best=Interception(at,bp,lerp(p0,p1,f),f0+f*angle,u.zone,point,jump)
            if e>t1: break
            index+=1
        if best is not None: return best
        previous=current
    return None


def trace_pass(state, direction, distance, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, properties=None):
    """Follow a pass to its target plane, a whole-ball exit or a stopped ball."""
    ux,uy=direction
    target=(ux,uy,ux*state.position[0]+uy*state.position[1]+distance)
    if distance<=0: return state,None
    state,event,_=trace_shot(state,target,surface=surface,atmosphere=atmosphere,properties=properties)
    return state,event

def aim_speed(distance, direction, elevation, height, spin, atmosphere, properties):
    """Bounded nominal speed for a descending delivery, before execution error.
    Use the flight forces without pitch collisions. The real trace still resolves
    boundaries and contacts. The 60 Hz aiming probe is not the live integrator.
    """
    ux,uy=math.cos(direction),math.sin(direction)
    ce,se=math.cos(elevation),math.sin(elevation)
    dt=1/60
    def descending_range(speed):
        position=(0.,0.,BALL_RADIUS)
        velocity=(speed*ce*ux,speed*ce*uy,speed*se)
        for tick in range(8*60):
            end,velocity=advance_ball(position,velocity,spin,dt,tick*dt,atmosphere=atmosphere,properties=properties)
            if position[2]>=height>end[2]:
                fraction=(position[2]-height)/(position[2]-end[2])
                return sum((a+fraction*(b-a))*u for a,b,u in zip(position,end,(ux,uy)))
            if end[2]<=BALL_RADIUS:
                break
            position=end
        return 0.

    low,high=0.,35.
    if descending_range(high)<distance:
        return high
    for _ in range(12):
        speed=(low+high)/2
        if descending_range(speed)<distance: low=speed
        else: high=speed
    return (low+high)/2


def flight_at(distance, speed, elevation, side=0., top=0., rise=0., direction=0., atmosphere=DEFAULT_ATMOSPHERE, properties=None):
    """(sideways, height) of a ball struck along ``direction`` when it is
    ``distance`` out, on the 60 Hz aiming probe; None if it never is."""
    # The wind as it blows seen along the strike.
    c,s=math.cos(direction),math.sin(direction)
    atmosphere=replace(atmosphere,**{k:(w[0]*c+w[1]*s,w[1]*c-w[0]*s,w[2]) for k,w in (('wind',atmosphere.wind),('gust',atmosphere.gust))}) if atmosphere!=DEFAULT_ATMOSPHERE else atmosphere
    position=(0.,0.,rise); velocity=(speed*math.cos(elevation),0.,speed*math.sin(elevation)); dt=1/60
    for tick in range(8*60):
        # Aimed as an unhindered flight, so the turf does not catch it.
        end,velocity=advance_ball((*position[:2],position[2]+100.),velocity,(0.,top,side),dt,tick*dt,atmosphere=atmosphere,properties=properties)
        end=(*end[:2],end[2]-100.)
        if end[0]>=distance:
            f=(distance-position[0])/(end[0]-position[0])
            return tuple(a+f*(b-a) for a,b in zip(position[1:],end[1:]))
        if velocity[0]<=0: return None
        position=end
    return None


def launch_clearance(origin, displacement, lofted, atmosphere=DEFAULT_ATMOSPHERE, properties=None):
    """Provisional launch from a legacy intended displacement, not a measured kick."""
    dx,dy=displacement
    distance=math.hypot(dx,dy)
    state=BallState((*origin,BALL_RADIUS))
    if not distance: return state
    ux,uy=dx/distance,dy/distance
    if not lofted:
        # Provisional driven clearance: retain 8 m/s at the intended contest plane.
        speed=ground_launch_speed(distance,8.,DEFAULT_SURFACE)
        return BallState(state.position,(speed*ux,speed*uy,0))
    elevation=math.radians(30)
    speed=aim_speed(distance,math.atan2(dy,dx),elevation,BALL_RADIUS,(0.,0.,0.),atmosphere,properties)
    horizontal=speed*math.cos(elevation)
    state=BallState(state.position,(horizontal*ux,horizontal*uy,speed*math.sin(elevation)))
    return state


def trace_clearance(origin, displacement, lofted, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, properties=None, *, initial=None):
    state=initial if initial is not None else launch_clearance(origin,displacement,lofted,atmosphere,properties)
    distance=math.hypot(*displacement)
    if not distance: return state,None
    if not lofted:
        return trace_pass(state,tuple(v/distance for v in displacement),distance,surface,atmosphere,properties)
    state,event,_=trace_shot(state,landing=True,surface=surface,atmosphere=atmosphere,properties=properties)
    return state,event

def delivery_height(kind, distance, elevation):
    """Aimed arrival height at the target. A pass to a receiver lands at them, dropping
    through foot, thigh and chest height; a cross arrives at a descending, playable
    height (short ones have less room to rise)."""
    if kind in ('chipped','switch'): return BALL_RADIUS
    return min(1.6,BALL_RADIUS+.5*distance*math.tan(elevation))

def launch_delivery(origin, target, kind, skill, pressure, rng, team, atmosphere=DEFAULT_ATMOSPHERE, properties=None, max_speed=math.inf):
    """One delivery strike for ground passes, chipped passes and crosses."""
    dx,dy=(b-a for a,b in zip(origin,target))
    distance=math.hypot(dx,dy)
    direction=math.atan2(dy,dx)
    skill=clamp(skill,0,1); pressure=clamp(pressure,0,1)
    angle=direction+rng.gauss(0,.025+.10*(1-skill)+.06*pressure)
    elevation={'lofted_cross':30,'early_cross':25,'whipped_cross':22,'driven_cross':5,'chipped':30,'switch':25}.get(kind,0)
    aerial=kind in ('lofted_cross','early_cross','whipped_cross','chipped','switch')
    spin=(0.,0.,math.copysign(18,-dy*(1 if team==0 else -1))) if kind=='whipped_cross' else (0.,0.,0.)
    if elevation:
        e=math.radians(elevation)
        height=delivery_height(kind,distance,e) if aerial else BALL_RADIUS
        speed=aim_speed(distance,direction,e,height,spin,atmosphere,properties)
        if any(spin):
            # Struck off line by what it bends, with the pace for that longer way.
            ahead,turn=distance,0.
            for _ in range(3):
                bend=(flight_at(ahead,speed,e,spin[2],0.,BALL_RADIUS,direction-turn,atmosphere,properties) or (0.,0.))[0]
                ahead=math.sqrt(max(0.,distance**2-bend**2)); turn=math.atan2(bend,ahead)
                speed=aim_speed(ahead,direction-turn,e,height,spin,atmosphere,properties)
            angle-=turn
    else:
        e=0.
        speed=ground_launch_speed(distance,8.,DEFAULT_SURFACE)
    speed=min(max_speed,speed*max(.5,1+rng.gauss(0,.035+.09*(1-skill)+.05*pressure)))
    horizontal=speed*math.cos(e)
    initial=BallState((*origin,BALL_RADIUS),(horizontal*math.cos(angle),horizontal*math.sin(angle),speed*math.sin(e)),spin)
    return initial,speed


def trace_cross(origin, target, kind, skill, pressure, rng, team, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, properties=None, *, launch=None):
    """Legacy reception-plane trace uses exactly the same delivery launch."""
    initial,speed=launch if launch is not None else launch_delivery(origin,target,kind,skill,pressure,rng,team,atmosphere,properties)
    dx,dy=(b-a for a,b in zip(origin,target))
    distance=math.hypot(dx,dy)
    direction=math.atan2(dy,dx)
    aerial=kind in ('lofted_cross','early_cross','whipped_cross')
    ux,uy=math.cos(direction),math.sin(direction)
    state,terminal=trace_pass(initial,(ux,uy),distance,surface,atmosphere,properties)
    x,y,z=state.position
    lateral=-(x-origin[0])*uy+(y-origin[1])*ux
    reachable=(terminal is not None and terminal['kind']=='target' and
               abs(lateral)<=(1.6 if aerial else 1.2) and
               (.6<=z<=2.6 if aerial else z<=1.5))
    elapsed=state.elapsed
    execution=dict(launch_speed_ms=round(speed,2),arrival_speed_ms=round(math.hypot(*state.velocity),2),
                   flight_seconds=round(elapsed,2),lateral_error_m=round(lateral,2),
                   reachable=reachable,end_xyz=list(state.position),arrival_velocity=list(state.velocity),terminal=terminal)
    return state,execution

def launch_shot(origin, team, kind, power, technique, placement, composure, balance, pressure, rng, foot=1, incoming=(0,0,0)):
    """Aim at the goal before applying strike execution error. Coefficients provisional."""
    sign=1 if team==0 else -1
    goal_x=105 if team==0 else 0
    aim_y=34+sign*rng.choice((-1,1))*rng.uniform(.4,3.2)
    aim_z=rng.uniform(.25,2.1)
    if kind in ('tap_in','backheel','driven','half_volley'): aim_z=rng.uniform(.15,.65)
    if kind in ('chip','panenka','dipping'): aim_z=rng.uniform(1.3,2.1)
    dx,dy=goal_x-origin[0],aim_y-origin[1]
    distance=max(.2,math.hypot(dx,dy))
    speed=STRIKES[kind][0]*striking_speed(power)
    # First approximation to drag-adjusted flight time and required elevation,
    # then corrected by the flight itself, with the strike's nominal spin.
    duration=math.expm1(AIR_DRAG*min(distance,80))/(AIR_DRAG*speed)
    elevation=math.degrees(math.atan2(aim_z-origin[2]+.5*GRAVITY*duration**2,distance))
    direction=math.atan2(dy,dx)
    turn=0.
    _,_,side,top=STRIKES[kind]
    for correct in (True,True,True,False):
        if kind in ('chip','panenka'): elevation=max(elevation,30)
        elevation=clamp(elevation,-35,55)
        reached=flight_at(distance,speed,math.radians(elevation),2*math.pi*foot*side,2*math.pi*top,origin[2])
        if reached is None: break
        turn=math.atan2(reached[0],distance)
        if correct: elevation+=math.degrees(math.atan2(aim_z-reached[1],distance))
    direction-=turn
    velocity,spin=strike_velocity(kind,direction,power,technique,rng,foot,placement,composure,balance,pressure,incoming,elevation)
    return BallState(origin,velocity,spin),(goal_x,aim_y,aim_z)


def trace_shot(state, target=None, landing=False, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, players=(), properties=None):
    """Trace moving ball to a target, moving player contact or boundary, retaining solid contacts."""
    contacts=[]
    while state.elapsed<30 and (state.position[2]>BALL_RADIUS or math.hypot(*state.velocity)>0):
        state,events=step_ball_with_events(state,target=target,landing=landing,surface=surface,atmosphere=atmosphere,players=players,properties=properties)
        for event in events:
            if event['kind'] not in ('ground','goal_frame'):
                return state,event,contacts
            contacts.append(event)
            if landing and event['kind']=='ground': return state,event,contacts
    return state,None,contacts


def keeper_contact(state, team, start_y, reflexes, diving, handling, positioning, rng):
    """Provisional keeper reach and contact model at the interception plane.

    Team is the shooter. The keeper has finite reaction time and movement range.
    A touch is not a guaranteed save: the deflected ball can still cross the line.
    """
    t=state.elapsed
    x,y,z=state.position
    speed=math.hypot(*state.velocity)
    lateral=abs(y-start_y)
    reach=.70+min(2.5,max(0,t-(.35-.002*reflexes))*(2+diving/40))
    vertical=1.1+min(1.7,max(0,t-.12)*(1.2+diving/60))
    if lateral>reach or z>vertical: return None,state
    stretch=max(lateral/reach,z/vertical)
    control=clamp((handling+positioning)/200-.012*speed-.002*math.hypot(*state.spin)-.32*stretch,.03,.85)
    if rng.random()<control:
        kind='collected' if z<.5 and speed<14 else 'caught'
        return kind,BallState(state.position,ticks=state.ticks,tick_fraction=state.tick_fraction)
    side=math.copysign(1,y-start_y or state.velocity[1] or 1)
    sign=1 if team==0 else -1
    kind=rng.choices(('parried_safe','parried_danger','fumble','fingertip','punch','foot_save','body_block'),
        (3*handling/100,2,1-control,3*stretch if z>.7 else 0,2 if z>1.5 else 0,2 if z<.65 else 0,2 if lateral<.65 else 0))[0]
    nx,ny,nz,e,f={
        'parried_safe':(-.65,.76,.10,.55,.3), 'parried_danger':(-.98,.12,.08,.42,.3),
        'fumble':(-1,0,0,.08,.65), 'fingertip':(-.28,.65,.71,.40,.12),
        'punch':(-.80,.25,.54,.75,.2), 'foot_save':(-.88,.38,.28,.65,.25),
        'body_block':(-1,0,0,.32,.4),
    }[kind]
    length=math.hypot(nx,ny,nz)
    normal=(sign*nx/length,side*ny/length,nz/length)
    velocity,spin=contact_impulse(state.velocity,state.spin,normal,restitution=e,friction=f)
    if velocity==state.velocity and spin==state.spin: return None,state
    return kind,BallState(state.position,velocity,spin,state.ticks,state.tick_fraction)


def shot_shadow(initial, aim, team, rng, keeper=None, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, properties=None):
    """Compare unopposed flight and a separate keeper-only trajectory, never live scoring."""
    target=None
    if keeper:
        sign=1 if team==0 else -1
        goal=105 if team==0 else 0
        plane=goal-sign*min(1.5,max(.05,sign*(goal-initial.position[0])/2))
        if sign*(plane-initial.position[0])>0: target=(sign,0,sign*plane)
    state,terminal,contacts=trace_shot(initial,target,surface=surface,atmosphere=atmosphere,properties=properties)
    save=None
    if terminal and terminal['kind']=='target':
        contact=state
        state,terminal,after=trace_shot(state,surface=surface,atmosphere=atmosphere,properties=properties)
        contacts+=after
        kind,rebound=keeper_contact(contact,team,*keeper,rng)
        if kind:
            result,event,hits=(rebound,None,[]) if kind in ('caught','collected') else trace_shot(rebound,surface=surface,atmosphere=atmosphere,properties=properties)
            save=dict(kind=kind,contact_xyz=contact.position,arrival_velocity=contact.velocity,
                      arrival_spin=contact.spin,outgoing_velocity=rebound.velocity,outgoing_spin=rebound.spin,
                      end_xyz=result.position,terminal=event,contacts=hits,
                      restart=boundary_restart(event,1-team) if event else None)
    def outcome(event):
        if event is None: return 'stopped'
        if event['kind']=='goal_line': return 'over' if event['position'][2]>2.44-BALL_RADIUS else 'wide'
        return event['kind']
    return dict(aim=aim,launch_xyz=initial.position,launch_velocity=initial.velocity,launch_spin=initial.spin,
                launch_speed_ms=math.hypot(*initial.velocity),end_xyz=state.position,terminal=terminal,
                outcome=outcome(terminal),keeper_outcome=outcome(save['terminal'] if save else terminal),contacts=contacts,keeper=save)


def boundary_restart(event, last_touch, direct_goal=True):
    """Resolve the restart using the actual exit side and last touching team."""
    if event['kind']=='touchline': return 'throw_in',1-last_touch
    defending=int(event['side']=='x_max')
    if event['kind']=='goal' and direct_goal: return 'kick_off',defending
    if event['kind'] in ('goal_line','goal'):
        return ('corner',1-defending) if last_touch==defending else ('goal_kick',defending)
    raise ValueError("Not a terminal boundary event")

