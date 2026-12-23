"""Starting a possession: who has the ball and where everyone stands."""
import math
import movement
from utils import clamp


class Possession:
    def restart_play(self):
        """Put the ball where the restart is taken and give it to that side."""
        if self.active_restart:
            self.holder=None
            self.kind,team,reason=self.active_restart
            self.clock+=self.timing_rng.uniform(*{"throw_in":(8,20),"corner":(15,30),"goal_kick":(12,25),"kick_off":(8,18),"free_kick":(10,25),"indirect_free_kick":(10,25)}.get(self.kind,(10,25)))
            if self.kind=="kick_off": self.locate(team,.5,0,reason="kick_off")
            elif self.kind=="goal_kick": self.locate(team,.055,0,reason="goal_kick")
            elif self.kind in ('throw_in','corner'):
                x,y=self.ball_state.position[:2]
                self.reset_ball_state((clamp(x,0,105),clamp(y,0,68)), self.kind)
            self.restart_events.append(dict(minute=self.minute,type=self.kind,team=self.sides[team],reason=reason)); self.coordinated[self.kind+'_restarts']+=1
            if self.goal_kick is None: self.poss[self.i]-=1; self.i=team; self.j=1-self.i; self.poss[self.i]+=1; self.transition=None

    def take_positions(self):
        """Move every player towards its place for this phase, as far as it can get."""
        for t in (self.i,self.j):
            phase_name='attack' if t==self.i else 'defend'
            for k in list(self.movement_positions[t]):
                if k not in self.line[t]: del self.movement_positions[t][k]; self.movement_targets[t].pop(k,None)
            for k in self.line[t]:
                pos,w,d=self.phase_assignments[t][phase_name].get(k,(self.p(k)['pos'],0,.055))
                if phase_name=='attack' and pos in ('LW','RW','LM','RM','LB','RB') and w: w=math.copysign(.65+.33*self.width_preference[t],w)
                if phase_name=='attack' and k!=self.holder and pos!='GK' and len(self.line[self.j])>=2:
                    limit=max(.5,(self.ball_state.position[0] if self.i==0 else 105-self.ball_state.position[0])/105,1-sorted(self.defensive_depth(opponent,self.j) for opponent in self.line[self.j])[1])
                    d=min(d,limit+.04*(1-self.eff(k,'decision')/100))
                if self.active_restart and self.active_restart[0]=='kick_off' or k not in self.movement_positions[t]:
                    self.movement_positions[t][k]=(pos,w,min(d,.49) if self.active_restart and self.active_restart[0]=='kick_off' else d)
                    self.movement_targets[t].pop(k,None)
                    continue
                _,old_w,old_d=self.movement_positions[t][k]
                distance=math.hypot(34*(w-old_w),105*(d-old_d))
                fraction=min(1,(2+self.eff(k,'pace')/20)*(.5+self.eff(k,'stamina')/200)/max(distance,.01))
                self.movement_positions[t][k]=(pos,old_w+(w-old_w)*fraction,old_d+(d-old_d)*fraction)
                if self.shadow_movement: self.movement_targets[t][k]=(105*(d if t==0 else 1-d),34+34*(1 if t==0 else -1)*w)
                if distance>.01: self.coordinated['gradual_repositioning']+=1

    def place_newcomers(self):
        """Bodies for substitutes and for the kick-off line-up."""
        for t in (0,1):
            for k in self.line[t]:
                if k not in self.physical_states or (self.active_restart and self.active_restart[0]=='kick_off'):
                    _,w,d=self.movement_positions[t][k]
                    self.physical_players[k]=movement.PhysicalPlayer.stationary(t,w,d,self.clock,**self.physique(k))

    def recovery_runs(self):
        """Defenders caught upfield run back."""
        for k in self.line[self.j]:
            if self.p(k)['pos']!='GK' and self.defensive_depth(k,self.j)>.30 and self.defense_rng.random()<.045*(self.eff(k,'stamina')/75)*(self.p(k)['professionalism']/10)*(1+.6*(self.score[self.j]>self.score[self.i]))*clamp((self.defensive_depth(k,self.j)-.30)/.45,.1,1)*(4 if self.p(k)['pos'] in ('LW','RW') else 1):
                self.tracking.add(k); pos,w,d=self.position(k,self.j,'defend'); self.movement_targets[self.j].pop(k,None); self.movement_positions[self.j][k]=(pos,w,max(.30,d-(3+self.eff(k,'pace')/15)/105)); self.coordinated['recovery_runs']+=1; self.coordinated['recovery_runs_'+self.p(k)['pos']]+=1
