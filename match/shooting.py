"""Shots and what comes of them."""
import ball as ball_logic
import math
import random
from tactics import player_fit
from utils import clamp
from .state import Shot
from stats.playerank_xg import shot_xg
from ball.shots import shot_flight_outcome


class Shooting:
    def size_up_shot(self):
        """Quality and technique of the chance, and its record."""
        attack=self.attack
        shot=Shot()
        cross_flight=attack.delivery.get('physics') if attack.cross and attack.delivery else None
        origin=tuple(cross_flight['end_xyz']) if cross_flight else self.ball_state.position
        if attack.set_piece=='penalty': origin=(94. if self.attacking==0 else 11.,34.,ball_logic.BALL_RADIUS)
        x,y=origin[:2]
        if self.attacking==1: x,y=105-x,68-y
        distance=math.hypot(105-x,34-y)
        shot.quality=self.dice.match.choices([.035,.085,.16,.32,.52],[30,36,23,9,2])[0]; shot.quality=clamp(shot.quality*(.8+self.eff(attack.creator,'decision')/250)*(1.1-self.eff(attack.marker,'defend')/500),.015,.65)
        shot.error=attack.set_piece is None and self.dice.detail.random()<.035*(1.5-self.eff(attack.marker,'decision')/100)*clamp(1+.12*attack.overload+.25*(1-player_fit(self.players[attack.marker],self.role(attack.marker))),.6,1.6)
        if shot.error: shot.quality=min(.65,shot.quality*1.5); self.stats[attack.marker]['errors_to_shot']+=1; self.record.events.append([self.minute,'defensive_error',self.sides[self.defending],self.player(attack.marker)['name']])
        if attack.second_ball: shot.quality*=.85
        if attack.delivery and not attack.set_piece: shot.quality=clamp(shot.quality*{'through_ball':1.55,'cutback':1.40,'backheel':1.08,'early_cross':.9}.get(attack.delivery['technique'],1),.015,.65)
        if attack.set_piece: shot.quality={'penalty':.76,'direct_free_kick':.065,'corner':.105,'indirect_free_kick':.13}[attack.set_piece]
        if attack.set_piece is None and self.has(attack.shooter,'longshot') and self.dice.match.random()<.35: shot.quality*=.55
        # Technique is chosen before resolution; cross represents an aerial delivery.
        shot.flair=1+self.has(attack.shooter,'flair')
        if attack.cross and attack.aerial:
            shot.technique=self.dice.shots.choices(['header','diving_header','volley','half_volley','overhead_kick'],[75+self.eff(attack.shooter,'aerial')/10,2,12,10,shot.flair])[0]
        elif attack.set_piece=='penalty':
            shot.technique=self.dice.shots.choices(['placed','power','panenka'],[65,34,shot.flair])[0]
        elif attack.set_piece=='direct_free_kick':
            shot.technique=self.dice.shots.choices(['curl','power','placed'],[55,30,15])[0]
        else:
            shot.technique=self.dice.shots.choices(['placed','power','curl','tap_in','half_volley','volley','chip','backheel'],[35+8*self.has(attack.shooter,'composed'),25+15*self.has(attack.shooter,'power'),12*shot.flair,15 if distance<=6 and shot.quality>=.30 else 0,14,5,2*shot.flair if shot.quality>=.16 else 0,.4*shot.flair if shot.quality>=.16 else 0])[0]
        shot.headed=shot.technique in ('header','diving_header')
        shot.quality=shot_xg(x,y,shot.headed,{'penalty':'Penalty','direct_free_kick':'Free kick shot'}.get(attack.set_piece,'Shot'))
        shot.record=dict(minute=self.minute,team=self.sides[self.attacking],player=self.player(attack.shooter)['name'],technique=shot.technique,body_part='head' if shot.headed else 'foot',type=attack.set_piece or 'open_play',xg=shot.quality,first_time=attack.cross or shot.technique in ('tap_in','volley','half_volley','backheel'),zone=attack.zone_name,origin=attack.rebound[2] if attack.rebound else 'second_ball' if attack.second_ball else 'delivery' if attack.delivery else 'individual')
        self.holder=None
        shot.record['position']=self.role(attack.shooter)
        shot.record['player_id']=attack.shooter
        shot.record['action_order']=len(self.record.passes)+len(self.record.dribbles)+len(self.record.shots)
        self.record.shots.append(shot.record)
        if attack.creator!=attack.shooter:
            self.stats[attack.creator]['key_passes']+=1; self.stats[attack.creator]['xa']+=shot.quality
            if attack.delivery: attack.delivery['shot_index']=len(self.record.shots)-1; shot.record['delivery']=attack.delivery['technique']
        if shot.quality>=.30: self.stats[attack.shooter]['big_chances']+=1
        if attack.set_piece=='penalty': self.stats[attack.marker]['penalties_conceded']+=1
        if shot.headed: self.stats[attack.shooter]['headed_shots']+=1
        self.stats[attack.shooter]['shots_'+shot.technique]+=1
        self.record.zones[self.attacking][attack.zone_name+'_shots']+=1; self.record.zones[self.attacking][attack.zone_name+'_xg']+=shot.quality
        self.record.recent_shots[self.attacking].append((self.minute,attack.zone,shot.quality)); self.record.xg[self.attacking]+=shot.quality; self.stats[attack.shooter]['shots']+=1; self.stats[attack.shooter]['xg']+=shot.quality
        return shot

    def strike_shot(self,shot):
        """Launch the shot and set its chance of beating the keeper."""
        attack=self.attack
        shot.gk=attack.keepers[0] if attack.keepers else None; shot.keeper=self.eff(shot.gk,'keeping') if shot.gk else 25
        # Shared live execution determines the shot outcome.
        cross_flight=attack.delivery.get('physics') if attack.cross and attack.delivery else None
        origin=tuple(cross_flight['end_xyz']) if cross_flight else self.ball_state.position
        incoming=tuple(cross_flight['arrival_velocity']) if cross_flight else self.ball_state.velocity
        if attack.set_piece=='penalty': origin=(94. if self.attacking==0 else 11.,34.,ball_logic.BALL_RADIUS)
        strike=shot.technique
        if shot.technique=='power':
            strike=self.dice.strikes.choices(('power','driven','knuckleball','topspin','dipping'),(55,20,5,12,8))[0]
        elif shot.technique=='curl':
            strike=self.dice.strikes.choices(('curl','finesse','trivela'),(55,40,5*shot.flair))[0]
        elif shot.technique=='placed':
            strike=self.dice.strikes.choices(('placed','driven','backspin'),(80,18,2))[0]
        foot=-1 if self.player(attack.shooter).get('foot','left' if random.Random(attack.shooter+':foot').random()<(.85 if self.player(attack.shooter)['pos']=='LB' else .65 if self.player(attack.shooter)['pos'] in ('LW','LM') else .15 if self.player(attack.shooter)['pos']=='RB' else .25) else 'right')=='left' else 1
        distance_to_marker=math.hypot(origin[0]-(105*self.defensive_depth(attack.marker,self.defending) if self.defending==0 else 105*(1-self.defensive_depth(attack.marker,self.defending))),origin[1]-(34+34*(1 if self.defending==0 else -1)*self.defensive_width(attack.marker,self.defending)))
        pressure=0 if attack.set_piece=='penalty' else clamp((5-distance_to_marker)/4,0,1)
        placement=self.eff(attack.shooter,'penalty' if attack.set_piece=='penalty' else 'free_kicks' if attack.set_piece=='direct_free_kick' else 'heading' if shot.headed else 'finish')
        initial,aim=ball_logic.launch_shot(origin,self.attacking,strike,self.eff(attack.shooter,'shot_power'),self.eff(attack.shooter,'heading' if shot.headed else 'technique'),placement,
            self.eff(attack.shooter,'composure'),self.eff(attack.shooter,'balance'),pressure,self.dice.strikes,foot,incoming)
        keeper_attrs=(34+34*(1 if self.defending==0 else -1)*self.defensive_width(shot.gk,self.defending),*(self.eff(shot.gk,attr) for attr in ('gk_reflexes','gk_diving','gk_handling','gk_positioning'))) if shot.gk else None
        shadow=ball_logic.shot_shadow(initial,aim,self.attacking,self.dice.strikes,keeper_attrs)
        shadow.update(strike=strike,pressure=pressure,contact_height_m=origin[2],incoming_velocity=incoming)
        # Evidence snapshot for post-match xG; no influence on shot outcome.
        # Shot records are initially created before the physical strike location is known.
        shot.record['time_s']=self.clock
        shot.record['shot_xy']=list(origin[:2])
        shot.record['attacking_side']=self.attacking
        shot.record['pressure']=pressure
        shot.record['players_xy']={
            k:list(p.position) for k,p in self.physical_states.items()
            if k in self.line[0] or k in self.line[1]
        }
        shot.record['physics_shadow']=shadow
        frame, diagnostic=self.shadow_execution(initial,attack.shooter,self.attacking,action='shot',
                                                direct_goal=attack.set_piece!='indirect_free_kick',authority=True,
                                                restart_kind=attack.set_piece if attack.set_piece in ('penalty','direct_free_kick') else None)
        self.commit_physical_frame(frame)
        shot.record['contact_shadow']=diagnostic

    def settle_shot(self,shot):
        """Blocked, scored, saved or wide."""
        attack=self.attack
        flight=shot.record['physics_shadow']
        diagnostic=shot.record['contact_shadow']
        result=diagnostic['outcomes']['mid_mass']
        terminal=result['terminal'] or {}
        restart=result['restart']
        if 'end_xyz' in result: shot.record['end_xy']=list(result['end_xyz'][:2])
        if terminal.get('kind')=='goal' and restart==('kick_off',self.defending):
            shot.record['outcome']='goal'; self.stats[attack.shooter]['goals_'+shot.technique]+=1
            self.record.zones[self.attacking][attack.zone_name+'_goals']+=1
            self.score[self.attacking]+=1; self.stats[attack.shooter]['goals']+=1;
            if shot.error: self.stats[attack.marker]['errors_to_goal']+=1
            if shot.gk: self.stats[shot.gk]['goals_conceded']+=1
            if attack.set_piece: self.stats[attack.shooter][attack.set_piece+'_goals']+=1
            self.stats[attack.shooter]['on_target']+=1; assist=attack.creator if attack.creator!=attack.shooter else None
            if assist:
                self.stats[assist]['assists']+=1; self.stats[assist]['key_passes']-=1
                if attack.delivery: attack.delivery['goal_assist']=True; self.stats[assist]['assists_'+attack.delivery['technique']]+=1
            self.record.goals.append(dict(minute=self.minute,team=self.sides[self.attacking],player=self.player(attack.shooter)['name'],type=attack.set_piece or 'open_play',technique=shot.technique,assist=self.player(assist)['name'] if assist else None,player_id=attack.shooter,assist_id=assist)); self.record.events.append([self.minute,'goal',self.sides[self.attacking],self.player(attack.shooter)['name']])
            self.award('kick_off',self.defending,'goal scored')
            q=self.player(attack.shooter)
            if self.dice.discipline.random()<.006*(1+.6*self.has(attack.shooter,'flair'))*self.misconduct_risk(attack.shooter)*(1+.5*(self.minute>=75 and self.score[self.attacking]-self.score[self.defending]==1)):
                self.misconduct(attack.shooter,self.attacking,self.dice.discipline.choices(['removing shirt during celebration','provocative celebration','mask celebration','climbing perimeter fence'],[12,4,1,1])[0])
        else:
            if shot.quality>=.30: self.stats[attack.shooter]['big_chances_missed']+=1
            if attack.set_piece=='penalty': self.stats[attack.shooter]['penalties_missed']+=1
            if result.get('save_candidate') and diagnostic['keeper_contact']==shot.gk:
                shot.record['outcome']='saved'
                self.stats[attack.shooter]['on_target']+=1
                self.stats[shot.gk]['saves']+=1
                shot.record['save_player_id']=shot.gk
                shot.record['save_type']=result['keeper_outcome']
                self.stats[shot.gk]['save_'+result['keeper_outcome']]+=1
            else:
                # Only the first player the shot meets can block it: a defender who collects it later has not.
                blocker=(diagnostic['terminal'] or {}).get('player')
                if blocker not in self.line[self.defending] or blocker==diagnostic['keeper_contact']: blocker=None
                outcome=shot_flight_outcome(terminal) if terminal.get('kind')=='goal_line' and terminal.get('side')==('x_max' if self.attacking==0 else 'x_min') and 'position' in terminal else terminal.get('kind')
                shot.record['outcome']='blocked' if blocker else outcome if outcome in ('wide','over') else 'mishit'
                if blocker:
                    self.intervention(blocker,'shot_blocks','physical contact')
                    shot.record['block_player_id']=blocker
                self.stats[attack.shooter]['shots_'+shot.record['outcome']]+=1
            if terminal.get('kind')=='goal' and restart==('kick_off',self.attacking):
                # The already committed whole-ball goal is at our end. Count
                # it once for the other side, not as a goal by the shot taker.
                last=result['last_touch']
                team=self.attacking if last in self.line[self.attacking] else self.defending
                self.physical_path(team,last,shot.record['shot_xy'],terminal,'shot flight',shot.technique,
                                   resolved_restart=restart)
                shot.record['goal_against']=True
            elif restart:
                self.award(*restart,'shot flight')
            else:
                self.transition=self.attacking if self.holder in self.line[self.attacking] else self.defending
        if shot.gk: self.stats[shot.gk]['xg_faced']+=shot.quality
