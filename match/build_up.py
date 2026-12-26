"""Passing and carrying until a chance opens."""
import ball as ball_logic
import math
from utils import clamp, mean
from .constants import DELIBERATE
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
            chain.carrier=min(self.line[self.attacking],key=lambda k:math.hypot(105*(self.position(k,self.attacking,"attack")[2]-bx),34*(self.attack_width(k,self.attacking)-by))/(.5+self.eff(k,"decision")/100))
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
                self.record_pass(chain.carrier,chain.receiver,chain.recorded_kind,False,'build_up',restart=attack.restarted_by if chain.step==0 and attack.restarted_by in ('free_kick','indirect_free_kick') else None); attack.next_side=self.defending; self.award('indirect_free_kick',self.defending,'offside'); break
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
        if kind=='contain':
            self.ground_duel(opponent,chain.carrier,kind,'contained')
            return 'continue'
        from dataclasses import replace
        import ball as ball_logic
        from physics import PhysicalFrame, trace_ground_duel
        self.advance_shadow(self.clock,observe=False)
        carrier=chain.carrier
        sign=1 if self.attacking==0 else -1
        position=self.physical_states[carrier].position
        target=(clamp(position[0]+(8 if move=='knock_and_run' else 4)*sign,.1,104.9),position[1])
        initial=replace(self.ball_state,ticks=0,tick_fraction=1.)
        surface=replace(ball_logic.DEFAULT_SURFACE,sliding=True)
        final,players,result=trace_ground_duel(initial,dict(self.physical_states),carrier,opponent,target=target,
            technique=kind,quality={carrier:self.eff(carrier,'dribbling')/100,opponent:self.eff(opponent,'defend')/100},
            delays={k:self.cue(k)[0] for k in (carrier,opponent)},limits=self.limits,time_origin=self.clock,
            mass_bound='mid_mass',surface=surface,stability={k:self.stability(k) for k in (carrier,opponent)},
            controlled_start=True)
        terminal=result['terminal']
        if result['controlled_by'] is not None:
            terminal=dict(kind='controlled',player=result['controlled_by'],time=final.elapsed,position=final.position)
        if terminal is None:
            final,players,recovery=self.shadow_recovery(final,players,'mid_mass',self.attacking,surface,authority=True,previous_touch=result['last_touch'] or carrier)
            terminal=recovery['terminal']
        frame=PhysicalFrame.from_trace(initial,final,self.physical_states,players,terminal,time_origin=self.clock,
            last_touch=result['last_touch'] or carrier,teams={k:t for t in (0,1) for k in self.line[t] if k in players})
        self.commit_physical_frame(frame)
        retained=frame.holder in self.line[self.attacking]
        won=retained and (self.physical_states[carrier].position[0]-self.physical_states[opponent].position[0])*sign>0
        outcome='beaten defender' if won else 'dispossessed' if frame.holder in self.line[self.defending] else 'forced backwards' if retained else 'heavy touch'
        self.stats[carrier]['dribbles']+=1
        self.stats[carrier]['dribble_'+move]+=1
        self.stats[carrier]['dribbles_completed']+=int(won)
        self.ground_duel(opponent,carrier,kind,'won' if frame.holder in self.line[self.defending] else 'lost' if retained else 'unresolved',recovery_player=frame.holder)
        self.record.dribbles.append(dict(time_s=self.clock,action_order=len(self.record.passes)+len(self.record.dribbles)+len(self.record.shots),
            minute=self.minute,player=carrier,defender=opponent,technique=move,completed=won,zone=self.lane(carrier),
            outcome=outcome,start_xy=start_xy,end_xy=list(self.ball_state.position[:2]),team=self.sides[self.attacking]))
        if frame.restart:
            self.award(*frame.restart,'physical dribble')
            return 'break'
        if frame.holder in self.line[self.defending]:
            self.record.turnovers[self.attacking].append((self.minute,self.lane(carrier)))
            attack.next_side=self.defending
            return 'break'
        if retained:
            chain.carrier=frame.holder
            return 'continue'
        attack.next_side=None
        return 'break'

    def press_carrier(self,chain):
        """The nearest defender challenges before the pass."""
        attack=self.attack
        opponent=chain.nearby[0]
        if self.transition==self.attacking and not self.in_box(self.defending) and self.eff(chain.carrier,'pace')>self.eff(opponent,'pace') and self.breach(opponent,chain.carrier,self.attacking,self.defending,DELIBERATE,{'tactical trip':5,'shirt pull':3,'obstruction':1.5,'deliberate handball':.2}): return 'break'
        tackle=self.tackle_type(opponent,chain.carrier)
        if tackle=='contain':
            self.ground_duel(opponent,chain.carrier,tackle,'contained')
            return 'continue'
        from dataclasses import replace
        import ball as ball_logic
        from physics import PhysicalFrame, trace_ground_duel
        self.advance_shadow(self.clock,observe=False)
        carrier=chain.carrier
        sign=1 if self.attacking==0 else -1
        position=self.physical_states[carrier].position
        target=(clamp(position[0]+4*sign,.1,104.9),position[1])
        initial=replace(self.ball_state,ticks=0,tick_fraction=1.)
        surface=replace(ball_logic.DEFAULT_SURFACE,sliding=True)
        final,players,result=trace_ground_duel(initial,dict(self.physical_states),carrier,opponent,target=target,
            technique=tackle,quality={carrier:self.eff(carrier,'dribbling')/100,opponent:self.eff(opponent,'defend')/100},
            delays={k:self.cue(k)[0] for k in (carrier,opponent)},limits=self.limits,time_origin=self.clock,
            mass_bound='mid_mass',surface=surface,stability={k:self.stability(k) for k in (carrier,opponent)},
            controlled_start=True)
        terminal=result['terminal']
        if result['controlled_by'] is not None:
            terminal=dict(kind='controlled',player=result['controlled_by'],time=final.elapsed,position=final.position)
        if terminal is None:
            final,players,recovery=self.shadow_recovery(final,players,'mid_mass',self.attacking,surface,authority=True,previous_touch=result['last_touch'] or carrier)
            terminal=recovery['terminal']
        last=result['last_touch'] or carrier
        frame=PhysicalFrame.from_trace(initial,final,self.physical_states,players,terminal,time_origin=self.clock,
            last_touch=last,teams={k:t for t in (0,1) for k in self.line[t] if k in players})
        self.commit_physical_frame(frame)
        outcome='won' if frame.holder in self.line[self.defending] else 'lost' if frame.holder in self.line[self.attacking] else 'unresolved'
        self.ground_duel(opponent,carrier,tackle,outcome,recovery_player=frame.holder)
        if frame.restart:
            self.award(*frame.restart,'physical tackle')
            return 'break'
        if frame.holder in self.line[self.defending]:
            self.record.turnovers[self.attacking].append((self.minute,self.lane(carrier)))
            attack.next_side=self.defending
            return 'break'
        if frame.holder in self.line[self.attacking]:
            chain.carrier=frame.holder
            return 'continue'
        attack.next_side=None
        return 'break'

    def strike_physical_pass(self,chain):
        """Launch an open-play pass and commit its actual contact outcome."""
        attack=self.attack
        distance,_,_=self.pass_geometry(chain.receiver)
        nearest=min((math.hypot(105*self.defensive_depth(d,self.defending)-(chain.pass_origin[0] if self.defending==0 else 105-chain.pass_origin[0]),34*self.defensive_width(d,self.defending)-(chain.pass_origin[1]-34)*(1 if self.defending==0 else -1)) for d in attack.defenders if d in self.line[self.defending] and self.role(d)!='GK'),default=5)
        sign=1 if self.attacking==0 else -1
        intended=(105*(chain.depth if self.attacking==0 else 1-chain.depth),34+sign*34*self.attack_width(chain.receiver,self.attacking))
        if chain.kind in ('chipped','switch') or distance>30:
            skill=(self.eff(chain.carrier,'long_passing')+self.eff(chain.carrier,'technique'))/200
            initial,_=ball_logic.launch_delivery(chain.pass_origin,intended,chain.kind,skill,chain.pressure,self.dice.delivery_shadow,self.attacking)
        else:
            direction=math.atan2(intended[1]-chain.pass_origin[1],intended[0]-chain.pass_origin[0])
            velocity,_,_,_=self.short_launch(chain.carrier,distance,direction,nearest)
            initial=ball_logic.BallState((*chain.pass_origin,ball_logic.BALL_RADIUS),velocity)
        frame,diagnostic=self.shadow_execution(initial,chain.carrier,self.attacking,chain.receiver,authority=True)
        self.commit_physical_frame(frame)
        chain.complete=frame.holder==chain.receiver
        event=self.record_pass(chain.carrier,chain.receiver,chain.recorded_kind,chain.complete,'build_up',chain.pass_origin,
            physical_end=frame.ball.position,intended=intended,restart=attack.restarted_by if chain.step==0 and attack.restarted_by in ('free_kick','indirect_free_kick') else None)
        event['contact_shadow']=diagnostic
        contact=diagnostic['terminal'] or {}
        classification=diagnostic['classification']
        if classification in ('interceptions','blocked_passes') and contact.get('player') in self.line[self.defending]:
            self.intervention(contact['player'],classification,'possession won' if frame.holder==contact['player'] else 'deflected')
        terminal=diagnostic['outcomes']['mid_mass']['terminal']
        event['physics']=dict(terminal=terminal,end_xyz=list(frame.ball.position))
        if frame.restart:
            team=self.attacking if frame.last_touch in self.line[self.attacking] else self.defending
            self.physical_path(team,frame.last_touch,chain.pass_origin,terminal,'pass flight',chain.recorded_kind)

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
