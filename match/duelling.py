"""Tackles, headers and loose balls in the statistical match."""
import ball as ball_logic
import defending
import duels
import math
from utils import clamp
from .constants import PLAYING_DISTANCE


class Duelling:
    def aerial_skill(self,k):
        return duels.aerial_skill(self.eff, k)

    def aerial_duel(self,x,y,context,chance):
        winner,event=duels.aerial_duel(self.contest_foul, self.dice.aerials, self.stats, self.minute, self.record.aerials, x, y, context, chance)
        if event is not None:
            event['positions']={x:self.role(x),y:self.role(y)}
        return winner,event

    def physical_aerial_duel(self,contact,players,context):
        """Record a header as a duel when an opponent also went up for it, or tried to head it, within playing distance."""
        if not contact or contact.get('action')!='header': return
        from physics import body_zones
        winner=contact['player']
        if self.role(winner)=='GK': return
        opponents=self.line[1 if winner in self.line[0] else 0]
        at=self.clock+contact['time']
        candidates=[]
        for k in opponents:
            player=players.get(k)
            if player is None or self.role(k)=='GK': continue
            control=player.control
            heading=isinstance(control,ball_logic.BodyControl) and control.zone=='head' and control.ready_at<=at<=control.end_at
            # A loser is held off the ball by the winner's body, so it often has a jump but no header of its own.
            if not heading and not player.airborne(at): continue
            head=next(z for z in body_zones(k,player,at) if z.zone=='head')
            gap=math.dist(head.centre[:2],contact['position'][:2])
            if gap<=PLAYING_DISTANCE: candidates.append((gap,k))
        if not candidates:
            self.record.counts['uncontested_aerial_deliveries']+=1
            return
        loser=min(candidates)[1]
        for k in (winner,loser):
            self.stats[k]['aerial_attempts']+=1
            self.stats[k]['aerial_duels']+=1
        self.stats[winner]['aerials']+=1
        self.stats[winner]['aerial_duels_won']+=1
        self.record.aerials.append(dict(minute=self.minute,winner=winner,loser=loser,context=context,
            positions={k:self.role(k) for k in (winner,loser)},physical_contact=contact))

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
        self.advance_shadow(self.clock,observe=False)
        facing_goal=math.cos(self.physical_states[k].facing)*(1 if self.defending==0 else -1)<0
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
        frame,diagnostic=self.shadow_execution(initial,k,self.defending,action='clearance',authority=True)
        self.commit_physical_frame(frame)
        team=self.defending if frame.last_touch in self.line[self.defending] else self.attacking
        self.physical_path(team,frame.last_touch,origin,diagnostic['outcomes']['mid_mass']['terminal'],reason,'clearance')
        if frame.restart:
            return True
        elif frame.holder is not None:
            self.clearance_recovery=self.defending if frame.holder in self.line[self.defending] else self.attacking
        return True
