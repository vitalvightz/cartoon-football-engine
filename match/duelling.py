"""Tackles, headers and loose balls in the statistical match."""
import ball as ball_logic
import defending
import duels
import math
from utils import clamp


class Duelling:
    def aerial_skill(self,k):
        return duels.aerial_skill(self.eff, k)

    def aerial_duel(self,x,y,context,chance):
        winner,event=duels.aerial_duel(self.contest_foul, self.dice.aerials, self.stats, self.minute, self.record.aerials, x, y, context, chance)
        if event is not None:
            event['positions']={x:self.role(x),y:self.role(y)}
        return winner,event

    def tackle_type(self,k,attacker):
        if self.in_box(self.defending) and self.dice.duels.random()<.65*self.eff(k,'decision')/100:
            return 'contain'
        return self.dice.duels.choices(['standing','sliding','recovery','shoulder','poke','block'],[35,8*(1+self.has(k,'aggressive'))*(.35 if self.in_box(self.defending) else 1),8*self.eff(k,'pace')/100*(1+self.has(attacker,'rapid'))*(.35 if self.in_box(self.defending) else 1),8*self.eff(k,'strength')/100*(1+self.has(k,'physical'))*(.5 if self.in_box(self.defending) else 1),15*self.eff(k,'decision')/100,12*(1+self.has(k,'blocker'))])[0]

    def tackle_recovery(self,k,attacker,kind):
        attack=self.attack
        origin=list(self.ball_state.position[:2])
        out=self.tackle_path(self.defending,kind,k,attacker,kind in ('sliding','recovery','block'))
        if out: return out,self.next_restart[1]==self.defending,None
        self.record.counts['second_ball_contests']+=1
        def arrival(player,team):
            if player==attacker:
                x,y=origin
            elif player==k:
                w,d=self.position(k,self.defending,'defend')[1:]
                dx,dy=((105*d,34*(1+w)) if self.defending==0 else (105*(1-d),34*(1-w)))
                gap=math.hypot(dx-origin[0],dy-origin[1])
                reach=min(1,gap)/max(gap,1e-9)
                x,y=origin[0]+(dx-origin[0])*reach,origin[1]+(dy-origin[1])*reach
            else:
                w,d=self.position(player,team,'attack' if team==self.attacking else 'defend')[1:]
                x,y=(105*d,34*(1+w)) if team==0 else (105*(1-d),34*(1-w))
            distance=math.hypot(self.ball_state.position[0]-x,self.ball_state.position[1]-y)
            speed=3+7*self.eff(player,'pace')/99
            acceleration=2+4*self.eff(player,'acceleration')/99
            ramp=speed/acceleration
            travel=math.sqrt(2*distance/acceleration) if distance<=.5*acceleration*ramp*ramp else ramp+(distance-.5*acceleration*ramp*ramp)/speed
            delay=({'sliding':.85,'recovery':.45,'block':.25}.get(kind,.10) if player==k else .35 if player==attacker else .15)
            return travel+delay+.25*(1-self.eff(player,'decision')/100)
        winner,team=min(((player,team) for team,group in ((self.attacking,attack.attackers),(self.defending,attack.defenders)) for player in group if self.role(player)!='GK'),key=lambda item:arrival(*item))
        return False,team==self.defending,winner

    def tackle_adjust(self,k,attacker,kind):
        return duels.tackle_adjust(self.eff, k, attacker, kind)

    def ground_duel(self,k,attacker,kind,outcome,physical=None,*,recovery_player=None):
        duels.ground_duel(self.stats, self.minute, self.record.tackles, k, attacker, kind, outcome)
        self.record.tackles[-1]['recovery_player']=recovery_player
        self.record.tackles[-1]['positions']={k:self.role(k),attacker:self.role(attacker)}
        if physical is not None: self.record.tackles[-1]['contact_shadow']=physical

    def intervention(self,k,kind,outcome):
        result=defending.intervention(self.stats, self.record.defending, self.minute, k, kind, outcome)
        self.record.defending[-1]['position']=self.role(k)
        return result

    def recover_deflection(self):
        return defending.recover_deflection(self.position, self.attacking, self.defensive_depth, self.ball_state.position[:2], self.attack_width, self.defensive_width, self.eff, self.record.counts, self.defending, self.line, self.dice.defending)

    def goal_line_deflection(self,marker):
        return defending.goal_line_deflection(lambda *args: self.locate(*args,action='goal_line_deflection'), self.defending, self.dice.restarts, self.deflect_path, self.eff, self.recover_deflection, marker)

    def clear_danger(self,k,z,pressure,depth=.85,contact=False):
        # Clear only when a defender reaches a dangerous ball and lacks a safe outlet.
        if k not in self.line[self.defending]: return False
        # Reject clearances outside the defensive danger area.
        own_depth=self.defensive_depth(k,self.defending) if contact else self.ball_state.position[0]/105 if self.defending==0 else 1-self.ball_state.position[0]/105
        if own_depth>.55: return False
        cover=[d for d in self.line[self.defending] if d!=k and self.role(d)!='GK']
        outlets=sum(self.coverage(d,z,False,self.defending) for d in cover if .30<self.defensive_depth(d,self.defending)<=.55)
        urgency=clamp(.12+.48*depth+.32*pressure+.20*(1-self.eff(k,'decision')/100)-.055*outlets+.12*self.direct[self.defending],.08,.95)
        if self.dice.defending.random()>=urgency: return False
        if contact: self.locate(self.defending,self.defensive_depth(k,self.defending),self.defensive_width(k,self.defending),action='defensive_contact')
        pressure=clamp(pressure,0,1)
        facing_goal=self.dice.defending.random()<clamp(.2+.4*pressure+.2*depth-.2*self.eff(k,'decision')/100,.1,.8)
        kind=self.dice.defending.choices(['short clearance','touchline clearance','long clearance'],[3+5*pressure,2+4*facing_goal,3+3*self.direct[self.defending]+3*(not facing_goal)*(1-pressure)])[0]
        self.intervention(k,'clearances',kind)
        self.record.counts['clearance_'+kind.replace(' ','_')]+=1
        self.clearance_recovery=None; self.clearance_chance=None
        if kind=='touchline clearance':
            # Under pressure a clearance aimed sideways can also travel behind goal.
            dx=self.dice.defending.uniform(-.35,.35) if facing_goal else self.dice.defending.uniform(0,.35)
            wide=(self.ball_state.position[1]-34)/34*(1 if self.defending==0 else -1)
            dy=1.1 if wide>=0 else -1.1
            reason='emergency clearance'
        else:
            distance=self.dice.defending.uniform(8,22) if kind=='short clearance' else self.dice.defending.uniform(30,60)
            dx=distance/105
            if facing_goal: dx*=self.dice.defending.uniform(-.35,1)
            dy=self.dice.defending.uniform(-distance*.65,distance*.65)/34
            reason=kind
        origin=list(self.ball_state.position[:2])
        sign=1 if self.defending==0 else -1
        displacement=(sign*105*dx,sign*34*dy)
        initial=ball_logic.launch_clearance(origin,displacement,kind=='long clearance')
        contact_shadow=self.shadow_execution(initial,k,self.defending,action='clearance') if self.shadow_contacts else None
        self.ball_state,terminal=ball_logic.trace_clearance(origin,displacement,kind=='long clearance',initial=initial)
        restart_team=self.physical_path(self.defending,k,origin,terminal,reason,'clearance')
        if contact_shadow is not None: self.record.ball_paths[-1]['contact_shadow']=contact_shadow
        if restart_team is not None: return True
        a=[d for d in self.line[self.attacking] if self.role(d)!='GK']; b=[d for d in self.line[self.defending] if self.role(d)!='GK']
        if not a or not b: return True
        # Contest the actual landing or rollout endpoint.
        landing=(self.ball_state.position[1]-34)/34*(1 if self.defending==0 else -1)
        def weight(d,t): return self.coverage(d,landing if t==self.defending else -landing,t==self.attacking,t)*(.5+self.eff(d,'decision')/100)
        x=self.dice.defending.choices(a,[weight(d,self.attacking) for d in a])[0]; y=self.dice.defending.choices(b,[weight(d,self.defending) for d in b])[0]
        self.record.counts['second_ball_contests']+=1; self.record.counts['clearance_contests']+=1
        skill='aerial' if kind=='long clearance' else 'strength'
        chance=clamp(.5+(self.eff(x,skill)-self.eff(y,skill))/180+.12*(weight(x,self.attacking)-weight(y,self.defending)),.15,.85)
        if kind=='long clearance' and self.dice.aerials.random()<.75:
            winner,event=self.aerial_duel(x,y,'long clearance',clamp(.5+(self.aerial_skill(x)-self.aerial_skill(y))/140,.12,.88))
            if winner is None: return True
            chance=clamp(chance+(.20 if winner==x else -.20),.10,.90)
            self.clearance_recovery=self.attacking if self.dice.defending.random()<chance else self.defending
            event['possession']=self.sides[self.clearance_recovery]
        else:
            self.clearance_recovery=self.attacking if self.dice.defending.random()<chance else self.defending
        if kind=='short clearance' and self.clearance_recovery==self.attacking and self.dice.defending.random()<.35*pressure:
            self.clearance_chance=(self.attacking,x,'poor clearance')
        elif kind=='long clearance' and self.clearance_recovery==self.defending and self.dice.defending.random()<.22*self.eff(y,'pace')/100:
            self.clearance_chance=(self.defending,y,'long clearance counter')
        if self.contest_foul(x,y,'second-ball',.09):
            self.clearance_chance=None
            self.clearance_recovery=None
            self.record.counts['clearance_fouls']+=1
        elif skill == 'strength':
            self.record.loose_ball_duels.append(dict(player=x, opponent=y,
                outcome='won' if self.clearance_recovery==self.attacking else 'lost',
                positions={x:self.role(x),y:self.role(y)}, minute=self.minute))
        return True
