"""One moment of the match: ball, players and clock."""
import math
from ball import BallState, boundary_restart
from collections.abc import Mapping
from dataclasses import dataclass
from utils import replace
from movement import PhysicalPlayer
from types import MappingProxyType

@dataclass(frozen=True)
class PhysicalFrame:
    """A whole-action snapshot: ball, roster and ownership on one clock.

    No reception placement or legacy outcome is permitted in this frame.
    A loose ball preserves its original clock and momentum for continuation.
    """
    ball: BallState
    players: Mapping[str,PhysicalPlayer]
    time_origin: float
    holder: str | None
    last_touch: str | None
    restart: tuple | None

    @property
    def clock(self):
        return self.time_origin+self.ball.elapsed

    @classmethod
    def from_trace(cls, initial, final, before, after, terminal, *, time_origin, last_touch, teams, direct_goal=True, untouched_restart=None):
        if final.elapsed<initial.elapsed or before.keys()!=after.keys() or set(after)!=set(teams):
            raise ValueError('Physical action must advance the complete roster together')
        if not math.isfinite(time_origin):
            raise ValueError('Invalid physical match clock')
        if last_touch is not None and last_touch not in after:
            raise ValueError('Last touch must be an active player')
        holder=None;restart=None
        if terminal is not None:
            if (not math.isfinite(terminal['time']) or not all(math.isfinite(x) for x in terminal['position'])
                    or abs(terminal['time']-final.elapsed)>1e-8 or math.dist(terminal['position'],final.position)>1e-8):
                raise ValueError('Outcome does not match the physical endpoint')
            if terminal['kind']=='controlled':
                holder=terminal['player']
                if holder not in after or holder!=last_touch:
                    raise ValueError('Control must follow an actual touch')
            elif terminal['kind']=='offside':
                player=terminal['player']
                if player not in teams or player!=last_touch:
                    raise ValueError('Offside must follow the flagged player’s actual touch')
                restart=('indirect_free_kick',1-teams[player])
            elif terminal.get('side') is not None:
                if last_touch is None: raise ValueError('Boundary requires a last touch')
                restart=boundary_restart(terminal,teams[last_touch],direct_goal,untouched_restart=untouched_restart)
            else:
                raise ValueError('Unresolved contact cannot commit a terminal outcome')
        return cls(final,MappingProxyType(dict(after)),time_origin,holder,last_touch,restart)

    def launch(self,kicker,velocity,spin=(0.,0.,0.)):
        """A controlled player may strike from the actual ball position only."""
        if self.restart is not None or self.holder is None or kicker!=self.holder:
            raise ValueError('Cannot strike without physical control or during a restart')
        return replace(self.ball,velocity=velocity,spin=spin,ticks=0,tick_fraction=1.),self.clock
