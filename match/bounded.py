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
from .passes import completed_physical_pass
from .state import BoundedRun


class Bounded:
    def play_bounded(self):
        """A short run played wholly by the physics; ends with its own report."""
        run=self.set_up_bounded()
        for _ in range(self.physical_pass_limit):
            # Preserve the legal positions of each stopped restart until its first delivery.
            # Only open play may use the hold/press assessment window.
            if not self.physical_mixed_actions and self.physical_possession_phase and run.restart_kind is None and (run.actions or self.physical_scenario is not None):
                run.frame=self.assess_physical_possession(run.frame,0 if run.frame.holder in self.line[0] else 1)
                run.frame=self.commit_physical_frame(run.frame)
            run.carrier=run.frame.holder
            self.attacking=0 if run.carrier in self.line[0] else 1;self.defending=1-self.attacking
            run.origin=run.frame.ball.position
            run.defenders=[k for k in self.line[self.defending] if self.role(k)!='GK']
            # The keeper races passes and carries like any opponent (shots model them apart).
            run.rivals=[k for k in self.line[self.defending] if k in self.physical_states]
            # Do not choose a teammate occupying the carrier's body.
            # Approach to an overlapping body is not a pass option.
            run.options=[k for k in self.line[self.attacking] if k!=run.carrier and self.role(k)!='GK'
                     and math.dist(self.physical_states[run.carrier].position,self.physical_states[k].position)>=.486
                     and .486<=math.dist(run.origin[:2],self.physical_states[k].position)<=(math.inf if self.physical_mixed_actions else 30)]
            run.live_choice=self.physical_mixed_actions and (run.actions or self.physical_scenario is not None) and run.restart_kind is None
            if not run.options and not run.live_choice: run.stop='no_short_receiver';break
            run.marker=min(run.defenders,key=lambda k:math.dist(run.origin[:2],run.frame.players[k].position),default=None)
            run.nearest=math.dist(run.origin[:2],run.frame.players[run.marker].position) if run.marker else 5.
            run.surface=replace(ball_logic.DEFAULT_SURFACE,sliding=True)
            run.delivery=run.selected=run.preferences=None;run.decision_scores=[];run.target=None;run.intention=None;run.shooting=False
            self.choose_action(run)
            if run.receiver is None and run.intention is None and run.marker is None and not run.shooting:
                run.stop='no_short_receiver';break
            if self.take_action(run): break
            run.restart_kind=None
            if self.physical_mixed_actions:
                run.event.update(nearest_defender=run.nearest,directness=self.direct[self.attacking],opponent_press=self.press[self.defending],decision_scores=run.decision_scores,selected_route=run.selected,preferences=run.preferences)
            run.actions.append(run.event)
            if (run.event.get('terminal') or {}).get('kind')=='offside':
                self.stats[run.event['terminal']['player']]['offsides']+=1
            if self.physical_mixed_actions and run.event['action'] in ('pass','shot') and run.outcome['handling_review']:
                run.stop='handling_review';break
            if run.frame.restart:
                if self.restart_bounded(run): break
                continue
            if self.holder is None:
                run.stop='recovery_horizon';break
        return dict(mode='physical_mixed_actions' if self.physical_mixed_actions else 'physical_pass_validation',stop_reason=run.stop,actions=run.actions,
            clock=run.frame.clock,holder=run.frame.holder,last_touch=run.frame.last_touch,restart=run.frame.restart,
            physical_frame=run.frame,ball=run.frame.ball.snapshot(),
            players={k:dict(state=p.state,facing=p.facing) for k,p in run.frame.players.items()},
            restart_setups=run.restart_setups,score=self.score,ball_events=self.record.ball_paths,reset_counts=dict(self.shadow.reset_counts))

    def set_up_bounded(self):
        """Players and ball at the kick-off or in the chosen scenario."""
        attack=self.attack
        run=BoundedRun()
        if self.physical_scenario is None:
            if attack.restarted_by!='kick_off':
                raise RuntimeError('Physical validation requires kickoff')
            self.attacking=attack.from_restart[1]
            for k,(x,y) in self.physical_shape(self.attacking,kickoff=True).items():
                t=0 if k in self.line[0] else 1; sign=1 if t==0 else -1
                self.physical_players[k]=movement.PhysicalPlayer.stationary(
                    t,(y-34)/34*sign,(x if t==0 else 105-x)/105,self.clock,**self.physique(k))
        else:
            zones={'deep_build_up':15.,'midfield_possession':52.5,'high_press':52.5,'attacking_third':82.,'box_possession':94.}
            if self.physical_scenario not in zones: raise ValueError(f'Unknown physical diagnostic scenario: {self.physical_scenario}')
            # Explicit diagnostic-only open-play start; standard kickoff path remains unchanged.
            self.ball_state=ball_logic.BallState((zones[self.physical_scenario],34.,ball_logic.BALL_RADIUS))
            self.attacking=0
            for t in (0,1):
                sign=1 if t==0 else -1
                for k,(x,y) in self.physical_shape(self.attacking if self.physical_mixed_actions else t).items():
                    if self.physical_mixed_actions and k not in self.line[t]: continue
                    self.physical_players[k]=movement.PhysicalPlayer.stationary(
                        t,(y-34)/34*sign,(x if t==0 else 105-x)/105,self.clock,**self.physique(k))
        self.holder=min((k for k in self.line[self.attacking] if self.role(k)!='GK'),key=lambda k:math.dist(self.physical_states[k].position,self.ball_state.position[:2]))
        sign=1 if self.attacking==0 else -1; x,y=self.ball_state.position[:2]
        # Stand the holder's left foot (stature units .095 across, .05 ahead) at the ball.
        tall=self.stature(self.holder)
        self.physical_players[self.holder]=movement.PhysicalPlayer.stationary(self.attacking,(y-34)/34*sign-.095*tall/34,(x if self.attacking==0 else 105-x)/105-.05*tall/105,self.clock,**self.physique(self.holder))
        if self.physical_scenario=='high_press':
            for n,k in enumerate(sorted((k for k in self.line[1] if self.role(k)!='GK'),key=lambda k:math.dist(self.physical_states[k].position,(x,y)))[:3]):
                px,py=x+2+n,y+(n-1)*3
                self.physical_players[k]=movement.PhysicalPlayer.stationary(1,(34-py)/34,(105-px)/105,self.clock,**self.physique(k))
        for k,player in self.physical_players.items():
            if player.capacity is None: self.physical_players[k]=replace(player,**self.abilities(k))
        run.frame=PhysicalFrame(self.ball_state,MappingProxyType(dict(self.physical_players)),self.clock,self.holder,self.holder,None)
        if self.physical_mixed_actions:
            for k,target in self.physical_support(self.attacking,self.holder,run.frame.ball.position[:2]).items():
                player=self.physical_states[k]
                self.physical_players[k]=player.target(target,player.facing,self.clock,self.cue(k)[0],
                                                  watch=tuple(run.frame.ball.position[:2]),yields=True)
            run.frame=PhysicalFrame(run.frame.ball,MappingProxyType(dict(self.physical_players)),self.clock,self.holder,self.holder,None)
        run.stop='action_limit' if self.physical_mixed_actions else 'pass_limit';run.actions=[];run.restart_setups=[]
        run.restart_kind='kick_off' if self.physical_scenario is None else None
        return run

    def choose_action(self,run):
        """The carrier weighs passes, carries and a shot, and picks one."""
        if self.physical_mixed_actions:
            self.choose_freely(run)
        else:
            self.choose_pass(run)

    def choose_pass(self, run):
        """Passes only: the safest, or the least exposed."""
        targets,clear,margins=passing.physical_pass_options(
            run.origin,self.physical_states,run.carrier,run.options,run.defenders,self.physical_shape(self.attacking)[run.carrier],self.clock,self.limits,self.cue,run.surface)
        viable=list(dict.fromkeys([*clear,*margins]))
        route_margins={k:margins[k] if k in clear else min(0.,margins[k]) for k in viable}
        safe=[k for k in viable if route_margins[k]>0]
        if viable and not safe:
            # No unthreatened route: keep the least exposed options.
            best=max(route_margins.values())
            safe=[k for k in viable if route_margins[k]>=best-1.]
        receiver_space={k:1-max((math.exp(-math.dist(self.physical_states[k].position,self.physical_states[d].position)/8)
            for d in run.defenders),default=0) for k in (safe or viable)}
        run.receiver=passing.select_receiver(self.pass_geometry,self.pass_probability,self.direct,self.attacking,self.transition,self.eff,self.choose,
            run.carrier,safe or viable,pressure=clamp((5-run.nearest)/3,0,1),receiver_space=receiver_space) if viable else None
        run.target=targets.get(run.receiver)

    def choose_freely(self, run):
        """One choice over every pass, carry and shot, valued on identical terms."""
        # One choice over every physical opportunity, valued on identical terms.
        max_speed=ball_logic.striking_speed(self.eff(run.carrier,'shot_power'))
        jumps=self.jump_speeds([*run.options,*run.rivals])
        ground_targets={k:passing.lead_target(run.origin,k,self.physical_states[k],self.clock,self.limits,run.surface,math.inf) for k in run.options}
        routes=passing.delivery_routes(run.origin,self.physical_states,run.carrier,run.options,run.rivals,ground_targets,
            self.clock,self.limits,self.cue,jumps,run.surface,max_speed)
        on_ground=run.frame.ball.position[2]<=ball_logic.BALL_RADIUS+1e-8
        if run.live_choice and run.marker and on_ground:
            touch_xy=ball_logic.ground_motion(run.origin,run.frame.ball.velocity,run.frame.ball.spin,self.cue(run.carrier)[0],run.surface)[0][:2]
            routes.update(duels.carry_routes(run.frame,run.carrier,run.rivals,run.marker,touch_xy,self.eff(run.carrier,'dribbling'),
                self.cue,jumps,self.limits,self.clock))
        SHOT=('shot',None)
        shooting_possible=run.live_choice and self.role(run.carrier)!='GK' and on_ground
        if routes:
            keys=list(routes)
            optimistic=[self.route_value(run,route,routes[route]) for route in keys]
            # Decision sharpens the choice relative to how distinct the options are;
            # poorer deciders sample more widely. Scale-free across pitch zones.
            spread=statistics.pstdev(optimistic) if len(optimistic)>1 else 0.
            temperature=.5*(1.5-self.eff(run.carrier,'decision')/100)*spread+1e-9
            # Control can only lower a value: test the physical reception only
            # where the route could still carry at least 1% of the best weight.
            # Repeat against the current best: a downgraded leader can lift an
            # unchecked route above the 1% threshold, and it must be checked too.
            values=optimistic
            while True:
                best=max(values)
                pending=[route for route,v in zip(keys,values)
                         if routes[route]['controlled'] is None and math.exp((v-best)/temperature)>=.01]
                if not pending: break
                for route in pending:
                    c=routes[route]
                    c['controlled']=passing.receivable(c['launch'],self.physical_states,route[0],self.cue,self.limits,self.clock,run.surface)
                values=[self.route_value(run,route,routes[route]) for route in keys]
            # Shooting competes on the same terms as every pass and carry.
            choices=keys+[SHOT] if shooting_possible else keys
            scores=values+[self.shot_value(run,max_speed)] if shooting_possible else values
            top=max(scores)
            weights=[math.exp((v-top)/temperature) for v in scores]
            # Temperature already sets how widely a decider samples; no floor weight
            # for routes the softmax rules out.
            run.selected=self.dice.match.choices(choices,weights=weights,k=1)[0]
            run.shooting=run.selected==SHOT
            neutral=[self.route_value(run,route,routes[route],True) for route in keys]
            for route,v,nv,w in zip(keys,values,neutral,weights):
                c=routes[route]
                run.decision_scores.append(dict(receiver=route[0],delivery=route[1] or 'ground',value=v,neutral_value=nv,weight=w,
                    margin=c['margin'],closing=c['closing'],distance=c['distance'],jump=c['jump'],controlled=c['controlled'],obstructed=c.get('obstructed')))
            run.preferences=dict(preferred=choices[scores.index(top)],preferred_neutral=keys[neutral.index(max(neutral))])
            if run.shooting:
                run.receiver=run.delivery=None
                run.decision_scores.append(dict(receiver=None,delivery='shot',value=scores[-1],neutral_value=self.shot_value(run,max_speed,True),weight=weights[-1]))
            else:
                run.receiver,run.delivery=run.selected
                run.target=routes[run.selected]['target']
            if run.shooting: pass
            elif run.delivery in ('carry','dribble'):
                run.intention=(run.delivery,run.target,routes[run.selected]['defender']);run.receiver=run.delivery=None
        else:
            run.receiver=None

    def route_value(self,run,route,c,neutral=False):
        """Expected change in possession value (EPV form): success gain against turnover cost."""
        pressure=clamp((5-run.nearest)/3,0,1)
        receiver,kind=route
        rate=(lambda k,a:70.) if neutral else self.eff
        carry=kind in ('carry','dribble')
        if carry: receiver=run.carrier
        skill=(rate(run.carrier,'dribbling') if carry else
               (rate(run.carrier,'long_passing' if kind or c['distance']>30 else 'passing')+rate(run.carrier,'technique'))/2)/100
        # Anticipated execution error (metres) is time an opponent gains.
        error=0. if carry else c['distance']*((.025+.10*(1-skill)+.06*pressure) if kind else (.008+.035*(1-skill)+.012*pressure))
        # Metres of error become time for the opponent who threatens this route.
        rival_top=self.capacity(c['rival'])['top'] if c.get('rival') else self.limits['top']
        margin=c['margin']-error/rival_top
        # Vision recognises threats; composure keeps that recognition under pressure.
        vision=rate(run.carrier,'vision')/100*(1-.5*pressure*(1-rate(run.carrier,'composure')/100))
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
        continuation=passing.pitch_value((clamp(point[0]+onward[0],0,105),clamp(point[1]+onward[1],0,68)),self.attacking)-passing.pitch_value(point,self.attacking)
        # Turnover cost: opponent threat at the loss, scaled by goal-side numbers.
        behind=lambda team:sum((p.position[0]-point[0])*(1 if self.attacking==0 else -1)<0 for k,p in self.physical_states.items()
                               if k in self.line[team] and k not in (run.carrier,receiver) and self.role(k)!='GK')
        exposure=1/(1+math.exp(behind(self.attacking)-behind(self.defending)))
        risk=1.5-(.5 if neutral else self.direct[self.attacking])
        return (safety*(passing.pitch_value(point,self.attacking)+max(0.,continuation))
                -(1-safety)*risk*passing.pitch_value(point,self.defending)*exposure-passing.pitch_value(run.origin[:2],self.attacking))

    def shot_value(self,run,max_speed,neutral=False):
        """Goal value of shooting now on route_value's scale (xT: a goal is 1).

        Spread comes from the strike's own execution error; the keeper and
        blockers are raced with the same movement estimates as a pass."""
        rate=(lambda k,a:70.) if neutral else self.eff
        goal=(105. if self.attacking==0 else 0.,34.)
        distance=math.dist(run.origin[:2],goal)
        speed=ball_logic.STRIKES['placed'][0]*max_speed
        flight=distance/speed
        sd_y,sd_z=ball_logic.strike_error(rate(run.carrier,'technique'),rate(run.carrier,'finish'),rate(run.carrier,'balance'),
                                          rate(run.carrier,'composure'),clamp((5-run.nearest)/4,0,1))
        keeper=next((k for k in self.line[self.defending] if self.role(k)=='GK'),None)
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
        direction=((goal[0]-run.origin[0])/distance,(goal[1]-run.origin[1])/distance)
        lane=passing.lane_margin(run.origin,(direction[0]*speed,direction[1]*speed,0.),flight,run.defenders,
                                 self.physical_states,self.cue,self.limits,run.surface) if run.defenders else math.inf
        scored*=1/(1+math.exp(-clamp(lane/.25,-30,30)))
        risk=1.5-(.5 if neutral else self.direct[self.attacking])
        return scored-(1-scored)*risk*passing.pitch_value(run.origin[:2],self.defending)-passing.pitch_value(run.origin[:2],self.attacking)

    def take_action(self,run):
        """Carry out the chosen action. True if the run has to stop."""
        if run.shooting:
            initial,aim=ball_logic.launch_shot(run.origin,self.attacking,'placed',self.eff(run.carrier,'shot_power'),
                self.eff(run.carrier,'technique'),self.eff(run.carrier,'finish'),self.eff(run.carrier,'composure'),self.eff(run.carrier,'balance'),
                clamp((5-run.nearest)/4,0,1),self.dice.strikes,incoming=run.frame.ball.velocity)
            proposed,diagnostic=self.shadow_execution(initial,run.carrier,self.attacking,action='shot',authority=True,restart_kind=run.restart_kind,check_offside=True)
            run.outcome=diagnostic['outcomes']['mid_mass']
            run.event=dict(action='shot',carrier=run.carrier,role=self.role(run.carrier),target=aim,
                start_clock=self.clock,physical_clock=proposed.clock,physical_start=run.origin,
                physical_end=proposed.ball.position,actual_holder=proposed.holder,
                terminal=run.outcome['terminal'],touches=run.outcome['touches'],
                restart=proposed.restart,last_touch=proposed.last_touch,
                offside_candidates=diagnostic['offside_candidates'],offside_first_touch=diagnostic['offside_first_touch'])
            run.frame=self.commit_physical_frame(proposed)
        elif run.intention:
            proposed,run.event=self.execute_ground(run.frame,run.carrier,self.attacking,run.intention,run.surface)
            run.frame=self.commit_physical_frame(proposed)
        elif run.target is None:
            run.stop='no_short_receiver';return True
        else:
            distance=math.dist(run.origin[:2],run.target)
            direction=math.atan2(run.target[1]-run.origin[1],run.target[0]-run.origin[0])
            if run.delivery:
                skill=(self.eff(run.carrier,'long_passing')+self.eff(run.carrier,'technique'))/200
                launch,_=ball_logic.launch_delivery(run.origin[:2],run.target,run.delivery,skill,clamp((5-run.nearest)/3,0,1),self.dice.delivery_shadow,self.attacking,
                                                     max_speed=ball_logic.striking_speed(self.eff(run.carrier,'shot_power')))
                initial,launch_time=run.frame.launch(run.carrier,launch.velocity,launch.spin)
            else:
                velocity,_,_,_=self.short_launch(run.carrier,distance,direction,run.nearest)
                initial,launch_time=run.frame.launch(run.carrier,velocity)
            if abs(launch_time-self.clock)>1e-8: raise RuntimeError('Physical clocks diverged')
            proposed,diagnostic=self.shadow_execution(initial,run.carrier,self.attacking,run.receiver,authority=True,restart_kind=run.restart_kind,check_offside=True)
            run.outcome=diagnostic['outcomes']['mid_mass']
            if run.outcome['handling_review'] and not self.physical_mixed_actions:
                run.stop='handling_review';return True
            # Commit actual endpoint together, without legacy reception placement.
            run.frame=self.commit_physical_frame(proposed)
            complete=completed_physical_pass(run.carrier,self.holder,self.line[self.attacking],self.line[self.defending],run.outcome['touches'])
            # Technique from the actual delivery and aimed direction, not from length alone.
            progress=(1 if self.attacking==0 else -1)*(run.target[0]-run.origin[0])
            technique=run.delivery or ('forward' if progress>2 else 'backward' if progress<-2 else 'short')
            run.event=self.record_pass(run.carrier,self.holder if complete else run.receiver,technique,complete,'build_up',
                              list(run.origin[:2]),physical_end=run.frame.ball.position,intended=run.target,restart=run.restart_kind)
            run.event.update(offside_candidates=diagnostic['offside_candidates'],offside_first_touch=diagnostic['offside_first_touch'],
                         delivery=run.delivery or 'ground',intended_receiver=run.receiver,actual_holder=self.holder,physical_start=run.origin,
                         physical_end=run.frame.ball.position,time_s=launch_time,start_clock=launch_time,physical_clock=self.clock,
                         last_touch=run.frame.last_touch,restart=run.frame.restart,terminal=run.outcome['terminal'],
                         touches=run.outcome['touches'],recovery_windows=run.outcome['recovery_windows'],
                         intended_target=run.target,intended_distance=distance,launch_velocity=initial.velocity,
                         passer_nearest_defender=run.nearest,first_contact=diagnostic['terminal'],
                         first_contact_velocity=run.outcome['first_contact_velocity'])
            if self.physical_mixed_actions:
                run.event.update(action='pass',carrier=run.carrier,role=self.role(run.carrier))
                run.event['outcome']=self.physical_outcome(run.event,self.attacking,run.receiver)

    def restart_bounded(self,run):
        """Set up the restart after a physical boundary or factual first-touch offence."""
        restart=run.frame.restart; stopped_at=run.frame.clock
        self.physical_path(0 if run.frame.last_touch in self.line[0] else 1,run.frame.last_touch,run.origin[:2],
                      run.event['terminal'],'offside' if run.event['terminal']['kind']=='offside' else 'physical action boundary' if self.physical_mixed_actions else 'physical pass boundary',
                      run.event.get('action','short'),resolved_restart=restart)
        ready=self.setup_physical_restart(run.frame)
        if ready is None:
            run.stop='restart_unresolved';return True
        run.restart_setups.append(dict(kind=restart[0],team=restart[1],
            whistle_clock=stopped_at,restart_clock=ready.clock,
            taker=ready.holder,spot=ready.ball.position[:2]))
        run.frame=self.commit_physical_frame(ready)
        run.restart_kind=restart[0]
