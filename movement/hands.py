"""What arms, hands and wrists are doing."""
import math
from dataclasses import dataclass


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
class Swung:
    """An arm that something has knocked out of its pose (native/physics/swings.cpp),
    in its own body's frame: forward, left, up."""
    turn: tuple = (0.,0.,0.)        # its shoulder, about which axis and by how much, radians
    bend: float = 0.                # its elbow, radians more than its pose has it
    turning: tuple = (0.,0.,0.)     # how fast those change, 1/s
    bending: float = 0.
    went: tuple = (0.,0.,0.)        # how fast its shoulder went, across the pitch, m/s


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
