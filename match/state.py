"""What the steps of a match share, grouped by how long it lasts.

Whole match:  Dice, Record, Shadow
One attack:   Attack (self.attack)
Within one:   Chain, Shot, BoundedRun, handed from step to step

Those made afresh each time have no defaults, so reading a value that no step
has set yet is an error, never something left over from an earlier attack."""
import math
import random
from collections import Counter
from dataclasses import dataclass


class Dice:
    """Separate random streams, so that a change to one part of play leaves the others' luck alone."""

    def __init__(self,season,home,away,match):
        def stream(name): return random.Random(f"{season['seed']}:{season['day']}:{home}:{away}:{name}")
        self.match=match    # the caller's own
        self.defending=random.Random(match.getstate()[1][1])
        self.detail=stream('detail')
        self.shots=stream('shots')
        self.strikes=stream('shot_physics')
        self.duels=stream('duels')
        self.aerials=stream('aerial')
        self.restarts=stream('restarts')
        self.moves=stream('movement')
        self.passes=stream('passes')
        self.pass_physics=stream('pass_physics')
        self.touches=stream('touches')
        self.delivery_shadow=stream('delivery_shadow')
        self.cross_physics=stream('cross_physics')
        self.discipline=stream('discipline')
        self.time_wasting=stream('game_management')
        self.timing=stream('timing')


class Record:
    """What happened, for the match report. Pairs are by side: home, away."""

    def __init__(self):
        self.shots=[]; self.passes=[]; self.dribbles=[]; self.runs=[]; self.tackles=[]; self.defending=[]; self.aerials=[]; self.restarts=[]; self.loose_ball_duels=[]
        self.ball_paths=[]
        self.goals=[]; self.events=[]
        self.xg=[0.,0.]; self.possessions=[0,0]
        self.zones=[Counter(),Counter()]
        self.penalty_offenders=Counter()
        self.counts=Counter()
        self.sequence_lengths=[]
        # The managers read these two back to diagnose what goes wrong.
        self.recent_shots=[[],[]]; self.turnovers=[[],[]]


def keeper_time_expired(control_at, now):
    """Law 12: more than eight seconds since actual hand/arm control began."""
    return now>control_at+8.


def restart_countdown_expired(signal_at, now, *, taking=False):
    """2026/27 deliberate-delay countdown, after the referee's warning.

    Taking a throw-in/goal kick already in progress at expiry is not penalised.
    This timer does not decide that a delayed restart warranted a warning.
    """
    return not taking and now>=signal_at+5.


class HalfTiming:
    """Law 7 accounting over the match's existing clock, not a second clock.

    The caller records observed time lost to eligible causes (injuries, team
    changes, disciplinary action, celebrations, reviews, deliberate delay,
    etc.). Ordinary time with the ball out is not automatically all added on.
    Referee judgement of eligibility and the live match wiring are separate.
    Times are absolute seconds on the same clock; a new half has a new ledger.
    """
    def __init__(self,start,seconds=45*60):
        if not math.isfinite(start) or not math.isfinite(seconds) or start<0 or seconds<=0:
            raise ValueError('Invalid half timing')
        self.start=start
        self.regulation_end=start+seconds
        self.losses=[]
        self.announced=0.

    def record_loss(self,start,end,reason):
        if not math.isfinite(start) or not math.isfinite(end) or start<self.start or end<start or not reason:
            raise ValueError('Invalid lost-time interval')
        self.losses.append((start,end,reason))

    def lost_between(self,start,end):
        """Union of elapsed intervals: simultaneous causes count only once."""
        end=max(start,end)
        spans=sorted((max(start,a),min(end,b)) for a,b,_ in self.losses if a<end and b>start)
        total=0.
        covered=start
        for a,b in spans:
            total+=max(0.,b-max(a,covered))
            covered=max(covered,b)
        return total

    def announce(self,minimum_seconds):
        if not math.isfinite(minimum_seconds) or minimum_seconds<self.announced:
            raise ValueError('Announced additional time cannot decrease')
        self.announced=minimum_seconds

    def deadline(self,now):
        """No compensation between halves; losses during added time extend it."""
        regular=self.lost_between(self.start,min(now,self.regulation_end))
        extra=self.lost_between(self.regulation_end,now)
        return self.regulation_end+max(regular,self.announced)+extra

    def finished(self,now,*,penalty_pending=False):
        # A penalty due before the end, including a retake, must be completed.
        return not penalty_pending and now>=self.regulation_end and now+1e-9>=self.deadline(now)


class Shadow:
    """How far the physical players are from where the statistical match has them."""

    def __init__(self):
        self.time=None  # the players have been moved up to here
        self.samples=0; self.error=0.; self.max_error=0.; self.max_speed=0.; self.max_excess=0.; self.seconds=0.
        self.errors=[]; self.target_errors=[]; self.target_jumps=[]; self.worst=[]
        self.reset_counts=Counter(); self.reset_details=[]


@dataclass(init=False,repr=False,slots=True)
class Attack:
    """One side's spell with the ball, from start to shot or loss."""
    restart_pass_recorded: bool
    from_restart: tuple | None      # (kind, side, reason) of the restart it began with
    goal_kick: int | None           # the side taking a goal kick, if it began with one
    rebound: tuple | None           # (side, player) following up a poor clearance
    set_piece: str | None           # the corner, penalty or free kick the chance comes from
    attackers: list                 # without goalkeepers
    defenders: list
    keepers: list
    creator: str | None             # who makes the chance
    next_side: int | None           # who has the ball next if no chance comes of it
    counterattack: bool
    zone: int                       # -1 left, 0 centre, 1 right
    zone_name: str
    wide: bool
    marker: str                     # who defends against the creator, later the shooter
    support: float                  # defenders near the ball
    overload: float                 # attackers to spare in the zone
    aerial_edge: float              # best header of the ball against theirs
    early_delivery: bool
    shooter: str
    central: list                   # who a cross can look for
    cross: bool
    aerial: bool                    # the cross is in the air
    second_ball: bool
    delivery: dict | None           # record of the pass before the shot

    @property
    def restarted_by(self):
        """The kind of restart it began with, if any."""
        return self.from_restart[0] if self.from_restart else None


@dataclass(init=False,repr=False,slots=True)
class Chain:
    """Passes in a row while building up. The later fields are about the pass being played."""
    step: int                       # passes and duels so far
    goal_kick: bool                 # it begins with a goal kick
    throw_in: bool                  # it begins with a throw-in
    carrier: str
    options: list
    receiver: str
    nearby: list                    # the two closest defenders
    pressure: float
    kind: str
    long_goal_kick: bool
    high_kind: str | None           # what a pass in the air counts as in a header
    pass_origin: list
    depth: float                    # of the receiver, later the carrier: 0 own goal, 1 theirs
    complete: bool
    execution: dict | None          # what the ball physics made of a ground pass
    terminal: dict | None           # how that pass ended
    long_shadow: dict | None

    @property
    def from_goal_kick(self): return self.goal_kick and self.step==0

    @property
    def from_throw_in(self): return self.throw_in and self.step==0

    @property
    def recorded_kind(self): return 'throw_in' if self.from_throw_in else self.kind


@dataclass(init=False,repr=False,slots=True)
class Shot:
    quality: float                  # expected goals
    error: bool                     # a defender's mistake led to it
    flair: float
    technique: str
    headed: bool
    record: dict
    gk: str | None
    keeper: float                   # the goalkeeper's rating
    chance: float                   # of scoring if not blocked


@dataclass(init=False,repr=False,slots=True)
class BoundedRun:
    """A short physical run. From ``carrier`` on, it is about the action being chosen."""
    frame: object                   # PhysicalFrame the run has reached
    actions: list
    restart_setups: list
    restart_kind: str | None         # pending first delivery from a known restart
    stop: str                       # why it ended
    carrier: str
    origin: tuple
    options: list
    defenders: list
    rivals: list                    # defenders and their keeper
    marker: str | None
    nearest: float                  # m to the marker
    surface: object
    live_choice: bool               # carries and shots may be weighed too
    receiver: str | None
    target: tuple | None
    delivery: object
    intention: object
    shooting: bool
    selected: object
    preferences: object
    decision_scores: list
    event: dict
    outcome: dict
