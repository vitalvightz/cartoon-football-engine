"""Playing a match: match(season, home, away, random).

state.py       What the steps share: random streams, records, and one attack, chain or shot.
setup.py       What a match starts with.
players.py     Player lookups: ratings, roles, positions, tiredness, body limits.
management.py  Managers: tactics, formations, substitutions, pressing.
referee.py     Fouls, cards, penalties and tempers.
restarts.py    Where the ball goes when play stops, and moving it there.
duelling.py    Tackles, headers and loose balls in the statistical match.
passes.py      Choosing, recording, reading and cutting out passes.
physical.py    Playing actions through the physics: shapes, support, pressing, shadow runs.
possession.py  Starting a possession: who has the ball and where everyone stands.
bounded.py     Short physical runs, used by tests and benchmarks.
build_up.py    Passing and carrying until a chance opens.
chances.py     Turning possession into a chance.
crossing.py    Crosses.
shooting.py    Shots and what comes of them.
reporting.py   Ratings and the match record.

play() below is the order of events in a match, play_attack() in one attack.
Sides are numbered: 0 home, 1 away."""
from copy import deepcopy
import math
from .setup import Setup
from .players import Players
from .management import Management
from .referee import Referee
from .restarts import Restarts
from .duelling import Duelling
from .passes import Passes
from .physical import Physical
from .possession import Possession
from .bounded import Bounded
from .build_up import BuildUp
from .chances import Chances
from .crossing import Crossing
from .shooting import Shooting
from .reporting import Reporting


class Match(Setup, Players, Management, Referee, Restarts, Duelling, Passes, Physical, Possession, Bounded, BuildUp, Chances, Crossing, Shooting, Reporting):
    """One match. Its files each hold the part of the play they are named after;
    what they share lives on self, grouped by how long it lasts in state.py."""

    def __init__(self,season,home,away,dice,shadow_movement,shadow_contacts,physical_pass_limit,physical_possession_phase,physical_scenario,physical_mixed_actions):
        self.season=season; self.home=home; self.away=away
        self.shadow_movement=shadow_movement
        self.shadow_contacts=shadow_contacts
        self.physical_pass_limit=physical_pass_limit
        self.physical_possession_phase=physical_possession_phase
        self.physical_scenario=physical_scenario
        self.physical_mixed_actions=physical_mixed_actions
        self.prepare(dice)

    def play(self):
        for self.minute in range(1,91):
            self.manage_teams()
            if self.minute in (1,46) or self.next_restart is not None or not getattr(self,'physical_loose',False):
                self.make_substitutions()

            for t in (0,1):
                if self.shape_keys[t]!=(tuple(self.line[t]),self.shapes[t]):
                    self.assignments[t]=self.assign(self.line[t],self.shapes[t]); self.refresh(t); self.shape_keys[t]=(tuple(self.line[t]),self.shapes[t])
            self.adjust_pressing()
            self.tire_players()
            if not self.line[0] or not self.line[1]: break
            if self.minute in (1,46):
                self.clock=(self.minute-1)*60
                self.shadow.time=None
                self.physical_players.clear()
                self.physical_states_at_commit.clear()
            first=True
            while self.clock<self.minute*60:
                ready=self.start_attack(first); first=False
                if not ready: continue
                if self.physical_pass_limit is not None: return self.play_bounded()
                self.play_attack()
        return self.report()

    def play_attack(self):
        """From build-up to shot. Any step may end it."""
        attack=self.attack
        # Each minute contains several short possession chains. A failed pass ends its chain.
        attack.creator=None; attack.set_piece=None; attack.next_side=None
        if attack.restarted_by in ('corner','penalty','direct_free_kick'):
            attack.set_piece=attack.from_restart[0]; attack.creator=max(attack.attackers,key=lambda k:self.player(k)['penalty' if attack.set_piece=='penalty' else 'free_kicks' if attack.set_piece=='direct_free_kick' else 'delivery'])
        if attack.restarted_by=='free_kick':
            x,y=self.ball_state.position[:2]
            taker=max(attack.attackers,key=lambda k:self.eff(k,'free_kicks'))
            if math.hypot((105 if self.attacking==0 else 0)-x,y-34)<=28 and abs(y-34)<=15 and self.dice.detail.random()<self.eff(taker,'decision')/100:
                attack.set_piece='direct_free_kick'; attack.creator=taker
        self.build_up()
        if attack.rebound: attack.creator=attack.rebound[1]; self.holder=attack.creator
        if attack.creator is not None: self.clock+=self.dice.timing.uniform(1,4) if attack.rebound else self.dice.timing.uniform(4,10)
        self.advance_shadow(self.clock)
        if self.next_restart is not None: return
        if attack.creator is None: self.transition=attack.next_side; return
        if self.try_simulation(): return
        self.read_chance()
        if self.stray_incidents(): return
        attack.aerial_edge=max(self.eff(k,'aerial') for k in attack.attackers)-max(self.eff(k,'aerial') for k in attack.defenders)
        self.make_runs()
        attack.early_delivery=not attack.rebound and (attack.set_piece in ("corner","indirect_free_kick") or (attack.set_piece is None and abs(self.ball_state.position[1]-34)>=7 and (self.ball_state.position[0] if self.attacking==0 else 105-self.ball_state.position[0])>=52.5 and self.dice.match.random()<self.delivery_chance()))
        # Each minute samples a possession, then a contest, then a possible shot.
        if not attack.rebound and not attack.early_delivery and attack.set_piece is None and attack.overload<-.5 and self.pressure_reach(attack.marker,self.defending)>.5:
            self.holder=attack.creator; self.transition=self.attacking; self.record.counts["possession_recycles"]+=1; return
        if attack.set_piece is None and self.beat_marker(): return
        if self.next_restart is not None: return
        if attack.set_piece:
            self.stats[attack.creator][attack.set_piece+"s_taken"]+=1
        if not attack.rebound and attack.set_piece is None and len(attack.attackers)>1 and self.make_through_run(): return
        self.pick_shooter()
        if attack.cross and self.cross_ball(): return
        if not attack.rebound and attack.set_piece not in ("penalty","direct_free_kick") and self.dice.match.random()>(.72 if attack.set_piece=='corner' else .84)+.04*self.has(attack.shooter,'longshot'): return
        if not attack.cross and not attack.second_ball and attack.creator!=attack.shooter and self.final_pass(): return
        # Shot quality is separate from finishing and goalkeeper ability.
        shot=self.size_up_shot()
        self.strike_shot(shot)
        self.settle_shot(shot)


def match(s,h,a,r,*,shadow_movement=False, shadow_contacts=False, physical_pass_limit=None, physical_possession_phase=True, physical_scenario=None, physical_mixed_actions=False):
    # Bounded validation only; never enter legacy play after physical execution.
    if physical_mixed_actions and physical_pass_limit is None:
        raise ValueError('Mixed actions require a bounded physical run')
    if physical_pass_limit is not None:
        if type(physical_pass_limit) is not int or physical_pass_limit<=0:
            raise ValueError('Physical pass limit must be a positive integer')
        s=deepcopy(s)
        r=deepcopy(r)
        shadow_movement=True
    if shadow_contacts and not shadow_movement and physical_pass_limit is not None:
        raise ValueError('Contact shadow requires movement shadow')
    shadow_movement=True
    report = Match(s,h,a,r,shadow_movement,shadow_contacts,physical_pass_limit,physical_possession_phase,physical_scenario,physical_mixed_actions).play()
    if physical_pass_limit is None:
        from stats.report_playerank import playerank_report
        report['playerank_v7c'] = playerank_report(report)
        from stats.playerank_ratings import ratings
        report['playerank_ratings'] = ratings(report, (-0.021766171771593103, 0.11671092742208865))
    return report
