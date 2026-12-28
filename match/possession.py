"""Starting a possession: who has the ball and where everyone stands."""
import math
import movement
from utils import clamp
from .state import Attack


class Possession:
    def start_attack(self,first):
        """Decide who has the ball, stand everyone in place and open an Attack.
        ``first``: of this minute. False if a side has nobody left to play it."""
        self.advance_shadow(self.clock)
        self.clock+=self.dice.timing.uniform(.5,1.5)  # Control and orientation between actions.
        for t in (0,1): self.assignments[t]=self.assignments[t] if self.shape_keys[t] is None else self.phase_assignments[t]['base']
        previous_team=self.possession_team
        if self.transition is not None: self.possession_team=self.transition
        if self.possession_team!=previous_team and self.holder not in self.line[self.possession_team]: self.holder=None
        self.attacking=self.possession_team; self.defending=1-self.attacking; self.record.possessions[self.attacking]+=1
        if self.goal_kick_team is not None: self.award('goal_kick',self.goal_kick_team,'missed shot')
        self.goal_kick_team=None
        if first and self.minute in (1,46):
            self.next_restart=None
            self.award('kick_off',self.kickoff_team if self.minute==1 else 1-self.kickoff_team,'start of half')
        attack=self.attack=Attack()
        attack.restart_pass_recorded=False
        attack.from_restart=self.next_restart; self.next_restart=None
        attack.goal_kick=attack.from_restart[1] if attack.restarted_by=='goal_kick' else None
        self.restart_play()
        if attack.goal_kick is not None:
            self.give_ball_to(attack.goal_kick); self.transition=None
        attack.rebound=self.clearance_chance; self.clearance_chance=None
        if attack.from_restart: attack.rebound=None
        if attack.rebound and attack.rebound[1] in self.line[attack.rebound[0]]:
            self.give_ball_to(attack.rebound[0]); self.transition=self.attacking
        else: attack.rebound=None
        self.possession_team=self.attacking
        self.tracking.clear()
        self.take_positions()
        self.advance_shadow(self.clock,observe=False)
        # Initialise entrants and legal kickoff resets only; never copy tactical moves.
        self.place_newcomers()
        self.recovery_runs()
        self.advance_shadow(self.clock,'kickoff' if attack.restarted_by=='kick_off' else 'formation_and_recovery')
        if self.transition==self.attacking and self.attacking!=previous_team: self.record.counts['counterattacks']+=1
        else: self.transition=None
        self.assignments[self.attacking]=self.phase_assignments[self.attacking]['attack']; self.assignments[self.defending]=self.phase_assignments[self.defending]['defend']
        for t in (self.attacking,self.defending):
            for k in self.line[t]:
                minutes=self.players[k].setdefault('role_minutes',{}); pos=self.role(k); minutes[pos]=minutes.get(pos,0)+(1 if first else 0)
        attack.attackers=[k for k in self.line[self.attacking] if self.role(k)!='GK']; attack.defenders=[k for k in self.line[self.defending] if self.role(k)!='GK']; attack.keepers=[k for k in self.line[self.defending] if self.role(k)=='GK']
        return bool(attack.attackers and attack.defenders)

    def give_ball_to(self,side):
        """The possession just counted for one side is this one's instead."""
        self.record.possessions[self.attacking]-=1; self.attacking=side; self.defending=1-side; self.record.possessions[side]+=1

    def restart_play(self):
        """Put the ball where the restart is taken and give it to that side."""
        attack=self.attack
        if attack.from_restart:
            self.holder=None
            kind,team,reason=attack.from_restart
            self.clock+=self.dice.timing.uniform(*{"throw_in":(8,20),"corner":(15,30),"goal_kick":(12,25),"kick_off":(8,18),"free_kick":(10,25),"indirect_free_kick":(10,25)}.get(kind,(10,25)))
            if kind=="kick_off": self.locate(team,.5,0,reason="kick_off")
            elif kind=="goal_kick": self.locate(team,.055,0,reason="goal_kick")
            elif kind in ('throw_in','corner'):
                x,y=self.ball_state.position[:2]
                self.reset_ball_state((105 if team==0 else 0, 0 if y<34 else 68) if kind=='corner' else (clamp(x,0,105),0 if y<34 else 68), kind)
            elif kind=='penalty': self.reset_ball_state((94 if team==0 else 11,34),kind)
            self.record.restarts.append(dict(minute=self.minute,type=kind,team=self.sides[team],reason=reason)); self.record.counts[kind+'_restarts']+=1
            if attack.goal_kick is None: self.give_ball_to(team); self.transition=None

    def take_positions(self):
        """Move every player towards its place for this phase, as far as it can get."""
        attack=self.attack
        for t in (self.attacking,self.defending):
            phase_name='attack' if t==self.attacking else 'defend'
            for k in list(self.movement_positions[t]):
                if k not in self.line[t]: del self.movement_positions[t][k]; self.movement_targets[t].pop(k,None)
            for k in self.line[t]:
                pos,w,d=self.phase_assignments[t][phase_name].get(k,(self.player(k)['pos'],0,.055))
                if phase_name=='attack' and pos in ('LW','RW','LM','RM','LB','RB') and w: w=math.copysign(.65+.33*self.width_preference[t],w)
                if phase_name=='attack' and k!=self.holder and pos!='GK' and len(self.line[self.defending])>=2:
                    limit=max(.5,(self.ball_state.position[0] if self.attacking==0 else 105-self.ball_state.position[0])/105,1-sorted(self.defensive_depth(opponent,self.defending) for opponent in self.line[self.defending])[1])
                    d=min(d,limit+.04*(1-self.eff(k,'decision')/100))
                if attack.restarted_by=='kick_off' or k not in self.movement_positions[t]:
                    self.movement_positions[t][k]=(pos,w,min(d,.49) if attack.restarted_by=='kick_off' else d)
                    self.movement_targets[t].pop(k,None)
                    continue
                _,old_w,old_d=self.movement_positions[t][k]
                distance=math.hypot(34*(w-old_w),105*(d-old_d))
                fraction=min(1,(2+self.eff(k,'pace')/20)*(.5+self.eff(k,'stamina')/200)/max(distance,.01))
                self.movement_positions[t][k]=(pos,old_w+(w-old_w)*fraction,old_d+(d-old_d)*fraction)
                if self.shadow_movement: self.movement_targets[t][k]=(105*(d if t==0 else 1-d),34+34*(1 if t==0 else -1)*w)
                if distance>.01: self.record.counts['gradual_repositioning']+=1

    def place_newcomers(self):
        """Bodies for substitutes and for the kick-off line-up."""
        attack=self.attack
        for t in (0,1):
            for k in self.line[t]:
                if k not in self.physical_states or (attack.restarted_by=='kick_off'):
                    _,w,d=self.movement_positions[t][k]
                    self.physical_players[k]=movement.PhysicalPlayer.stationary(t,w,d,self.clock,**self.physique(k))

    def recovery_runs(self):
        """Defenders caught upfield run back."""
        for k in self.line[self.defending]:
            if self.player(k)['pos']!='GK' and self.defensive_depth(k,self.defending)>.30 and self.dice.defending.random()<.045*(self.eff(k,'stamina')/75)*(self.player(k)['professionalism']/10)*(1+.6*(self.score[self.defending]>self.score[self.attacking]))*clamp((self.defensive_depth(k,self.defending)-.30)/.45,.1,1)*(4 if self.player(k)['pos'] in ('LW','RW') else 1):
                self.tracking.add(k); pos,w,d=self.position(k,self.defending,'defend'); self.movement_targets[self.defending].pop(k,None); self.movement_positions[self.defending][k]=(pos,w,max(.30,d-(3+self.eff(k,'pace')/15)/105)); self.record.counts['recovery_runs']+=1; self.record.counts['recovery_runs_'+self.player(k)['pos']]+=1
