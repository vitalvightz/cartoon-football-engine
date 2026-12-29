"""Where the ball goes when play stops, and moving it there."""
import math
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


def dropped_ball_restart(stopped_at, last_touch_team, *, possession_team=None, interference_at=None):
    """Law 8: recipient team, location, and whether the recipient must be the keeper.

    ``possession_team`` is the team that retained/would have gained possession
    (including the next restart), if established; do not guess it here. Where
    an official/outside agent interfered, use the location of the interference.
    """
    spot=tuple((stopped_at if interference_at is None else interference_at)[:2])
    for team in (0,1):
        if ball_logic.in_box(spot,team): return team,spot,True
    team=last_touch_team if possession_team is None else possession_team
    if team not in (0,1): raise ValueError('Dropped ball needs a recipient team')
    return team,spot,False


def restart_player_ready(kind, team, spot, player_team, position):
    """Point-position restrictions for an ordinary non-taker at a set restart.

    IFAB Laws 8, 13–17. For a penalty the defending keeper is handled separately
    (their feet, not their centre, must be judged). Quick restarts with players
    unable to retreat are also separate referee decisions. This checks geometry
    only; it does not move anybody, whistle or authorise a kick.
    """
    x,y=position[:2]
    if not (0. <= x <= 105. and 0. <= y <= 68.): return False
    distance=math.dist(spot[:2],(x,y))
    # Numerical roundoff at an exact legal distance, not an officiating margin.
    eps=1e-9
    opponent=player_team!=team
    if kind=='kick_off':
        own_half=x<=52.5 if player_team==0 else x>=52.5
        return own_half and (not opponent or distance>=9.15-eps)
    if kind=='penalty':
        behind=x<spot[0] if team==0 else x>spot[0]
        return behind and distance>=9.15-eps and not ball_logic.in_box((x,y),1-team)
    if kind=='dropped_ball': return distance>=4.-eps
    if kind=='goal_kick': return not opponent or not ball_logic.in_box((x,y),team)
    if kind=='corner':
        corner=(105. if team==0 else 0.,0. if spot[1]<34. else 68.)
        return not opponent or math.dist(corner,(x,y))>=10.15-eps   # 9.15 m from the 1 m corner arc
    if kind=='throw_in':
        return not opponent or math.dist((spot[0],0. if spot[1]<34. else 68.),(x,y))>=2.-eps
    if kind in ('free_kick','direct_free_kick','indirect_free_kick'):
        if not opponent: return True
        if ball_logic.in_box(spot,team) and ball_logic.in_box((x,y),team): return False
        on_goal_line=x==(105. if team==0 else 0.) and abs(y-34.)<=3.66
        return distance>=9.15-eps or on_goal_line
    raise ValueError(f'Unsupported restart: {kind}')


def restart_double_touch(kind, team, *, accidental_penalty=False, scored=False):
    """Ordinary repeat touch before any other player, during the match.

    The caller establishes the actual touch and that it is not a handball
    offence. Penalty shoot-outs and advantage are handled separately. A dropped
    ball is not taken by a player; its own two-player goal rule is in bounds.py.
    """
    if kind=='dropped_ball': return None
    if kind=='penalty' and accidental_penalty and scored: return 'penalty',team
    if kind in ('kick_off','goal_kick','corner','throw_in','free_kick',
                'direct_free_kick','indirect_free_kick','penalty'):
        return 'indirect_free_kick',1-team
    raise ValueError(f'Unsupported restart: {kind}')


def delayed_restart(kind, team):
    """2026/27: an observed deliberate delay and expired five-second warning.

    Not a blanket time limit on taking every restart. The actual countdown and
    judgement of delay belong to the referee/clock, not this consequence.
    """
    if kind=='throw_in': return 'throw_in',1-team
    if kind=='goal_kick': return 'corner',1-team
    raise ValueError(f'No five-second countdown for {kind}')


class Restarts:
    def award(self,kind,team,reason):
        if self.next_restart is None: self.next_restart=(kind,team,reason)

    def physical_path(self,team,player,origin,terminal,reason,technique,direct_goal=True,*,resolved_restart=None,untouched_restart=None):
        edge=None
        boundary=terminal is not None and terminal.get('side') is not None
        if boundary:
            kind,restart_team=resolved_restart or ball_logic.boundary_restart(terminal,team,direct_goal,untouched_restart=untouched_restart)
            edge='side' if terminal['kind']=='touchline' else 'far' if terminal['side']==('x_max' if team==0 else 'x_min') else 'near'
            if kind=='kick_off':
                reason=('pass' if technique=='short' else technique)+' crossed goal line'
                scored=1-restart_team
                self.score[scored]+=1
                own=scored!=team
                self.stats[player]['own_goals' if own else 'goals']+=1
                keeper=next((k for k in self.line[restart_team] if self.role(k)=='GK'),None)
                if keeper: self.stats[keeper]['goals_conceded']+=1
                self.record.goals.append(dict(minute=self.minute,team=self.sides[scored],player=self.player(player)['name'],type='own_goal' if own else 'open_play',technique=technique,assist=None,player_id=player,assist_id=None))
                self.record.events.append([self.minute,'goal',self.sides[scored],self.player(player)['name']])
            self.award(kind,restart_team,reason)
        self.record.ball_paths.append(dict(minute=self.minute,reason=reason,start=origin,end=list(self.ball_state.position[:2]),last_touch=self.sides[team],last_touch_player_id=player,boundary=edge,physics=terminal))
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
