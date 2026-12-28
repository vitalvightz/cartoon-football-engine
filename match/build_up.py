"""Passing and carrying until a chance opens."""
import ball as ball_logic
import math
import passing
from dataclasses import replace
from utils import clamp, mean
from .state import Chain

BESIDE_BALL=.35        # m behind the ball a carrier waits: a short step from its next touch
PRESS_GAP=2.           # m goal side of the ball a pressing defender holds (estimate)
PLAYING_DISTANCE=1.3   # m, as discipline.physical_challenge judges a ball within playing distance
DUEL_REACH=1.          # s: half the two seconds a ground duel is traced for


class BuildUp:
    def build_up(self):
        """Chains of passes, take-ons and challenges until a chance opens or the ball is lost."""
        attack=self.attack
        chain=Chain()
        if attack.rebound or attack.set_piece or self.next_restart is not None: return
        if self.holder is None and getattr(self,'physical_loose',False) and not attack.from_restart:
            from dataclasses import replace
            from physics import PhysicalFrame
            origin=list(self.ball_state.position[:2])
            initial=replace(self.ball_state,ticks=0,tick_fraction=1.)
            surface=replace(ball_logic.DEFAULT_SURFACE,sliding=True)
            last=self.physical_last_touch
            final,players,recovery=self.shadow_recovery(initial,dict(self.physical_states),'mid_mass',self.attacking,surface,authority=True,previous_touch=last)
            last=recovery.get('last_touch',last)
            terminal=recovery['terminal']
            teams={k:t for t in (0,1) for k in self.line[t] if k in players}
            frame=PhysicalFrame.from_trace(initial,final,self.physical_states,players,terminal,time_origin=self.clock,last_touch=last,teams=teams)
            self.commit_physical_frame(frame)
            if frame.restart:
                self.physical_path(teams[last],last,origin,terminal,'loose ball','recovery')
                return
            if frame.holder not in self.line[self.attacking]:
                attack.next_side=self.defending if frame.holder in self.line[self.defending] else None
                return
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
            self.close_on_ball(chain.carrier)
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
            challenger=self.challenger(chain.carrier)
            # Take-ons during build-up replace a pass, rather than adding free progression.
            if not (chain.step==0 and attack.from_restart) and self.role(chain.carrier)!='GK' and challenger and self.dice.moves.random()<0.78*clamp(.048+.035*self.has(chain.carrier,'dribbler')+.018*self.has(chain.carrier,'flair')+.012*(self.role(chain.carrier) in ('LW','RW','LM','RM')),.02,.15):
                then=self.try_take_on(chain,challenger)
                if then=='break': break
                if then=='continue': continue
            # Pressing challenges can interrupt a pass before it is attempted.
            if not (chain.step==0 and attack.from_restart) and self.role(chain.carrier)!='GK' and challenger and self.dice.duels.random()<.0455*(.7+chain.pressure):
                then=self.press_carrier(chain,challenger)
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
            # All build-up deliveries use the physical flight and actual receiving contact.
            self.strike_physical_pass(chain)
            if self.next_restart is not None or self.holder not in self.line[self.attacking]:
                attack.next_side=self.defending if self.holder in self.line[self.defending] else None
                if attack.next_side is not None: self.record.turnovers[self.attacking].append((self.minute,self.lane(chain.carrier)))
                break
            chain.carrier=self.holder
            # Advance to chance creation when the carrier sees an attacking opening.
            self.holder=chain.carrier
            chain.depth=(self.ball_state.position[0] if self.attacking==0 else 105-self.ball_state.position[0])/105
            chain.pressure=max((self.pressure_reach(d,self.defending) for d in attack.defenders if d in self.line[self.defending]),default=0)
            if chain.depth>.48 and self.dice.timing.random()<clamp((chain.depth-.48)*self.eff(chain.carrier,'decision')/80*(1-.45*clamp(chain.pressure,0,1)),0,.45):
                attack.creator=chain.carrier; break
        else:
            attack.creator=None; attack.next_side=self.attacking; self.holder=chain.carrier
        self.record.sequence_lengths.append(chain.step+1)

    def nearest_defender(self):
        """The outfield defender whose body is nearest the ball."""
        ball_xy=self.ball_state.position[:2]
        return min((d for d in self.line[self.defending] if d in self.physical_states and self.role(d)!='GK'),
                   key=lambda d:math.dist(self.physical_states[d].position,ball_xy),default=None)

    def close_on_ball(self,carrier):
        """The carrier stays with the ball between actions and the nearest defender comes to it, goal side."""
        x,y=self.ball_state.position[:2]
        sign=1 if self.attacking==0 else -1
        for k,ahead in ((carrier,-BESIDE_BALL),(self.nearest_defender(),PRESS_GAP)):
            if k not in self.physical_states: continue
            facing=0. if (ahead<0)==(sign>0) else math.pi
            self.physical_players[k]=self.physical_states[k].target((clamp(x+sign*ahead,0.,105.),y),facing,self.clock,
                                                                    watch=(x,y),yields=k!=carrier)

    def challenger(self,carrier):
        """Who can contest the ball now: nobody unless its carrier has it and a defender can get there within a duel."""
        defender=self.nearest_defender()
        if defender is None or carrier not in self.physical_states: return None
        spot=self.ball_state.position[:2]
        if math.dist(self.physical_states[carrier].position,spot)>PLAYING_DISTANCE: return None
        player=self.physical_states[defender]
        there=player.target(spot,player.facing,self.clock,self.cue(defender)[0]).advance(self.clock,self.clock+DUEL_REACH,**self.limits)
        return defender if min(math.dist(player.position,spot),math.dist(there.position,spot))<=PLAYING_DISTANCE else None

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

    def try_take_on(self,chain,opponent):
        """Carry past the nearest defender using the existing ground solver."""
        carrier=chain.carrier
        start_xy=list(self.ball_state.position[:2])
        move=self.dice.moves.choices(['burst','knock_and_run'],[1/4,1/6])[0]
        kind=self.tackle_type(opponent,carrier)
        frame,result,foul=self.resolve_build_up_duel(carrier,opponent,kind,8 if move=='knock_and_run' else 4)
        sign=1 if self.attacking==0 else -1
        won=not foul and frame.holder==carrier and (frame.players[carrier].position[0]-frame.players[opponent].position[0])*sign>0
        retained=frame.holder in self.line[self.attacking]
        outcome='fouled' if foul else 'beaten defender' if won else 'dispossessed' if frame.holder in self.line[self.defending] else 'forced backwards' if retained else 'heavy touch'
        self.stats[carrier]['dribbles']+=1
        self.stats[carrier]['dribble_'+move]+=1
        self.stats[carrier]['dribbles_completed']+=int(won)
        self.record.dribbles.append(dict(time_s=self.clock,action_order=len(self.record.passes)+len(self.record.dribbles)+len(self.record.shots),
            minute=self.minute,player=carrier,defender=opponent,technique=move,completed=won,zone=self.lane(carrier),
            outcome=outcome,start_xy=start_xy,end_xy=list(self.ball_state.position[:2]),team=self.sides[self.attacking]))
        return self.finish_build_up_duel(chain,frame,result,foul,opponent,kind,start_xy)

    def press_carrier(self,chain,opponent):
        """The nearest defender challenges before the pass."""
        carrier=chain.carrier
        kind=self.tackle_type(opponent,carrier)
        start_xy=list(self.ball_state.position[:2])
        frame,result,foul=self.resolve_build_up_duel(carrier,opponent,kind,4)
        return self.finish_build_up_duel(chain,frame,result,foul,opponent,kind,start_xy)

    def resolve_build_up_duel(self,carrier,opponent,kind,distance):
        from dataclasses import replace
        from physics import PhysicalFrame, trace_ground_duel
        import discipline
        self.advance_shadow(self.clock,observe=False)
        sign=1 if self.attacking==0 else -1
        x,y=self.physical_states[carrier].position
        target=(clamp(x+distance*sign,.1,104.9),y)
        initial=replace(self.ball_state,ticks=0,tick_fraction=1.)
        surface=replace(ball_logic.DEFAULT_SURFACE,sliding=True)
        final,players,result=trace_ground_duel(initial,dict(self.physical_states),carrier,opponent,target=target,
            technique=kind,quality={carrier:self.eff(carrier,'dribbling')/100,opponent:self.eff(opponent,'defend')/100},
            delays={k:self.cue(k)[0] for k in (carrier,opponent)},limits=self.limits,time_origin=self.clock,
            mass_bound='mid_mass',surface=surface,stability={k:self.stability(k) for k in (carrier,opponent)},
            controlled_start=True)
        last=result['last_touch'] or carrier
        foul=next((foul for incident in result['incidents']
            if (foul:=discipline.physical_challenge(incident,result['contacts'],time_origin=self.clock,defending_team=self.defending)) is not None),None)
        advantage=bool(foul and not (foul['card']=='yellow' and self.stats[foul['player']]['yellow']) and
            discipline.physical_advantage(foul,result,final,self.line[self.attacking],self.attacking))
        terminal=result['terminal']
        result['advantage']=advantage
        if foul and not advantage:
            terminal=None
        elif result['controlled_by'] is not None:
            terminal=dict(kind='controlled',player=result['controlled_by'],time=final.elapsed,position=final.position)
        elif terminal is None:
            final,players,recovery=self.shadow_recovery(final,players,'mid_mass',self.attacking,surface,authority=True,previous_touch=last)
            terminal=recovery['terminal']
            last=recovery.get('last_touch',last)
        frame=PhysicalFrame.from_trace(initial,final,self.physical_states,players,terminal,time_origin=self.clock,
            last_touch=last,teams={k:t for t in (0,1) for k in self.line[t] if k in players})
        self.commit_physical_frame(frame)
        result['terminal']=terminal
        return frame,result,foul

    def finish_build_up_duel(self,chain,frame,result,foul,opponent,kind,origin):
        carrier=chain.carrier
        retained=frame.holder in self.line[self.attacking]
        won=frame.holder in self.line[self.defending]
        if foul:
            outcome='foul'
        elif result['tackle_contacts']:
            outcome='won' if won else 'lost' if retained else 'unresolved'
        else:
            outcome='contained' if kind=='contain' and retained else 'missed' if retained else 'unresolved'
        self.ground_duel(opponent,carrier,kind,outcome,recovery_player=frame.holder)
        if foul: self.record_physical_challenge(foul,result['advantage'])
        if foul and not result['advantage']:
            return 'break'
        if frame.restart:
            team=self.attacking if frame.last_touch in self.line[self.attacking] else self.defending
            self.physical_path(team,frame.last_touch,origin,result['terminal'],'physical duel',kind)
            return 'break'
        if won:
            self.record.turnovers[self.attacking].append((self.minute,self.lane(carrier)))
            self.attack.next_side=self.defending
            return 'break'
        if retained:
            chain.carrier=frame.holder
            return 'continue'
        self.attack.next_side=None
        return 'break'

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
        direct_goal=not (chain.from_throw_in or attack.restarted_by=='indirect_free_kick' and chain.step==0)
        frame,diagnostic=self.shadow_execution(initial,chain.carrier,self.attacking,chain.receiver,direct_goal=direct_goal,authority=True)
        self.commit_physical_frame(frame)
        chain.complete=frame.holder==chain.receiver
        event=self.record_pass(chain.carrier,chain.receiver,chain.recorded_kind,chain.complete,'build_up',chain.pass_origin,
            physical_end=frame.ball.position,intended=intended,restart=attack.restarted_by if chain.step==0 and attack.restarted_by in ('free_kick','indirect_free_kick','goal_kick','throw_in') else None)
        event['contact_shadow']=diagnostic
        contact=diagnostic['terminal'] or {}
        classification=diagnostic['classification']
        if classification in ('interceptions','blocked_passes') and contact.get('player') in self.line[self.defending]:
            self.intervention(contact['player'],classification,'possession won' if frame.holder==contact['player'] else 'deflected')
        terminal=diagnostic['outcomes']['mid_mass']['terminal']
        event['physics']=dict(terminal=terminal,end_xyz=list(frame.ball.position))
        if frame.restart:
            team=self.attacking if frame.last_touch in self.line[self.attacking] else self.defending
            self.physical_path(team,frame.last_touch,chain.pass_origin,terminal,'pass flight',chain.recorded_kind,frame.restart[0]=='kick_off')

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
