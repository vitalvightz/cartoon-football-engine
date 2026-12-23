"""Passing and carrying until a chance opens."""
import ball as ball_logic
import math
from utils import clamp, mean
from .constants import DELIBERATE


class BuildUp:
    def build_up(self):
        """Chains of passes, take-ons and challenges until a chance opens or the ball is lost."""
        for self.chain in range(0 if self.pending or self.restart else 1):
            if self.next_restart is not None: break
            if self.holder in self.line[self.i]:
                self.carrier=self.holder; self.coordinated['retained_carrier_phases']+=1
            else:
                bx=self.ball_state.position[0]/105 if self.i==0 else 1-self.ball_state.position[0]/105
                by=(self.ball_state.position[1]-34)/34*(1 if self.i==0 else -1)
                self.carrier=min(self.line[self.i],key=lambda k:math.hypot(105*(self.position(k,self.i,"attack")[2]-bx),34*(self.attack_width(k,self.i)-by))/(.5+self.eff(k,"decision")/100))
            self.holder=self.carrier
            self.kick=self.goal_kick==self.i and self.chain==0
            if self.kick:
                self.carrier=next((k for k in self.line[self.i] if self.role(k)=='GK'),self.carrier)
                self.holder=self.carrier
                self.coordinated['goal_kicks']+=1
            self.step=-1
            while self.clock<self.minute*60:
                self.step+=1
                self.advance_shadow(self.clock)
                self.clock+=self.timing_rng.uniform(2,6)*(1.15-.3*self.press[self.j])
                self.options=[k for k in self.attackers if k!=self.carrier]
                # Keep close support players spread across distinct passing angles.
                self.spread_support()
                self.receiver=self.select_receiver(self.carrier,self.options)
                self.nearby=self.pressure_order(self.defenders,self.j)[:2]
                self.pressure=self.press[self.j]*mean([self.eff(k,'stamina')/100 for k in self.nearby])
                trigger=self.eff(self.carrier,'decision')<75 or self.step==0
                if trigger and len(self.nearby)>=2: self.coordinated['press_triggers']+=1
                # Take-ons during build-up replace a pass, rather than adding free progression.
                if not (self.kick and self.step==0) and self.role(self.carrier)!='GK' and self.nearby and self.move_rng.random()<0.78*clamp(.048+.035*self.has(self.carrier,'dribbler')+.018*self.has(self.carrier,'flair')+.012*(self.role(self.carrier) in ('LW','RW','LM','RM')),.02,.15):
                    then=self.try_take_on()
                    if then=='break': break
                    if then=='continue': continue
                # Pressing challenges can interrupt a pass before it is attempted.
                if not (self.kick and self.step==0) and self.role(self.carrier)!='GK' and self.nearby and self.duel_rng.random()<.0455*(.7+self.pressure):
                    then=self.press_carrier()
                    if then=='break': break
                    if then=='continue': continue
                from_goal_kick=self.kick and self.step==0
                self.launch=from_goal_kick and self.aerial_rng.random()<clamp(.40+.45*(self.direct[self.i]-.5)+.20*(self.press[self.j]-.5),.15,.80)
                if from_goal_kick:
                    targets=[k for k in self.options if self.position(k,self.i,"attack")[2]>=.5] if self.launch else [k for k in self.options if self.position(k,self.i,"attack")[2]<.5]
                    if targets: self.receiver=self.choose(targets,[self.eff(k,'aerial') if self.launch else self.eff(k,'passing') for k in targets])
                    self.kind='chipped' if self.launch else 'short'
                    self.coordinated['long_goal_kicks']+=int(self.launch)
                else: self.kind=self.pass_type(self.carrier,self.receiver)
                if not from_goal_kick and not (self.active_restart and self.active_restart[0]=='throw_in' and self.chain==self.step==0) and self.offside(self.receiver,self.carrier,self.kind):
                    self.record_pass(self.carrier,self.receiver,self.kind,False,'build_up'); self.next_transition=self.j; self.award('indirect_free_kick',self.j,'offside'); break
                # A dangerous delivery can be reached by a defender before its intended receiver.
                self.pass_origin=list(self.ball_state.position[:2])
                self.depth=self.position(self.receiver,self.i,"attack")[2]
                back=[d for d in self.defenders if d in self.line[self.j] and self.defensive_depth(d,self.j)<=.55]
                if not from_goal_kick and self.depth>=.65 and self.kind in ('forward','through_ball','chipped') and back:
                    defender=max(back,key=lambda d:self.coverage(d,-self.lane(self.receiver),False,self.j)*self.eff(d,'defend'))
                    danger=clamp((self.depth-.5)*.85*self.coverage(defender,-self.lane(self.receiver),False,self.j)*self.eff(defender,'defend')/75,.02,.30)
                    if self.defense_rng.random()<danger and self.clear_danger(defender,-self.lane(self.receiver),self.pressure+.35,self.depth,contact=True):
                        self.record_pass(self.carrier,self.receiver,self.kind,False,'build_up',self.pass_origin)
                        self.next_transition=self.clearance_recovery
                        break
                self.long_shadow=self.long_pass_shadow(self.carrier,self.receiver,self.kind,self.pressure) if self.kind!='short' and not (self.active_restart and self.active_restart[0]=='throw_in' and self.chain==self.step==0) else None
                intercepted=self.read_pass(self.defenders,self.receiver,self.kind,self.carrier) if not from_goal_kick and not (self.active_restart and self.active_restart[0]=='throw_in' and self.chain==self.step==0) else None
                if intercepted is not None:
                    self.record_pass(self.carrier,self.receiver,self.kind,False,'build_up',self.pass_origin); self.next_transition=intercepted
                    if self.long_shadow is not None: self.pass_events[-1]['contact_shadow']=self.long_shadow
                    self.turnovers[self.i].append((self.minute,self.lane(self.carrier))); break
                self.complete=self.r.random()<=self.pass_probability(self.carrier,self.receiver,self.kind)
                self.execution=None
                self.terminal=None
                if self.kind=='short' and not from_goal_kick and not (self.active_restart and self.active_restart[0]=='throw_in' and self.chain==self.step==0):
                    self.strike_short_pass()
                # High deliveries may be contested at their destination, not the passer's location.
                self.high_kind = 'goalkeeper launch' if self.role(self.carrier)=='GK' and self.kind=='chipped' else 'chipped pass' if self.kind=='chipped' else None
                if self.high_kind:
                    then=self.contest_high_pass()
                    if then=='break': break
                    if then=='continue': continue

                self.record_pass(self.carrier,self.receiver,self.kind,self.complete,'build_up',self.pass_origin)
                if self.long_shadow is not None: self.pass_events[-1]['contact_shadow']=self.long_shadow
                if self.execution is not None: self.pass_events[-1]['physics']=self.execution
                if not self.complete:
                    if self.lose_pass(): break
                self.carrier=self.receiver
                # Advance to chance creation when the carrier sees an attacking opening.
                self.holder=self.carrier
                self.depth=(self.ball_state.position[0] if self.i==0 else 105-self.ball_state.position[0])/105
                self.pressure=max((self.pressure_reach(d,self.j) for d in self.defenders if d in self.line[self.j]),default=0)
                if self.depth>.48 and self.timing_rng.random()<clamp((self.depth-.48)*self.eff(self.carrier,'decision')/80*(1-.45*clamp(self.pressure,0,1)),0,.45):
                    self.creator=self.carrier; break
            else:
                self.creator=None; self.next_transition=self.i; self.holder=self.carrier
            self.sequence_lengths.append(self.step+1)

    def spread_support(self):
        """Three players move to give the carrier passing angles."""
        if not (self.kick and self.step==0):
            bx=self.ball_state.position[0]/105 if self.i==0 else 1-self.ball_state.position[0]/105
            by=(self.ball_state.position[1]-34)/34*(1 if self.i==0 else -1)
            available=[k for k in self.options if math.hypot(105*(self.position(k,self.i,'attack')[2]-bx),34*(self.attack_width(k,self.i)-by))<=30]
            for dx,dy in ((-10,0),(5,-12),(5,12)):
                if not available: break
                td=clamp(bx+dx/105,.03,.97); tw=clamp(by+dy/34,-.95,.95)
                if len(self.line[self.j])>=2: td=min(td,max(bx,.5,1-sorted(self.defensive_depth(d,self.j) for d in self.line[self.j])[1]))
                k=min(available,key=lambda k:math.hypot(105*(self.position(k,self.i,'attack')[2]-td),34*(self.attack_width(k,self.i)-tw)))
                available.remove(k)
                pos,ow,od=self.position(k,self.i,'attack')
                distance=math.hypot(105*(td-od),34*(tw-ow))
                fraction=min(1,(2+self.eff(k,'acceleration')/20)*(self.eff(k,'off_the_ball')+self.eff(k,'teamwork'))/200/max(distance,.01))
                self.movement_positions[self.i][k]=(pos,ow+(tw-ow)*fraction,od+(td-od)*fraction)
                self.coordinated['support_moves']+=int(distance>.5)

    def try_take_on(self):
        """The carrier takes on the nearest defender."""
        opponent=self.nearby[0]
        pace=self.eff(self.carrier,'pace'); self.technique=(self.eff(self.carrier,'passing')+self.eff(self.carrier,'finish'))/2
        self.move=self.move_rng.choices(['burst','knock_and_run','body_feint','stepover','nutmeg','roulette','drag_back','elastico','rainbow_flick'],[pace/4,pace/6,self.technique/4,self.technique/7*(1+self.has(self.carrier,'flair')),2,1,5,.5,.08])[0]
        skill=pace if self.move in ('burst','knock_and_run') else self.technique
        self.kind=self.tackle_type(opponent,self.carrier)
        physical=self.shadow_ground(self.carrier,opponent,self.kind,self.move)
        if self.kind=='contain':
            self.ground_duel(opponent,self.carrier,self.kind,'contained',physical); return 'continue'
        won=self.move_rng.random()<clamp(.53-self.tackle_adjust(opponent,self.carrier,self.kind)+(skill-self.eff(opponent,'defend'))/180-.05*self.pressure-{'nutmeg':.08,'roulette':.07,'elastico':.12,'rainbow_flick':.22}.get(self.move,0),.15,.85)
        self.outcome='beaten defender' if won else self.move_rng.choices(['dispossessed','heavy touch','forced backwards'],[65,15,20])[0]
        self.stats[self.carrier]['dribbles']+=1; self.stats[self.carrier]['dribble_'+self.move]+=1; self.stats[self.carrier]['dribbles_completed']+=int(won)
        if (self.outcome in ('dispossessed','loose ball retained') or self.outcome=='beaten defender') and self.challenge_foul(opponent,self.carrier,self.kind,self.i,self.j): return 'break'
        self.out=False
        if self.outcome=='dispossessed':
            self.out,recover,winner=self.tackle_recovery(opponent,self.carrier,self.kind)
            self.outcome='dispossessed' if recover else 'loose ball retained'
            if not self.out and not recover: self.carrier=winner; self.holder=winner
        self.ground_duel(opponent,self.carrier,self.kind,{'dispossessed':'won','loose ball retained':'lost','beaten defender':'missed','forced backwards':'contained','heavy touch':'miscontrol'}[self.outcome],physical)
        self.dribble_events.append(dict(minute=self.minute,player=self.carrier,defender=opponent,technique=self.move,completed=won,zone=self.lane(self.carrier),outcome=self.outcome))
        if physical is not None: self.dribble_events[-1]['contact_shadow']=physical
        if self.out: return 'break'
        if self.outcome=='dispossessed' or self.outcome=='heavy touch' and self.move_rng.random()<.65:
            self.turnovers[self.i].append((self.minute,self.lane(self.carrier))); self.next_transition=self.j; return 'break'
        return 'continue'

    def press_carrier(self):
        """The nearest defender challenges before the pass."""
        opponent=self.nearby[0]
        if self.transition==self.i and not self.in_box(self.j) and self.eff(self.carrier,'pace')>self.eff(opponent,'pace') and self.breach(opponent,self.carrier,self.i,self.j,DELIBERATE,{'tactical trip':5,'shirt pull':3,'obstruction':1.5,'deliberate handball':.2}): return 'break'
        self.tackle=self.tackle_type(opponent,self.carrier)
        physical=self.shadow_ground(self.carrier,opponent,self.tackle)
        if self.tackle=='contain':
            self.ground_duel(opponent,self.carrier,self.tackle,'contained',physical); return 'continue'
        contact=self.duel_rng.random()<clamp(.55+(self.eff(opponent,'defend')-self.eff(self.carrier,'decision'))/180+self.tackle_adjust(opponent,self.carrier,self.tackle),.25,.8)
        if (contact or not self.in_box(self.j)) and self.challenge_foul(opponent,self.carrier,self.tackle,self.i,self.j): return 'break'
        if contact:
            self.out,recover,winner=self.tackle_recovery(opponent,self.carrier,self.tackle)
            self.ground_duel(opponent,self.carrier,self.tackle,'won' if recover else 'lost',physical)
            if self.out: return 'break'
            if recover:
                self.turnovers[self.i].append((self.minute,self.lane(self.carrier))); self.next_transition=self.j; return 'break'
            self.carrier=winner; self.holder=self.carrier
        else:
            self.ground_duel(opponent,self.carrier,self.tackle,'missed',physical)
        return 'continue'

    def strike_short_pass(self):
        """A ground pass, struck and rolled by the ball physics."""
        distance,_,_=self.pass_geometry(self.receiver)
        self.nearest=min((math.hypot(105*self.defensive_depth(d,self.j)-(self.pass_origin[0] if self.j==0 else 105-self.pass_origin[0]),34*self.defensive_width(d,self.j)-(self.pass_origin[1]-34)*(1 if self.j==0 else -1)) for d in self.defenders if d in self.line[self.j] and self.role(d)!='GK'),default=5)
        sign=1 if self.i==0 else -1
        direction=math.atan2(34+sign*34*self.attack_width(self.receiver,self.i)-self.pass_origin[1],105*(self.depth if self.i==0 else 1-self.depth)-self.pass_origin[0])
        ux,uy=math.cos(direction),math.sin(direction)
        velocity,bobble,self.launch,execution_pressure=self.short_launch(self.carrier,distance,direction,self.nearest)
        self.ball_state=ball_logic.BallState((*self.pass_origin,ball_logic.BALL_RADIUS),velocity)
        contact_shadow=None
        if self.shadow_contacts:
            contact_shadow=self.shadow_execution(self.ball_state,self.carrier,self.i,self.receiver)
        self.ball_state,self.terminal=ball_logic.trace_pass(self.ball_state,(ux,uy),distance)
        x,y,z=self.ball_state.position
        lateral=-(x-self.pass_origin[0])*uy+(y-self.pass_origin[1])*ux
        arrival=math.hypot(*self.ball_state.velocity)
        reachable=(distance<=0 or self.terminal is not None and self.terminal['kind']=='target') and abs(lateral)<=.8 and z<=1.5
        self.complete=reachable
        elapsed=self.ball_state.elapsed
        self.execution=dict(launch_speed_ms=round(self.launch,2),arrival_speed_ms=round(arrival,2),flight_seconds=round(elapsed,2),lateral_error_m=round(lateral,2),bobble=bobble,reachable=reachable,end_xyz=list(self.ball_state.position),terminal=self.terminal)
        if contact_shadow is not None: self.execution['contact_shadow']=contact_shadow

    def contest_high_pass(self):
        """A defender may challenge a high ball in the air."""
        candidates=[d for d in self.defenders if d in self.line[self.j]]
        if candidates:
            weights=[math.exp(-5*(self.defensive_depth(d,self.j)-(1-self.depth))**2-1.8*(self.lane(d)+self.lane(self.receiver))**2) for d in candidates]
            opponent=self.aerial_rng.choices(candidates,weights)[0]
            if self.aerial_rng.random()<(.95 if self.launch else .34)*weights[candidates.index(opponent)]*(.7+.6*self.direct[self.i]):
                self.locate(self.i,self.depth,self.attack_width(self.receiver,self.i),action='pass_reception')
                winner,self.event=self.aerial_duel(self.receiver,opponent,self.high_kind,clamp(.5+(self.aerial_skill(self.receiver)-self.aerial_skill(opponent))/140,.12,.88))
                if winner is None: return 'break'
                self.complete=winner==self.receiver
                self.event['outcome']='directed header' if self.aerial_rng.random()<self.eff(winner,'decision')/100 else 'loose ball'
                if self.event['outcome']=='loose ball':
                    self.coordinated['second_ball_contests']+=1
                    self.event['recovery_team']=self.sides[self.i] if self.aerial_rng.random()<(.65 if self.complete else .35) else self.sides[self.j]
                else: self.event['recovery_team']=self.sides[self.i] if self.complete else self.sides[self.j]
                self.record_pass(self.carrier,self.receiver,self.kind,self.complete,'build_up',self.pass_origin)
                if self.long_shadow is not None: self.pass_events[-1]['contact_shadow']=self.long_shadow
                if self.event['recovery_team']==self.sides[self.j]:
                    self.next_transition=self.j; self.turnovers[self.i].append((self.minute,self.lane(self.receiver))); return 'break'
                self.carrier=self.receiver if self.complete and self.event['outcome']=='directed header' else self.choose(self.options,[self.coverage(k,self.lane(self.receiver),True,self.i)*self.eff(k,'decision') for k in self.options])
                self.holder=self.carrier
                return 'continue'

    def lose_pass(self):
        """A pass that went astray: who gets it."""
        if self.execution is not None:
            self.pass_events[-1]['end_xy']=list(self.ball_state.position[:2])
            if self.terminal is not None and self.terminal['side'] is not None:
                self.next_transition=self.physical_path(self.i,self.carrier,self.pass_origin,self.terminal,'misplaced pass','short')
                return True
        elif self.inaccurate_path(self.i,self.depth,self.attack_width(self.receiver,self.i),'misplaced pass',self.eff(self.carrier,'passing'),self.pressure,.18 if self.kind=='short' else .32):
            self.next_transition=self.j; return True
        self.turnovers[self.i].append((self.minute,self.lane(self.carrier))); self.zones[self.i][{-1:"left",0:"centre",1:"right"}[self.lane(self.carrier)]+"_turnovers"]+=1
        self.depth=self.position(self.receiver,self.i,"attack")[2]
        back=[d for d in self.defenders if d in self.line[self.j] and self.defensive_depth(d,self.j)<=.55]
        if self.depth>=.65 and self.kind in ('forward','through_ball','chipped') and back and self.defense_rng.random()<.48:
            defender=max(back,key=lambda d:self.coverage(d,-self.lane(self.receiver),False,self.j)*self.eff(d,'defend'))
            if not self.clear_danger(defender,-self.lane(self.receiver),self.pressure): self.next_transition=self.intercept(self.defenders,-self.lane(self.receiver),self.receiver,self.kind); return True
            else: self.next_transition=self.clearance_recovery; return True
        else: self.next_transition=self.intercept(self.defenders,-self.lane(self.receiver),self.receiver,self.kind)
        return True
