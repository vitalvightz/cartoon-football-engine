"""Playing actions through the physics: shapes, support, pressing, shadow runs."""
import ball as ball_logic
import defending
import discipline
import math
import movement
from dataclasses import replace
from physics import PhysicalFrame, body_zones, plan_keeper, plan_pursuit, plan_receiving_control, pursue_loose_ball, trace_contact_response, trace_ground_duel, trace_live_pass
from types import MappingProxyType
from utils import clamp, mean
from .restarts import restart_spot, restart_player_ready
from .passes import offside_extent, offside_positions, offside_involvement


class Physical:
    def advance_shadow(self,now, action='action_boundary', *, observe=True):
        if not self.shadow_movement: return
        if self.shadow.time is not None and now>self.shadow.time:
            duration=now-self.shadow.time
            self.shadow.seconds+=duration
            for k, player in self.physical_states.items():
                try:
                    updated=player.advance(self.shadow.time,now,**self.limits)
                except (ValueError, AssertionError) as exc:
                    raise ValueError(f'Player {k}: movement interval {self.shadow.time:.9f}–{now:.9f}s, start state={player.state!r}: {exc}') from exc
                self.shadow.max_speed=max(self.shadow.max_speed,math.hypot(*updated.state[2:]))
                self.shadow.max_excess=max(self.shadow.max_excess,math.dist(player.position,updated.position)-max((player.capacity or self.limits)['top'],math.hypot(*player.state[2:]))*duration)
                self.physical_players[k]=updated
        self.shadow.time=now
        for k in tuple(self.physical_states):
            if k not in self.line[0] and k not in self.line[1]: del self.physical_players[k]
        if not observe: return
        for t in (0,1):
            for k in self.line[t]:
                if k not in self.physical_states or k not in self.movement_positions[t]: continue
                _,w,d=self.movement_positions[t][k]
                xy=(105*(d if t==0 else 1-d),34+34*(1 if t==0 else -1)*w)
                player=self.physical_states[k]
                error=math.dist(player.position,xy)
                self.shadow.error+=error; self.shadow.samples+=1; self.shadow.max_error=max(self.shadow.max_error,error)
                self.shadow.errors.append(error)
                old=player.pending or player.active
                target=self.movement_targets[t].get(k,xy)
                self.shadow.target_errors.append(math.dist(player.position,old.target))
                if target!=old.target: self.shadow.target_jumps.append(math.dist(target,old.target))
                if len(self.shadow.worst)<10 or error>self.shadow.worst[-1]['error_m']:
                    self.shadow.worst.append(dict(error_m=error,time=now,player=k,action=action,position=player.position,legacy_position=xy,target=target,active_target=player.active.target,target_error_m=math.dist(player.position,player.active.target),velocity=player.state[2:],facing=player.facing,pending=player.pending is not None))
                    self.shadow.worst.sort(key=lambda x:x['error_m'],reverse=True); del self.shadow.worst[10:]
                # Players keep an eye on the ball; the body picks backpedal,
                # shuffle or turn-and-run (movement.travel_facing).
                self.physical_players[k]=player.target(target,player.facing,now,watch=tuple(self.ball_state.position[:2]),
                                                      yields=k!=self.holder and k not in self.tracking)

    def attempt(self,k):
        """The reaction, and how far off its plan this one touch is."""
        rivals=[self.physical_states[d].position for d in self.line[k in self.line[0]] if d in self.physical_states]
        nearest=min((math.dist(self.physical_states[k].position,xy) for xy in rivals),default=5.)
        spread=ball_logic.touch_spread(self.eff(k,'first_touch'),self.eff(k,'composure'),(5-nearest)/3)
        return self.cue(k)[0],tuple(self.dice.touches.gauss(0,s) for s in spread)

    def physical_shape(self,team, *, kickoff=False):
        targets={}
        for t in (0,1):
            sign=1 if t==0 else -1
            attack=t==team
            # Provisional compact block dimensions (professional tracking ranges).
            # Move targets with the ball; actual positions still use the shared clock.
            length,width=(40.,48.) if attack else (35.,40.)
            bx=self.ball_state.position[0] if t==0 else 105-self.ball_state.position[0]
            centre=51.45-length/2 if kickoff else clamp(bx-(4 if attack else 8),length/2,105-length/2)
            for k in self.line[t]:
                pos,w,d=self.phase_assignments[t]['attack' if attack else 'defend'].get(k,(self.role(k),0,.055))
                if pos=='GK':
                    depth=105*d
                else:
                    depth=centre+length*((d-.25)/.63-.5)
                    if attack: w*= (.65+.33*self.width_preference[t])/.8645
                y=34+sign*w*width/1.5
                if kickoff and not attack and abs(y-34)<9.15:
                    depth=min(depth,52.5-math.sqrt(9.15**2-(y-34)**2))
                targets[k]=(depth if t==0 else 105-depth,y)
        return targets

    def physical_support(self,team,carrier,ball_xy):
        """Reuse shared support intelligence; movement still follows physical intents."""
        sign=1 if team==0 else -1
        rel=lambda xy: (xy[0] if team==0 else 105-xy[0],sign*(xy[1]-34))
        available=[k for k in self.line[team] if k!=carrier and self.role(k)!='GK']
        defenders=[k for k in self.line[1-team] if self.role(k)!='GK']
        if not available or not defenders: return {}
        ball=rel(ball_xy)
        teammates={k:rel(self.physical_states[k].position) for k in available}
        opponents=[rel(self.physical_states[k].position) for k in defenders]
        second_last=sorted((rel(self.physical_states[k].position)[0] for k in self.line[1-team]),reverse=True)[1]
        offside=max(52.5,ball[0],second_last)
        intelligence={k:mean([self.eff(k,a) for a in ('decision','anticipation','off_the_ball','teamwork')])/100 for k in available}
        return {k:(x if team==0 else 105-x,34+sign*y) for k,(x,y) in
                movement.support_targets(ball,teammates,opponents,offside,intelligence).items()}

    def press_targets(self,opponent,ball_xy,start,limits):
        """Instructed pressers close the ball by earliest arrival; the rest hold the defensive shape."""
        duration=1.0
        defenders=[k for k in self.line[opponent] if self.role(k)!='GK']
        reachable=[]
        for k in defenders:
            player=self.physical_states[k]; delay,_=self.cue(k)
            facing=math.atan2(ball_xy[1]-player.position[1],ball_xy[0]-player.position[0])
            intent=player.target(ball_xy,facing,start,delay)
            try:
                arrival=movement.player_arrival_time(player.state,player.facing,player.active,intent.pending,
                    start,start+duration,ball_xy,1.25,**limits(k))
            except (ValueError,AssertionError):
                arrival=None
            if arrival is not None: reachable.append((arrival,math.dist(player.position,ball_xy),-self.eff(k,'defend'),k))
        pressers=max(1,min(3,math.ceil(self.press[opponent]*3)))
        reachable.sort()
        chosen=[item[3] for item in reachable[:pressers]]
        if self.instructions[opponent] and self.instructions[opponent][0] in [item[3] for item in reachable]:
            instructed=self.instructions[opponent][0]
            chosen=[instructed]+[k for k in chosen if k!=instructed]
            chosen=chosen[:pressers]
        targets={}
        cover=self.physical_shape(opponent)
        targets.update({k:cover[k] for k in defenders if k not in chosen})
        for index,k in enumerate(chosen):
            p=self.physical_states[k]; angle=math.atan2(p.position[1]-ball_xy[1],p.position[0]-ball_xy[0])+index*math.pi/2
            targets[k]=(clamp(ball_xy[0]+1.15*math.cos(angle),.3,104.7),clamp(ball_xy[1]+1.15*math.sin(angle),.3,67.7))
        return targets

    def assess_physical_possession(self,frame,team):
        """Advance a controlled hold before the next pass decision on the shared clock."""
        duration=1.0  # provisional assessment window; benchmarked explicitly in Batch 3A
        start=frame.clock; holder=frame.holder; ball_xy=frame.ball.position[:2]
        if holder is None: return frame
        inherited={k:(self.capacity(k),math.hypot(*p.state[2:])) for k,p in self.physical_states.items()}
        def limits(k):
            # Same V2 limits as the mixed mode; momentum above them is braked, not erased.
            own,speed=inherited[k]
            return {**own,'top':max(own['top'],speed)}
        targets=self.press_targets(1-team,ball_xy,start,limits)
        targets[holder]=ball_xy
        support=self.physical_support(team,holder,ball_xy)
        targets.update(support)
        shape=self.physical_shape(team)
        for k in self.line[team]:
            if k!=holder and k not in support: targets[k]=shape[k]
        for k,target in targets.items():
            player=self.physical_states[k]
            facing=math.atan2(target[1]-player.position[1],target[0]-player.position[0]) if math.dist(target,player.position)>.05 else player.facing
            delay=0. if k==holder else self.cue(k)[0]
            self.physical_players[k]=player.target(target,facing,start,delay,yields=k!=holder)
        now=start; dt=1/60
        while now<start+duration-1e-9:
            end=min(start+duration,now+dt); updated={}
            for k,player in self.physical_states.items():
                updated[k]=player.advance(now,end,**limits(k))
                self.shadow.max_speed=max(self.shadow.max_speed,math.hypot(*updated[k].state[2:]))
                self.shadow.max_excess=max(self.shadow.max_excess,math.dist(player.position,updated[k].position)-limits(k)['top']*(end-now))
            # Keep possession only while the integrated carrier remains in immediate ball-control range.
            if math.dist(updated[holder].position,ball_xy)>1.2: break
            self.physical_players.update(updated); now=end
        if now==start: return frame
        self.clock=self.shadow.time=now; self.shadow.seconds+=now-start
        held=replace(frame.ball,ticks=0,tick_fraction=1.)
        self.ball_state=held
        return PhysicalFrame(held,MappingProxyType(dict(self.physical_players)),now,holder,frame.last_touch,frame.restart)

    def commit_physical_frame(self,frame):
        """Atomically hand the bounded physical path to its persistent live snapshot."""
        if frame.clock<self.clock-1e-9:
            raise RuntimeError('Physical frame clock moved backwards')
        if set(frame.players)!=set(self.physical_states):
            raise RuntimeError('Physical frame roster changed across an action boundary')
        elapsed=frame.clock-self.clock
        self.physical_players.clear()
        self.physical_players.update(frame.players)
        if elapsed>0:
            for k,player in frame.players.items():
                if player.capacity is None: continue
                # Transient load: time spent above 70% of own top speed, recovering meanwhile.
                before=self.physical_states_at_commit.get(k,player)
                fast=math.dist(before.position,player.position)/elapsed>=.7*player.capacity['top']
                self.sprint_load[k]=self.sprint_load.get(k,0.)*math.exp(-elapsed/45)+(elapsed if fast else 0.)
                self.physical_players[k]=replace(player,**self.abilities(k))
        self.physical_states_at_commit.clear(); self.physical_states_at_commit.update(self.physical_players)
        self.clock=self.shadow.time=frame.clock
        self.ball_state=frame.ball
        self.holder=frame.holder
        return frame

    def setup_physical_restart(self,frame):
        """Run the existing restart delay with live player momentum, then hand back a ready frame."""
        if frame.restart is None: return frame
        kind,team=frame.restart
        if kind not in ('kick_off','goal_kick','corner','throw_in','indirect_free_kick'): return None
        spot=restart_spot(kind,team,frame.ball.position)
        # The bounded throw-in is still a ground-ball proxy, not a lawful throw.
        # Keep the old inset for this and the corner so the sphere starts in play.
        if kind in ('corner','throw_in'):
            spot=(clamp(spot[0],.11,104.89),clamp(spot[1],.11,67.89))
        self.ball_state=ball_logic.BallState((*spot,ball_logic.BALL_RADIUS))
        targets=self.physical_shape(team,kickoff=kind=='kick_off')
        takers=[k for k in self.line[team] if kind=='goal_kick' or self.role(k)!='GK']
        if not takers: return None
        kicker=(next((k for k in takers if self.role(k)=='GK'),None) if kind=='goal_kick' else None)
        kicker=kicker or min(takers,key=lambda k:math.dist(self.physical_states[k].position,spot))
        for t in (0,1):
            for k in self.line[t]:
                if k==kicker: continue
                x,y=targets[k]
                x,y=clamp(x,.1,104.9),clamp(y,.1,67.9)
                if kind=='kick_off':
                    x=min(x,52.4) if t==0 else max(x,52.6)
                if not restart_player_ready(kind,team,spot,t,(x,y)):
                    # Put a movement target just inside the legal area; actual
                    # readiness below still uses the law, never a tolerance waiver.
                    if kind=='goal_kick': x=16.7 if team==0 else 88.3
                    elif kind=='throw_in': y=2.2 if spot[1]<34 else 65.8
                    elif kind=='corner':
                        corner=restart_spot(kind,team,spot)
                        dx,dy=x-corner[0],y-corner[1]
                        length=math.hypot(dx,dy)
                        if length: x,y=corner[0]+10.35*dx/length,corner[1]+10.35*dy/length
                    elif kind=='indirect_free_kick':
                        # Only ordinary stopped restarts; do not anticipate a quick kick.
                        sign=1 if team==0 else -1
                        if ball_logic.in_box(spot,team):
                            x=max(16.7,spot[0]+9.35) if team==0 else min(88.3,spot[0]-9.35)
                        else:
                            x=spot[0]-sign*9.35
                            if not .1<=x<=104.9: x=spot[0]+sign*9.35
                    elif kind=='kick_off':
                        dx,dy=x-52.5,y-34.
                        length=math.hypot(dx,dy)
                        x,y=52.5+9.35*dx/length,34.+9.35*dy/length
                targets[k]=(clamp(x,.1,104.9),clamp(y,.1,67.9))
        targets[kicker]=spot
        def position_ready():
            return (math.dist(self.physical_states[kicker].position,spot)<=1. and
                    all(restart_player_ready(kind,team,spot,t,self.physical_states[k].position)
                        for t in (0,1) for k in self.line[t] if k!=kicker))
        start=frame.clock
        delay=self.dice.timing.uniform(*{'throw_in':(8,20),'corner':(15,30),'goal_kick':(12,25),'kick_off':(8,18),'indirect_free_kick':(10,25)}[kind])
        deadline=start+delay; now=start; maximum=deadline+20.
        for k,target in targets.items():
            player=self.physical_states[k]
            facing=math.atan2(target[1]-player.position[1],target[0]-player.position[0]) if math.dist(target,player.position)>.05 else player.facing
            self.physical_players[k]=player.target(target,facing,start,0. if k==kicker else self.cue(k)[0])
        while now<maximum-1e-9:
            remaining=maximum-now
            dt=min(1/60,remaining)
            updated={k:player.advance(now,now+dt,**self.limits)
                     for k,player in self.physical_states.items()}
            self.physical_players.update(updated); now+=dt
            if now>=deadline and position_ready(): break
        if not position_ready(): return None
        self.shadow.seconds+=now-start; self.clock=self.shadow.time=now
        return PhysicalFrame(ball_logic.BallState((*spot,ball_logic.BALL_RADIUS)),
            MappingProxyType(dict(self.physical_players)),now,kicker,kicker,None)

    def shadow_recovery(self,state,players,bound,team,physical_surface,keeper_teams=None,*,authority=False,previous_touch=None):
        if authority:
            # Keepers chase loose balls like anyone else; hands only through keeper_teams.
            teams={k:t for t in (0,1) for k in self.line[t] if k in players}
            candidates={k:self.attempt(k) for k in teams}
            touches=[]
            recovered,recovery_players=state,players
            terminal=None
            windows=0
            deadline=state.elapsed+16.
            # Keep one clock and momentum through each recovery window. The
            # bounded validation stops explicitly if this safety budget expires.
            for windows in range(1,17):
                recovered,recovery_players,terminal=pursue_loose_ball(
                    recovered,recovery_players,candidates,limits=self.limits,time_origin=self.clock,
                    max_ticks=min(960,max(1,math.ceil((deadline-recovered.elapsed)/ball_logic.PHYSICS_DT))),
                    surface=physical_surface,jump_speeds=self.jump_speeds(teams),teams=teams,previous_touch=previous_touch,shape_targets=self.physical_shape(team))
                if terminal and terminal['kind']=='player_contact':
                    touches.append(terminal)
                    recovered,recovery_players,terminal,events=trace_contact_response(
                        recovered,recovery_players,terminal,mass_bound=bound,limits=self.limits,
                        time_origin=self.clock,max_ticks=480,surface=physical_surface,keeper_teams=keeper_teams)
                    touches.extend(e for e in events if e['kind']=='player_contact')
                    previous_touch=touches[-1]['player']
                if terminal is not None or recovered.elapsed>=deadline: break
            result=dict(terminal=terminal,elapsed=recovered.elapsed,end_xyz=recovered.position,
                        contacts=tuple(touches),windows=windows)
            if touches: result['last_touch']=touches[-1]['player']
            return recovered,recovery_players,result
        nearest=[min((k for k in self.line[t] if k in players),
                     key=lambda k:math.dist(players[k].position,state.position[:2]),
                     default=None) for t in (team,1-team)]
        recovered,recovery_players,recovery=pursue_loose_ball(
            state,players,
            {k:self.attempt(k) for k in nearest if k is not None},
            limits=self.limits,time_origin=self.clock,max_ticks=960,surface=physical_surface,jump_speeds=self.jump_speeds(k for k in nearest if k is not None))
        result=dict(first_contact=recovery)
        if recovery and recovery['kind']=='player_contact':
            recovered,recovery_players,recovery,recovery_events=trace_contact_response(
                recovered,recovery_players,recovery,mass_bound=bound,
                limits=self.limits,time_origin=self.clock,max_ticks=480,surface=physical_surface,keeper_teams=keeper_teams)
            result['contacts']=tuple(item for item in recovery_events if item['kind']=='player_contact')
            result['last_touch']=result['contacts'][-1]['player'] if result['contacts'] else result['first_contact']['player']
        result.update(terminal=recovery,elapsed=recovered.elapsed,end_xyz=recovered.position)
        return recovered,recovery_players,result

    def shadow_execution(self,initial,kicker,team,receiver=None,contenders=(),*,action="short_pass",direct_goal=True,authority=False,restart_kind=None,check_offside=False):
        """All launched actions use the same clock, contacts and recovery."""
        self.advance_shadow(self.clock,observe=False)
        physical_surface=replace(ball_logic.DEFAULT_SURFACE,sliding=True)
        initial_players=dict(self.physical_states)
        if kicker not in initial_players: return None
        launch_players=initial_players if check_offside else None
        initial_players = self.players_after_launch(authority, contenders, initial, initial_players, kicker, physical_surface, receiver, team)
        keeper_teams={k:1-team for k in self.line[1-team] if k in initial_players and self.role(k)=='GK'}
        # The opposing keeper may handle any ball reaching their box, not only shots and
        # crosses; where no hand plan reaches it, the pursuit plan (feet) stands.
        for k,t in keeper_teams.items():
            initial_players[k]=plan_keeper(initial,initial_players[k],k,t,limits=self.limits,time_origin=self.clock,
                delay=.35-.002*self.eff(k,'gk_reflexes'),quality=self.eff(k,'gk_handling')/100,
                dive_speed=math.sqrt(2*ball_logic.GRAVITY*(.2+.4*self.eff(k,'gk_diving')/100)),surface=physical_surface)
        flight_impacts=[]
        predicted,contact_players,contact=trace_live_pass(initial,initial_players,limits=self.limits,time_origin=self.clock,passer=kicker,surface=physical_surface,impacts=flight_impacts)
        contacted=contact.get('player') if contact is not None else None
        # Check only an actual first teammate touch. Use the frozen launch
        # bodies, never the players' later positions at the reception. Saves,
        # opponent deflections, interference and possible handball need more evidence.
        candidates=frozenset()
        if (check_offside and restart_kind not in ('goal_kick','throw_in','corner')
                and contacted in self.line[team] and contacted!=kicker
                and contact.get('kind')=='player_contact' and not contact.get('zone','').endswith(('_hand','_arm'))):
            extents={k:offside_extent(body_zones(k,p,self.clock),team) for k,p in launch_players.items()}
            candidates=offside_positions(team,initial.position[0],
                {k:extents[k] for k in self.line[team] if k in extents},
                {k:extents[k] for k in self.line[1-team] if k in extents},toucher=kicker,direct_restart=restart_kind)
        offside=offside_involvement(candidates,contacted,touched=True)
        offside_event=dict(kind='offside',player=contacted,time=predicted.elapsed,
                           position=predicted.position) if offside else None
        contact_intent=None
        if contacted in self.line[1-team] and contacted in contact_players:
            contact_intent=defending.pass_contact_intent(
                initial_players[contacted],contact_players[contacted],contact)
        response=(ball_logic.contact_impulse_envelope(predicted,contact)
                  if contact is not None and contact.get('kind')=='player_contact' and not offside else None)
        touch_assessment=(ball_logic.first_touch_assessment(
            predicted,contact,min(99,self.eff(contacted,'first_touch')))
            if contacted is not None and contact is not None
            and contact.get('kind')=='player_contact' and not offside else None)
        snapshots={}
        bounds=('mid_mass',) if authority else ('min_mass','max_mass')
        if offside:
            snapshots.update({bound:(predicted,contact_players) for bound in bounds})
        else:
            self.follow_contact(authority, bounds, contact, contact_players, contacted, keeper_teams, kicker, physical_surface, predicted, response, snapshots, team)
        loose_recoveries={}
        if contact is None:
            for bound in bounds:
                final,final_players,loose_recoveries[bound]=self.shadow_recovery(predicted,contact_players,bound,team,physical_surface,keeper_teams,authority=authority,previous_touch=kicker)
                snapshots[bound]=(final,final_players)
        outcomes={}
        for bound in bounds:
            branch=response['continuations'][bound] if response else {}
            recovery=branch.get('recovery') or loose_recoveries.get(bound) or {}
            terminal=offside_event or recovery.get('terminal',branch.get('terminal',contact))
            last_touch=contacted if offside else recovery.get('last_touch',branch.get('last_touch',kicker))
            final,final_players=snapshots.get(bound,(predicted,contact_players))
            teams={k:t for t in (0,1) for k in self.line[t] if k in final_players}
            touches=tuple(e for e in (contact,*branch.get('contacts',()),recovery.get('first_contact'),*recovery.get('contacts',())) if e and e.get('kind')=='player_contact')
            untouched=(restart_kind if restart_kind and last_touch==kicker and
                       not any(e['player']!=kicker for e in touches) else None)
            frame=PhysicalFrame.from_trace(initial,final,initial_players,final_players,terminal,
                                           time_origin=self.clock,last_touch=last_touch,teams=teams,
                                           direct_goal=direct_goal if restart_kind is None else True,
                                           untouched_restart=untouched)
            boundary=frame.restart
            handling_review=tuple(e for e in touches if e['zone'].endswith(('_hand','_arm')) and
                (e['player'] not in keeper_teams or not ball_logic.in_box(e['position'],keeper_teams[e['player']])))
            outcomes[bound]=dict(terminal=terminal,last_touch=frame.last_touch,restart=boundary,handling_review=handling_review,
                holder=frame.holder,elapsed=frame.ball.elapsed,end_xyz=frame.ball.position,clock=frame.clock,
                active_players=len(frame.players))
            if authority: outcomes[bound].update(touches=touches,recovery_windows=recovery.get('windows',0),
                first_contact_velocity=predicted.velocity if contacted is not None else None)
        self.judge_save(action, contacted, initial, keeper_teams, outcomes, physical_surface)
        terminals=[item['terminal'] for item in outcomes.values()]
        controller=terminals[0]['player'] if terminals and all(
            event and event['kind']=='controlled' and event['player']==terminals[0]['player']
            for event in terminals) else None
        diagnostic=dict(action=action,terminal=contact,elapsed=predicted.elapsed,end_xyz=predicted.position,
                            launch_xyz=initial.position,launch_velocity=initial.velocity,launch_spin=initial.spin,
                            flight_impacts=tuple(flight_impacts),outcomes=outcomes,
                            keeper_contact=contacted if contacted is not None and self.role(contacted)=='GK' else None,
                            keeper_dives={k:dict(takeoff=player.dive.launched_at-self.clock,landing=player.dive.landing_at-self.clock,
                                recovery=player.dive.recovery,vertical_speed=player.dive.speed,direction=player.dive.direction)
                                for k,player in initial_players.items() if player.dive is not None},
                            intent=contact_intent,response_envelope=response,
                            first_touch_assessment=touch_assessment,
                            loose_recoveries=loose_recoveries,
                            controlled_by=controller,
                            completion_candidate=controller in self.line[team] if controller is not None else None,
                            classification=defending.classify_pass_contact(contact,self.line[1-team],intent=contact_intent,controlled=controller==contacted and controller is not None))
        if check_offside:
            diagnostic['offside_candidates']=tuple(sorted(candidates))
            diagnostic['offside_first_touch']=contacted if offside else None
        return (frame,diagnostic) if authority else diagnostic

    def judge_save(self, action, contacted, initial, keeper_teams, outcomes, physical_surface):
        """Whether the keeper kept out a shot that was going in."""
        if action=='shot' and contacted in keeper_teams:
            _,_,unopposed=trace_live_pass(initial,{},limits=self.limits,time_origin=self.clock,surface=physical_surface)
            for outcome in outcomes.values():
                end=outcome['terminal']
                outcome['save_candidate']=bool(unopposed and unopposed['kind']=='goal' and end and end['kind']!='goal')
                if end and end.get('mode')=='held': outcome['keeper_outcome']='caught'
                elif end and end['kind']=='goal': outcome['keeper_outcome']='goal'
                else: outcome['keeper_outcome']='deflected'

    def follow_contact(self, authority, bounds, contact, contact_players, contacted, keeper_teams, kicker, physical_surface, predicted, response, snapshots, team):
        """Play on from the first contact: rebounds, then who recovers the ball."""
        if response is not None:
            continuations={}
            for bound in bounds:
                continued,continued_players,next_contact,impacts=trace_contact_response(
                    predicted,contact_players,contact,
                    mass_bound=bound,
                    limits=self.limits,time_origin=self.clock,
                    exclude=(kicker,),max_ticks=480 if contact.get('action') else 120,surface=physical_surface,keeper_teams=keeper_teams)
                recovery_info=None
                if next_contact is None:
                    final,final_players,recovery_info=self.shadow_recovery(continued,continued_players,bound,team,physical_surface,keeper_teams,authority=authority,
                        previous_touch=next((e['player'] for e in reversed(impacts) if e['kind']=='player_contact'),contacted))
                else:
                    final,final_players=continued,continued_players
                snapshots[bound]=(final,final_players)
                continuations[bound]=dict(
                    elapsed=continued.elapsed,end_xyz=continued.position,
                    velocity=continued.velocity,spin=continued.spin,
                    terminal=next_contact,
                    termination=next_contact['kind'] if next_contact and next_contact['kind']=='controlled' else 'boundary' if next_contact else 'rest'
                    if not any(continued.velocity) and continued.position[2]<=ball_logic.BALL_RADIUS
                    and not any(continued.spin[:2]) else 'horizon',
                    impacts=tuple(item['kind'] for item in impacts),
                    contacts=tuple(item for item in impacts if item['kind']=='player_contact'),
                    recovery=recovery_info,
                    last_touch=next((item['player'] for item in reversed(impacts)
                                     if item['kind']=='player_contact'),contacted))
            response['continuations']=continuations

    def players_after_launch(self, authority, contenders, initial, initial_players, kicker, physical_surface, receiver, team):
        """Everyone who reacts to a launched ball sets off: the receiver, contenders, or both whole sides."""
        if authority:
            teams={k:t for t in (0,1) for k in self.line[t] if k in initial_players and k!=kicker}
            candidates={k:self.attempt(k) for k in teams}
            shape_targets=self.physical_shape(team)
            if self.physical_mixed_actions:
                # Support forms around where the ball is going, not where it was struck.
                hub=receiver if receiver in initial_players else kicker
                shape_targets.update(self.physical_support(team,hub,initial_players[hub].position))
                if receiver in initial_players:
                    # Instructed pressers close the intended receiver while the ball travels.
                    shape_targets.update(self.press_targets(1-team,initial_players[receiver].position,self.clock,lambda k:self.limits))
            initial_players=plan_pursuit(initial,initial_players,candidates,limits=self.limits,
                time_origin=self.clock,surface=physical_surface,jump_speeds=self.jump_speeds(candidates),teams=teams,receiver=receiver,shape_targets=shape_targets)
        elif contenders:
            initial_players=plan_pursuit(initial,initial_players,{k:self.attempt(k) for k in contenders if k in initial_players},
                limits=self.limits,time_origin=self.clock,surface=physical_surface,jump_speeds=self.jump_speeds(contenders))
        elif receiver in initial_players:
            delay,miss=self.attempt(receiver)
            initial_players[receiver]=plan_receiving_control(
                initial,initial_players[receiver],receiver,limits=self.limits,
                time_origin=self.clock,reaction_delay=delay,miss=miss,surface=physical_surface)
        return initial_players

    def execute_ground(self,frame, carrier, team, intention, surface):
        action,target,defender=intention
        initial=replace(frame.ball,ticks=0,tick_fraction=1.)
        keys=(carrier,defender)
        players=dict(frame.players)
        targets=self.physical_shape(team)
        targets.update(self.press_targets(1-team,initial.position[:2],frame.clock,lambda k:self.limits))
        for k,xy in targets.items():
            if k not in keys:
                player=players[k]
                players[k]=player.target(xy,player.facing,frame.clock,self.cue(k)[0],watch=tuple(initial.position[:2]),yields=True)
        final,players,result=trace_ground_duel(initial,players,carrier,defender,target=target,
            technique='standing',quality={carrier:self.eff(carrier,'dribbling')/100,defender:self.eff(defender,'defend')/100},
            delays={k:self.cue(k)[0] for k in keys},limits=self.limits,time_origin=frame.clock,
            mass_bound='mid_mass',surface=surface,stability={k:self.stability(k) for k in keys},
            controlled_start=True)
        last=result['last_touch'] or frame.last_touch
        end=result['terminal']
        owner=result['controlled_by']
        touches=list(result['contacts'])
        if owner:
            end=dict(kind='controlled',player=owner,time=final.elapsed,position=final.position)
        elif end is None:
            final,players,recovery=self.shadow_recovery(final,players,'mid_mass',team,surface,authority=True,previous_touch=last)
            last=recovery.get('last_touch',last)
            touches.extend(recovery['contacts'])
            end=recovery['terminal']
        teams={k:t for t in (0,1) for k in self.line[t]}
        proposed=PhysicalFrame.from_trace(initial,final,frame.players,players,end,time_origin=frame.clock,
            last_touch=last,teams=teams)
        event=dict(action=action,carrier=carrier,role=self.role(carrier),defender=defender,target=target,
            start_clock=frame.clock,physical_clock=proposed.clock,physical_start=initial.position,
            physical_end=final.position,actual_holder=proposed.holder,terminal=end,touches=touches,
            attacker_start=frame.players[carrier].state,attacker_end=players[carrier].state,
            defender_start=frame.players[defender].state,defender_end=players[defender].state,
            incidents=result['incidents'],segments=result['samples'],possession=result['possession'])
        event['outcome']=self.physical_outcome(event,team,carrier)
        if action=='dribble' and event['outcome']=='retained':
            # A take-on succeeds only if the carrier finishes past the opponent along the route.
            heading=(target[0]-initial.position[0],target[1]-initial.position[1])
            ahead=lambda state:state[0]*heading[0]+state[1]*heading[1]
            event['outcome']='beaten' if ahead(players[carrier].state)>ahead(players[defender].state) else 'not_beaten'
        return proposed,event

    def physical_outcome(self,event,team,intended):
        """Classify what the physics produced, without changing it."""
        holder=event['actual_holder']
        touches=[t for t in event['touches'] if t.get('player')]
        terminal=event.get('terminal') or {}
        if holder==intended: return 'intended' if event.get('action')=='pass' else 'retained'
        if holder in self.line[team]: return 'teammate'
        if any(t['player']==intended for t in touches) and event.get('action')=='pass': return 'miscontrolled'
        if holder is not None: return 'intercepted' if any(t['player'] in self.line[1-team] for t in touches) else 'opponent'
        if terminal.get('kind')=='offside': return 'offside'
        if terminal.get('side'): return 'out_of_play'
        return 'loose'

    def shadow_ground(self,carrier,defender,technique,move=None):
        if not self.shadow_contacts: return None
        self.advance_shadow(self.clock,observe=False)
        if carrier not in self.physical_states or defender not in self.physical_states: return None
        initial=replace(self.ball_state,ticks=0,tick_fraction=1.)
        # Existing tactical attack direction; a knock-and-run requests a longer movement.
        sign=1 if self.attacking==0 else -1
        x,y=self.physical_states[carrier].position
        target=(clamp(x+sign*(8 if move=='knock_and_run' else 4),0,105),y)
        quality={carrier:self.eff(carrier,'dribbling')/100,defender:self.eff(defender,'defend')/100}
        delays={k:.15+.25*(1-self.eff(k,'decision')/100) for k in (carrier,defender)}
        surface=replace(ball_logic.DEFAULT_SURFACE,sliding=True)
        results={}
        for bound in ('min_mass','max_mass'):
            final,updated,result=trace_ground_duel(initial,self.physical_states,carrier,defender,target=target,
                technique=technique,quality=quality,delays=delays,limits=self.limits,time_origin=self.clock,
                mass_bound=bound,surface=surface,stability={k:(self.eff(k,'strength')+self.eff(k,'balance'))/200 for k in (carrier,defender)})
            trace_final=final
            end=result['terminal'];owner=result['controlled_by'];touch=result['last_touch']
            foul=next((foul for incident in result['incidents']
                        if (foul:=discipline.physical_challenge(incident,result['contacts'],time_origin=self.clock,defending_team=self.defending)) is not None),None)
            advantage=bool(foul and discipline.physical_advantage(foul,result,final,self.line[self.attacking],self.attacking))
            # Continue only if play would remain live. A foul restart takes precedence.
            if end is None and owner is None and foul is None:
                final,updated,recovery=self.shadow_recovery(final,updated,bound,self.attacking,surface)
                end=recovery['terminal'];touch=recovery.get('last_touch',touch)
                owner=end['player'] if end and end['kind']=='controlled' else None
                result.update(recovery=recovery,terminal=end,controlled_by=owner,last_touch=touch)
            restart=ball_logic.boundary_restart(end,self.attacking if touch in self.line[self.attacking] else self.defending) if touch is not None and end and end.get('side') else None
            first_tackle=result['tackle_contacts'][0]['time'] if result['tackle_contacts'] else None
            foul_review=bool(foul)
            if foul and not advantage:
                restart=foul['restart']
                owner=None
                result.update(controlled_by=None,terminal=dict(kind='foul',time=foul['time'],position=foul['position']))
            result.update(foul=foul,advantage_candidate=advantage,trace_elapsed=trace_final.elapsed,trace_end_xyz=trace_final.position)
            before_ball=any(event['time']-self.clock<(first_tackle if first_tackle is not None else math.inf) for event in result['incidents'])
            ahead=sign*(updated[carrier].position[0]-updated[defender].position[0])>0
            result.update(end_xyz=foul['ball_position'] if foul and not advantage else result.get('recovery',{}).get('end_xyz',final.position),elapsed=foul['time'] if foul and not advantage else result.get('recovery',{}).get('elapsed',final.elapsed),restart=restart,foul_review=foul_review,player_contact_before_ball=before_ball,
                dribble_candidate=('fouled' if foul else 'completed' if owner==carrier and ahead else 'lost' if owner in self.line[self.defending] else 'unresolved') if move else None,
                tackle_candidate=('foul' if foul_review else 'won' if owner in self.line[self.defending] or (restart and restart[1]==self.defending) else 'lost' if owner in self.line[self.attacking] else 'unresolved') if foul_review or first_tackle is not None else None)
            if not foul:
                terminal=end or (dict(kind='controlled',player=owner,time=final.elapsed,position=final.position) if owner is not None else None)
                frame=PhysicalFrame.from_trace(initial,final,self.physical_states,updated,terminal,time_origin=self.clock,
                      last_touch=touch,teams={k:t for t in (0,1) for k in self.line[t] if k in updated})
                result['physical_frame']=dict(holder=frame.holder,last_touch=frame.last_touch,restart=frame.restart,
                    elapsed=frame.ball.elapsed,end_xyz=frame.ball.position,clock=frame.clock,active_players=len(frame.players))
            results[bound]=result
        return results

    def long_pass_shadow(self,k,receiver,kind,pressure):
        if not self.shadow_contacts or kind=='throw_in': return None
        origin=self.ball_state.position[:2]
        sign=1 if self.attacking==0 else -1
        depth=self.position(receiver,self.attacking,'attack')[2]
        target=(105*(depth if self.attacking==0 else 1-depth),34+sign*34*self.attack_width(receiver,self.attacking))
        if kind not in ('chipped','switch') and math.dist(origin,target)<=30: return None
        skill=(self.eff(k,'long_passing')+self.eff(k,'technique'))/200
        initial,_=ball_logic.launch_delivery(origin,target,kind,skill,pressure,self.dice.delivery_shadow,self.attacking)
        self.advance_shadow(self.clock,observe=False)
        opponent=min((d for d in self.line[self.defending] if d in self.physical_states and self.role(d)!='GK'),
                     key=lambda d:math.dist(self.physical_states[d].position,target),default=None)
        return self.shadow_execution(initial,k,self.attacking,receiver,tuple(d for d in (receiver,opponent) if d is not None),action='long_pass')
