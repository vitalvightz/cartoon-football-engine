"""Playing a match: match(season, home, away, random).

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

play() below is the order of events, minute by minute and possession by possession."""
import discipline
from copy import deepcopy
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
    what they share (the score, the ball, who has it ...) lives on self."""

    def __init__(self,s,h,a,r,shadow_movement,shadow_contacts,physical_pass_limit,physical_possession_phase,physical_scenario,physical_mixed_actions):
        self.s=s
        self.h=h
        self.a=a
        self.r=r
        self.shadow_movement=shadow_movement
        self.shadow_contacts=shadow_contacts
        self.physical_pass_limit=physical_pass_limit
        self.physical_possession_phase=physical_possession_phase
        self.physical_scenario=physical_scenario
        self.physical_mixed_actions=physical_mixed_actions
        self.prepare()

    def play(self):
        for self.minute in range(1,91):
            self.manage_teams()
            self.make_substitutions()

            for t in (0,1):
                if self.shape_keys[t]!=(tuple(self.line[t]),self.shapes[t]):
                    self.assignments[t]=self.assign(self.line[t],self.shapes[t]); self.refresh(t); self.shape_keys[t]=(tuple(self.line[t]),self.shapes[t])
            self.adjust_pressing()
            self.tire_players()
            if not self.line[0] or not self.line[1]: break
            if self.minute in (1,46):
                self.clock=(self.minute-1)*60
                self.shadow_time=None
            phase=0
            while self.clock<self.minute*60:
                phase+=1
                self.advance_shadow(self.clock)
                self.clock+=self.timing_rng.uniform(.5,1.5)  # Control and orientation between actions.
                for t in (0,1): self.assignments[t]=self.assignments[t] if self.shape_keys[t] is None else self.phase_assignments[t]['base']
                previous_team=self.possession_team
                if self.transition is not None: self.possession_team=self.transition
                if self.possession_team!=previous_team: self.holder=None
                self.i=self.possession_team; self.j=1-self.i; self.poss[self.i]+=1
                if self.goal_kick_team is not None: self.award('goal_kick',self.goal_kick_team,'missed shot')
                self.goal_kick_team=None
                if phase==1 and self.minute in (1,46):
                    self.next_restart=None
                    self.award('kick_off',self.kickoff_team if self.minute==1 else 1-self.kickoff_team,'start of half')
                self.active_restart=self.next_restart; self.next_restart=None
                self.goal_kick=self.active_restart[1] if self.active_restart and self.active_restart[0]=='goal_kick' else None
                self.restart_play()
                if self.goal_kick is not None:
                    self.poss[self.i]-=1; self.i=self.goal_kick; self.j=1-self.i; self.poss[self.i]+=1; self.transition=None
                self.pending=self.clearance_chance; self.clearance_chance=None
                if self.active_restart: self.pending=None
                if self.pending and self.pending[1] in self.line[self.pending[0]]:
                    self.poss[self.i]-=1; self.i=self.pending[0]; self.j=1-self.i; self.poss[self.i]+=1; self.transition=self.i
                else: self.pending=None
                self.possession_team=self.i
                self.tracking.clear()
                self.take_positions()
                self.advance_shadow(self.clock,observe=False)
                # Initialise entrants and legal kickoff resets only; never copy tactical moves.
                self.place_newcomers()
                self.recovery_runs()
                self.advance_shadow(self.clock,'kickoff' if self.active_restart and self.active_restart[0]=='kick_off' else 'formation_and_recovery')
                if self.transition==self.i and self.i!=previous_team: self.coordinated['counterattacks']+=1
                else: self.transition=None
                self.assignments[self.i]=self.phase_assignments[self.i]['attack']; self.assignments[self.j]=self.phase_assignments[self.j]['defend']
                for t in (self.i,self.j):
                    for k in self.line[t]:
                        minutes=self.P[k].setdefault('role_minutes',{}); pos=self.role(k); minutes[pos]=minutes.get(pos,0)+(1 if phase==1 else 0)
                self.attackers=[k for k in self.line[self.i] if self.role(k)!='GK']; self.defenders=[k for k in self.line[self.j] if self.role(k)!='GK']; self.keepers=[k for k in self.line[self.j] if self.role(k)=='GK']
                if not self.attackers or not self.defenders: continue
                if self.physical_pass_limit is not None:
                    return self.play_bounded()

                # Each minute contains several short possession chains. A failed pass ends its chain.
                self.creator=None; self.restart=None; self.next_transition=None
                if self.active_restart and self.active_restart[0] in ('corner','penalty','direct_free_kick'):
                    self.restart=self.active_restart[0]; self.creator=max(self.attackers,key=lambda k:self.p(k)['delivery'])
                self.build_up()
                if self.pending: self.creator=self.pending[1]; self.holder=self.creator
                if self.creator is not None: self.clock+=self.timing_rng.uniform(1,4) if self.pending else self.timing_rng.uniform(4,10)
                self.advance_shadow(self.clock)
                if self.next_restart is not None: continue
                if self.creator is None: self.transition=self.next_transition; continue
                q=self.p(self.creator)
                if self.tempted(self.creator,self.i,'simulation',.003):
                    self.stats[self.creator]['dives']+=1
                    if discipline.sees('simulation',self.referee,self.discipline_rng.random()):
                        self.misconduct(self.creator,self.i,'diving to win a free kick'); self.transition=self.j; continue
                    if self.discipline_rng.random()<.3:
                        # Taken in, he gives what he thinks he saw; otherwise play goes on.
                        self.stats[self.creator]['dives_rewarded']+=1
                        self.award('penalty' if self.in_box(self.j) else 'free_kick',self.i,'simulation'); continue
                self.read_chance()
                if self.stray_incidents(): continue
                self.aerial_edge=max(self.eff(k,'aerial') for k in self.attackers)-max(self.eff(k,'aerial') for k in self.defenders)
                self.make_runs()
                self.early_delivery=not self.pending and (self.restart in ("corner","indirect_free_kick") or (self.restart is None and abs(self.ball_state.position[1]-34)>=7 and (self.ball_state.position[0] if self.i==0 else 105-self.ball_state.position[0])>=52.5 and self.r.random()<self.delivery_chance()))
                # Each minute samples a possession, then a contest, then a possible shot.
                if not self.pending and not self.early_delivery and self.restart is None and self.overload<-.5 and self.pressure_reach(self.marker,self.j)>.5:
                    self.holder=self.creator; self.transition=self.i; self.coordinated["possession_recycles"]+=1; continue
                if self.beat_marker(): continue
                if self.next_restart is not None: continue
                if self.restart:
                    self.creator=max(self.attackers,key=lambda k:self.p(k)["penalty" if self.restart=="penalty" else "delivery"]); self.stats[self.creator][self.restart+"s_taken"]+=1
                run=None; runner=None
                if not self.pending and self.restart is None and len(self.attackers)>1:
                    if self.make_through_run(): continue
                self.pick_shooter()
                if self.cross:
                    if self.cross_ball(): continue
                if not self.pending and self.restart not in ("penalty","direct_free_kick") and self.r.random()>(.72 if self.restart=='corner' else .84)+.04*self.has(self.shooter,'longshot'): continue
                if not self.cross and not self.second_ball and self.creator!=self.shooter:
                    if self.final_pass(): continue
                # Shot quality is separate from finishing and goalkeeper ability.
                self.size_up_shot()
                self.strike_shot()
                if self.settle_shot(): continue
        return self.report()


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
    if shadow_contacts and not shadow_movement:
        raise ValueError('Contact shadow requires movement shadow')
    return Match(s,h,a,r,shadow_movement,shadow_contacts,physical_pass_limit,physical_possession_phase,physical_scenario,physical_mixed_actions).play()
