"""Where the ball goes when play stops, and moving it there."""
import ball as ball_logic
from utils import clamp


def restart_spot(kind, team, location):
    """Choose a lawful spot on the 105 x 68 m pitch (IFAB 2026/27, Laws 8, 13–17).

    ``location`` is the observed exit, offence or stoppage location; it is not
    a forecast. This chooses a spot only, not a taker, delivery or readiness.
    A free kick to a defending side inside its own goal area may be placed at
    the offence spot; an attacking indirect kick there has a special spot.
    Dropped-ball location/recipient exceptions are not handled here.
    """
    opposite = 105. if team == 0 else 0.
    x, y = location[:2]
    if kind == 'kick_off': return 52.5, 34.
    if kind == 'goal_kick': return (5.5 if team == 0 else 99.5), 34.
    if kind == 'penalty': return (94. if team == 0 else 11.), 34.
    if kind == 'corner': return opposite, (0. if y < 34. else 68.)
    if kind == 'throw_in': return clamp(x, 0., 105.), (0. if y < 34. else 68.)
    if kind == 'indirect_free_kick' and abs(x-opposite) <= 5.5 and abs(y-34.) <= 9.16:
        return (99.5 if team == 0 else 5.5), y
    if kind in ('free_kick', 'direct_free_kick', 'indirect_free_kick'): return x, y
    raise ValueError(f'Unsupported restart spot: {kind}')


class Restarts:
    def award(self,kind,team,reason):
        if self.next_restart is None: self.next_restart=(kind,team,reason)

    def physical_path(self,team,player,origin,terminal,reason,technique,direct_goal=True):
        edge=None
        boundary=terminal is not None and terminal.get('side') is not None
        if boundary:
            kind,restart_team=ball_logic.boundary_restart(terminal,team,direct_goal)
            edge='side' if terminal['kind']=='touchline' else 'far' if terminal['side']==('x_max' if team==0 else 'x_min') else 'near'
            if kind=='kick_off':
                reason=('pass' if technique=='short' else technique)+' crossed goal line'
                scored=1-restart_team
                self.score[scored]+=1
                own=scored!=team
                self.stats[player]['own_goals' if own else 'goals']+=1
                keeper=next((k for k in self.line[restart_team] if self.role(k)=='GK'),None)
                if keeper: self.stats[keeper]['goals_conceded']+=1
                self.record.goals.append(dict(minute=self.minute,team=self.sides[scored],player=self.player(player)['name'],type='own_goal' if own else 'open_play',technique=technique,assist=None))
                self.record.events.append([self.minute,'goal',self.sides[scored],self.player(player)['name']])
            self.award(kind,restart_team,reason)
        self.record.ball_paths.append(dict(minute=self.minute,reason=reason,start=origin,end=list(self.ball_state.position[:2]),last_touch=self.sides[team],boundary=edge,physics=terminal))
        return restart_team if boundary else None

    def reset_ball_state(self,xy, reason, action=None):
        self.shadow.reset_counts[reason]+=1
        if self.shadow_movement:
            self.shadow.reset_details.append(dict(time=self.clock,action=action or reason,origin=self.ball_state.position,destination=(*xy,ball_logic.BALL_RADIUS),velocity=self.ball_state.velocity,airborne=self.ball_state.position[2]>ball_logic.BALL_RADIUS+1e-9))
        self.ball_state=ball_logic.BallState((*xy,ball_logic.BALL_RADIUS))

    def locate(self,team,depth,wide,reason='legacy_locate',action=None):
        xy=list(self.ball_state.position[:2])
        ball_logic.locate(xy, team, depth, wide)
        self.reset_ball_state(xy, reason, action)

    def ball_path(self,team, dx, dy, reason):
        xy=list(self.ball_state.position[:2])
        out=ball_logic.ball_path(xy, self.record.ball_paths, self.minute, self.sides, self.award, team, dx, dy, reason)
        self.reset_ball_state(xy, 'legacy_ball_path', reason)
        return out

    def inaccurate_path(self,team,depth,wide,reason,skill,pressure,spread):
        return ball_logic.inaccurate_path(self.ball_state.position[:2], self.dice.restarts, self.ball_path, team, depth, wide, reason, skill, pressure, spread)

    def deflect_path(self,team,reason,incoming,force,angle,skill,proximity=1):
        return ball_logic.deflect_path(self.dice.restarts, self.ball_path, team, reason, incoming, force, angle, skill, proximity)

    def tackle_path(self,team,kind,defender,attacker,contested=False):
        return ball_logic.tackle_path(self.eff, self.deflect_path, team, kind, defender, attacker, contested)

    def in_box(self,team):
        return ball_logic.in_box(self.ball_state.position[:2], team)
