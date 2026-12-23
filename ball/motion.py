"""The ball's state and stepping it through time with its contacts."""
import math
from dataclasses import dataclass
from utils import GRAVITY, clamp
from .air import BALL_RADIUS, DEFAULT_ATMOSPHERE, PHYSICS_DT, WALL_REBOUND, air_drag, air_lift, restitution_at
from .ground import DEFAULT_SURFACE, ground_motion
from .contact import EFFECTIVE_MASS_RANGES, bone_contact, contact_impulse, effective_mass_range, swept_contact
from .bounds import earliest_boundary, earliest_impact, swept_goal_frame, swept_plane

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
