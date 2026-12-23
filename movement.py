import ctypes
import math
import os
import platform
import random
import struct
import subprocess
import sys
import tempfile
import zlib
from dataclasses import dataclass
from pathlib import Path
from utils import GRAVITY, clamp, mean, replace

GATHERS = 3.  # m/s^2 a walker slows by to wait for the step it jumps off (estimate; walkers stop in about half a second)
TICK = 1/240+1e-9  # s; the longest step of the live clock
SPEED_EPSILON = 1e-9  # m/s; less than 5e-12 m per 240 Hz tick

def coverage(position, defensive_depth, eff, press, instructions, transition, k,z,attacking,team):
    pos,base_x,depth=position(k,team,"attack" if attacking else "defend"); side=base_x/.75
    if not attacking: depth=defensive_depth(k,team)
    mobility=(eff(k,'pace')+eff(k,'work_rate'))/200
    x=side*.75+clamp(z-side*.75,-1,1)*mobility*(.25 if attacking else .18+.22*press[team])
    y=clamp(depth+(.12 if attacking else -.12)*mobility,0,1)
    instruction=instructions[team]
    if instruction and instruction[0]==k:
        problem,zone=instruction[1:]
        if not attacking and problem!="limited_attack": x+=.20*(zone*.75-x); y+=.12*(.35-y)
        if attacking and problem=="limited_attack": y=min(1,y+.08)
    if not attacking:
        x*=.92; y+=.10*(.35-y)
        if transition==team: y+=.06*mobility
    elif transition==team:
        y=min(1,y+.08*mobility)
    target=.75 if attacking else .35
    return math.exp(-1.8*(x-z*.75)**2-2*(y-target)**2)*(.8+.2*eff(k,'off_the_ball' if attacking else 'positioning')/100)

def support_targets(ball, teammates, opponents, offside, intelligence, supporters=3):
    """Coordinated support from live space, in team-relative metres (x attacks, y from centre).

    Candidate points ring the ball; each offers an open lane, free space and a gain
    in positional threat (xT). Football intelligence decides how much a player
    weighs that opportunity against the run it costs. Greedy assignment keeps
    supporters apart, so the shape emerges from space instead of fixed slots.
    """
    from passing import pitch_value
    def lane(target):
        x,y=target[0]-ball[0],target[1]-ball[1]
        length=x*x+y*y
        clearance=5.
        for px,py in opponents:
            t=clamp(((px-ball[0])*x+(py-ball[1])*y)/length,0,1)
            clearance=min(clearance,math.hypot(px-ball[0]-t*x,py-ball[1]-t*y))
        return clearance
    here=pitch_value((ball[0],34+ball[1]),0)
    opportunities=[]
    for radius in (7.,13.,20.):
        for step in range(12):
            angle=step*math.pi/6
            target=(min(clamp(ball[0]+radius*math.cos(angle),3.15,101.85),offside),clamp(ball[1]+radius*math.sin(angle),-32.3,32.3))
            if math.dist(target,ball)<1: continue
            space=min((math.dist(target,o) for o in opponents),default=10.)
            gain=pitch_value((target[0],34+target[1]),0)-here
            opportunities.append((target,lane(target),min(space,10.),gain))
    if not opportunities: return {}
    scale=max(abs(o[3]) for o in opportunities) or 1.
    targets={}
    while len(targets)<min(supporters,len(teammates)):
        best=None
        for k,position in teammates.items():
            if k in targets: continue
            for target,clearance,space,gain in opportunities:
                spacing=min((math.dist(target,v) for v in targets.values()),default=10.)
                if spacing<6: continue
                # Opportunity in [0,3]: open lane, free space, threat gain relative to the options.
                value=clearance/5+space/10+gain/scale
                score=intelligence[k]*value-math.dist(position,target)/10
                if best is None or score>best[0]: best=(score,k,target)
        if best is None: break
        targets[best[1]]=best[2]
    return targets


def pressure_reach(ball, defensive_width, defensive_depth, eff, k,team):
    x=ball[0]/105 if team==0 else 1-ball[0]/105
    y=(ball[1]-34)/34*(1 if team==0 else -1)
    wide=defensive_width(k,team)
    distance=math.hypot(105*(defensive_depth(k,team)-x),34*(wide-y))
    return math.exp(-distance/(12+(.5*eff(k,'pace')+.5*eff(k,'acceleration'))/5))

def step_player(x,y,vx,vy,tx,ty,pace,acceleration,agility,dt):
    top=3+7*pace/99
    accel=1+5*acceleration/99
    brake=accel*(1+agility/99)
    return step_player_si(x,y,vx,vy,tx,ty,top,accel,brake,dt)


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


def turf_grip(point,grip,turf):
    """How hard the turf at ``point`` holds a boot, over its load: ``grip`` on
    the whole, on a pitch (how uneven, which) ``turf``."""
    uneven,pitch=turf
    if not uneven: return grip
    total=0.
    for size in PATCHES:
        x,y=(p/size for p in point); i,j=math.floor(x),math.floor(y)
        u,v=((3-2*f)*f*f for f in (x-i,y-j))
        a,b,c,d=(zlib.crc32(b'%d,%d,%d,%d'%(pitch,size*10,i+n,j+m))/2**32 for m in (0,1) for n in (0,1))
        total+=(a+(b-a)*u)*(1-v)+(c+(d-c)*u)*v
    # The two together have a mean of 1 and vary by .3035.
    return grip*(1+uneven*(total-1)/.3035)


@dataclass(frozen=True)
class PlayerIntent:
    """A chosen target/heading based on a cue, with nonnegative response delay.

    Cue times may precede ball release. Predictions can be wrong; the caller
    supplies the observed target, never a guaranteed future ball position.
    """
    target: tuple
    facing: float
    observed_at: float
    delay: float
    expected_at: float | None = None
    # Velocity to pass through the target with; None means stop there.
    arrival: tuple | None = None
    # A point the player keeps an eye on (the ball, an attacker). With one,
    # the body chooses its heading as it moves (travel_facing): it watches
    # while backpedalling or shuffling, turns to run over a longer recovery,
    # and faces the point again once there. ``facing`` is then unused.
    watch: tuple | None = None

    def __post_init__(self):
        if not isinstance(self.target,tuple) or len(self.target)!=2 or not all(math.isfinite(v) for v in (*self.target,self.facing,self.observed_at,self.delay,self.ready_at)) or self.delay<0:
            raise ValueError('Invalid player intent')
        if self.expected_at is not None and (not math.isfinite(self.expected_at) or self.expected_at<self.observed_at):
            raise ValueError('Invalid predicted arrival time')
        if self.watch is not None and (not isinstance(self.watch,tuple) or len(self.watch)!=2 or not all(math.isfinite(v) for v in self.watch)):
            raise ValueError('Invalid watch point')
        if self.arrival is not None and (not isinstance(self.arrival,tuple) or len(self.arrival)!=2 or not all(math.isfinite(v) for v in self.arrival)):
            raise ValueError('Invalid arrival velocity')

    @property
    def ready_at(self):
        return self.observed_at+self.delay


def turning_rate(speed,top,turn_rate=None,turn_slow=None,**_):
    """Individual body rotation slows with speed; balance reduces the penalty."""
    return (yaw_rate_limit(speed) if turn_rate is None else
            turn_rate/(1+turn_slow*min(1.,speed/top)**1.35) if turn_slow is not None else turn_rate)


def step_reacting_player(state,facing,active,pending,time,dt,*,top,accel,brake,turn_rate,side_speed,back_speed,lateral_accel=None,falloff=None,turn_slow=None,brake_taper=None,load=None,coast=0.):
    """Continue the current intent until a new one is ready; split at that time.

    Returns (movement state, facing, active intent). Passive collisions are
    independent of this command delay. The caller can replace pending cues.
    """
    if not math.isfinite(time+dt) or dt<=0 or active.ready_at>time+1e-12:
        raise ValueError('Invalid reaction step or active intent')
    if pending is not None and pending.observed_at<active.observed_at:
        raise ValueError('Stale pending intent')
    waiting=dt if pending is None else clamp(pending.ready_at-time,0,dt)
    for duration,intent in ((waiting,active),(dt-waiting,pending)):
        if duration>0:
            speed=math.hypot(*state[2:])
            state=step_player_si(*state,*intent.target,top,accel,brake,duration,
                                 facing=facing,side_speed=side_speed,back_speed=back_speed,lateral_accel=lateral_accel,falloff=falloff,brake_taper=brake_taper,load=load,coast=coast,
                                 arrival=intent.arrival,
                                 remaining=None if intent.expected_at is None else intent.expected_at-(time+dt-duration if intent is pending else time))
            rate=turning_rate(speed,top,turn_rate,turn_slow)
            heading=intent.facing if intent.watch is None else travel_facing(
                state[:2],state[2:],facing,intent.target,intent.watch,top=top,accel=accel,
                side_speed=side_speed,back_speed=back_speed,turn_rate=rate)
            facing=step_facing(facing,heading,rate,duration)
    if pending is not None and pending.ready_at<=time+dt:
        active=pending
    return state,facing,active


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
# ahead of the middle the turf holds it back), of stature (estimates; the last
# from Neymar rolling to a stop over 8 m in 3.5 s against Serbia, 2018).
LOG,ON_SIDE,HOLDS_BACK=.1,.04,.02
# Going down fast (from the first of these to the second, m/s) it turns a
# shoulder under and curls up, knees to chest, to roll the speed off as sliding
# tackles' victims do, as soon as its limbs can (s), and opens as it slows.
ROLLS,CURLS=(2.,5.),.3
# A hit this fast begins to hurt and one this fast hurts most (m/s); it is still
# felt this long after (s), and keeps a player down up to this long (estimates).
HURTFUL,HURTS,ACHES=(3.,9.),1.5,2.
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
# Coming down at a sprint anyone means to go round about this often, helping
# the roll on where it falls short, which takes the speed off gently (Dai et al. 2020, Puddle & Maulder 2013; estimate).
GOES_WITH=1.
ACTS,ACT_SPIN,ACT_PUSH=2.5,6.,70.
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
        """Seconds a slide takes to get up: off the folded leg and a hand, its
        hips come up slower than a jump's (estimate)."""
        return .7 if self.lead else .35

    @property
    def settled_at(self):
        """When a fallen body lies flat: its trunk goes down after its hips."""
        return self.landing_at+(self.landing_at-self.launched_at)/2 if self.fall else self.landing_at

    @property
    def rising_at(self): return self.ready_at-self.get_up

    def up(self,time,start=0.,end=1.):
        """How far (0-1) a fallen body is through that part of getting up."""
        return ease(clamp(((time-self.rising_at)/self.get_up-start)/(end-start),0.,1.))

    def hips(self,time):
        """1 while a fallen body's hips are down, 0 once it stands: off its
        front they come up before its trunk, off its back after it."""
        back=(1-self.front)/2
        return 1-self.up(time,.3*back,.75+.25*back)

    def loose(self,time):
        """How far its legs have left the turf it stood on to lie as they fall."""
        down=self.settled_at-self.landing_at
        return ease(clamp((time-self.landing_at+down/2)/(1.5*down),0.,1.))*(1-self.up(time,0.,.45))

    def saves(self,time,late=0.):
        """How far (0-1) an arm is on its way to the turf to break the fall."""
        return ease(clamp((time-self.alert-late)/(ARM_SAVE*self.slow),0.,1.))*(1-self.up(time,.35,.8))

    def laid_out(self,time):
        """How far a body going down has left its stride: 1 on the ground."""
        return self.angle(time)/(math.pi/2) if self.fall or self.lead else 0.

    def angle(self,time):
        if self.fall:
            down=(time-self.launched_at)/(self.landing_at-self.launched_at)
            over=TOPPLED*max(0.,down)**2 if down<1 else math.pi/2-(math.pi/2-TOPPLED)*max(0.,1-(down-1)*2)**2
            back=(1-self.front)/2
            return over*(1-self.up(time,.25*(1-back),1-.5*back))-back*BOW*self.up(time,.2,.6)*(1-self.up(time,.6,1.))
        flight=min(max(0.,time-self.launched_at),self.landing_at-self.launched_at)
        rise=min(self.recovery,self.rising) if self.ground_decel else self.recovery
        return min(math.pi/2,flight*self.rotation_rate)*clamp((self.ready_at-time)/rise,0.,1.)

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

def ease(x): return x*x*(3-2*x)


def target_facing(position,target,ball_position,fallback):
    x,y=ball_position if ball_position is not None else target
    dx,dy=x-position[0],y-position[1]
    return math.atan2(dy,dx) if math.hypot(dx,dy)>SPEED_EPSILON else fallback


# Speed and acceleration by direction relative to facing, as shares of the
# forward values. Backward sprint: about 70% of forward speed (Arata: 5.1
# against 7.3 m/s; collegiate footballers 29% slower backward, J Sports Sci
# 2021), and backward acceleration about half of forward (handball players
# 1.41-1.65 s for 5 m backward against 1.07-1.17 s forward, Frontiers 2023;
# time from rest goes as 1/sqrt(a)). Sideways shuffle: .5 of top speed
# reproduces college basketball 5-5 shuffle times (3.6-3.9 s), an estimate.
SIDE_SPEED_SHARE=.5
BACK_SPEED_SHARE=.7
BACK_ACCEL_SHARE=.5


def direction_shares(facing,direction):
    """(forward, lateral) components of a unit direction in the body frame."""
    f,r,_=body_frame(facing)
    return direction[0]*f[0]+direction[1]*f[1],direction[0]*r[0]+direction[1]*r[1]


def _cover_time(distance,cap,accel,start=0.,brake=None):
    """Time to cover a distance speeding up from ``start`` to ``cap``, and with ``brake`` to pull up there."""
    start=min(max(0.,start),cap)
    if brake:
        peak=min(cap,math.sqrt((2*accel*brake*max(0.,distance)+brake*start*start)/(accel+brake)))
        if peak<start: return start/brake       # he pulls up past it
        return (peak-start)/accel+peak/brake+max(0.,distance-(peak*peak-start*start)/(2*accel)-peak*peak/(2*brake))/cap
    ramp=(cap*cap-start*start)/(2*accel)
    if distance<=ramp:
        return (math.sqrt(start*start+2*accel*distance)-start)/accel
    return (cap-start)/accel+(distance-ramp)/cap


# A player keeps watching the play (backpedalling or shuffling) while that
# costs at most this much time against turning to run (an estimate).
MONITOR_MARGIN=.3


def travel_facing(position,velocity,facing,target,watch,*,top,accel,side_speed,back_speed,turn_rate=None,**_):
    """Heading for moving to ``target`` while watching ``watch``.

    Keeping the watch heading moves the body backwards or sideways, slower
    and with less acceleration; turning the hips costs turning time but then
    runs forwards. The player keeps watching unless turning to run is
    faster by more than MONITOR_MARGIN: short drops are backpedalled, long
    recoveries run. With nothing to watch the player faces the run.
    """
    dx,dy=target[0]-position[0],target[1]-position[1]
    distance=math.hypot(dx,dy)
    look=None
    if watch is not None:
        wx,wy=watch[0]-position[0],watch[1]-position[1]
        if math.hypot(wx,wy)>SPEED_EPSILON: look=math.atan2(wy,wx)
    if distance<=SPEED_EPSILON:
        return look if look is not None else facing
    run=math.atan2(dy,dx)
    if look is None:
        return run
    speed=math.hypot(*velocity)
    rate=yaw_rate_limit(speed) if turn_rate is None else turn_rate
    along=(velocity[0]*dx+velocity[1]*dy)/distance
    unit=(dx/distance,dy/distance)
    ahead,across=direction_shares(look,unit)
    cap=min(top,1/math.hypot(ahead/(top if ahead>=0 else back_speed),across/side_speed))
    gain=accel/math.hypot(ahead/(1. if ahead>=0 else BACK_ACCEL_SHARE),across)
    watching=abs(math.remainder(look-facing,math.tau))/rate+_cover_time(distance,cap,gain,along)
    running=abs(math.remainder(run-facing,math.tau))/rate+_cover_time(distance,top,accel,along)
    return look if watching<=running+MONITOR_MARGIN else run


def _tapered_speed(room,passing,brake,taper,top,dt):
    """End-of-tick speed v that still arrives under the tapered braking law.

    Solves D(v) + v*dt/2 = room, where D is the distance to brake from v to the
    arrival speed when capacity is brake*(1-taper*(v/top)^2).
    """
    sq=top*top
    start=1-taper*min(1.,passing*passing/sq)
    scale=2*taper*brake/sq
    def excess(v):
        return math.log(start/(1-taper*v*v/sq))/scale+v*dt/2-room
    if excess(0.)>=0: return 0.
    # The continuous solution is an upper bound; the function is convex, so
    # Newton steps come down to the root without passing it.
    v=min(top,math.sqrt(max(0.,sq/taper*(1-start*math.exp(-scale*room)))))
    for _ in range(6):
        error=excess(v)
        if error<=0: break
        v=max(0.,v-error/(v/(brake*(1-taper*v*v/sq))+dt/2))
    return v


def step_player_si(x,y,vx,vy,tx,ty,top,accel,brake,dt,*,facing=None,side_speed=None,back_speed=None,lateral_accel=None,falloff=None,brake_taper=None,arrival=None,remaining=None,load=None,coast=0.):
    """Move towards a target using metres, seconds and explicit physical limits.

    Braking can be stronger than acceleration; turning still costs lateral
    acceleration. Direct reversals brake to rest before accelerating again,
    using separate braking and acceleration rates to model a planted cut.
    Optional body-relative speed limits constrain the desired velocity, not
    existing momentum. Facing need not match the movement direction.
    Optional individual limits: forward acceleration falls off as
    accel*(1-(v/top)**falloff) and direction changes use lateral_accel;
    without them the original constant-acceleration law applies.
    With brake_taper k, brake is the peak deceleration at low speed and capacity
    falls as brake*(1-k*(v/top)**2); approach speeds use the same law.
    ``load`` is how hard the feet press on the ground, in body weights: the
    push they can give goes with it, none at all in the air. The limits are
    what a stride averages (one body weight), and what the player plans on,
    allowing for the ``coast`` seconds a step may spend in the air first.
    """
    # Averaged strides (no ``load``) keep the original law: turning at walking
    # pace they overshoot the way they turn to by up to a tick's acceleration.
    live=load is not None
    if not live: load=1.
    if not math.isfinite(x+y+vx+vy+tx+ty+top+accel+brake+dt) or top<=0 or accel<=0 or brake<=0 or dt<=0:
        raise ValueError('Invalid movement state or limits')
    if math.hypot(vx,vy)<SPEED_EPSILON: vx=vy=0.
    dx,dy=tx-x,ty-y
    distance=math.hypot(dx,dy)
    def braking(v):
        return brake if brake_taper is None else brake*(1-brake_taper*min(1.,v/top)**2)
    # A target is passed through with ``arrival`` velocity (default: at rest),
    # so the braking profile ends at that speed instead of always at zero.
    passing=math.hypot(*arrival) if arrival is not None else 0.
    if passing and dx*arrival[0]+dy*arrival[1]<=passing*passing*dt:
        # At or past the target: continue with the intended arrival velocity.
        dx,dy=arrival[0]*dt,arrival[1]*dt
        distance=math.hypot(dx,dy)
        speed=min(top,passing)
    else:
        # The braking profile the tick itself keeps: this tick's travel on
        # its average velocity, (v0 + v1)/2*dt, plus the braking distance
        # from its end speed v1 to the arrival speed fills the distance. The
        # continuous sqrt(arrival^2 + 2*brake*distance) lags a tick behind it
        # and carries a stopping player past the target.
        closing=max(0.,(vx*dx+vy*dy)/distance) if distance else 0.
        room=distance-closing*(dt/2+coast)
        if brake_taper is None:
            rest=room+passing*passing/(2*brake)
            reach=brake*(math.sqrt(dt*dt/4+2*rest/brake)-dt/2) if rest>0 else 0.
        else:
            reach=_tapered_speed(room,passing,brake,brake_taper,top,dt)
        speed=min(top,reach,distance/dt if not passing else math.inf)
        if remaining is not None and remaining>dt:
            # Arrive when expected, not early: the uniform-acceleration speed
            # that covers the distance in the remaining time and ends at the
            # arrival speed ((v + arrival)/2 = distance / remaining).
            speed=min(speed,max(0.,2*distance/remaining-passing))
    if facing is not None or side_speed is not None or back_speed is not None:
        if facing is None or side_speed is None or back_speed is None or not math.isfinite(facing+side_speed+back_speed) or not (0<side_speed<=top and 0<back_speed<=top):
            raise ValueError('Invalid directional speed limits')
        if distance:
            f,r,_=body_frame(facing)
            forward=(dx*f[0]+dy*f[1])/distance
            lateral=(dx*r[0]+dy*r[1])/distance
            speed=min(speed,1/math.hypot(forward/(top if forward>=0 else back_speed),lateral/side_speed))
            # Speeding up backwards is weaker than forwards (BACK_ACCEL_SHARE).
            accel=accel/math.hypot(forward/(1. if forward>=0 else BACK_ACCEL_SHARE),lateral)
    if load<=0:
        # In the air nothing pushes the body: it keeps its velocity.
        return step_coasting(x,y,vx,vy,dt)
    ux,uy=(dx/distance*speed,dy/distance*speed) if distance else (0,0)
    dvx,dvy=ux-vx,uy-vy
    current=math.hypot(vx,vy)
    if current:
        along=(vx*dvx+vy*dvy)/current
        lateral=(vx*dvy-vy*dvx)/current
        if along < -current and abs(lateral)<=SPEED_EPSILON and current/(load*braking(current))<dt:
            stop=current/(load*braking(current))
            return step_player_si(clamp(x+vx*stop/2,0,105),clamp(y+vy*stop/2,0,68),0.,0.,tx,ty,top,accel,brake,dt-stop,facing=facing,side_speed=side_speed,back_speed=back_speed,lateral_accel=lateral_accel,falloff=falloff,brake_taper=brake_taper,arrival=arrival,remaining=None if remaining is None else remaining-stop,load=load if live else None,coast=coast)
        if along>0 and falloff is not None:
            # Propulsive force falls as speed approaches the player's maximum.
            gain=load*accel*max(0.,1-(current/top)**falloff)*dt
            if along>gain:
                if live:
                    # It turns only as far as the way it means to go.
                    turn=lateral*(current+gain)/(current+along)
                    dvx+=(turn-lateral)*-vy/current; dvy+=(turn-lateral)*vx/current; lateral=turn
                dvx-=(along-gain)*vx/current; dvy-=(along-gain)*vy/current; along=gain
        # Tapered capacity rises as the player slows: take it at the tick's
        # mid speed, so the tick keeps the braking profile it planned on.
        limit=min(load*braking(max(0.,current-load*braking(current)*dt/2)),current/dt) if along<0 else load*accel
        required=math.hypot(along/limit if along else 0.,lateral/(load*(lateral_accel or accel)))
    else:
        required=math.hypot(dvx,dvy)/(load*accel)
    fraction=min(1,dt/required) if required else 0
    nvx,nvy=vx+dvx*fraction,vy+dvy*fraction
    return step_coasting(x,y,vx,vy,dt,nvx,nvy)


def step_coasting(x,y,vx,vy,dt,nvx=None,nvy=None):
    """Move for a tick from one velocity to another (default: unchanged)."""
    if nvx is None: nvx,nvy=vx,vy
    if math.hypot(nvx,nvy)<SPEED_EPSILON: nvx=nvy=0.
    nx=clamp(x+(vx+nvx)*dt/2,0,105)
    ny=clamp(y+(vy+nvy)*dt/2,0,68)
    if nx==0 and nvx<0 or nx==105 and nvx>0: nvx=0.
    if ny==0 and nvy<0 or ny==68 and nvy>0: nvy=0.
    return nx,ny,nvx,nvy


def resolve_player_normal_contact(first, second, normal, first_mass, second_mass):
    """Apply an inelastic impulse along the normal from second to first."""
    length=math.hypot(*normal)
    if not length:
        return first,second
    normal=tuple(x/length for x in normal)
    closing=sum((b-a)*n for a,b,n in zip(first.state[2:],second.state[2:],normal))
    if closing<=0:
        return first,second
    impulse=closing/(1/first_mass+1/second_mass)
    first_velocity=tuple(v+n*(impulse/first_mass) for v,n in zip(first.state[2:],normal))
    second_velocity=tuple(v+n*(-impulse/second_mass) for v,n in zip(second.state[2:],normal))
    return (replace(first,state=(*first.position,*first_velocity)),
            replace(second,state=(*second.position,*second_velocity)))


def _load_c():
    """movement_step.c, the steps below in C, built on first use; None without a C compiler."""
    try:
        source=Path(__file__).with_name('movement_step.c')
        built=source.parent/'__pycache__'/f'movement_step-{zlib.crc32(source.read_bytes()):08x}-{sys.platform}-{platform.machine()}.so'
        if not built.exists():
            built.parent.mkdir(exist_ok=True)
            with tempfile.TemporaryDirectory(dir=built.parent) as made:
                # No fused or rewritten sums: they would round differently from Python.
                subprocess.run([os.environ.get('CC','cc'),'-O2','-ffp-contract=off','-fno-builtin','-shared','-fPIC',
                                str(source),'-o',f'{made}/step','-lm'],check=True,capture_output=True)
                os.replace(f'{made}/step',built)
        run=ctypes.CDLL(str(built)).movement_run
    except (OSError,subprocess.CalledProcessError):
        return None
    run.argtypes=ctypes.c_char_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_char_p
    return run


_C=_load_c()
_IN,_ROW=struct.Struct('40d'),struct.Struct('7d')


def _step_in_c(state,facing,active,pending,time,arrival,dt,steps,last,*,top,accel,brake,turn_rate,side_speed,back_speed,lateral_accel=None,falloff=None,turn_slow=None,brake_taper=None,load=None,coast=0.):
    """The steps from ``time`` to ``arrival`` as rows (time, state, facing, whether the
    pending intent is on), or None for Python to run them: C refuses what Python would."""
    none=math.nan
    def numbers(intent):
        return (*intent.target,intent.facing,intent.ready_at,intent.observed_at,none if intent.expected_at is None else intent.expected_at,
                *(intent.arrival or (none,none)),*(intent.watch or (none,none)))
    now=numbers(active)
    given=_IN.pack(*state,facing,time,arrival,dt,*now,*(now if pending is None else numbers(pending)),
                   top,accel,brake,*(none if v is None else v for v in (turn_rate,side_speed,back_speed,lateral_accel,falloff,turn_slow,brake_taper,load)),coast)
    out=ctypes.create_string_buffer(56*(1 if last else steps))
    rows=_C(given,pending is not None,2 if active is pending else active==pending,steps,not last,out)
    return None if rows<0 else _ROW.iter_unpack(out.raw[:56*rows])


def _movement_samples(state,facing,active,pending,time,arrival,*,dt=1/240,last=False,**limits):
    """Forecast one proposed intent on the live movement model, not an optimal reach envelope.

    Absolute times share the ball clock. Return position, velocity, heading and
    active intent at arrival without changing the input or restarting reaction.
    ``last`` asks only for the start and the arrival.
    """
    if not all(math.isfinite(v) for v in (time,arrival,dt)) or dt<=0 or arrival<time:
        raise ValueError('Invalid movement prediction interval')
    first=math.floor(time/dt)
    steps=math.ceil(arrival/dt)-first
    if steps>10000:
        raise ValueError('Movement prediction exceeds step budget')
    yield time,state,facing,active
    run=_step_in_c(state,facing,active,pending,time,arrival,dt,steps,last,**limits) if _C and steps>0 else None
    if run is not None:
        for end,x,y,vx,vy,facing,changed in run: yield end,(x,y,vx,vy),facing,pending if changed else active
        return
    for i in range(steps):
        start=max(time,(first+i)*dt)
        end=min(arrival,(first+i+1)*dt)
        if end>start:
            try:
                state,facing,active=step_reacting_player(state,facing,active,pending,start,end-start,**limits)
            except ValueError as exc:
                raise ValueError(f'time={start:.9f}s tick={math.floor(start*240)} state={state!r}: {exc}') from exc
            if active == pending: pending=None
            yield end,state,facing,active


def predict_player_movement(state,facing,active,pending,time,arrival,*,dt=1/240,**limits):
    """Return the executable pose at an absolute time, without changing live state."""
    for _,state,facing,active in _movement_samples(state,facing,active,pending,time,arrival,dt=dt,last=True,**limits):
        pass
    return state,facing,active


def player_arrival_time(state,facing,active,pending,time,horizon,target,radius,*,dt=1/240,**limits):
    """First swept horizontal reach of a fixed target, or None by absolute horizon.

    Caller supplies the existing reaction intent (including any new deflection delay).
    This is a centre-radius screening test, not a full limb/pose contact test.
    Interpolate within the live movement step; no requirement to stop at contact.
    """
    if not math.isfinite(radius) or radius<0 or len(target)!=2 or not all(math.isfinite(v) for v in target):
        raise ValueError('Invalid reach target')
    previous=None
    for at,pose,_,_ in _movement_samples(state,facing,active,pending,time,horizon,dt=dt,**limits):
        dx,dy=pose[0]-target[0],pose[1]-target[1]
        if previous is None:
            if math.hypot(dx,dy)<=radius:
                return at
        else:
            before,x,y=previous
            vx,vy=dx-x,dy-y
            a=vx*vx+vy*vy
            b=x*vx+y*vy
            c=x*x+y*y-radius*radius
            discriminant=b*b-a*c
            if a and discriminant>=0:
                fraction=(-b-math.sqrt(discriminant))/a
                if 0<=fraction<=1:
                    return before+(at-before)*fraction
        previous=at,dx,dy
    return None


# The hardest horizontal push against a fixed body, m/s^2 at no strength and
# what full strength adds: footballers reach 10.1+-1.6 N/kg, recreational
# players, put at 40, 6.2 (isometric horizontal push test, PMC9331346).
BRACE=(1.8,11.)
# The share of it a player means to give for longer than a moment; feet set
# for more would be further back than the legs reach (estimate).
EFFORT=.3
# And with its arms, feet apart: young men push 233 N so (Halim et al. 2022).
ARM_EFFORT=.5
STRENGTH=BALANCE=.75    # the norm's share of the strength and balance scales
# The furthest lean young adults recover from in one step; more steps add
# about a degree (Cyr & Smeesters 2009). Balance scales what a player manages.
RECOVERY_LEAN=dict(front=math.radians(30.9),side=math.radians(22.),back=math.radians(16.4))
# (Estimate; footballers do better than untrained adults. Reactions and agility
# account for the rest of the spread: PhysicalPlayer.latency, step_slowness.)
BALANCE_RANGE=(.875,1.275)
# Holding a body on the leg it lands on takes strength as well as balance
# (weaker legs limit the lean older adults recover from; the split is an
# estimate).
BALANCE_SHARE=.7
CENTRE_OF_MASS=.55      # of stature, standing (Winter)
HIP_HEIGHT=.53
# A standing body topples as a pendulum 1.24 leg lengths long, not as a point at
# its centre of mass (Massen & Kodde 1979, in Hof 2005): the difference is its
# own inertia, stature^2.
OWN_INERTIA=(1.24*HIP_HEIGHT-CENTRE_OF_MASS)*CENTRE_OF_MASS
TRUNK_INERTIA=.037      # trunk, head and arms about the hips, of mass*stature^2 (Winter)
# Balance answers a push with a delay of 200 ms (Hof et al. 2010). Of that,
# 130+-20 ms go by before the feet do anything (young adults' lateral steps,
# PMC7815571): that much of it is its player's own reactions, for those of
# average ones (PhysicalPlayer.reaction).
BALANCE_DELAY,LATENCY,REACTION=.2,.13,.28
# An agile player's rescue steps swing faster: a tenth for 25 points either
# side of the norm (estimate: explosive strength and swing time, r=-.58).
AGILITY,STEP_AGILITY=.75,.4
# A step to save it takes at least 300 ms (Hof et al. 2010).
STEP_TIME=.3
# Hips dropping this fast as the saving step lands, a slipping body falls even
# if balanced: speed over sqrt(g stature) by hip height over stature (69 young
# adults, Yang et al. 2011: all falls and 98% of recoveries told apart).
LIMB_SUPPORT=.25
# Boots on turf hold .97+-.19 of the load on them, and turn against about
# 30 N m at 580 N (27-59 measured, players use 23-36). A standing body's
# inertia about its long axis is about 1.2 kg m^2 (75 kg, 1.8 m).
TRACTION,TURNING_GRIP,TURN_INERTIA=.97,.05,.0049
# No pitch grips the same all over: worn, wet or diseased patches hold less
# (Straw et al. 2020, Veith 2026). How uneven it is (sd over mean), and how far
# across a patch and a boot-sized tuft are, m (estimates; grids of 3-10 m show
# them). Studs let go at their hardest hold (Koerber et al. 2026), and leave
# the friction and shear under the sole (Forrester et al. 2019): .6 of it, and
# a leg pushes its foot along no faster than about 5 m/s (estimates: slipping
# feet reach 1-3 m/s).
UNEVEN,PATCHES,TORN,SLIP_SPEED=.1,(3.,.3),.6,5.
# How far a knock of 1 m/s throws the arms, as a rate (1/s) (estimate).
ARMS_LAG=20.
# A collision seen coming is got ready for from about .3 s before it (Santos
# et al. 2010), by a player of average reactions; the eyes take in about 100
# degrees to each side. Trunks meet about BODY_WIDTH apart.
READY,FIELD_OF_VIEW,BODY_WIDTH=.3,math.radians(100),.5
# Someone last seen or felt there is kept in mind, less and less surely, for as
# long as footballers go between looks round (.44 a second, Jordet et al. 2020).
MEMORY=1/.44
# A touch that has moved it no faster than this, m/s, has not taken its balance
# but tells it who is there (estimate: a light hand for .2 s).
LIGHT_TOUCH=.25


# Going over someone on the ground: how far from its middle it keeps them, how
# far it readily draws its feet up (stature), how high it jumps when that is
# not known (m), and how upset it can be and still try (estimates).
HOP_BERTH,HOP_TUCK,HOP_HEIGHT,HOP_BALANCE=.12,.22,.45,.5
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
# Going round it instead: how far off it means to pass (stature, estimate)
# and the changes of velocity it weighs up, m/s, the least that does first.
SWERVE_BERTH,SWERVES=.16,(1.,2.,3.,4.5)
# The most a player changes its velocity by to be spared a hit, as a share of
# the speed that comes at: the most timid and the bravest (estimates). A
# bigger change than that costs it more than the hit it expects.
DREAD=1.1,.3
MIND=.75        # anticipation, decisions and bravery of an average player (0-1)


def body_mass(height, strength=None):
    """Footballers average 23.4 kg/m^2 (75.8 kg at 1.80 m, Serie A) with a
    spread of about 5%, which stronger players sit at the top of (estimate)."""
    if strength is None: return 75.
    return 23.4*height**2*(1+.2*(min(1.,max(0.,strength/99))-STRENGTH))


# One hand pushes about 250 N and pulls 400 N at most, standing (average men,
# Das & Wang 2004), and grips about 490 N: over their mass times their 6.2
# N/kg of bracing, so that strength, size and tiredness count once.
ARM_PUSH,ARM_PULL,HAND_GRIP=.53,.85,1.05


# Water, litres and hours. A match in the cool sweats 1.0 +- .3 l/h (BJSM 2011;45:A13), and
# one at 43 C 1.6 times one at 21 C, 3% a degree (Mohr et al. 2012). Trained
# players sweat sooner and more (Baker 2017), here by up to a tenth. What kit
# and skin hold, how fast they dry (still air, and per m/s of it) and the area
# rain falls on, m^2, are estimates.
SWEAT,SWEAT_HEAT,KIT_HOLDS,DRIES,DRIES_WIND,RAIN_AREA=1.,.03,.5,.5,.3,.4
PLAYING_SPEED=3.    # m/s: the air a player meets by moving about at match pace


def wetness(wet, hours, work, air, stamina=.75):
    """How wet (0 dry, 1 soaked) a player's kit and skin are after ``hours`` at
    ``work`` (1: match pace, 0: rest) in ``air`` (ball.Atmosphere)."""
    gains=SWEAT*work*max(0.,1+SWEAT_HEAT*(air.temperature_c-15))*(.85+.2*stamina)+air.rain*RAIN_AREA
    loses=DRIES+DRIES_WIND*(math.hypot(*air.wind[:2])+PLAYING_SPEED*work)
    settles=gains/loses
    return min(1.,settles+(wet-settles)*math.exp(-loses/KIT_HOLDS*hours))


@dataclass(frozen=True)
class Reach:
    """What a player means an arm to do to another body: an intention only.

    ``push`` is the share of its strength it pushes with (negative: pulls),
    ``grip`` how hard the hand closes on what it touches. A hand held out
    pushes a little, a shove pushes hard, a hold only grips, a shirt pull
    does both."""
    player: object
    push: float = .3
    grip: float = 0.


@dataclass(frozen=True)
class Hand:
    """Where a reaching arm is and what it has done since it touched."""
    player: object
    zone: int                       # which of the other's trunk spheres it goes for
    goal: tuple                     # (forward, left, up) of its own body, m
    share: float = 0.               # of the way from the arm's own swing to there
    rate: float = 0.
    held: tuple | None = None       # the point it touches, from that sphere, in the other's frame
    force: float = 0.               # N, pushing; negative pulling
    since: float | None = None      # when it touched
    pushed: float = 0.              # N s given so far, pushing and pulling
    pulled: float = 0.
    # How far the arm is folded into a forearm bar, how fast that changes, and
    # where its elbow and wrist are as one, in its own body's frame, m.
    bar: float = 0.
    bar_rate: float = 0.
    folded: tuple | None = None


@dataclass(frozen=True)
class Wrist:
    """How a hand is held on its forearm (body.move_wrist)."""
    bend: tuple = (math.radians(16),0.)     # (back, to the thumb's side), radians
    twist: float = 0.               # of the forearm from thumb up, + palm down
    curl: float = .5                # of the fingers: 0 straight, .5 at rest, 1 a fist
    spread: float = 0.              # of the fingers: 0 side by side, 1 as wide as they go
    tense: float = 0.               # 0 loose, 1 locked
    # Where the hand points in the world and how fast that turns, where its
    # rest is, and where the wrist was and how fast it went, a tick ago.
    way: tuple | None = None
    rate: tuple = (0.,0.,0.)
    rest: tuple | None = None
    at: tuple | None = None
    goes: tuple = (0.,0.,0.)


@dataclass(frozen=True)
class PhysicalPlayer:
    """Persistent SI snapshot; tactical coordinates are not physical state."""
    state: tuple
    facing: float
    active: PlayerIntent
    pending: PlayerIntent | None = None
    jump: Jump | None = None
    pose: BodyPose | None = None
    control: object | None = None
    dive: Dive | None = None
    # Individual movement limits; they override the caller's shared limits.
    capacity: dict | None = None
    # Individual jump capability: max height (m), recovery (s), agility, balance (0-1).
    leap: dict | None = None
    mass: float = 75.
    height: float = 1.8
    gait: object | None = None  # body.Gait; experimental connected body only
    gait_style: str | None = None  # body.GAIT_STYLES name; None draws from the norm
    balance: float | None = None   # balance attribute (0-99); None: the norm
    strength: float | None = None  # strength attribute (0-99); None: the norm
    # Out of balance after contact, (x, y) pairs: velocity the feet are not yet
    # under, m/s; how much of it is the body turning over them; the push they
    # answer it with, m/s^2. None: balanced.
    sway: tuple | None = None
    # The push (x, y), m/s^2, of a collision it sees coming, and how long it
    # takes to react (s), which sets how early it gets ready for one.
    awaited: tuple = (0.,0.)
    reaction: float = .28
    # Whom it knows to be about: (key, since when, last seen or felt) of each.
    aware: tuple = ()
    upset_at: float = 0.    # when what its sway answers began
    # Anticipation, decisions and bravery (0-1): how well it reads where another
    # body will go, how many ways out it thinks of, what it shies away from.
    reading: float = MIND
    judgement: float = MIND
    bravery: float = MIND
    freshness: float = 1.   # share of its strength and balance left
    wet: float = 0.         # its kit and skin: 0 dry, 1 soaked
    grip: float = TRACTION  # hardest horizontal push of its boots, over their load
    turf: tuple = (UNEVEN,0)    # how uneven the pitch's grip is, and which pitch it is
    hurt: tuple | None = None   # (part hit, how hard 0-1, when) of the last knock worth feeling
    swerve: tuple | None = None     # (PlayerIntent, until when) that takes it round something in its way
    theatre: float = 0.     # how much it makes of a fall: 0 nothing, 1 all it can
    spin: float = 0.        # rad/s to the left, as an off-centre hit turned it
    weight: tuple | None = None     # body.weigh of its pose, the centre from its position; None: not posed yet
    arms: tuple = (None,None)       # Reach meant for the left and right arm
    hands: tuple = (None,None)      # Hand: what each is doing
    side_on: float = 0.             # how far its hips are to turn from its heading to bar a body behind it, + left
    wrists: tuple = (Wrist(),)*2    # left and right
    # Where its head is turned: (heading, down) radians, and how fast each changes.
    gaze: tuple | None = None
    squared: float = 0.     # how far (0-1) a push on its trunk has untwisted its back
    bent: tuple | None = None   # (x, y) m its chest is driven back by a body pressed into it
    aside: tuple = (None,)*4        # (forward, left, up) m another body has pushed each hand and lying foot out of its way

    @property
    def position(self):
        return self.state[:2]

    @classmethod
    def stationary(cls, team, wide, depth, time, height=1.8, gait_style=None, balance=None, strength=None):
        direction = 1 if team == 0 else -1
        xy = (105 * (depth if team == 0 else 1-depth), 34+34*direction*wide)
        facing = 0. if team == 0 else math.pi
        return cls((*xy, 0., 0.), facing, PlayerIntent(xy, facing, time, 0.), height=height, gait_style=gait_style, balance=balance, strength=strength, mass=body_mass(height, strength))


    def advance(self, start, end, *, metrics=None, **limits):
        if self.capacity: limits={**limits,**self.capacity}
        if self.gait is not None and self.gait.rise is not None and end-start<=TICK:
            if self.jump is not None and start<=self.jump.launched_at and not (self.gait.hop and len(self.gait.hop)>2): self=self._springing(start,end)
            # Live, the feet push only as hard as they press on the turf; a
            # longer look ahead uses the stride's average, one body weight.
            from body import flight_time, LEG_FORCE
            load=self.gait.rise[2]
            limits.update(load=load,coast=flight_time(math.hypot(*self.state[2:]),self.height,self.gait.style))
            feet=[name for name in ('accel','brake','lateral_accel') if limits.get(name) is not None]
            trusts=self.trusts
            slips=[side for side in self.slipping if start-getattr(self.gait,side).slip[0]>self.latency]
            if slips: trusts=min(trusts,*(self.holds(self.gait,side) for side in slips))
            limits.update({name:min(limits[name],trusts*GRAVITY) for name in feet})
            if self.sway is not None and math.hypot(*self.sway[4:])>.1:
                # Leaning into a body, the feet push harder than they run.
                limits.update({name:max(limits[name],min(self.bracing,trusts*GRAVITY)) for name in feet})
            if self.dive is None and not self.airborne(start):
                # Its hips knocked low, it slows until its legs can raise them.
                from body import rising_speed
                slower=rising_speed(self.gait,self.position,self.state[2:],self.facing,self.height)
                # Coming to a jump too early for its feet, a walker holds back.
                if self._gathers(start)[1]:
                    eased=math.hypot(*self.state[2:])-GATHERS*(end-start); slower=eased if slower is None else min(slower,eased)
                if slower is not None and slower<min(limits['top'],math.hypot(*self.state[2:])):
                    # It brakes as hard as it could at this speed before.
                    if limits.get('brake_taper'): limits['brake_taper']*=min(1.,math.hypot(*self.state[2:])/limits['top'])**2
                    limits.update({name:min(limits[name],slower) for name in ('top','side_speed','back_speed') if limits.get(name) is not None})
            # A leg already giving all it has to hold the body up has nothing
            # left to drive it along with. (Braking and landing legs bear more.)
            if load and feet:
                limits.update(lateral_accel=limits.get('lateral_accel') or limits['accel'],
                              accel=max(1e-9,min(limits['accel'],math.sqrt(max(0.,LEG_FORCE**2-load**2))*GRAVITY/load)))
            after=self._driven(start,end,trusts,metrics,limits) if self.jump is not None and self.gait.hop and len(self.gait.hop)==2 else self._move(start, end, metrics=metrics, **limits)
            heading=None
            if self.dive is None and not self.airborne(start):
                # It turns over its boots, and steps round to where it means to face.
                from body import turned_over
                intent=self.swerve[0] if self.swerve is not None and start<self.swerve[1] else after.active
                heading=intent.facing if intent.watch is None else travel_facing(after.position,after.state[2:],after.facing,intent.target,intent.watch,**limits)
                wanted=after.facing
                if self.side_on and end>start:
                    heading+=self.side_on
                    wanted=step_facing(self.facing,heading,turning_rate(math.hypot(*self.state[2:]),**limits),end-start)
                after=replace(after,facing=turned_over(self.gait,self.facing,wanted,self.position,self.state[2:],self.height,end-start))
            if self.sway is not None or self.spin: after=self._turned(after, end-start)
            if self.sway is not None: after=self._braced(after, start, end-start)
            slid,after=self._slipped(after, start, end-start)
            after=slid._step_gait(after, start, end, heading)
        else:
            after=self._step_gait(self._move(start, end, metrics=metrics, **limits), start, end)
            if after.gait is not None and after.airborne(end):
                from body import in_flight
                # From the turf it is to leave as it means to; in the air it flies on as it is.
                if self.airborne(start) and self.gait.rise is not None: rise,moving=self.gait.rise[0],end-start
                else: rise,moving=0.,None
                z,v=after.jump.sample(end) if moving is None else (rise+self.gait.rise[1]*moving-GRAVITY*moving**2/2,self.gait.rise[1]-GRAVITY*moving)
                after=replace(after,gait=in_flight(after.gait,(z,v),(after.jump.speed,0.,after.jump.launched_at)))
        # Landed and ready for the next, a jump is over.
        return replace(after,jump=None) if after.jump is not None and end>=after.jump.ready_at else after

    @property
    def stride_velocity(self):
        """The velocity its legs are striding at: its own, unless it is down."""
        return self.state[2:] if self.dive is None or self.gait is None else self.gait.velocity

    @property
    def bracing(self):
        """The hardest it can push along the ground against a body, m/s^2."""
        return self.freshness*(BRACE[0]+BRACE[1]*(STRENGTH if self.strength is None else min(1.,max(0.,self.strength/99))))

    @property
    def _met(self):
        """The lasting push of another body its feet mean to meet, over g:
        the next step goes where that can come from. (A knock is stepped
        under by the stride itself, at the velocity it gave.)"""
        ax,ay=max(self.sway[4:],self.awaited,key=lambda v: math.hypot(*v)) if self.sway else self.awaited
        size=math.hypot(ax,ay)
        ahead=[b-a for a,b in zip(self.position,self.active.target)]
        far=math.hypot(*ahead)
        if self.sway and size>1. and far:
            # Meaning to go through it, the feet go where its hardest push can come from.
            drive=max(0.,-(ahead[0]*ax+ahead[1]*ay)/size/max(far,.3))
            more=max(1.,drive*EFFORT*self.bracing/size)
            ax*=more; ay*=more
        return -ax/GRAVITY,-ay/GRAVITY

    def _answer(self, gait, load):
        """(direction its feet answer its sway in, how hard they mean to,
        how hard they can from where they stand), m/s^2."""
        ux,uy,_,_,ax,ay=self.sway
        rx,ry=ax+2*self.balance_rate*ux,ay+2*self.balance_rate*uy
        size=math.hypot(rx,ry)
        if not size: return (0.,0.),0.,0.
        along=(rx/size,ry/size)
        most=self.bracing*min(1.,load)
        if gait is not None:
            # Each foot pushes as far as it stands out that way, as it grips,
            # and as much of the body's weight as its joints bear so.
            from body import SIDES, foothold, leg_bears
            pose=self.position,self.state[2:],self.facing,self.height
            strong=self.bracing/(BRACE[0]+BRACE[1]*STRENGTH)
            holds=[(min(self.holds(gait,side),foothold(gait,side,along,self.position,self.facing,self.height,self.offset)),side) for side,_ in SIDES]
            most=min(most,GRAVITY*max(hold*min(load,leg_bears(gait,side,along,hold,*pose,strong)) if hold>0 else 0. for hold,side in holds))
        return along,size,most

    def airborne(self, time):
        """Whether it is in the air of a jump at ``time``."""
        return self.jump is not None and self.jump.launched_at<=time<self.jump.landing_at

    def _driven(self, start, end, grips, metrics, limits):
        """Moved a tick as it springs: its legs, driving it up, also give its
        jump's push along the turf, spread over what is left of the drive."""
        jump,load,dt=self.jump,self.gait.rise[2],end-start
        gave=jump.given; left=[p-g for p,g in zip(jump.push,gave[2:])]; size=math.hypot(*left)
        adds=(0.,0.)
        if size and load>1:
            # (It may leave a little sooner than it means to.)
            most=(SPRUNG*self.gait.hop[0]-self.gait.rise[1])/((load-1)*GRAVITY)
            adds=tuple(v*min(1.,dt/max(dt,most),grips*load*GRAVITY*dt/size) for v in left)
        # What it does on the turf goes on as if it had not been pushed.
        after=replace(self,jump=replace(jump,push=(0.,0.),given=(0.,)*4),state=tuple(s-g for s,g in zip(self.state,gave)))._move(start,end,metrics=metrics,**limits)
        gave=(*(g+(v+a/2)*dt for g,v,a in zip(gave[:2],gave[2:],adds)),*(g+a for g,a in zip(gave[2:],adds)))
        return replace(after,state=tuple(s+g for s,g in zip(after.state,gave)),jump=replace(jump,given=gave))

    def _springing(self, start, end):
        """This player as its legs get ready for the jump it means to make,
        which waits until they have pushed it off."""
        from body import STEP_PACE, WALKS_IN, gait_timing, running_spring, spring_time, springs_from, stance_left
        gait,jump=self.gait,self.jump
        down=sum(f.lift is None for f in (gait.left,gait.right)); velocity=self.state[2:]
        if gait.hop is None and down:
            speed=math.hypot(*velocity); step=gait_timing(speed,self.height,gait.style)[1]/2
            left,ready,landed=stance_left(gait,velocity,self.position,self.facing,self.height),True,None
            if left is not None:
                # A leg driving the body up is straight before its stride would have it leave.
                landed=max(f.landed or -math.inf for f in (gait.left,gait.right) if f.lift is None)
                # Only from the start of a contact can it.
                left,ready=jump_contact(left+start-landed)-(start-landed),start-landed<.05
            else:
                # Standing or walking, it dips and springs, as long as that takes.
                left,ready=spring_time(jump.speed,down,self.height,speed),springs_from(gait,self.position,velocity,self.facing,self.height,jump.speed)
                if speed<=WALKS_IN: step=0.
            # It leaves off the step that can have it nearest to as high as it
            # means to be when it means to; standing, just when it means to.
            rises=jump.speed/GRAVITY; most=max(1.,min(self.spring_speed(down),running_spring(speed,self.height,gait.style)))
            def best(flies):
                fast=min(most,jump.speed*rises/2/flies+GRAVITY*flies/2) if flies>0 else 0.
                return fast*flies-GRAVITY*flies**2/2,fast
            flies=jump.launched_at+rises-start-left; up=None
            # A walker can have its next step come sooner or later, or stop.
            then=flies-step if landed is not None else min(flies-min(step/STEP_PACE[1],(speed-WALKS_IN)/GATHERS),rises)
            # It waits on this one for as long as that stays under it.
            holds=landed is None and step and flies>rises and springs_from(gait,tuple(p+v*TICK for p,v in zip(self.position,velocity)),velocity,self.facing,self.height,jump.speed)
            # (Not while the last step still pushes it up: it would never dip.)
            if step and landed is None: ready=ready and not (gait.rise[2]>1.5 and gait.rise[1]>0)
            if ready and not holds and (flies<=rises if not step else best(flies)[0]>=best(then)[0]-1e-6):
                up=jump.speed if not step or flies<rises/2 else min(self.spring_speed(down),jump.speed*rises/2/flies+GRAVITY*flies/2)
            if up: gait=replace(gait,hop=(up,0.))
        if end>jump.launched_at: jump=replace(jump,launched_at=end+TICK)
        return replace(self,gait=gait,jump=jump)

    def _floats(self, start):
        """How much longer than usual a runner's next flight has to be, s, for
        a later contact to end as it means to jump."""
        from body import gait_timing, stance_left
        if self.jump is None or self.gait.hop or start>=self.jump.launched_at: return 0.
        left=stance_left(self.gait,self.state[2:],self.position,self.facing,self.height)
        if left is None: return 0.
        _,period,duty=gait_timing(math.hypot(*self.state[2:]),self.height,self.gait.style); step=period/2
        wait=self.jump.launched_at-start-left-(step-duty*period)-jump_contact(duty*period)
        steps=max(0,round(wait/step))
        return (wait-steps*step)/(steps+1)

    def _gathers(self, start):
        """(how much quicker than usual a walker steps, whether it slows down)
        for a foot to land under it when it means to start its spring."""
        from body import SIDES, STEP_PACE, WALKS_IN, gait_timing, spring_time, springs_from, stance_left, step_pace
        gait,velocity,jump=self.gait,self.state[2:],self.jump; speed=math.hypot(*velocity)
        if gait is None or jump is None or gait.hop or speed<=WALKS_IN or None not in (gait.left.lift,gait.right.lift) or stance_left(gait,velocity,self.position,self.facing,self.height) is not None: return 1.,False
        wait=max(1e-6,jump.launched_at-spring_time(jump.speed,1,self.height,speed)-start); step=gait_timing(speed,self.height,gait.style)[1]/2
        # On a foot it can spring off, it holds itself there.
        if springs_from(gait,self.position,velocity,self.facing,self.height,jump.speed): return 1.,True
        # Its next foot down too late, it stops sooner than that to spring off both.
        due=min((at-gait.phase)%1 for _,at in SIDES)*2*step/STEP_PACE[1]
        if due>wait: return STEP_PACE[1],(speed-WALKS_IN)/GATHERS<due
        pace=step_pace(gait,wait,speed,self.height)
        return max(1.,pace),pace<1.

    def jump_lead(self, up):
        """How long (s) before it leaves the turf at ``up`` m/s its legs have
        to start: a dip and a drive, or running a step to come to it."""
        if self.gait is None: return 0.
        from body import gait_timing, running_spring, spring_time
        speed=math.hypot(*self.state[2:])
        if math.isfinite(running_spring(speed,self.height,self.gait.style)): return gait_timing(speed,self.height,self.gait.style)[1]/2
        return spring_time(up,2,self.height,speed)

    def spring_speed(self, feet):
        """The hardest it can leave the turf, m/s, off one or two feet."""
        leap=self.leap or dict(height=HOP_HEIGHT,agility=AGILITY,balance=BALANCE)
        base,gain,_=TAKEOFF['two' if feet==2 else 'one']; top=self.capacity['top'] if self.capacity else 9.
        return (base+(0. if self.leap else gain))*math.sqrt(2*GRAVITY*jump_height(leap,math.hypot(*self.state[2:]),top))

    def _turned(self, after, dt):
        """``after`` this tick, turning as a hit has it until its boots stop it."""
        if after.dive is not None and after.dive.fall: return after
        if not self.spin or after.dive is not None: return replace(after,spin=0.) if self.spin else after
        load=self.gait.rise[2]
        slowed=math.copysign(max(0.,abs(self.spin)-TURNING_GRIP*GRAVITY*load/self.turn_inertia*dt),self.spin)
        # Turning to bar the one who shoves it, it goes on turning as it is shoved.
        own=after.facing if self.side_on else self.facing
        return replace(after,facing=math.remainder(own+(self.spin+slowed)/2*dt,math.tau),spin=slowed)

    @property
    def trusts(self):
        """How hard it dares push along the turf, over the load: it knows how
        the pitch grips on the whole, and the better its decisions the more it
        keeps in hand for a bad patch."""
        return self.grip*(1-self.turf[0]*self.judgement)

    @property
    def slipping(self):
        """The sides of the feet whose turf has given way under them."""
        return [side for side in ('left','right') if (foot:=getattr(self.gait,side)).slip and foot.lift is None]

    def holds(self, gait, side):
        """The hardest the turf under that foot can be pushed, over its load."""
        foot=getattr(gait,side)
        return turf_grip(foot.anchor,self.grip,self.turf)*(TORN if foot.slip else 1.)

    def _slipped(self, after, start, dt):
        """This body and ``after`` this tick once its feet have pushed no
        harder than the turf holds them. A foot asked for more slides away
        the way it pushes; the body gets only what is left of the push it was
        leaning on, and topples over the foot that went."""
        gait=self.gait; feet={side:foot for side in ('left','right') if (foot:=getattr(gait,side)).lift is None}
        load=gait.rise[2]
        if after.dive is not None or not feet or load<=0 or dt<1e-12: return self,after
        push=[v-u for u,v in zip(self.state[2:],after.state[2:])]; size=math.hypot(*push); full=GRAVITY*load*dt
        want=size/full; sliding=self.slipping
        # No turf holds less than this, so most steps need no look at it.
        if not sliding and want<self.grip*(1-self.turf[0]/.3035): return self,after
        holds={side:self.holds(gait,side) for side in feet}
        have=sum(holds.values())/len(holds)
        if not sliding and want<=have*(1+1e-9): return self,after
        from physics_clock import SWEPT_MASS
        way=[p/size for p in push] if size else [0.,0.]; moved={}; gone=0.
        for side,foot in feet.items():
            since,vx,vy,far=foot.slip or (start,0.,0.,0.)
            speed=math.hypot(vx,vy); hold=holds[side]
            if not speed and want<=(hold if foot.slip else max(hold,have)): continue
            # The leg drives it one way and the turf drags on it the other.
            drives=want*max(0.,1-max(0.,-(vx*way[0]+vy*way[1]))/SLIP_SPEED)*full/len(feet)/SWEPT_MASS
            drags=hold*full/len(feet)/SWEPT_MASS
            vx-=way[0]*drives; vy-=way[1]*drives; quick=math.hypot(vx,vy)
            left=max(0.,1-drags/quick) if quick else 0.
            vx*=left; vy*=left; step=math.hypot(vx,vy)*dt
            far+=step
            if left: gone+=far/len(feet)
            moved[side]=replace(foot,slip=(since,vx,vy,far),anchor=(foot.anchor[0]+vx*dt,foot.anchor[1]+vy*dt))
        slid=replace(self,gait=replace(gait,**moved))
        short=max(0.,want-have)*full
        if short:
            x,y,vx,vy=after.state; dx,dy=(-short*w for w in way)
            after=replace(after,state=(x+dx*dt/2,y+dy*dt/2,vx+dx,vy+dy))
        tip=short+GRAVITY*gone/self.centre*dt
        if tip and any(way):
            ux,uy,wx,wy,*answer=after.sway or (0.,0.,0.,0.,*self.awaited)
            after=replace(after,sway=(ux+tip*way[0],uy+tip*way[1],wx+tip*way[0],wy+tip*way[1],*answer),
                          upset_at=after.upset_at if after.sway else start)
            # The trunk goes over with the rest of the body.
            slid=replace(slid,gait=replace(slid.gait,lean_rate=tuple(r+tip/self.centre*(way[0]*a[0]+way[1]*a[1])
                                                                     for r,a in zip(slid.gait.lean_rate,body_frame(self.facing)))))
        return slid,after

    def _braced(self, after, time, dt):
        """``after`` this tick's own movement, with no more push against its
        sway than its feet can give."""
        if after.dive is not None or self.airborne(time): return after
        load=self.gait.rise[2]
        along,wanted,most=self._answer(self.gait,load)
        over=max(0.,-sum((v-u)*a for u,v,a in zip(self.state[2:],after.state[2:],along))-most*dt)
        dx,dy=(over*a for a in along)
        ux,uy,wx,wy,*push=after.sway or self.sway
        turning=math.hypot(wx,wy)
        if wanted>most and turning and not self.slipping:
            # Overpowered, it gives ground: what its legs have left drives it
            # the way it topples, back under its trunk, and it topples that
            # much less. (A leg that is all taken up with holding it up has none.)
            from body import LEG_FORCE
            left=min(load*min(self.bracing,GRAVITY*self.grip),GRAVITY*math.sqrt(max(0.,LEG_FORCE**2-load**2)))
            goes=min(turning,max(0.,left-most)*dt)/turning
            dx+=wx*goes; dy+=wy*goes
            after=replace(after,sway=(ux,uy,wx*(1-goes),wy*(1-goes),*push))
        if not (dx or dy): return after
        x,y,vx,vy=after.state
        return replace(after,state=(x+dx*dt/2,y+dy*dt/2,vx+dx,vy+dy))

    @property
    def imbalance(self):
        """How far out of balance it is: at 1 its feet can no longer save it.

        A body goes over only as fast as it moves or turns that way: one
        stopped in its tracks has lost its stride, not its balance.
        """
        if self.sway is None: return 0.
        ux,uy,wx,wy,*_=self.sway
        size=math.hypot(ux,uy)
        if not size: return 0.
        moving=max(0.,(self.state[2]*ux+self.state[3]*uy)/size)+max(0.,(wx*ux+wy*uy)/size)
        return min(size,moving)/self.balance_limit((ux,uy))

    @property
    def lowered(self):
        """How far its hips are above (below: negative) standing, m."""
        return self.gait.rise[0] if self.gait is not None and self.gait.rise is not None else 0.

    @property
    def centre(self):
        """Height of its centre of mass over the feet, m."""
        return self.weight[0][2] if self.poised else CENTRE_OF_MASS*self.height+self.lowered

    @property
    def poised(self):
        """Whether it is up, and its weight known from its pose."""
        return self.weight is not None and self.dive is None

    @property
    def middle(self):
        """(x, y) of its centre of mass."""
        return tuple(p+o for p,o in zip(self.position,self.offset or (0.,0.)))

    @property
    def offset(self):
        """(x, y) of its centre of mass from its position, if known."""
        return self.weight[0][:2] if self.poised else None

    @property
    def turn_inertia(self):
        """Its inertia about its long axis, m^2 (per kg)."""
        return self.weight[1] if self.poised else TURN_INERTIA*self.height**2

    @property
    def tip_inertia(self):
        """Its inertia about a level axis, m^2 (per kg)."""
        return self.weight[2] if self.poised else OWN_INERTIA*self.height**2

    def weighed(self, zones):
        """This player as its pose weighs up. What turns it is not lost as its
        limbs come in or go out: it turns faster or slower."""
        from body import weigh
        (x,y,z),turn,level=weigh(zones,self.height)
        was=self.turn_inertia
        after=replace(self,weight=((x-self.position[0],y-self.position[1],z),turn,level))
        return replace(after,spin=self.spin*was/after.turn_inertia) if self.spin and self.poised else after

    @property
    def latency(self):
        """How long a knock it did not see coming goes unanswered (s)."""
        return LATENCY*self.reaction/REACTION

    @property
    def balance_rate(self):
        return 1/(BALANCE_DELAY-LATENCY+self.latency)

    @property
    def step_slowness(self):
        """How long its rescue steps swing, over an average player's."""
        return 1-STEP_AGILITY*((self.leap['agility'] if self.leap else AGILITY)-AGILITY)

    @property
    def topples(self):
        """How fast it topples (1/s), and the knock (m/s) whose tipping a foot
        set 1 m further out would catch."""
        length=self.centre+self.tip_inertia/self.centre
        return math.sqrt(GRAVITY/length),math.sqrt(GRAVITY*length)/self.centre

    def _posture(self,time):
        """The posture it means to hold at ``time``, as body.Gait keeps it."""
        # A foot action goes down with its hips, from when it is meant.
        down=self.control.crouch if getattr(self.control,'action',None)=='tackle_contact' and time<self.control.end_at else 0.
        if self.pose is None:
            # Dipping to jump and taking the landing, the trunk leans over the knees.
            dips=min(1.,max(0.,-self.gait.rise[0]/JUMP_DIPS[0])) if self.jump is not None and self.gait.rise is not None and self.gait.rise[1]<.5 else 0.
            tips=self.jump.lean if self.jump is not None else (0.,0.); ahead,right=(tips[0]*a[0]+tips[1]*a[1] for a in body_frame(self.facing)[:2])
            return (JUMP_DIPS[1]*dips+ahead,right,*(0.,)*4,down)
        from body import FEET_STANDING, TRUNK_BALANCE
        ahead,right=self.pose.lean
        # The feet stand under the centre of mass, which a leaning trunk moves.
        under=TRUNK_BALANCE*self.height*math.sin(ahead),-TRUNK_BALANCE*self.height*math.sin(right)
        feet=[u if foot is None else foot[k]-(0.,sign*FEET_STANDING*self.height)[k]
              for sign,foot in zip((1,-1),self.pose.feet) for k,u in enumerate(under)]
        return (ahead,right,*feet,max(down,self.pose.low))

    def balance_limit(self, direction):
        """The sudden velocity (m/s) that direction the feet can still get under."""
        length=math.hypot(*direction)
        forward,right,_=body_frame(self.facing)
        ahead,across=((direction[0]*a[0]+direction[1]*a[1])/length if length else 0. for a in (forward,right))
        lean=1/math.hypot(ahead/math.tan(RECOVERY_LEAN['front' if ahead>=0 else 'back']),across/math.tan(RECOVERY_LEAN['side'])) if length else 1.
        balance,strength=(norm if rated is None else min(1.,max(0.,rated/99)) for norm,rated in ((BALANCE,self.balance),(STRENGTH,self.strength)))
        rating=BALANCE_SHARE*balance+(1-BALANCE_SHARE)*strength
        # A step reaches as far from lowered hips, which topple over it faster.
        rate,caught=self.topples
        # One that comes later, for slower reactions or legs, catches less.
        step=STEP_TIME+self.latency-LATENCY+(self.step_slowness-1)*(STEP_TIME-LATENCY)
        limit=math.exp(rate*(STEP_TIME-step))*lean*CENTRE_OF_MASS*self.height*caught*(BALANCE_RANGE[0]+(BALANCE_RANGE[1]-BALANCE_RANGE[0])*rating)
        if length and self.gait is not None:
            # That is from an ordinary stance. Over a foot already set further
            # out that way it topples later, by the time the step takes.
            from body import footing, FEET_STANDING, FOOT, BALL_BREADTH, HIP
            sole=FOOT*math.hypot((.75 if ahead>0 else .25)*ahead,BALL_BREADTH/2*across)
            reach=footing(self.gait,(direction[0]/length,direction[1]/length),self.position,self.facing,self.height,self.offset)*(HIP*self.height+self.lowered)
            limit+=caught*(1-math.exp(-rate*step))*max(0.,reach-(FEET_STANDING*abs(across)+sole)*self.height)
        return self.freshness*limit

    def sees(self, other):
        """Whether ``other`` is in view of its eyes, which go with its head."""
        ahead=[b-a for a,b in zip(self.position,other.position)]; way=self.facing if self.gaze is None else self.gaze[0]
        return ahead[0]*math.cos(way)+ahead[1]*math.sin(way)>math.hypot(*ahead)*math.cos(FIELD_OF_VIEW)

    def notices(self, key, time, state):
        """This player, having seen or felt ``key`` at ``time``, where and going as ``state`` has it."""
        since=next((s for k,s,last,_ in self.aware if k==key and time-last<MEMORY),time)
        return replace(self,aware=(*(a for a in self.aware if a[0]!=key and time-a[2]<MEMORY),(key,since,time,state)))

    def takes_in(self, me, players, time):
        """This player, ``me``, having noticed all it sees of ``players``."""
        old={a[0]:a for a in self.aware if time-a[2]<MEMORY}
        for key,other in players.items():
            if key!=me and self.sees(other): old[key]=(key,old[key][1] if key in old else time,time,other.state)
        return replace(self,aware=tuple(old.values()))

    def pictures(self, key, other, time):
        """``other`` where this player has it in mind: as it is, in view; else
        gone on as when last seen or felt; or None, not known or not there
        where it looks for it."""
        if self.sees(other): return other
        last,(x,y,vx,vy)=next(((last,state) for k,_,last,state in self.aware if k==key),(-math.inf,other.state))
        if time-last>=MEMORY: return None
        other=replace(other,state=(x+vx*(time-last),y+vy*(time-last),vx,vy))
        return None if self.sees(other) else other

    def sure_of(self, key, time):
        """How surely (0-1) it knows, unseen, where ``key`` is: what it saw or
        felt takes its reaction time to tell it anything, and fades."""
        return next((max(0.,1-(time-last)/MEMORY) for k,since,last,_ in self.aware if k==key and time-since>=self.reaction),0.)

    def foresees(self, other, sure=0.):
        """The push it gets ready for from ``other``, as it ``pictures`` it, if it sees them about to
        collide (Santos et al. 2010), or is ``sure`` of them unseen, or None."""
        gap=[b-a for a,b in zip(self.position,other.position)]
        travel=[b-a for a,b in zip(self.state[2:],other.state[2:])]
        apart,speed=math.hypot(*gap),math.hypot(*travel)
        if self.sway is not None and math.hypot(*self.sway[:2])>LIGHT_TOUCH or self.dive is not None or not apart or not speed: return None
        until=-(gap[0]*travel[0]+gap[1]*travel[1])/speed**2
        miss=abs(gap[0]*travel[1]-gap[1]*travel[0])/speed
        if until<=0 or miss>=BODY_WIDTH: return None
        until-=math.sqrt(BODY_WIDTH**2-miss**2)/speed
        if self.sees(other): sure=1.
        if not sure or until>READY+.28-self.reaction: return None
        # Along the line between them when they meet.
        meet=[-(g+t*max(0.,until)) for g,t in zip(gap,travel)]
        size=math.hypot(*meet)
        closing=sum(m*t for m,t in zip(meet,travel))/size
        # Standing off its feet by v*sqrt(l/g), it would be balanced once the
        # hit has changed its speed by v: what a lasting v*sqrt(g/l) asks.
        knock=closing*other.mass/(self.mass+other.mass)
        push=sure*min(self.bracing,knock*math.sqrt(GRAVITY/self.centre))
        return tuple(m/size*push for m in meet)

    def avoids(self, other, parts, since, time, limits):
        """This player, set to keep clear of ``other``, who lies or slides in
        its way and whom it has seen there ``since`` then, or None.

        ``parts`` gives the (centre, radius) of ``other``'s body as it will be
        laid out so long from now. It goes round, speeds up, holds back or
        hops over: whichever changes its velocity least of those it thinks of
        and that the foot it is on and the time left allow. If that is more
        than its bravery grants the hit it sees coming, it takes the hit.
        """
        gait,(x,y),(vx,vy)=self.gait,self.position,self.state[2:]
        if gait is None or gait.rise is None or gait.hop or self.dive is not None or self.jump is not None or self.control is not None: return None
        if time-since<self.reaction or self.imbalance>HOP_BALANCE or self.swerve is not None and time<self.swerve[1]: return None
        (ux,uy),decel=other.state[2:],other.dive.ground_decel; pace=math.hypot(ux,uy)
        # Read badly, a slide goes on as it is now: as fast and no more laid out.
        shapes=[parts(self.reading*t) for t in (.1,.3,.6)]
        def under(t,berth=HOP_BERTH,off=(0.,0.)):
            # How high what lies under it then is.
            gone=t-self.reading*(t-min(t,pace/decel)+decel*min(t,pace/decel)**2/2/pace) if pace and decel else t
            at=(x+vx*t+off[0]-ux*gone,y+vy*t+off[1]-uy*gone)
            return max((c[2]+r for c,r in shapes[(t>.2)+(t>.45)] if math.dist(at,c[:2])<r+berth*self.height),default=0.)
        times=[n*.02 for n in range(1,41)]; high=[under(t) for t in times]
        way=[t for t,h in zip(times,high) if h]
        if not way: return None
        slows=max(0.,1-self.reading*(decel or 0.)*way[0]/pace) if pace else 0.
        hit=math.hypot(vx-ux*slows,vy-uy*slows)
        most=hit*(DREAD[0]+(DREAD[1]-DREAD[0])*self.bravery)
        up,clears,over=self._over(times,high,way)
        around=self._round(under,times,way,time,{**limits,**(self.capacity or {})},min(most,up) if clears else most)
        if around is not None: return replace(self,swerve=around)
        return over if up<=most else None

    def _round(self, under, times, way, time, limits, most):
        """(intent, until when) of the least change of velocity that keeps it
        clear of what is ``under`` its path, no more than ``most``, or None."""
        from body import SIDES, gait_timing
        gait,(x,y),(vx,vy)=self.gait,self.position,self.state[2:]; speed=math.hypot(vx,vy)
        _,period,duty=gait_timing(speed,self.height,gait.style)
        def pushes(side):
            # When that foot can next push: a step is steered as it lands.
            foot=getattr(gait,side); down=foot.lift is None
            if not speed: return 0.
            if down and ((dict(SIDES)[side]+duty-gait.phase)%1)>duty/2: return 0.
            land=foot.land if not down else dict(SIDES)[side]+math.ceil(gait.phase-dict(SIDES)[side])
            return max(0.,land-gait.phase)*period
        when={side:pushes(side) for side,_ in SIDES}
        (fx,fy),(rx,ry)=(a[:2] for a in body_frame(self.facing)[:2])
        # On and back come to mind first, then to the side it can go sooner.
        thinks=((0,4,2,6,1,3,7,5) if when['left']<=when['right'] else (0,4,6,2,7,5,1,3))[:2+round(6*self.judgement)]
        for change in SWERVES:
            if change>most: break
            best=None
            for n in thinks:
                ahead,right=math.cos(n*math.pi/4),math.sin(n*math.pi/4)
                # Holding back it stops at the most, unless it stood already.
                along=vx*fx+vy*fy; size=min(change,along) if n==4 and along>1. else change
                wx,wy=vx+size*(ahead*fx+right*rx),vy+size*(ahead*fy+right*ry); goes=math.hypot(wx,wy)
                if goes>limits['top']: continue
                # Off the right foot to the left, off the left foot to the right.
                delay=when['left'] if right>.1 else when['right'] if right<-.1 else min(when.values())
                if delay>=way[0]: continue
                brake=limits['brake']*(1-(limits.get('brake_taper') or 0.)*min(1.,speed/limits['top'])**2)
                drive=limits['accel']*max(.05,1-(speed/limits['top'])**(limits.get('falloff') or 2.))
                back=brake if along>-size*ahead-1e-9 else limits['accel']*BACK_ACCEL_SHARE
                hard=1/math.hypot(ahead/(drive if ahead>0 else back),right/min(limits['accel'],limits.get('lateral_accel') or limits['accel']))
                def off(t,delay=delay,hard=hard,size=size,ahead=ahead,right=right):
                    gone=max(0.,t-delay); took=min(gone,size/hard); far=hard*took*took/2+size*(gone-took)
                    return far*(ahead*fx+right*rx),far*(ahead*fy+right*ry)
                if any(under(t,SWERVE_BERTH,off(t)) for t in times): continue
                # Of those that do, the soonest begun.
                if best is None or delay<best[0]: best=delay,(wx,wy),goes
            if best is not None:
                delay,went,goes=best
                target=(x+went[0]*2,y+went[1]*2) if goes>.3 else (x,y)
                return PlayerIntent(target,self.facing,time,delay,arrival=went if goes>.3 else None),time+way[-1]+.02
        return None

    def _over(self, times, high, way):
        """(the speed it must leave the turf with to go over what is ``high``
        in its ``way``, whether that clears it, this player set to, or None if
        it is not time yet)."""
        no=math.inf,False,None
        gait,(x,y),(vx,vy)=self.gait,self.position,self.state[2:]
        from body import HIP, SHIN, KNEE_FLEXION, LEG_FORCE, gait_timing, hop_share, meeting_rise, spring_time, stance_left
        down=sum(f.lift is None for f in (gait.left,gait.right))
        if not down: return no
        left=leaves=stance_left(gait,(vx,vy),(x,y),self.facing,self.height); springs=leaves is None
        if springs:
            # Standing or walking, it dips and springs, as long as that takes.
            takes=lambda up: spring_time(up,down,self.height,math.hypot(vx,vy))
        elif way[0]<=leaves: return no
        _,period,_=gait_timing(math.hypot(vx,vy),self.height,gait.style)
        # There is another step to take first.
        waits=not springs and leaves+period/2<way[0]-.06
        # That one leaves the turf last before it.
        if waits: left=leaves=leaves+math.floor((way[0]-.02-leaves)/(period/2))*period/2
        most=self.spring_speed(down)
        # What its leg can still give before that foot leaves (a half sine's mean).
        if not springs: most=min(most,gait.rise[1]+(LEG_FORCE*2/math.pi-1)*GRAVITY*leaves)
        if most<=.3: return no
        end=next((t for t,h in zip(times,high) if t>way[0] and not h),way[-1]); tall=max(high)+.03
        fold=(HIP-SHIN*math.sin(KNEE_FLEXION))*self.height
        up,clear,over=most,fold,False; meets=meeting_rise(gait,'left',(x,y),(vx,vy),self.facing,self.height)-gait.rise[0]
        def raised(t,rises):
            # How far its feet are up then.
            leaves=takes(rises*GRAVITY) if springs else left
            flight=rises+math.sqrt(2*max(0.,GRAVITY*rises**2/2-meets)/GRAVITY)
            return hop_share(t-leaves,leaves+flight-t)
        for n in range(4,int(most*10)+1):
            rises=n/10/GRAVITY; share=min(raised(t,rises) for t in (way[0],end))
            # As low as it can, its feet drawn up no more than is easy.
            if share>0 and tall/share<=HOP_TUCK*self.height+n*n/200/GRAVITY: up,clear,over=n/10,tall/share,True; break
        if springs:
            if takes(up)>=way[0]: return no
            waits=takes(up)<way[0]-HOP_SPARE
        # One that will not clear it is a last resort.
        return up,over,None if waits else replace(self,gait=replace(gait,hop=(up,clear)))

    def pushed(self, pushes, time, dt, caught=()):
        """This body after ``pushes`` ((impulse N s, height m, angular impulse
        about its long axis N m s), ...) over ``dt``.

        They change its velocity by impulse/mass. Its feet answer after a
        delay, as in balance experiments, so a brief knock is carried until
        they get under it, a steady push is leant into, and one harder than
        the player can push back at throws it further and further off, until
        it falls. ``caught`` has (side, direction from the obstacle, how far
        it was taken along) of each leg something stopped in its swing, or
        swept off the turf.
        """
        x=sum(i[0] for i,_,_ in pushes)/self.mass; y=sum(i[1] for i,_,_ in pushes)/self.mass
        centre=self.centre
        ux,uy,wx,wy,ax,ay=self.sway or (0.,0.,0.,0.,*self.awaited)
        # One it was ready for, it answers at once.
        since=self.upset_at if self.sway else time-(self.latency if any(self.awaited) else 0.)
        size=math.hypot(x,y)
        if self.gait is not None and size:
            # As far as it leans into the push, its weight already meets it.
            forward,right,_=body_frame(self.facing)
            along=(x/size,y/size)
            lean=-sum((self.gait.lean[0]*f+self.gait.lean[1]*r)*a for f,r,a in zip(forward,right,along))
            more=GRAVITY*math.tan(max(0.,lean))-(ax*along[0]+ay*along[1])
            if more>0: ax+=more*along[0]; ay+=more*along[1]
        gait=self.gait
        if caught and gait is not None:
            from body import catch_foot
            for leg in caught: gait=catch_foot(gait,*leg[:2],self.position,self.state[2:],self.facing,self.height,time,swept=leg[2])
        vx,vy=self.state[2]+x,self.state[3]+y
        down=self.dive is not None and self.dive.launched_at<=time<self.dive.ready_at
        if gait is not None and not down:
            # Its feet are already on their way for a push it feels coming on
            # and for what it does itself: only the rest takes them unawares.
            from body import knocked
            gait=knocked(gait,self.position,(self.state[2]+ax*dt,self.state[3]+ay*dt),(vx,vy),self.facing,self.height)
        load=gait.rise[2] if gait is not None and gait.rise is not None else 1.
        if self.jump is not None and time<self.jump.landing_at: load=0.
        # About the foot it stands or next lands on, a push above the centre of
        # mass tips the body more, and one below it less.
        # With no foot down, one below it turns the body over its legs instead.
        stands=gait is None or self.jump is not None or any(f.lift is None and f.caught is None for f in (gait.left,gait.right))
        def tips(h): return h/centre if stands or h>=centre else 1+(h-centre)*centre/self.tip_inertia
        tip=[sum(i[k]*tips(h) for i,h,_ in pushes)/self.mass for k in (0,1)]
        if gait is not None and size and not down:
            # The arms stay behind as the body is knocked from under them.
            forward,right,_=body_frame(self.facing); jolt=(x-ax*dt,y-ay*dt)
            gait=replace(gait,thrown_rate=tuple(r+ARMS_LAG*(jolt[0]*a[0]+jolt[1]*a[1]) for r,a in zip(gait.thrown_rate,(forward,right))))
        # It meets the push it feels, up to what it can give, and what is left over.
        felt=min(1.,self.bracing*dt/max(1e-9,math.hypot(x,y)))/dt
        ax+=(x*felt-ax)*self.balance_rate*dt; ay+=(y*felt-ay)*self.balance_rate*dt
        along,wanted,most=replace(self,sway=(ux,uy,wx,wy,ax,ay))._answer(gait,load)
        rx,ry=(min(wanted,most)*a for a in along)
        ux+=tip[0]; uy+=tip[1]; wx+=tip[0]-x; wy+=tip[1]-y
        before=math.hypot(ux,uy)
        ux-=rx*dt; uy-=ry*dt
        if before:
            left=min(1.,math.hypot(ux,uy)/before); wx*=left; wy*=left
        sway=(ux,uy,wx,wy,ax,ay)
        if not pushes and math.hypot(ux,uy)<1e-3 and math.hypot(ax,ay)<1e-2: sway=None
        if gait is not None and pushes and not down:
            # The ground did not give this push, so the trunk does not line up
            # with it; it is turned by it, about the hips.
            forward,right,_=body_frame(self.facing)
            turn=[sum(i[k]*(h-HIP_HEIGHT*self.height-self.lowered) for i,h,_ in pushes)/(TRUNK_INERTIA*self.mass*self.height**2) for k in (0,1)]
            gait=replace(gait,velocity=(gait.velocity[0]+x,gait.velocity[1]+y),
                         lean_rate=tuple(r+turn[0]*a[0]+turn[1]*a[1] for r,a in zip(gait.lean_rate,(forward,right))))
        after=replace(self,state=(*self.state[:2],vx,vy),gait=gait,sway=None if down else sway,upset_at=since,awaited=(0.,0.),
                      spin=(self.spin if self.dive.fall else 0.) if down else self.spin+sum(t for _,_,t in pushes)/(self.turn_inertia*self.mass))
        if after.imbalance<=1 or self.jump is not None and time<self.jump.landing_at: return after
        return after._fall((ux,uy),time,math.hypot(ux,uy)*(1-1/after.imbalance)/centre)

    @property
    def aches(self):
        """Seconds it stays down holding what was hit, longer for show."""
        return ACHES*self.hurt[1]*(1+2*self.theatre) if self.hurt and self.dive is not None and self.hurt[2]>self.dive.launched_at-HURTS else 0.

    def _fall(self,direction,time,over=0.):
        """Go down ``direction`` (x, y) from now, sliding as fast as it moved, and
        turning ``over`` (rad/s) faster than it needs to."""
        length=math.hypot(*direction)
        unit=tuple(d/length for d in direction) if length else (math.cos(self.facing),math.sin(self.facing))
        decel,speed=SLIDE_FRICTION*GRAVITY,math.hypot(*self.state[2:])
        # With a foot still down its legs give way under it; with none it drops.
        gait=self.gait
        stands=gait is None or any(foot.lift is None and foot.caught is None for foot in (gait.left,gait.right))
        bears=LEGS_BEAR*min(1.5,self.bracing/(BRACE[0]+BRACE[1]*STRENGTH)) if stands else 0.
        takes=math.sqrt(2*FALL_DROP*self.height/GRAVITY/(1-bears))
        slow=self.step_slowness/self.freshness
        feet=()
        if gait is not None:
            from body import _rate, gait_foot, left_at, pelvis_drop
            body=self.position,self.stride_velocity,self.facing,self.height,time
            # A foot the body has already left out of reach has come along.
            gait=replace(gait,**{side:replace(getattr(gait,side),anchor=left_at(gait,side,*body)) for side in ('left','right') if getattr(gait,side).lift is None})
            def ankle(side,gait): return gait_foot(gait,side,*body,pelvis_drop(gait,*body))[0]
            for side in ('left','right'):
                at,swings=ankle(side,gait),None
                if getattr(gait,side).lift is not None:
                    rate=_rate(gait,math.hypot(*self.stride_velocity),self.height,side)
                    before=ankle(side,replace(gait,phase=gait.phase-.004))
                    swings=tuple((a-b)/.004*rate for a,b in zip(at,before))
                    at=(at[0]-self.position[0],at[1]-self.position[1],at[2])
                feet+=((at,swings),)
        fall=Dive(time,0.,unit,math.pi/2/takes,time+takes,takes/2+speed/decel+GET_UP*slow,decel,fall=True,
                  alert=max(time,self.upset_at+ARM_LATENCY*self.reaction/REACTION),slow=slow,
                  tip_rate=over,acts=math.tau*(ACTS*self.theatre*min(1.,speed/SPRINT_FALL)+GOES_WITH*clamp((speed-ROLLS[1])/(SPRINT_FALL-ROLLS[1]),0.,1.))*random.Random(repr((time,self.state))).uniform(.5,1.5),get_up=GET_UP*slow,
                  bent=1. if gait is not None and gait.left.lift is not None else -1.,feet=feet)
        control=self.control if self.control is not None and self.control.ready_at<=time else None
        return replace(self,sway=None,dive=fall,control=control,gait=gait)

    def _tumble(self, start, end):
        """A falling body's own way from ``start`` to ``end``: over the turf,
        then down on it, sliding, swinging round and rolling as its momentum
        has it, until it gets up. Rolling is turning about its long axis."""
        dive=self.dive
        x,y,vx,vy=self.state
        facing,spin=self.facing,self.spin
        (ux,uy),turning=dive.direction,dive.turning
        steps=max(1,math.ceil((end-start)*120-1e-6)); dt=(end-start)/steps
        tipped,tip_rate,curl,acts=dive.tipped,dive.tip_rate,dive.curl,dive.acts
        impact=2*FALL_DROP*self.height/(dive.landing_at-dive.launched_at)/GRAVITY/(dive.settled_at-dive.landing_at)
        for n in range(steps):
            now=start+(n+.5)*dt
            roll=math.remainder(facing-math.atan2(uy,ux),math.tau)
            thick,head,middle,end_over=((a+(b-a)*curl)*self.height for a,b in (OVER,ON_HEAD,MIDDLE,OVER_INERTIA))
            inertia,radius=TURN_INERTIA*self.height**2*(ROUND[0]+(ROUND[1]-ROUND[0])*curl),LOG*self.height+(thick-LOG*self.height)*curl
            end_over*=self.height
            hurry=max(math.hypot(vx,vy),radius*abs(spin),thick*abs(tip_rate))
            fast=ease(clamp((hurry-ROLLS[0])/(ROLLS[1]-ROLLS[0]),0.,1.)) if now>dive.alert and now<dive.rising_at else 0.
            # It does not open up on its way over its head, nor before it has slowed.
            stays=max(min(1.,2*abs(math.sin(tipped))),clamp(hurry/ROLLS[0]-.5,0.,1.)*(now<dive.rising_at))
            curl+=clamp(max(fast,curl*stays)-curl,-dt/CURLS/dive.slow,dt/CURLS/dive.slow)
            # The way it already turns, or over the leg that was left behind.
            # Stood on its head it cannot roll like a log (level: 1 lying, 0 on its head).
            across,level=vy*ux-vx*uy,math.cos(tipped)
            over=math.copysign(1.,-across*level if abs(across*level)>.5 and now>=dive.landing_at else spin if abs(spin)>.5 else math.sin(roll) if abs(math.sin(roll))>.05 else dive.bent)
            if now<dive.landing_at:
                # It turns to meet the turf with its front, or its back if that is nearer.
                if now>dive.alert+(TWIST_LATENCY-ARM_LATENCY)*self.reaction/REACTION:
                    aim=over*fast*SHOULDER_UNDER if abs(roll)<=math.radians(100) else math.copysign(math.pi,roll)
                    wanted=clamp((aim-roll)*8,-TWIST/dive.slow,TWIST/dive.slow)
                    spin+=clamp(wanted-spin,-30*dt,30*dt)
            else:
                along=vx*ux+vy*uy
                slip=across+spin*radius*level
                # It comes down with more than its weight on the turf.
                load=1+impact*(now<dive.settled_at)
                skid=along-thick*tip_rate
                size=math.hypot(skid,slip)
                if size:
                    # Friction works against the way its surface slides, no
                    # further than to a stop, or to rolling without sliding.
                    drag=load*dive.ground_decel*dt/size
                    a=-skid*min(drag,1/(1+thick*thick/end_over)); b=-slip*min(drag,1/(1+(radius*level)**2/inertia))
                    vx+=a*ux-b*uy; vy+=a*uy+b*ux; spin+=b*radius*level/inertia
                    tip_rate-=a*thick/end_over
                    turning+=a*DRAGS_ASIDE*self.height*math.sin(roll)*level/(OVER_INERTIA[0]*self.height**2)
                # Lying on its side it is higher than on its front or back.
                spin-=GRAVITY*ON_SIDE*(ROUNDER[0]+(ROUNDER[1]-ROUNDER[0])*curl)*self.height*level**2*math.sin(2*roll)/inertia*dt
                if acts and hurry<ROLLS[1] and abs(level)>.5 and now>dive.settled_at:
                    if over*math.sin(2*roll)>=0:
                        # Slowing down, it swings itself up onto its side and lets
                        # go over it, more lazily the nearer it is to done.
                        aim=ACT_SPIN*min(1.,.5+acts/math.tau/2)/dive.slow
                        spin+=over*clamp(aim-over*spin,0.,ACT_PUSH/dive.slow*dt)
                    acts=max(0.,acts-abs(spin)*dt)
                # Knees and elbows make it no rounder a drum curled up.
                holds=HOLDS_BACK*radius/LOG*GRAVITY*dt
                spin-=clamp(spin,-holds/inertia,holds/inertia)
                # It lies on its length, less of it curled up, and must be
                # lifted over the end of that: dragging on the turf does not
                # do it, only a hit that sent it over hard enough.
                flat=GRAVITY*(LIES_ON[0]+(LIES_ON[1]-LIES_ON[0])*curl)*self.height*abs(level)*dt
                # Curled up it still has to be lifted to come up over its feet.
                if tipped<0: head=ON_HEAD[0]*self.height
                tip_rate-=(GRAVITY*head*math.sin(2*tipped)*dt+math.copysign(flat,tipped)*(tipped!=0))/end_over
                holds=(2*holds*abs(level)+flat*(tipped==0))/end_over
                tip_rate-=clamp(tip_rate,-holds,holds)
                was,tipped=tipped,tipped+tip_rate*dt
                if was*tipped<0: tip_rate*=curl; tipped*=curl>.5
                # Its middle goes on, and the hips go round that.
                x+=middle*math.sin(tipped)*tip_rate*dt*ux; y+=middle*math.sin(tipped)*tip_rate*dt*uy
                if abs(tipped)>math.radians(135):
                    # The same body, told from its other end.
                    ux,uy=-ux,-uy; tipped=math.copysign(math.pi,tipped)-tipped; tip_rate=-tip_rate
                # What drags sideways ahead of its middle swings it round; once it
                # rolls nothing does.
                if size: turning-=slip/size*SWINGS*load*min(1.,size)*dt
                # Friction along a sliding rod slows its turning at decel/speed,
                # sooner once it rolls, down to the curve it rolls round.
                curve=-spin*TAPER*(1-curl)*level
                turning=curve+(turning-curve)*math.exp(-dive.ground_decel/max(size,abs(turning)*self.height/3,.05)*dt)
                c,s=math.cos(turning*dt),math.sin(turning*dt)
                ux,uy=c*ux-s*uy,s*ux+c*uy
                facing+=turning*dt
            facing+=spin*dt
            x,y=clamp(x+vx*dt,0,105),clamp(y+vy*dt,0,68)
        size=math.hypot(ux,uy)
        return replace(self,state=(x,y,vx,vy),facing=math.remainder(facing,math.tau),spin=spin,
                       dive=replace(dive,direction=(ux/size,uy/size),turning=turning,tipped=tipped,tip_rate=tip_rate,curl=curl,acts=acts))

    def _step_gait(self, after, start, end, heading=None):
        """Carry the gait, if any, with the movement model's own state."""
        if after.gait is None or end-start < 1e-12:     # nothing but rounding left
            return after
        after=self._gait_stepped(after,start,end,heading)
        for side in ('left','right'):
            # A swinging boot comes round with the body, the way that turned.
            foot=getattr(after.gait,side)
            if foot.lift is None or foot.yaw is None: continue
            behind=math.remainder(foot.yaw-after.facing,math.tau)
            if abs(behind)>math.pi/2: after=replace(after,gait=replace(after.gait,**{side:replace(foot,yaw=after.facing+math.copysign(math.pi/2,behind))}))
        if after.dive is not None and after.dive.fall:
            from physics_clock import hands_led
            after=replace(after,dive=replace(after.dive,hands=hands_led(after,end,end-start)))
        return replace(after,gait=self._throw_arms(after.gait,start,end))

    def _throw_arms(self, gait, start, end):
        """``gait`` with its arms answering how far the body is off balance."""
        wanted=(0.,0.)
        falling=self.dive if self.dive is not None and self.dive.fall else None
        if falling is not None: off,size=falling.direction,float(end<falling.landing_at)
        elif self.sway is not None:
            off,size=self.sway[:2],min(1.,self.imbalance)
            tripped=[side for side in ('left','right') if getattr(gait,side).caught is not None or getattr(gait,side).slip]
            if tripped and any(off):
                # A leg taken from it, or sliding away, brings the arms out however little it
                # tips, the one on the other side most (Pijnappels et al. 2010).
                size=max(size,HOP_ARMS)
                if len(tripped)==1:
                    right=body_frame(self.facing)[1]; lost=(.5 if tripped[0]=='right' else -.5)*math.hypot(*off)
                    off=[o+lost*r for o,r in zip(off,right)]
            elif gait.hop:
                # Knocked in the air, its arms stay up, and answer the knock as far as it tips.
                tips=size/(math.hypot(*off) or 1.)
                off,size=[(1-size)*f+tips*o for f,o in zip(body_frame(self.facing)[0],off)],1. if self.jump else HOP_ARMS
        elif gait.hop:
            # Jumping it swings them back as it dips, then up.
            off,size=body_frame(self.facing)[0][:2],HOP_ARMS if self.jump is None else 1.
            if len(gait.hop)==2 and gait.rise is not None and gait.rise[1]<=0 and math.hypot(*self.state[2:])<2.: off=[-o for o in off]
        elif any(self.awaited): off,size=[-a for a in self.awaited],HOP_ARMS*min(1.,math.hypot(*self.awaited)/self.bracing)
        else: size=0.
        if size and (gait.hop or end-self.upset_at>=ARM_LATENCY*self.reaction/REACTION):
            forward,right,_=body_frame(self.facing); length=math.hypot(*off)
            wanted=tuple(size*(off[0]*a[0]+off[1]*a[1])/length for a in (forward,right))
        was=self.gait
        # From a jump's arms to a fall's and back in about .1 s.
        aloft=was.aloft+(bool(gait.hop)-was.aloft)*min(1.,(end-start)/.1)
        if not (any(wanted) or any(was.thrown) or any(was.thrown_rate)): return replace(gait,aloft=0.,air=None) if gait.aloft or gait.air else gait
        from body import _settle, jump_arms
        air=was.air
        if self.jump is not None and air is None:
            # Steady, fresh and well within itself it holds them as it likes to.
            most=math.sqrt(2*GRAVITY*self.leap['height']) if self.leap else AIR_FULL
            air=jump_arms(was.style,self.jump.launched_at,(self.balance/99 if self.balance is not None else .7)*self.freshness*(1-.2*min(1.,self.jump.speed/most)))
        moved=[_settle(t-w,r,end-start) for t,w,r in zip(was.thrown,wanted,was.thrown_rate)]
        thrown,rate=tuple(w+o for w,(o,_) in zip(wanted,moved)),tuple(r for _,r in moved)
        if not any(wanted) and math.hypot(*thrown)<1e-3 and math.hypot(*rate)<1e-2: thrown=rate=(0.,0.)
        return replace(gait,thrown=thrown,thrown_rate=rate,aloft=aloft,air=air)

    def _gait_stepped(self, after, start, end, heading=None):
        dive=self.dive
        if dive is not None and end>dive.launched_at and start<dive.ready_at:
            # Off its feet, the body comes to carry its legs along; the
            # stride they were in runs on as it dies away.
            from body import _rate, foot_point, pelvis_drop, within_reach
            free=math.exp(-max(0.,(start+end)/2-dive.launched_at)/STRIDE_FADE)
            moved=tuple((1-free)*(b-a) for a,b in zip(self.position,after.position))
            phase=self.gait.phase+free*_rate(self.gait,math.hypot(*self.state[2:]),self.height)*(end-start)
            phase=min([phase,*(foot.land for foot in (self.gait.left,self.gait.right) if foot.lift is not None)])
            feet={side:replace(foot,anchor=tuple(a+m for a,m in zip(foot.anchor,moved)))
                  for side in ('left','right') for foot in (getattr(self.gait,side),)}
            pose=self.gait.velocity,after.facing,after.height
            drop=pelvis_drop(self.gait,after.position,*pose,end)
            for side,foot in feet.items():
                # A foot left behind is dragged once its leg is straight.
                if foot.lift is None or foot.caught is not None:
                    high=foot_point(self.gait,side,after.position,*pose,0.,end)[2]
                    feet[side]=replace(foot,anchor=within_reach(self.gait,side,foot.anchor,after.position,*pose,drop+high))
            falling=dive.fall and after.dive is not None
            if falling and dive.settled_at<end<dive.rising_at and (math.hypot(*after.state[2:])>.3 or max(abs(after.spin),abs(after.dive.tip_rate))>1. or after.dive.curl>.05 or end<dive.settled_at+self.aches):
                # It does not get up before it has come to rest.
                after=replace(after,dive=replace(after.dive,recovery=max(after.dive.recovery,end+.05+dive.get_up-dive.landing_at)))
            rises=falling and start<after.dive.rising_at<=end
            if rises:
                roll=after.facing-math.atan2(after.dive.direction[1],after.dive.direction[0])
                after=replace(after,dive=replace(after.dive,front=math.cos(roll)))
            if (dive.fall or dive.lead) and start<dive.settled_at<=end or rises:
                # Laid out on the turf its legs are straight whatever the
                # stride was, and it gets up onto both feet from there.
                from body import steady_gait
                standing=steady_gait(after.position,(0.,0.),after.facing,after.height,self.gait.phase,end,self.gait.style)
                return replace(after,gait=replace(standing,arms=self.gait.arms,pelvis=self.gait.pelvis,
                                               arm_rate=(0.,)*4,pelvis_rate=(0.,)*2))
            fade=((1-dive.laid_out(end))/max(1e-9,1-dive.laid_out(start)) if (dive.fall or dive.lead) and end<dive.settled_at
                  else math.exp(-(end-start)/STRIDE_FADE))
            gait=replace(self.gait,phase=phase,velocity=tuple(v*fade for v in self.gait.velocity),**feet)
            if dive.fall or dive.lead:
                # Trunk and arms come to lie along the body too.
                gait=replace(gait,lean=tuple(x*fade for x in gait.lean),chest=tuple(x*fade for x in gait.chest),arms=gait.arms and tuple(x*fade for x in gait.arms),
                             posture=tuple(x*fade for x in gait.posture),brace=tuple(x*fade for x in gait.brace))
            return replace(after, gait=gait)
        from body import step_gait, landed_short, THIGH
        pose=after.position,after.state[2:],after.facing,after.height
        was=self.gait
        # It steps as fast against a body it feels or sees coming as to save itself.
        startled=self.sway is not None and end-self.upset_at<self.latency
        gait=step_gait(was, *pose, start, end, self._met, self._posture(end), 1. if any(self.awaited) or self.sway is not None and not startled else 0.,
                       pressed=self.sway is not None, startled=startled, slow=self.step_slowness, heading=heading,
                       turning=math.remainder(after.facing-self.facing,math.tau)/(end-start),
                       floats=self._floats(start),pace=self._gathers(start)[0])
        after=replace(after, gait=gait)
        if after.jump is not None and start<after.jump.launched_at and was.hop and len(was.hop)==2 and (gait.hop is None or len(gait.hop)>2):
            # Its feet are off the turf: the jump is what they gave it.
            after=replace(after,jump=replace(after.jump,launched_at=end,speed=gait.rise[1],push=(0.,0.),given=(0.,)*4) if gait.hop else None)
        _,rate=self.topples
        tripped=any(getattr(was,side).caught is not None and getattr(gait,side).lift is None for side in ('left','right'))
        short=landed_short(was,gait,*pose,end,rate) if tripped or after.sway is not None else None
        if tripped:
            # Landing short of where it was to hold the body up is so much
            # velocity still to get under (XcoM, Hof 2005).
            rest=after.sway[2:] if after.sway is not None else (0.,)*4
            after=replace(after,sway=(*(w+s*rate for w,s in zip(rest,short)),*rest))
            # With both legs taken from under it, the hips drop meanwhile, and
            # that and its balance decide together whether the step holds it.
            dropping=0.
            if was.rise is not None and was.left.caught is not None and was.right.caught is not None:
                dropping=max(0.,-was.rise[1])/math.sqrt(GRAVITY*self.height)/((HIP_HEIGHT*self.height+was.rise[0])/self.height)/LIMB_SUPPORT
            if after.imbalance+dropping>1: return after._fall(after.sway[:2],end)
        elif short is not None:
            # A step taken for the velocity a knock gave puts the feet back
            # under it, but for what the trunk still turns and as far as the
            # leg could not go where it was needed (Hof et al. 2010).
            ux,uy,*rest=after.sway
            size=math.hypot(ux,uy)
            if size:
                left=max(0.,sum((w+s*rate)*u for w,s,u in zip(rest,short,(ux,uy)))/size**2)
                if after.imbalance>1: return after._fall((ux,uy),end)
                if left<1: after=replace(after,sway=(ux*left,uy*left,*rest))
        if after.jump is None and gait.rise is not None and gait.rise[1]<0 and gait.rise[0]<-THIGH*after.height:
            # Its hips sinking past its knees (stumbling over someone, say),
            # it has fallen: a foot put down by then finds the knee on the turf.
            # The way it was being turned over, if it was.
            turned=after.sway[:2] if after.sway is not None and math.hypot(*after.sway[:2])>.3 else after.state[2:]
            return after._fall(turned,end)
        return after

    def _move(self, start, end, *, metrics=None, **limits):
        dive=self.dive
        if dive and start<dive.ready_at and end>dive.launched_at:
            current=self
            if start<dive.launched_at:
                current=replace(self,dive=None)._move(start,dive.launched_at,metrics=metrics,**limits)
                current=replace(current,dive=dive)
                start=dive.launched_at
            if dive.fall:
                current=current._tumble(start,min(end,dive.ready_at))
                if end<dive.ready_at: return current
                current=replace(current,dive=None,spin=0.)
                return current._move(dive.ready_at,end,metrics=metrics,**limits) if end>dive.ready_at else current
            x,y,vx,vy=current.state
            if start<=dive.launched_at: vx+=dive.push[0]; vy+=dive.push[1]
            grounded=dive.ground_decel and not (dive.fall or dive.lead)
            flight=0. if grounded else max(0.,min(end,dive.landing_at)-start)
            x+=vx*flight; y+=vy*flight
            recovery=max(0.,min(end,dive.ready_at)-max(start,dive.launched_at if grounded else dive.landing_at))
            if recovery and math.hypot(vx,vy)>SPEED_EPSILON:
                # Use the same ground braking law for the landing slide without
                # allowing a new target to accelerate a grounded keeper.
                decel=dive.ground_decel or limits['brake']
                braking=min(recovery,math.hypot(vx,vy)/decel)
                x,y,vx,vy=step_player_si(x,y,vx,vy,x,y,limits['top'],limits['accel'],decel,braking)
            current=replace(current,state=(x,y,vx,vy))
            if end>dive.ready_at:
                return replace(current,dive=None)._move(dive.ready_at,end,metrics=metrics,**limits)
            return current
        jump=self.jump
        if jump and start<jump.landing_at and end>jump.launched_at:
            # Ground movement up to take-off, then free flight: the push is
            # added once, and no cue can change horizontal velocity in the air.
            current=self; gave=jump.given[2:]; wait=max(0.,jump.launched_at-start)
            if wait:
                current=replace(self,jump=None,state=(*self.position,*(v-g for v,g in zip(self.state[2:],gave))))._move(start,jump.launched_at,metrics=metrics,**limits)
                current=replace(current,jump=jump); start=jump.launched_at
            x,y,vx,vy=current.state
            if start<=jump.launched_at:
                if self.gait is not None:
                    # Its legs move it along already as they give the push.
                    from body import spring_carry
                    carry=min(wait/(2 if any(gave) else 1),spring_carry(jump.speed,self.height,math.hypot(vx,vy),self.gait.style))
                    x,y=(q+g*wait+carry*(p-g) for q,g,p in zip((x,y),gave,jump.push))
                vx+=jump.push[0]; vy+=jump.push[1]
            flight=min(end,jump.landing_at)-start
            x,y=clamp(x+vx*flight,0,105),clamp(y+vy*flight,0,68)
            if x in (0,105): vx=0.
            if y in (0,68): vy=0.
            current=replace(current,state=(x,y,vx,vy))
            if end>jump.landing_at:
                return current._move(jump.landing_at,end,metrics=metrics,**limits)
            return current
        if self.swerve is not None and start<self.swerve[1]:
            # Out of something's way first; what it was about waits.
            intent,_=self.swerve; intent=intent if intent.ready_at<=start else self.active
            state,facing,_=predict_player_movement(self.state,self.facing,intent,None,start,end,**limits)
            late=self.pending is not None and self.pending.ready_at<=end
            return replace(self,state=state,facing=facing,active=self.pending if late else self.active,pending=None if late else self.pending)
        if metrics is None:
            state, facing, active = predict_player_movement(
                self.state, self.facing, self.active, self.pending, start, end, **limits)
        else:
            previous=self.state; heading=self.facing; before=start
            for at,state,facing,active in _movement_samples(self.state,self.facing,self.active,self.pending,start,end,**limits):
                dt=at-before
                if dt>0:
                    speed=math.hypot(*state[2:])
                    metrics['ticks']+=1
                    metrics['max_speed_ms']=max(metrics['max_speed_ms'],speed)
                    metrics['max_acceleration_ms2']=max(metrics['max_acceleration_ms2'],math.dist(previous[2:],state[2:])/dt)
                    metrics['max_turn_rate']=max(metrics['max_turn_rate'],abs(math.remainder(facing-heading,math.tau))/dt)
                    # Momentum above a (fatigued) top speed is braked, so bound by the entry speed too.
                    excess=math.dist(previous[:2],state[:2])-max(limits['top'],math.hypot(*previous[2:]))*dt
                    metrics['max_displacement_excess_m']=max(metrics['max_displacement_excess_m'],excess)
                    if excess>1e-8: raise AssertionError('Physical player displacement exceeded speed limit')
                    if self.pending is not None and at<self.pending.ready_at: metrics['waiting_ticks']+=1
                previous,heading,before=state,facing,at
        return replace(self, state=state, facing=facing, active=active,
                       pending=None if active == self.pending else self.pending)

    def advance_many(self, start, times, *, dt=1/240, **limits):
        """``[self.advance(start, t) for t in times]`` in one pass over the movement grid.

        ``advance`` integrates whole grid ticks and then one partial tick up to
        its end time, so every result is the grid state before ``t`` plus that
        same partial tick: identical arithmetic, without re-simulating from
        ``start`` for each time. ``times`` must be ascending.
        """
        if self.dive is not None or self.jump is not None or self.swerve is not None:
            return [self.advance(start, t, **limits) for t in times]
        first = math.floor(start/dt)
        grid = [(start, self.state, self.facing, self.active, self.pending)]
        out = []
        for t in times:
            k = max(0, math.ceil(t/dt)-first-1)
            while len(grid) <= k:
                at, state, facing, active, pending = grid[-1]
                end = max(start, (first+len(grid))*dt)
                if end > at:
                    state, facing, active = step_reacting_player(state, facing, active, pending, at, end-at, **limits)
                    if active == pending: pending = None
                grid.append((end, state, facing, active, pending))
            at, state, facing, active, pending = grid[k]
            if t > at:
                state, facing, active = step_reacting_player(state, facing, active, pending, at, t-at, **limits)
            out.append(self._step_gait(replace(self, state=state, facing=facing, active=active,
                               pending=None if active == self.pending else self.pending), start, t))
        return out

    def target(self, xy, facing, time, delay=0., *, expected_at=None, arrival=None, watch=None):
        old=self.pending or self.active
        if abs(math.remainder(facing-old.facing,math.tau))<=math.radians(.5): facing=old.facing
        intent = PlayerIntent(xy, facing, time, delay, expected_at, arrival, watch)
        if (xy, facing, expected_at, arrival, watch) == (old.target, old.facing, old.expected_at, old.arrival, old.watch):
            return self
        return replace(self, pending=intent)


def jump_height(leap, approach, top):
    """V2 jump execution: best from a controlled run-up (40% of top speed), less standing or sprinting."""
    s=min(1.,max(0.,approach/top))
    return leap['height']*(1-.20*max(0.,1-s/.4)**2
                           -(.40-.15*leap['agility']-.10*leap['balance'])*max(0.,(s-.4)/.6)**2)

