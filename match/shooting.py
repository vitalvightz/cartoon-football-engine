"""Shots and what comes of them."""
import ball as ball_logic
import math
import random
from tactics import player_fit
from utils import clamp


class Shooting:
    def size_up_shot(self):
        """Quality and technique of the chance, and its record."""
        self.quality=self.r.choices([.035,.085,.16,.32,.52],[30,36,23,9,2])[0]; self.quality=clamp(self.quality*(.8+self.eff(self.creator,'decision')/250)*(1.1-self.eff(self.marker,'defend')/500),.015,.65)
        self.error=self.restart is None and self.detail.random()<.035*(1.5-self.eff(self.marker,'decision')/100)*clamp(1+.12*self.overload+.25*(1-player_fit(self.P[self.marker],self.role(self.marker))),.6,1.6)
        if self.error: self.quality=min(.65,self.quality*1.5); self.stats[self.marker]['errors_to_shot']+=1; self.events.append([self.minute,'defensive_error',self.sides[self.j],self.p(self.marker)['name']])
        if self.second_ball: self.quality*=.85
        if self.delivery and not self.restart: self.quality=clamp(self.quality*{'through_ball':1.55,'cutback':1.40,'backheel':1.08,'early_cross':.9}.get(self.delivery['technique'],1),.015,.65)
        if self.restart: self.quality={'penalty':.76,'direct_free_kick':.065,'corner':.105,'indirect_free_kick':.13}[self.restart]
        if self.restart is None and self.has(self.shooter,'longshot') and self.r.random()<.35: self.quality*=.55
        # Technique is chosen before resolution; cross represents an aerial delivery.
        self.flair=1+self.has(self.shooter,'flair')
        if self.cross and self.aerial:
            self.technique=self.shot_rng.choices(['header','diving_header','volley','half_volley','overhead_kick'],[75+self.eff(self.shooter,'aerial')/10,2,12,10,self.flair])[0]
        elif self.restart=='penalty':
            self.technique=self.shot_rng.choices(['placed','power','panenka'],[65,34,self.flair])[0]
        elif self.restart=='direct_free_kick':
            self.technique=self.shot_rng.choices(['curl','power','placed'],[55,30,15])[0]
        else:
            self.technique=self.shot_rng.choices(['placed','power','curl','tap_in','half_volley','volley','chip','backheel'],[35+8*self.has(self.shooter,'composed'),25+15*self.has(self.shooter,'power'),12*self.flair,15 if self.quality>=.30 else 0,14,5,2*self.flair if self.quality>=.16 else 0,.4*self.flair if self.quality>=.16 else 0])[0]
        self.headed=self.technique in ('header','diving_header')
        factor={'header':.92,'diving_header':.82,'volley':.90,'half_volley':.95,'overhead_kick':.65,'chip':.90,'backheel':.75,'panenka':.95,'tap_in':1.10}.get(self.technique,1.0)
        if self.restart!='penalty': self.quality=clamp(self.quality*factor,.008,.76)
        self.shot=dict(minute=self.minute,team=self.sides[self.i],player=self.p(self.shooter)['name'],technique=self.technique,body_part='head' if self.headed else 'foot',type=self.restart or 'open_play',xg=round(self.quality,4),first_time=self.cross or self.technique in ('tap_in','volley','half_volley','backheel'),zone=self.zone_name,origin=self.pending[2] if self.pending else 'second_ball' if self.second_ball else 'delivery' if self.delivery else 'individual')
        self.holder=None
        self.shot_events.append(self.shot)
        if self.creator!=self.shooter:
            self.stats[self.creator]['key_passes']+=1; self.stats[self.creator]['xa']+=self.quality
            if self.delivery: self.delivery['shot_index']=len(self.shot_events)-1; self.shot['delivery']=self.delivery['technique']
        if self.quality>=.30: self.stats[self.shooter]['big_chances']+=1
        if self.restart=='penalty': self.stats[self.marker]['penalties_conceded']+=1
        if self.headed: self.stats[self.shooter]['headed_shots']+=1
        self.stats[self.shooter]['shots_'+self.technique]+=1
        self.zones[self.i][self.zone_name+'_shots']+=1; self.zones[self.i][self.zone_name+'_xg']+=self.quality
        self.recent[self.i].append((self.minute,self.zone,self.quality)); self.xg[self.i]+=self.quality; self.stats[self.shooter]['shots']+=1; self.stats[self.shooter]['xg']+=self.quality

    def strike_shot(self):
        """Launch the shot and set its chance of beating the keeper."""
        self.gk=self.keepers[0] if self.keepers else None; self.keeper=self.eff(self.gk,'keeping') if self.gk else 25
        # Shadow only: existing chance resolution remains authoritative until calibrated.
        cross_flight=self.delivery.get('physics') if self.cross and self.delivery else None
        self.origin=tuple(cross_flight['end_xyz']) if cross_flight else self.ball_state.position
        incoming=tuple(cross_flight['arrival_velocity']) if cross_flight else self.ball_state.velocity
        if self.restart=='penalty': self.origin=(94. if self.i==0 else 11.,34.,ball_logic.BALL_RADIUS)
        strike=self.technique
        if self.technique=='power':
            strike=self.shot_physics_rng.choices(('power','driven','knuckleball','topspin','dipping'),(55,20,5,12,8))[0]
        elif self.technique=='curl':
            strike=self.shot_physics_rng.choices(('curl','finesse','trivela'),(55,40,5*self.flair))[0]
        elif self.technique=='placed':
            strike=self.shot_physics_rng.choices(('placed','driven','backspin'),(80,18,2))[0]
        foot=-1 if self.p(self.shooter).get('foot','left' if random.Random(self.shooter+':foot').random()<(.85 if self.p(self.shooter)['pos']=='LB' else .65 if self.p(self.shooter)['pos'] in ('LW','LM') else .15 if self.p(self.shooter)['pos']=='RB' else .25) else 'right')=='left' else 1
        distance_to_marker=math.hypot(self.origin[0]-(105*self.defensive_depth(self.marker,self.j) if self.j==0 else 105*(1-self.defensive_depth(self.marker,self.j))),self.origin[1]-(34+34*(1 if self.j==0 else -1)*self.defensive_width(self.marker,self.j)))
        self.pressure=0 if self.restart=='penalty' else clamp((5-distance_to_marker)/4,0,1)
        placement=self.eff(self.shooter,'penalty' if self.restart=='penalty' else 'free_kicks' if self.restart=='direct_free_kick' else 'heading' if self.headed else 'finish')
        initial,aim=ball_logic.launch_shot(self.origin,self.i,strike,self.eff(self.shooter,'shot_power'),self.eff(self.shooter,'heading' if self.headed else 'technique'),placement,
            self.eff(self.shooter,'composure'),self.eff(self.shooter,'balance'),self.pressure,self.shot_physics_rng,foot,incoming)
        keeper_attrs=(34+34*(1 if self.j==0 else -1)*self.defensive_width(self.gk,self.j),*(self.eff(self.gk,attr) for attr in ('gk_reflexes','gk_diving','gk_handling','gk_positioning'))) if self.gk else None
        shadow=ball_logic.shot_shadow(initial,aim,self.i,self.shot_physics_rng,keeper_attrs)
        shadow.update(strike=strike,pressure=self.pressure,contact_height_m=self.origin[2],incoming_velocity=incoming)
        self.shot['physics_shadow']=shadow
        if self.shadow_contacts: self.shot['contact_shadow']=self.shadow_execution(initial,self.shooter,self.i,action='shot',direct_goal=self.restart!='indirect_free_kick')
        self.chance=clamp(self.quality*math.exp((self.eff(self.shooter,'finish')+2*self.has(self.shooter,'power')-75)/85-(self.keeper-75)/85),.008,.85)
        if self.restart=='penalty': self.chance=clamp(.76+(self.p(self.shooter)['penalty']-75)/300-(self.keeper-75)/400,.55,.9)
        if self.restart!='penalty':
            self.chance=min(.85,self.chance/((1-clamp(.18*(self.eff(self.marker,'defend')/75)*self.coverage(self.marker,-self.zone,False,self.j)*(1+.25*self.has(self.marker,'blocker')),.03,.32))*(1-.025*self.eff(self.marker,'decision')/75)))

    def settle_shot(self):
        """Blocked, scored, saved or wide."""
        if self.restart!='penalty' and self.defense_rng.random()<clamp(.18*(self.eff(self.marker,'defend')/75)*self.coverage(self.marker,-self.zone,False,self.j)*(1+.25*self.has(self.marker,'blocker')),.03,.32):
            self.shot['outcome']='blocked'; self.stats[self.shooter]['shots_blocked']+=1; self.intervention(self.marker,'shot_blocks','shot stopped')
            # Resolve contact along the shot's path towards goal, not at the shooter.
            sx=self.ball_state.position[0]/105 if self.j==0 else 1-self.ball_state.position[0]/105
            sy=(self.ball_state.position[1]-34)/34*(1 if self.j==0 else -1)
            t=clamp((105**2*(self.defensive_depth(self.marker,self.j)-sx)*(-sx)+34**2*(self.defensive_width(self.marker,self.j)-sy)*(-sy))/(105**2*sx*sx+34**2*sy*sy+1e-9),0,1)
            self.locate(self.j,sx*(1-t),sy*(1-t),action='shot_contact')
            if self.deflect_path(self.j,'blocked shot',35*{'power':1.25,'volley':1.15,'chip':.55,'tap_in':.65}.get(self.technique,1),25,math.atan2(-(self.ball_state.position[1]-34)*(1 if self.j==0 else -1),-max(.5,self.ball_state.position[0] if self.j==0 else 105-self.ball_state.position[0])),self.eff(self.marker,'defend')): pass
            else: self.transition=self.clearance_recovery if self.clear_danger(self.marker,-self.zone,.85) else self.j
        elif self.r.random()<self.chance:
            if self.restart!='penalty' and self.defense_rng.random()<.025*self.eff(self.marker,'decision')/75:
                self.shot['outcome']='goal_line_block'; self.stats[self.shooter]['on_target']+=1; self.intervention(self.marker,'goal_line_clearances','goal prevented'); self.transition=self.goal_line_deflection(self.marker); return True
            self.shot['outcome']='goal'; self.stats[self.shooter]['goals_'+self.technique]+=1
            self.zones[self.i][self.zone_name+'_goals']+=1
            self.score[self.i]+=1; self.stats[self.shooter]['goals']+=1;
            if self.error: self.stats[self.marker]['errors_to_goal']+=1
            if self.gk: self.stats[self.gk]['goals_conceded']+=1
            if self.restart: self.stats[self.shooter][self.restart+'_goals']+=1
            self.stats[self.shooter]['on_target']+=1; assist=self.creator if self.creator!=self.shooter else None
            if assist:
                self.stats[assist]['assists']+=1
                if self.delivery: self.delivery['goal_assist']=True; self.stats[assist]['assists_'+self.delivery['technique']]+=1
            self.goals.append(dict(minute=self.minute,team=self.sides[self.i],player=self.p(self.shooter)['name'],type=self.restart or 'open_play',technique=self.technique,assist=self.p(assist)['name'] if assist else None)); self.events.append([self.minute,'goal',self.sides[self.i],self.p(self.shooter)['name']])
            self.award('kick_off',self.j,'goal scored')
            q=self.p(self.shooter)
            if self.discipline_rng.random()<.006*(1+.6*self.has(self.shooter,'flair'))*self.misconduct_risk(self.shooter)*(1+.5*(self.minute>=75 and self.score[self.i]-self.score[self.j]==1)):
                self.misconduct(self.shooter,self.i,self.discipline_rng.choices(['removing shirt during celebration','provocative celebration','mask celebration','climbing perimeter fence'],[12,4,1,1])[0])
        else:
            if self.quality>=.30: self.stats[self.shooter]['big_chances_missed']+=1
            if self.restart=='penalty': self.stats[self.shooter]['penalties_missed']+=1
            if self.r.random()<.34:
                self.shot['outcome']='saved' if self.gk else 'goal_line_block'
                self.stats[self.shooter]['on_target']+=1
                if self.gk: self.stats[self.gk]['saves']+=1
                if self.gk:
                    force={'power':1.4,'volley':1.25,'half_volley':1.1,'chip':.55,'tap_in':.65}.get(self.technique,1)
                    control=clamp(self.keeper/85,.45,1.2)
                    save_type=self.restart_rng.choices(['caught','collected','parried_safe','parried_danger','fumble','fingertip'],[32*control/force,15*control/force,24*force,15*force/control,3/control,11*force])[0]
                    self.shot['save_type']=save_type; self.stats[self.gk]['save_'+save_type]+=1
                    self.transition=self.j
                    if save_type in ('caught','collected'): self.locate(self.j,.025,0,action='keeper_catch')
                    else:
                        dx,dy={'parried_safe':(self.restart_rng.uniform(-.09,.10),.38),'parried_danger':(self.restart_rng.uniform(-.04,.07),.12),'fumble':(.025,.04),'fingertip':(-.055,.18)}[save_type]
                        placement=self.restart_rng.uniform(-.108,.108)  # estimated on-target placement within goal width
                        self.shot['placement']=placement
                        self.locate(self.j,.025,placement,action='keeper_parry')
                        if not self.ball_path(self.j,dx*force*self.restart_rng.uniform(.5,1.5),dy*force*self.restart_rng.uniform(-1,1),'save '+save_type):
                            x=max(self.attackers,key=lambda k:self.coverage(k,self.zone,True,self.i)*self.eff(k,'decision'))
                            y=max(self.defenders,key=lambda k:self.coverage(k,-self.zone,False,self.j)*self.eff(k,'decision'))
                            attack=self.coverage(x,self.zone,True,self.i)*self.eff(x,'decision'); defend=self.coverage(y,-self.zone,False,self.j)*self.eff(y,'decision')
                            if self.restart_rng.random()<attack/(attack+defend*(2 if save_type=='parried_safe' else 1)):
                                self.transition=self.i; self.clearance_chance=(self.i,x,'goalkeeper rebound'); self.shot['recovery']=self.sides[self.i]
                            else:
                                self.shot['recovery']=self.sides[self.j]
                                if self.clear_danger(y,-self.zone,.95): self.transition=self.clearance_recovery if self.clearance_recovery is not None else self.j
                else:
                    self.intervention(self.marker,'goal_line_clearances','goal prevented'); self.transition=self.goal_line_deflection(self.marker)
            else:
                self.shot['outcome']=self.shot_rng.choices(['blocked','wide','over','woodwork','mishit'],[0,35,24,5,6])[0]
                self.stats[self.shooter]['shots_'+self.shot['outcome']]+=1
                if self.shot['outcome'] in ('wide','over'): self.award('goal_kick',self.j,'missed shot')
                elif self.shot['outcome']=='mishit':
                    if not self.inaccurate_path(self.i,1,0,'mishit shot',self.eff(self.shooter,'finish'),self.press[self.j],.55): self.transition=self.j
                else: # Woodwork: the ball rebounds into the field, not automatic keeper possession.
                    post=self.restart_rng.choice([-.108,.108])
                    self.locate(self.j,0,post,action='woodwork')  # shot reaches the post before rebounding
                    if not self.ball_path(self.j,self.restart_rng.uniform(.03,.18),self.restart_rng.uniform(-.25,.25),'woodwork rebound'):
                        x=max(self.attackers,key=lambda k:self.coverage(k,self.zone,True,self.i)*self.eff(k,'decision'))
                        y=max(self.defenders,key=lambda k:self.coverage(k,-self.zone,False,self.j)*self.eff(k,'decision'))
                        attack=self.coverage(x,self.zone,True,self.i)*self.eff(x,'decision'); defend=self.coverage(y,-self.zone,False,self.j)*self.eff(y,'decision')
                        if self.restart_rng.random()<attack/(attack+defend):
                            self.transition=self.i; self.clearance_chance=(self.i,x,'woodwork rebound')
                        else: self.transition=self.clearance_recovery if self.clear_danger(y,-self.zone,.85) else self.j
        if self.gk: self.stats[self.gk]['xg_faced']+=self.quality
