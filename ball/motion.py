"""The ball's state and stepping it through time with its contacts (native/ball/motion.cpp)."""
import ctypes
import math
import struct
from dataclasses import dataclass
from native import library
from .air import BALL_RADIUS, DEFAULT_ATMOSPHERE, PHYSICS_DT
from .ground import BALL, DEFAULT_SURFACE, ground_motion, world_row
from .contact import EFFECTIVE_MASS_RANGES, effective_mass_range, part_at
from .bounds import KINDS, SIDES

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

    def step(self, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, properties=None):
        """A tick on, whatever lines it crosses."""
        ball=_row(self)
        if not library().ball_step(ball,world_row(surface,atmosphere,properties),NO_TARGET,False,False,True,None,0): raise RuntimeError(TOO_MANY)
        return _state(ball)

TOO_MANY="Too many ball contacts in one physics tick"
PLANE,ZONE,EVENT,SEGMENT=struct.Struct('3d'),struct.Struct('22d'),struct.Struct('11d'),struct.Struct('8d')
NO_TARGET=PLANE.pack(0.,0.,math.nan)
NO_AXIS=(math.nan,)*3


def _row(state): return ctypes.create_string_buffer(BALL.pack(*state.position,*state.velocity,*state.spin,state.ticks,state.tick_fraction),BALL.size)


def _state(row):
    v=BALL.unpack(row); return BallState(v[:3],v[3:6],v[6:9],int(v[9]),v[10])


def zone_rows(zones):
    return b''.join(ZONE.pack(*z.centre,*z.velocity,*z.swing_velocity,*(z.axis or NO_AXIS),*z.turn,*z.swing_turn,z.radius,z.taper,z.active_from,z.active_until) for z in zones)


def _events(zones=()):
    """What the last step, trace or forecast met."""
    first=ctypes.c_void_p(); many=library().ball_events(ctypes.byref(first)); out=[]
    for kind,side,time,x,y,z,which,along,*normal in EVENT.iter_unpack(ctypes.string_at(first,many*EVENT.size) if many else b''):
        kind=KINDS[int(kind)]; event=dict(kind=kind,position=(x,y,z),time=time)
        if kind not in ('ground','goal_frame'): event['side']=SIDES[int(side)]
        if kind=='player_contact':
            zone=zones[int(which)]; part=zone.zone.split('_')[-1]
            if zone.axis is not None: zone=part_at(zone,along)
            event.update(player=zone.player,zone=zone.zone,normal=tuple(normal),surface_velocity=zone.velocity,swing_velocity=zone.swing_velocity,
                         body_velocity=tuple(v-s for v,s in zip(zone.velocity,zone.swing_velocity)),
                         body_mass_range=effective_mass_range(zone.zone) or (EFFECTIVE_MASS_RANGES['torso'] if zone.zone=='body' else None))
            if zone.control_quality is not None:
                event.update(action=zone.action or ('header' if part=='head' else part+'_control'),control_quality=zone.control_quality)
        out.append(event)
    return out


def advance_ball(position,velocity,spin,dt,flight_time=0,atmosphere=DEFAULT_ATMOSPHERE,properties=None):
    """Advance motion without resolving airborne impacts."""
    if position[2]<=BALL_RADIUS and velocity[2]<=0:
        return ground_motion(position,velocity,spin,dt,DEFAULT_SURFACE,flight_time,atmosphere,properties)[:2]
    ball=ctypes.create_string_buffer(BALL.pack(*position,*velocity,*spin,0.,1.),BALL.size)
    library().ball_fly(ball,world_row(None,atmosphere,properties),ctypes.c_double(dt),ctypes.c_double(flight_time))
    v=BALL.unpack(ball); return v[:3],v[3:6]


def earliest_player_contact(start,end,elapsed,dt,players,*,cull=True):
    """First approaching contact, each player's part in its own moving frame, as (fraction, sphere it meets, normal)."""
    out=(ctypes.c_double*6)(); players=tuple(players)
    library().ball_first_meeting((ctypes.c_double*6)(*start,*end),ctypes.c_double(elapsed),ctypes.c_double(dt),zone_rows(players),len(players),cull,out)
    fraction,which,along,*normal=out
    if which<0: return None
    zone=players[int(which)]
    return fraction,zone if zone.axis is None else part_at(zone,along),tuple(normal)


def step_ball_with_events(state, target=None, landing=False, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, players=(), properties=None, *, cull=True):
    """Return (state, chronological events). Stop at a boundary, target or requested landing.

    Event time is in seconds; terminal positions are interpolated within the tick.
    Ties favour solid impacts, then boundaries/targets, then player contact.
    A boundary state must not be stepped again before the restart.
    Moving player contacts end the step so the caller can resolve control or rebound.
    """
    ball=_row(state)
    if not library().ball_step(ball,world_row(surface,atmosphere,properties),NO_TARGET if target is None else PLANE.pack(*target),landing,True,cull,zone_rows(players),len(players)): raise RuntimeError(TOO_MANY)
    return _state(ball),_events(players)


@dataclass(frozen=True)
class BallPath:
    initial: BallState
    final: BallState
    rows: bytes         # its segments, a row of numbers each (SEGMENT)
    events: tuple

    @property
    def segments(self):
        """(start time, end time, start XYZ, end XYZ), split at every physical impact."""
        return tuple((v[0],v[1],v[2:5],v[5:]) for v in SEGMENT.iter_unpack(self.rows))

    @property
    def end_time(self):
        return SEGMENT.unpack_from(self.rows,len(self.rows)-SEGMENT.size)[1] if self.rows else self.final.elapsed

    def position_at(self, time):
        if not self.initial.elapsed <= time <= self.end_time:
            raise ValueError('Time outside forecast')
        out=(ctypes.c_double*3)(); library().ball_at(_row(self.initial),_row(self.final),self.rows,len(self.rows)//SEGMENT.size,ctypes.c_double(PHYSICS_DT),ctypes.c_double(time),out)
        return tuple(out)


def forecast_ball(state, steps, *, surface=DEFAULT_SURFACE, atmosphere=DEFAULT_ATMOSPHERE, properties=None):
    """Its path on live physics, without speculative player contacts.

    Steps count physics ticks (including any unfinished initial tick).
    Times remain on the original ball clock. It ends at rest or a terminal boundary.
    """
    if type(steps) is not int or steps < 0:
        raise ValueError("Prediction steps must be a non-negative integer")
    ball=_row(state); first=ctypes.c_void_p(); many=library().ball_forecast(ball,world_row(surface,atmosphere,properties),steps,ctypes.byref(first))
    if many<0: raise RuntimeError(TOO_MANY)
    return BallPath(state,_state(ball),ctypes.string_at(first,many*SEGMENT.size) if many else b'',tuple(_events()))
