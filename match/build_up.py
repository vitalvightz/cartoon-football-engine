"""Passing and carrying until a chance opens."""
import ball as ball_logic
import math
import passing
from dataclasses import replace
from utils import clamp, mean
from .constants import DELIBERATE
from .passes import completed_physical_pass
from .state import Chain


class BuildUp:
    def build_up(self):
        """Chains of passes, take-ons and challenges until a chance opens or the ball is lost."""
        attack=self.attack
        chain=Chain()
        if attack.rebound or attack.set_piece or self.next_restart is not None: return
        if self.holder in self.line[self.attacking]:
            chain.carrier=self.holder; self.record.counts['retained_carrier_phases']+=1
        else:
            bx=self.ball_state.position[0]/105 if self.attacking==0 else 1-self.ball_state.position[0]/105
            by=(self.ball_state.position[1]-34)/34*(1 if self.attacking==0 else -1)
            chain.carrier=min(self.line[self.attacking],key=lambda k:(math.dist(self.physical_states[k].position,self.ball_state.position[:2]) if k in self.physical_states else math.hypot(105*(self.position(k,self.attacking,"attack")[2]-bx),34*(self.attack_width(k,self.attacking)-by)))/(.5+self.eff(k,"decision")/100))
        self.holder=chain.carrier
        chain.goal_kick=attack.goal_kick==self.attacking; chain.throw_in=attack.restarted_by=='throw_in'
        if chain.goal_kick:
            chain.carrier=next((k for k in self.line[self.attacking] if self.role(k)=='GK'),chain.carrier)
            self.holder=chain.carrier
            self.record.counts['goal_kicks']+=1
        chain.step=-1
        while self.clock<self.minute*60 or (self.minute not in (45,90) and chain.step==-1 and attack.restarted_by in ('goal_kick','throw_in','free_kick','indirect_free_kick','kick_off')):
            chain.step+=1
            self.advance_shadow(self.clock)
            self.clock+=self.dice.timing.uniform(2,6)*(1.15-.3*self.press[self.defending])
            self.advance_shadow(self.clock,observe=False)
            chain.options=[k for k in attack.attackers if k!=chain.carrier]
            # Keep close support players spread across distinct passing angles.
            self.spread_support(chain)
            chain.receiver=self.select_receiver(chain.carrier,chain.options)
            chain.nearby=self.pressure_order(attack.defenders,self.defending)[:2]
            chain.pressure=self.press[self.defending]*mean([self.eff(k,'stamina')/100 for k in chain.nearby])
            trigger=self.eff(chain.carrier,'decision')<75 or chain.step==0
            if trigger and len(chain.nearby)>=2: self.record.counts['press_triggers']+=1
            # Take-ons during build-up replace a pass, rather than adding free progression.
            if not (chain.step==0 and attack.from_restart) and self.role(chain.carrier)!='GK' and chain.nearby and self.dice.moves.random()<0.78*clamp(.048+.035*self.has(chain.carrier,'dribbler')+.018*self.has(chain.carrier,'flair')+.012*(self.role(chain.carrier) in ('LW','RW','LM','RM')),.02,.15):
                then=self.try_take_on(chain)
                if then=='break': break
                if then=='continue': continue
            # Pressing challenges can interrupt a pass before it is attempted.
            if not (chain.step==0 and attack.from_restart) and self.role(chain.carrier)!='GK' and chain.nearby and self.dice.duels.random()<.0455*(.7+chain.pressure):
                then=self.press_carrier(chain)
                if then=='break': break
                if then=='continue': continue
            chain.long_goal_kick=chain.from_goal_kick and self.dice.aerials.random()<clamp(.40+.45*(self.direct[self.attacking]-.5)+.20*(self.press[self.defending]-.5),.15,.80)
            if chain.from_goal_kick:
                targets=[k for k in chain.options if self.position(k,self.attacking,"attack")[2]>=.5] if chain.long_goal_kick else [k for k in chain.options if self.position(k,self.attacking,"attack")[2]<.5]
                if targets: chain.receiver=self.choose(targets,[self.eff(k,'aerial') if chain.long_goal_kick else self.eff(k,'passing') for k in targets])
                chain.kind='chipped' if chain.long_goal_kick else 'short'
                self.record.counts['long_goal_kicks']+=int(chain.long_goal_kick)
            else: chain.kind=self.pass_type(chain.carrier,chain.receiver)
            if not chain.from_goal_kick and not chain.from_throw_in and self.offside(chain.receiver,chain.carrier,chain.kind):
                self.record_pass(chain.carrier,chain.receiver,chain.recorded_kind,False,'build_up',restart=attack.restarted_by if chain.step==0 and attack.restarted_by in ('free_kick','indirect_free_kick') else None).update(outcome='offside',offside_player_id=chain.receiver); attack.next_side=self.defending; self.award('indirect_free_kick',self.defending,'offside'); break
            chain.pass_origin=list(self.ball_state.position[:2])
            chain.depth=self.position(chain.receiver,self.attacking,"attack")[2]
            # Open-play passes use actual contact and possession, not legacy interception rolls.
            if not chain.from_goal_kick and not chain.from_throw_in:
                self.strike_physical_pass(chain)
                if self.next_restart is not None or self.holder not in self.line[self.attacking]:
                    attack.next_side=self.defending
                    self.record.turnovers[self.attacking].append((self.minute,self.lane(chain.carrier)))
                    break
                chain.carrier=self.holder
                chain.depth=(self.ball_state.position[0] if self.attacking==0 else 105-self.ball_state.position[0])/105
                chain.pressure=max((self.pressure_reach(d,self.defending) for d in attack.defenders if d in self.line[self.defending]),default=0)
                if chain.depth>.48 and self.dice.timing.random()<clamp((chain.depth-.48)*self.eff(chain.carrier,'decision')/80*(1-.45*clamp(chain.pressure,0,1)),0,.45):
                    attack.creator=chain.carrier; break
                continue
            # A dangerous delivery can be reached by a defender before its intended receiver.
            back=[d for d in attack.defenders if d in self.line[self.defending] and self.defensive_depth(d,self.defending)<=.55]
            if not chain.from_goal_kick and chain.depth>=.65 and chain.kind in ('forward','through_ball','chipped') and back:
                defender=max(back,key=lambda d:self.coverage(d,-self.lane(chain.receiver),False,self.defending)*self.eff(d,'defend'))
                danger=clamp((chain.depth-.5)*.85*self.coverage(defender,-self.lane(chain.receiver),False,self.defending)*self.eff(defender,'defend')/75,.02,.30)
                if self.dice.defending.random()<danger and self.clear_danger(defender,-self.lane(chain.receiver),chain.pressure+.35,chain.depth,contact=True):
                    self.record_pass(chain.carrier,chain.receiver,chain.recorded_kind,False,'build_up',chain.pass_origin,restart=attack.restarted_by if chain.step==0 and attack.restarted_by in ('free_kick','indirect_free_kick','throw_in') else None)
                    attack.next_side=self.clearance_recovery
                    break
            chain.long_shadow=self.long_pass_shadow(chain.carrier,chain.receiver,chain.kind,chain.pressure) if chain.kind!='short' and not chain.from_throw_in else None
            intercepted=self.read_pass(attack.defenders,chain.receiver,chain.kind,chain.carrier) if not chain.from_goal_kick and not chain.from_throw_in else None
            if intercepted is not None:
                self.record_pass(chain.carrier,chain.receiver,chain.recorded_kind,False,'build_up',chain.pass_origin,restart=attack.restarted_by if chain.step==0 and attack.restarted_by in ('free_kick','indirect_free_kick','throw_in') else None); attack.next_side=intercepted
                if chain.long_shadow is not None: self.record.passes[-1]['contact_shadow']=chain.long_shadow
                self.record.turnovers[self.attacking].append((self.minute,self.lane(chain.carrier))); break
            chain.complete=self.dice.match.random()<=self.pass_probability(chain.carrier,chain.receiver,chain.kind)
            chain.execution=None
            chain.terminal=None
            # High deliveries may be contested at their destination, not the passer's location.
            chain.high_kind = 'goalkeeper launch' if self.role(chain.carrier)=='GK' and chain.kind=='chipped' else 'chipped pass' if chain.kind=='chipped' else None
            if chain.high_kind:
                then=self.contest_high_pass(chain)
                if then=='break': break
                if then=='continue': continue

            self.record_pass(chain.carrier,chain.receiver,chain.recorded_kind,chain.complete,'build_up',chain.pass_origin,restart=self.attack.restarted_by if chain.step==0 and self.attack.restarted_by in ('goal_kick','free_kick','indirect_free_kick','throw_in') else None)
            if chain.long_shadow is not None: self.record.passes[-1]['contact_shadow']=chain.long_shadow
            if chain.execution is not None: self.record.passes[-1]['physics']=chain.execution
            if not chain.complete:
                if self.lose_pass(chain): break
            chain.carrier=chain.receiver
            # Advance to chance creation when the carrier sees an attacking opening.
            self.holder=chain.carrier
            chain.depth=(self.ball_state.position[0] if self.attacking==0 else 105-self.ball_state.position[0])/105
            chain.pressure=max((self.pressure_reach(d,self.defending) for d in attack.defenders if d in self.line[self.defending]),default=0)
            if chain.depth>.48 and self.dice.timing.random()<clamp((chain.depth-.48)*self.eff(chain.carrier,'decision')/80*(1-.45*clamp(chain.pressure,0,1)),0,.45):
                attack.creator=chain.carrier; break
        else:
            attack.creator=None; attack.next_side=self.attacking; self.holder=chain.carrier
        self.record.sequence_lengths.append(chain.step+1)

    def spread_support(self,chain):
        """Three players move to give the carrier passing angles."""
        if not chain.from_goal_kick:
            bx=self.ball_state.position[0]/105 if self.attacking==0 else 1-self.ball_state.position[0]/105
            by=(self.ball_state.position[1]-34)/34*(1 if self.attacking==0 else -1)
            available=[k for k in chain.options if math.hypot(105*(self.position(k,self.attacking,'attack')[2]-bx),34*(self.attack_width(k,self.attacking)-by))<=30]
            for dx,dy in ((-10,0),(5,-12),(5,12)):
                if not available: break
                td=clamp(bx+dx/105,.03,.97); tw=clamp(by+dy/34,-.95,.95)
                if len(self.line[self.defending])>=2: td=min(td,max(bx,.5,1-sorted(self.defensive_depth(d,self.defending) for d in self.line[self.defending])[1]))
                k=min(available,key=lambda k:math.hypot(105*(self.position(k,self.attacking,'attack')[2]-td),34*(self.attack_width(k,self.attacking)-tw)))
                available.remove(k)
                pos,ow,od=self.position(k,self.attacking,'attack')
                distance=math.hypot(105*(td-od),34*(tw-ow))
                fraction=min(1,(2+self.eff(k,'acceleration')/20)*(self.eff(k,'off_the_ball')+self.eff(k,'teamwork'))/200/max(distance,.01))
                self.movement_positions[self.attacking][k]=(pos,ow+(tw-ow)*fraction,od+(td-od)*fraction)
                self.record.counts['support_moves']+=int(distance>.5)

    def try_take_on(self,chain):
        """The carrier takes on the nearest defender."""
        attack=self.attack
        opponent=chain.nearby[0]
        start_xy=list(self.ball_state.position[:2])
        pace=self.eff(chain.carrier,'pace'); technique=(self.eff(chain.carrier,'passing')+self.eff(chain.carrier,'finish'))/2
        move=self.dice.moves.choices(['burst','knock_and_run','body_feint','stepover','nutmeg','roulette','drag_back','elastico','rainbow_flick'],[pace/4,pace/6,technique/4,technique/7*(1+self.has(chain.carrier,'flair')),2,1,5,.5,.08])[0]
        skill=pace if move in ('burst','knock_and_run') else technique
        kind=self.tackle_type(opponent,chain.carrier)
        physical=self.shadow_ground(chain.carrier,opponent,kind,move)
        if kind=='contain':
            self.ground_duel(opponent,chain.carrier,kind,'contained',physical); return 'continue'
        won=self.dice.moves.random()<clamp(.53-self.tackle_adjust(opponent,chain.carrier,kind)+(skill-self.eff(opponent,'defend'))/180-.05*chain.pressure-{'nutmeg':.08,'roulette':.07,'elastico':.12,'rainbow_flick':.22}.get(move,0),.15,.85)
        outcome='beaten defender' if won else self.dice.moves.choices(['dispossessed','heavy touch','forced backwards'],[65,15,20])[0]
        if (outcome in ('dispossessed','loose ball retained') or outcome=='beaten defender') and self.challenge_foul(opponent,chain.carrier,kind,self.attacking,self.defending): return 'break'
        self.stats[chain.carrier]['dribbles']+=1; self.stats[chain.carrier]['dribble_'+move]+=1; self.stats[chain.carrier]['dribbles_completed']+=int(won)
        carrier=chain.carrier
        out=False
        if outcome=='dispossessed':
            out,recover,winner=self.tackle_recovery(opponent,chain.carrier,kind)
            outcome='dispossessed' if recover else 'loose ball retained'
            if not out and not recover: chain.carrier=winner; self.holder=winner
        self.ground_duel(opponent,carrier,kind,{'dispossessed':'won','loose ball retained':'lost','beaten defender':'missed','forced backwards':'contained','heavy touch':'miscontrol'}[outcome],physical,recovery_player=winner if outcome in ('dispossessed','loose ball retained') else None)
        self.record.dribbles.append(dict(time_s=self.clock,action_order=len(self.record.passes)+len(self.record.dribbles)+len(self.record.shots),minute=self.minute,player=carrier,defender=opponent,technique=move,completed=won,zone=self.lane(carrier),outcome=outcome,start_xy=start_xy,end_xy=list(self.ball_state.position[:2]),team=self.sides[self.attacking]))
        if physical is not None: self.record.dribbles[-1]['contact_shadow']=physical
        if out: return 'break'
        if outcome=='dispossessed' or outcome=='heavy touch' and self.dice.moves.random()<.65:
            self.record.turnovers[self.attacking].append((self.minute,self.lane(chain.carrier))); attack.next_side=self.defending; return 'break'
        return 'continue'

    def press_carrier(self,chain):
        """The nearest defender challenges before the pass."""
        attack=self.attack
        opponent=chain.nearby[0]
        if self.transition==self.attacking and not self.in_box(self.defending) and self.eff(chain.carrier,'pace')>self.eff(opponent,'pace') and self.breach(opponent,chain.carrier,self.attacking,self.defending,DELIBERATE,{'tactical trip':5,'shirt pull':3,'obstruction':1.5,'deliberate handball':.2}): return 'break'
        tackle=self.tackle_type(opponent,chain.carrier)
        physical=self.shadow_ground(chain.carrier,opponent,tackle)
        if tackle=='contain':
            self.ground_duel(opponent,chain.carrier,tackle,'contained',physical); return 'continue'
        contact=self.dice.duels.random()<clamp(.55+(self.eff(opponent,'defend')-self.eff(chain.carrier,'decision'))/180+self.tackle_adjust(opponent,chain.carrier,tackle),.25,.8)
        if (contact or not self.in_box(self.defending)) and self.challenge_foul(opponent,chain.carrier,tackle,self.attacking,self.defending): return 'break'
        if contact:
            out,recover,winner=self.tackle_recovery(opponent,chain.carrier,tackle)
            self.ground_duel(opponent,chain.carrier,tackle,'won' if recover else 'lost',physical,recovery_player=winner)
            if out: return 'break'
            if recover:
                self.record.turnovers[self.attacking].append((self.minute,self.lane(chain.carrier))); attack.next_side=self.defending; return 'break'
            chain.carrier=winner; self.holder=chain.carrier
        else:
            self.ground_duel(opponent,chain.carrier,tackle,'missed',physical)
        return 'continue'

    def strike_physical_pass(self,chain):
        """Launch an open-play pass and commit its actual contact outcome."""
        attack=self.attack
        self.advance_shadow(self.clock,observe=False)
        origin=self.ball_state.position
        surface=replace(ball_logic.DEFAULT_SURFACE,sliding=True)
        receiver=self.physical_states[chain.receiver]
        intended=passing.lead_target(origin,chain.receiver,receiver,self.clock,self.limits,surface,math.inf)
        distance=math.dist(origin[:2],intended)
        nearest=min((math.dist(self.physical_states[d].position,origin[:2]) for d in attack.defenders if d in self.physical_states and self.role(d)!='GK'),default=5.)
        if chain.kind in ('chipped','switch') or distance>30:
            max_speed=ball_logic.striking_speed(self.eff(chain.carrier,'shot_power'))
            if chain.kind in ('chipped','switch'):
                for _ in range(3):
                    dx,dy=intended[0]-origin[0],intended[1]-origin[1]
                    distance=math.hypot(dx,dy)
                    if distance<.486: break
                    elevation=math.radians(25 if chain.kind=='switch' else 30)
                    speed=min(max_speed,ball_logic.aim_speed(distance,math.atan2(dy,dx),elevation,ball_logic.delivery_height(chain.kind,distance,elevation),(0.,0.,0.),ball_logic.DEFAULT_ATMOSPHERE,None))
                    horizontal=speed*math.cos(elevation)
                    probe=ball_logic.BallState(origin,(horizontal*dx/distance,horizontal*dy/distance,speed*math.sin(elevation)))
                    end,event=ball_logic.trace_pass(probe,(dx/distance,dy/distance),distance,surface)
                    if not event or event['kind']!='target': break
                    predicted=passing.on_pitch(receiver.advance(self.clock,self.clock+end.elapsed,**self.limits).position)
                    if math.dist(predicted,intended)<.05: break
                    intended=predicted
            skill=(self.eff(chain.carrier,'long_passing')+self.eff(chain.carrier,'technique'))/200
            launch,_=ball_logic.launch_delivery(origin[:2],intended,chain.kind,skill,chain.pressure,self.dice.delivery_shadow,self.attacking,max_speed=max_speed)
            initial=replace(self.ball_state,velocity=launch.velocity,spin=launch.spin,ticks=0,tick_fraction=1.)
        else:
            direction=math.atan2(intended[1]-origin[1],intended[0]-origin[0])
            velocity,_,_,_=self.short_launch(chain.carrier,distance,direction,nearest)
            initial=replace(self.ball_state,velocity=velocity,spin=(0.,0.,0.),ticks=0,tick_fraction=1.)
        launch_clock=self.clock
        restart_kind=attack.restarted_by if chain.step==0 else None
        frame,diagnostic=self.shadow_execution(initial,chain.carrier,self.attacking,chain.receiver,authority=True,
                                               restart_kind=restart_kind)
        self.commit_physical_frame(frame)
        outcome=diagnostic['outcomes']['mid_mass']
        # Keep the legacy live rating/management inputs until that phase is
        # revisited. The canonical event and final report use actual contacts.
        chain.complete=frame.holder==chain.receiver
        complete=completed_physical_pass(chain.carrier,frame.holder,self.line[self.attacking],self.line[self.defending],outcome['touches'])
        event=self.record_pass(chain.carrier,chain.receiver,chain.recorded_kind,chain.complete,'build_up',chain.pass_origin,
            physical_end=frame.ball.position,intended=intended,restart=restart_kind)
        recipient=frame.holder if complete else chain.receiver
        event.update(completed=complete,recipient=self.player(recipient)['name'],recipient_id=recipient,
                     contact_shadow=diagnostic,intended_receiver=chain.receiver,actual_holder=frame.holder,
                     time_s=launch_clock,start_clock=launch_clock,physical_clock=self.clock)
        contact=diagnostic['terminal'] or {}
        classification=diagnostic['classification']
        if classification in ('interceptions','blocked_passes') and contact.get('player') in self.line[self.defending]:
            self.intervention(contact['player'],classification,'possession won' if frame.holder==contact['player'] else 'deflected')
        terminal=diagnostic['outcomes']['mid_mass']['terminal']
        event['physics']=dict(terminal=terminal,end_xyz=list(frame.ball.position))
        if frame.restart:
            team=self.attacking if frame.last_touch in self.line[self.attacking] else self.defending
            self.physical_path(team,frame.last_touch,chain.pass_origin,terminal,'pass flight',chain.recorded_kind,resolved_restart=frame.restart)

    def contest_high_pass(self,chain):
        """A defender may challenge a high ball in the air."""
        attack=self.attack
        candidates=[d for d in attack.defenders if d in self.line[self.defending]]
        if candidates:
            weights=[math.exp(-5*(self.defensive_depth(d,self.defending)-(1-chain.depth))**2-1.8*(self.lane(d)+self.lane(chain.receiver))**2) for d in candidates]
            opponent=self.dice.aerials.choices(candidates,weights)[0]
            if self.dice.aerials.random()<(.95 if chain.long_goal_kick else .34)*weights[candidates.index(opponent)]*(.7+.6*self.direct[self.attacking]):
                self.locate(self.attacking,chain.depth,self.attack_width(chain.receiver,self.attacking),action='pass_reception')
                winner,event=self.aerial_duel(chain.receiver,opponent,chain.high_kind,clamp(.5+(self.aerial_skill(chain.receiver)-self.aerial_skill(opponent))/140,.12,.88))
                if winner is None: return 'break'
                chain.complete=winner==chain.receiver
                event['outcome']='directed header' if self.dice.aerials.random()<self.eff(winner,'decision')/100 else 'loose ball'
                if event['outcome']=='loose ball':
                    self.record.counts['second_ball_contests']+=1
                    event['recovery_team']=self.sides[self.attacking] if self.dice.aerials.random()<(.65 if chain.complete else .35) else self.sides[self.defending]
                else: event['recovery_team']=self.sides[self.attacking] if chain.complete else self.sides[self.defending]
                self.record_pass(chain.carrier,chain.receiver,chain.recorded_kind,chain.complete,'build_up',chain.pass_origin,restart=self.attack.restarted_by if chain.step==0 and self.attack.restarted_by in ('goal_kick','free_kick','indirect_free_kick','throw_in') else None)
                if chain.long_shadow is not None: self.record.passes[-1]['contact_shadow']=chain.long_shadow
                if event['recovery_team']==self.sides[self.defending]:
                    attack.next_side=self.defending; self.record.turnovers[self.attacking].append((self.minute,self.lane(chain.receiver))); return 'break'
                chain.carrier=chain.receiver if chain.complete and event['outcome']=='directed header' else self.choose(chain.options,[self.coverage(k,self.lane(chain.receiver),True,self.attacking)*self.eff(k,'decision') for k in chain.options])
                self.holder=chain.carrier
                return 'continue'

    def lose_pass(self,chain):
        """A pass that went astray: who gets it."""
        attack=self.attack
        if chain.execution is not None:
            self.record.passes[-1]['end_xy']=list(self.ball_state.position[:2])
            if chain.terminal is not None and chain.terminal['side'] is not None:
                attack.next_side=self.physical_path(self.attacking,chain.carrier,chain.pass_origin,chain.terminal,'misplaced pass','short')
                return True
        elif self.inaccurate_path(self.attacking,chain.depth,self.attack_width(chain.receiver,self.attacking),'misplaced pass',self.eff(chain.carrier,'passing'),chain.pressure,.18 if chain.kind=='short' else .32):
            attack.next_side=self.defending; return True
        self.record.turnovers[self.attacking].append((self.minute,self.lane(chain.carrier))); self.record.zones[self.attacking][{-1:"left",0:"centre",1:"right"}[self.lane(chain.carrier)]+"_turnovers"]+=1
        chain.depth=self.position(chain.receiver,self.attacking,"attack")[2]
        back=[d for d in attack.defenders if d in self.line[self.defending] and self.defensive_depth(d,self.defending)<=.55]
        if chain.depth>=.65 and chain.kind in ('forward','through_ball','chipped') and back and self.dice.defending.random()<.48:
            defender=max(back,key=lambda d:self.coverage(d,-self.lane(chain.receiver),False,self.defending)*self.eff(d,'defend'))
            if not self.clear_danger(defender,-self.lane(chain.receiver),chain.pressure): attack.next_side=self.intercept(attack.defenders,-self.lane(chain.receiver),chain.receiver,chain.kind); return True
            else: attack.next_side=self.clearance_recovery; return True
        else: attack.next_side=self.intercept(attack.defenders,-self.lane(chain.receiver),chain.receiver,chain.kind)
        return True
