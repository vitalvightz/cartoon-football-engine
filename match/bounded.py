"""Short physical runs, used by tests and benchmarks."""
import ball as ball_logic
import duels
import math
import movement
import passing
import statistics
from dataclasses import replace
from physics import PhysicalFrame
from types import MappingProxyType
from utils import clamp, mean
from .constants import GOAL_HALF_WIDTH


class Bounded:
    def play_bounded(self):
        """A short run played wholly by the physics; ends with its own report."""
        self.set_up_bounded()
        for _ in range(self.physical_pass_limit):
            # The first kick must preserve the statutory centre-circle exclusion.
            # Begin the hold/press phase after kickoff has put the ball in play.
            if not self.physical_mixed_actions and self.physical_possession_phase and (self.actions or self.physical_scenario is not None):
                self.frame=self.assess_physical_possession(self.frame,0 if self.frame.holder in self.line[0] else 1)
                self.frame=self.commit_physical_frame(self.frame)
            self.carrier=self.frame.holder
            self.i=0 if self.carrier in self.line[0] else 1;self.j=1-self.i
            self.origin=self.frame.ball.position
            self.defenders=[k for k in self.line[self.j] if self.role(k)!='GK']
            # The keeper races passes and carries like any opponent (shots model them apart).
            self.rivals=[k for k in self.line[self.j] if k in self.physical_states]
            # Do not choose a teammate occupying the carrier's body.
            # Approach to an overlapping body is not a pass option.
            self.options=[k for k in self.line[self.i] if k!=self.carrier and self.role(k)!='GK'
                     and math.dist(self.physical_states[self.carrier].position,self.physical_states[k].position)>=.486
                     and .486<=math.dist(self.origin[:2],self.physical_states[k].position)<=(math.inf if self.physical_mixed_actions else 30)]
            self.live_choice=self.physical_mixed_actions and (self.actions or self.physical_scenario is not None) and not (self.restart_setups and self.restart_setups[-1]['restart_clock']==self.clock)
            if not self.options and not self.live_choice: self.stop='no_short_receiver';break
            self.marker=min(self.defenders,key=lambda k:math.dist(self.origin[:2],self.frame.players[k].position),default=None)
            self.nearest=math.dist(self.origin[:2],self.frame.players[self.marker].position) if self.marker else 5.
            self.surface=replace(ball_logic.DEFAULT_SURFACE,sliding=True)
            self.delivery=self.selected=self.preferences=None;self.decision_scores=[];self.target=None;self.intention=None;self.shooting=False
            self.choose_action()
            if self.receiver is None and self.intention is None and self.marker is None and not self.shooting:
                self.stop='no_short_receiver';break
            if self.take_action(): break
            if self.physical_mixed_actions:
                self.event.update(nearest_defender=self.nearest,directness=self.direct[self.i],opponent_press=self.press[self.j],decision_scores=self.decision_scores,selected_route=self.selected,preferences=self.preferences)
            self.actions.append(self.event)
            if self.physical_mixed_actions and self.event['action'] in ('pass','shot') and self.outcome['handling_review']:
                self.stop='handling_review';break
            if self.frame.restart:
                if self.restart_bounded(): break
                continue
            if self.holder is None:
                self.stop='recovery_horizon';break
        return dict(mode='physical_mixed_actions' if self.physical_mixed_actions else 'physical_pass_validation',stop_reason=self.stop,actions=self.actions,
            clock=self.frame.clock,holder=self.frame.holder,last_touch=self.frame.last_touch,restart=self.frame.restart,
            physical_frame=self.frame,ball=self.frame.ball.snapshot(),
            players={k:dict(state=p.state,facing=p.facing) for k,p in self.frame.players.items()},
            restart_setups=self.restart_setups,score=self.score,ball_events=self.ball_events,reset_counts=dict(self.reset_counts))

    def set_up_bounded(self):
        """Players and ball at the kick-off or in the chosen scenario."""
        if self.physical_scenario is None:
            if not self.active_restart or self.active_restart[0]!='kick_off':
                raise RuntimeError('Physical validation requires kickoff')
            self.i=self.active_restart[1]
            for k,(x,y) in self.physical_shape(self.i,kickoff=True).items():
                t=0 if k in self.line[0] else 1; sign=1 if t==0 else -1
                self.physical_players[k]=movement.PhysicalPlayer.stationary(
                    t,(y-34)/34*sign,(x if t==0 else 105-x)/105,self.clock,**self.physique(k))
        else:
            self.zones={'deep_build_up':15.,'midfield_possession':52.5,'high_press':52.5,'attacking_third':82.,'box_possession':94.}
            if self.physical_scenario not in self.zones: raise ValueError(f'Unknown physical diagnostic scenario: {self.physical_scenario}')
            # Explicit diagnostic-only open-play start; standard kickoff path remains unchanged.
            self.ball_state=ball_logic.BallState((self.zones[self.physical_scenario],34.,ball_logic.BALL_RADIUS))
            self.i=0
            for t in (0,1):
                sign=1 if t==0 else -1
                for k,(x,y) in self.physical_shape(self.i if self.physical_mixed_actions else t).items():
                    if self.physical_mixed_actions and k not in self.line[t]: continue
                    self.physical_players[k]=movement.PhysicalPlayer.stationary(
                        t,(y-34)/34*sign,(x if t==0 else 105-x)/105,self.clock,**self.physique(k))
        self.holder=min((k for k in self.line[self.i] if self.role(k)!='GK'),key=lambda k:math.dist(self.physical_states[k].position,self.ball_state.position[:2]))
        sign=1 if self.i==0 else -1; x,y=self.ball_state.position[:2]
        # Stand the holder's left foot (stature units .095 across, .05 ahead) at the ball.
        tall=self.stature(self.holder)
        self.physical_players[self.holder]=movement.PhysicalPlayer.stationary(self.i,(y-34)/34*sign-.095*tall/34,(x if self.i==0 else 105-x)/105-.05*tall/105,self.clock,**self.physique(self.holder))
        if self.physical_scenario=='high_press':
            for n,k in enumerate(sorted((k for k in self.line[1] if self.role(k)!='GK'),key=lambda k:math.dist(self.physical_states[k].position,(x,y)))[:3]):
                px,py=x+2+n,y+(n-1)*3
                self.physical_players[k]=movement.PhysicalPlayer.stationary(1,(34-py)/34,(105-px)/105,self.clock,**self.physique(k))
        for k,player in self.physical_players.items():
            if player.capacity is None: self.physical_players[k]=replace(player,**self.abilities(k))
        self.frame=PhysicalFrame(self.ball_state,MappingProxyType(dict(self.physical_players)),self.clock,self.holder,self.holder,None)
        if self.physical_mixed_actions:
            for k,self.target in self.physical_support(self.i,self.holder,self.frame.ball.position[:2]).items():
                player=self.physical_states[k]
                self.physical_players[k]=player.target(self.target,player.facing,self.clock,self.cue(k)[0],
                                                  watch=tuple(self.frame.ball.position[:2]))
            self.frame=PhysicalFrame(self.frame.ball,MappingProxyType(dict(self.physical_players)),self.clock,self.holder,self.holder,None)
        self.chain=self.step=0
        self.stop='action_limit' if self.physical_mixed_actions else 'pass_limit';self.actions=[];self.restart_setups=[]

    def choose_action(self):
        """The carrier weighs passes, carries and a shot, and picks one."""
        if self.physical_mixed_actions:
            # One choice over every physical opportunity, valued on identical terms.
            max_speed=ball_logic.striking_speed(self.eff(self.carrier,'shot_power'))
            jumps=self.jump_speeds([*self.options,*self.rivals])
            ground_targets={k:passing.lead_target(self.origin,k,self.physical_states[k],self.clock,self.shadow_limits,self.surface,math.inf) for k in self.options}
            routes=passing.delivery_routes(self.origin,self.physical_states,self.carrier,self.options,self.rivals,ground_targets,
                self.clock,self.shadow_limits,self.cue,jumps,self.surface,max_speed)
            on_ground=self.frame.ball.position[2]<=ball_logic.BALL_RADIUS+1e-8
            if self.live_choice and self.marker and on_ground:
                touch_xy=ball_logic.ground_motion(self.origin,self.frame.ball.velocity,self.frame.ball.spin,self.cue(self.carrier)[0],self.surface)[0][:2]
                routes.update(duels.carry_routes(self.frame,self.carrier,self.rivals,self.marker,touch_xy,self.eff(self.carrier,'dribbling'),
                    self.cue,jumps,self.shadow_limits,self.clock))
            self.pressure=clamp((5-self.nearest)/3,0,1)
            def route_value(route,c,neutral=False):
                """Expected change in possession value (EPV form): success gain against turnover cost."""
                receiver,kind=route
                rate=(lambda k,a:70.) if neutral else self.eff
                carry=kind in ('carry','dribble')
                if carry: receiver=self.carrier
                skill=(rate(self.carrier,'dribbling') if carry else
                       (rate(self.carrier,'long_passing' if kind or c['distance']>30 else 'passing')+rate(self.carrier,'technique'))/2)/100
                # Anticipated execution error (metres) is time an opponent gains.
                error=0. if carry else c['distance']*((.025+.10*(1-skill)+.06*self.pressure) if kind else (.008+.035*(1-skill)+.012*self.pressure))
                # Metres of error become time for the opponent who threatens this route.
                rival_top=self.capacity(c['rival'])['top'] if c.get('rival') else self.shadow_limits['top']
                margin=c['margin']-error/rival_top
                # Vision recognises threats; composure keeps that recognition under pressure.
                vision=rate(self.carrier,'vision')/100*(1-.5*self.pressure*(1-rate(self.carrier,'composure')/100))
                # Danger the passer misses scales a losing margin towards zero (safe for infinities).
                if margin<0: margin*=1-.75*(1-vision)
                # Seconds, compared on the pursuit planner's 60-tick cue resolution.
                win=1/(1+math.exp(-clamp(margin/.25,-30,30)))
                # Reception difficulty comes from the physical receiving chain; vision is
                # how much of it the passer recognises (the unaware assume it will be controlled).
                control=1-vision if c['controlled'] is False else 1.
                # Time to act: the closing opponent must outlast the receiver's reaction.
                # Arriving into a challenge is part of keeping the ball, for every route.
                room=1/(1+math.exp(-clamp((c['closing']/rival_top-self.cue(receiver)[0])/.25,-30,30)))
                safety=win*control*room
                point=c['point'][:2]
                onward=c['receiver'].state[2:]
                continuation=passing.pitch_value((clamp(point[0]+onward[0],0,105),clamp(point[1]+onward[1],0,68)),self.i)-passing.pitch_value(point,self.i)
                # Turnover cost: opponent threat at the loss, scaled by goal-side numbers.
                behind=lambda team:sum((p.position[0]-point[0])*(1 if self.i==0 else -1)<0 for k,p in self.physical_states.items()
                                       if k in self.line[team] and k not in (self.carrier,receiver) and self.role(k)!='GK')
                exposure=1/(1+math.exp(behind(self.i)-behind(self.j)))
                risk=1.5-(.5 if neutral else self.direct[self.i])
                return (safety*(passing.pitch_value(point,self.i)+max(0.,continuation))
                        -(1-safety)*risk*passing.pitch_value(point,self.j)*exposure-passing.pitch_value(self.origin[:2],self.i))
            def shot_value(neutral=False):
                """Goal value of shooting now on route_value's scale (xT: a goal is 1).

                Spread comes from the strike's own execution error; the keeper and
                blockers are raced with the same movement estimates as a pass."""
                rate=(lambda k,a:70.) if neutral else self.eff
                goal=(105. if self.i==0 else 0.,34.)
                distance=math.dist(self.origin[:2],goal)
                speed=ball_logic.STRIKES['placed'][0]*max_speed
                flight=distance/speed
                sd_y,sd_z=ball_logic.strike_error(rate(self.carrier,'technique'),rate(self.carrier,'finish'),rate(self.carrier,'balance'),
                                                  rate(self.carrier,'composure'),clamp((5-self.nearest)/4,0,1))
                keeper=next((k for k in self.line[self.j] if self.role(k)=='GK'),None)
                reach=self.capacity(keeper)['top']*max(0.,flight-self.cue(keeper)[0]) if keeper else 0.
                keeper_y=self.physical_states[keeper].position[1] if keeper else 34.
                normal=lambda x:.5*(1+math.erf(x/math.sqrt(2)))
                # launch_shot aims uniformly .4-3.2 m either side of centre, .25-2.1 m high.
                scored=0.
                for offset in (.4,1.8,3.2):
                    for side in (-1,1):
                        aim=34+side*offset
                        wide=normal((34+GOAL_HALF_WIDTH-aim)/(distance*sd_y+1e-9))-normal((34-GOAL_HALF_WIDTH-aim)/(distance*sd_y+1e-9))
                        high=mean([normal((2.44-z)/(distance*math.radians(sd_z)+1e-9)) for z in (.25,1.18,2.1)])
                        scored+=wide*high*(abs(aim-keeper_y)>reach)/6
                direction=((goal[0]-self.origin[0])/distance,(goal[1]-self.origin[1])/distance)
                lane=passing.lane_margin(self.origin,(direction[0]*speed,direction[1]*speed,0.),flight,self.defenders,
                                         self.physical_states,self.cue,self.shadow_limits,self.surface) if self.defenders else math.inf
                scored*=1/(1+math.exp(-clamp(lane/.25,-30,30)))
                risk=1.5-(.5 if neutral else self.direct[self.i])
                return scored-(1-scored)*risk*passing.pitch_value(self.origin[:2],self.j)-passing.pitch_value(self.origin[:2],self.i)
            SHOT=('shot',None)
            shooting_possible=self.live_choice and self.role(self.carrier)!='GK' and on_ground
            if routes:
                keys=list(routes)
                optimistic=[route_value(route,routes[route]) for route in keys]
                # Decision sharpens the choice relative to how distinct the options are;
                # poorer deciders sample more widely. Scale-free across pitch zones.
                spread=statistics.pstdev(optimistic) if len(optimistic)>1 else 0.
                temperature=.5*(1.5-self.eff(self.carrier,'decision')/100)*spread+1e-9
                # Control can only lower a value: test the physical reception only
                # where the route could still carry at least 1% of the best weight.
                # Repeat against the current best: a downgraded leader can lift an
                # unchecked route above the 1% threshold, and it must be checked too.
                values=optimistic
                while True:
                    best=max(values)
                    self.pending=[route for route,v in zip(keys,values)
                             if routes[route]['controlled'] is None and math.exp((v-best)/temperature)>=.01]
                    if not self.pending: break
                    for route in self.pending:
                        c=routes[route]
                        c['controlled']=passing.receivable(c['launch'],self.physical_states,route[0],self.cue,self.shadow_limits,self.clock,self.surface)
                    values=[route_value(route,routes[route]) for route in keys]
                # Shooting competes on the same terms as every pass and carry.
                choices=keys+[SHOT] if shooting_possible else keys
                scores=values+[shot_value()] if shooting_possible else values
                top=max(scores)
                weights=[math.exp((v-top)/temperature) for v in scores]
                # Temperature already sets how widely a decider samples; no floor weight
                # for routes the softmax rules out.
                self.selected=self.r.choices(choices,weights=weights,k=1)[0]
                self.shooting=self.selected==SHOT
                neutral=[route_value(route,routes[route],True) for route in keys]
                for route,v,nv,w in zip(keys,values,neutral,weights):
                    c=routes[route]
                    self.decision_scores.append(dict(receiver=route[0],delivery=route[1] or 'ground',value=v,neutral_value=nv,weight=w,
                        margin=c['margin'],closing=c['closing'],distance=c['distance'],jump=c['jump'],controlled=c['controlled'],obstructed=c.get('obstructed')))
                self.preferences=dict(preferred=choices[scores.index(top)],preferred_neutral=keys[neutral.index(max(neutral))])
                if self.shooting:
                    self.receiver=self.delivery=None
                    self.decision_scores.append(dict(receiver=None,delivery='shot',value=scores[-1],neutral_value=shot_value(True),weight=weights[-1]))
                else:
                    self.receiver,self.delivery=self.selected
                    self.target=routes[self.selected]['target']
                if self.shooting: pass
                elif self.delivery in ('carry','dribble'):
                    self.intention=(self.delivery,self.target,routes[self.selected]['defender']);self.receiver=self.delivery=None
            else:
                self.receiver=None
        else:
            targets,clear,margins=passing.physical_pass_options(
                self.origin,self.physical_states,self.carrier,self.options,self.defenders,self.physical_shape(self.i)[self.carrier],self.clock,self.shadow_limits,self.cue,self.surface)
            viable=list(dict.fromkeys([*clear,*margins]))
            route_margins={k:margins[k] if k in clear else min(0.,margins[k]) for k in viable}
            safe=[k for k in viable if route_margins[k]>0]
            if viable and not safe:
                # No unthreatened route: keep the least exposed options.
                best=max(route_margins.values())
                safe=[k for k in viable if route_margins[k]>=best-1.]
            receiver_space={k:1-max((math.exp(-math.dist(self.physical_states[k].position,self.physical_states[d].position)/8)
                for d in self.defenders),default=0) for k in (safe or viable)}
            self.receiver=passing.select_receiver(self.pass_geometry,self.pass_probability,self.direct,self.i,self.transition,self.eff,self.choose,
                self.carrier,safe or viable,pressure=clamp((5-self.nearest)/3,0,1),receiver_space=receiver_space) if viable else None
            self.target=targets.get(self.receiver)

    def take_action(self):
        """Carry out the chosen action. True if the run has to stop."""
        if self.shooting:
            initial,aim=ball_logic.launch_shot(self.origin,self.i,'placed',self.eff(self.carrier,'shot_power'),
                self.eff(self.carrier,'technique'),self.eff(self.carrier,'finish'),self.eff(self.carrier,'composure'),self.eff(self.carrier,'balance'),
                clamp((5-self.nearest)/4,0,1),self.shot_physics_rng,incoming=self.frame.ball.velocity)
            proposed,diagnostic=self.shadow_execution(initial,self.carrier,self.i,action='shot',authority=True)
            self.outcome=diagnostic['outcomes']['mid_mass']
            self.event=dict(action='shot',carrier=self.carrier,role=self.role(self.carrier),target=aim,
                start_clock=self.clock,physical_clock=proposed.clock,physical_start=self.origin,
                physical_end=proposed.ball.position,actual_holder=proposed.holder,
                terminal=self.outcome['terminal'],touches=self.outcome['touches'])
            self.frame=self.commit_physical_frame(proposed)
        elif self.intention:
            proposed,self.event=self.execute_ground(self.frame,self.carrier,self.i,self.intention,self.surface)
            self.frame=self.commit_physical_frame(proposed)
        elif self.target is None:
            self.stop='no_short_receiver';return True
        else:
            distance=math.dist(self.origin[:2],self.target)
            direction=math.atan2(self.target[1]-self.origin[1],self.target[0]-self.origin[0])
            if self.delivery:
                skill=(self.eff(self.carrier,'long_passing')+self.eff(self.carrier,'technique'))/200
                self.launch,_=ball_logic.launch_delivery(self.origin[:2],self.target,self.delivery,skill,clamp((5-self.nearest)/3,0,1),self.delivery_shadow_rng,self.i,
                                                     max_speed=ball_logic.striking_speed(self.eff(self.carrier,'shot_power')))
                initial,launch_time=self.frame.launch(self.carrier,self.launch.velocity,self.launch.spin)
            else:
                velocity,_,_,_=self.short_launch(self.carrier,distance,direction,self.nearest)
                initial,launch_time=self.frame.launch(self.carrier,velocity)
            if abs(launch_time-self.clock)>1e-8: raise RuntimeError('Physical clocks diverged')
            proposed,diagnostic=self.shadow_execution(initial,self.carrier,self.i,self.receiver,authority=True)
            self.outcome=diagnostic['outcomes']['mid_mass']
            if self.outcome['handling_review'] and not self.physical_mixed_actions:
                self.stop='handling_review';return True
            # Commit actual endpoint together, without legacy reception placement.
            self.frame=self.commit_physical_frame(proposed)
            self.complete=self.holder in self.line[self.i] and self.holder!=self.carrier and not any(e['player'] in self.line[self.j] for e in self.outcome['touches'])
            # Technique from the actual delivery and aimed direction, not from length alone.
            progress=(1 if self.i==0 else -1)*(self.target[0]-self.origin[0])
            self.technique=self.delivery or ('forward' if progress>2 else 'backward' if progress<-2 else 'short')
            self.event=self.record_pass(self.carrier,self.holder if self.complete else self.receiver,self.technique,self.complete,'build_up',
                              list(self.origin[:2]),physical_end=self.frame.ball.position,intended=self.target)
            self.event.update(delivery=self.delivery or 'ground',intended_receiver=self.receiver,actual_holder=self.holder,physical_start=self.origin,
                         physical_end=self.frame.ball.position,start_clock=launch_time,physical_clock=self.clock,
                         last_touch=self.frame.last_touch,restart=self.frame.restart,terminal=self.outcome['terminal'],
                         touches=self.outcome['touches'],recovery_windows=self.outcome['recovery_windows'],
                         intended_target=self.target,intended_distance=distance,launch_velocity=initial.velocity,
                         passer_nearest_defender=self.nearest,first_contact=diagnostic['terminal'],
                         first_contact_velocity=self.outcome['first_contact_velocity'])
            if self.physical_mixed_actions:
                self.event.update(action='pass',carrier=self.carrier,role=self.role(self.carrier))
                self.event['outcome']=self.physical_outcome(self.event,self.i,self.receiver)

    def restart_bounded(self):
        """Set up the restart after the ball went out. True if it could not be."""
        self.restart=self.frame.restart; stopped_at=self.frame.clock
        self.physical_path(0 if self.frame.last_touch in self.line[0] else 1,self.frame.last_touch,self.origin[:2],
                      self.event['terminal'],'physical action boundary' if self.physical_mixed_actions else 'physical pass boundary',
                      self.event.get('action','short'))
        ready=self.setup_physical_restart(self.frame)
        if ready is None:
            self.stop='restart_unresolved';return True
        self.restart_setups.append(dict(kind=self.restart[0],team=self.restart[1],
            whistle_clock=stopped_at,restart_clock=ready.clock,
            taker=ready.holder,spot=ready.ball.position[:2]))
        self.frame=self.commit_physical_frame(ready)
