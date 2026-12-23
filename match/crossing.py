"""Crosses."""
import ball as ball_logic
import math
import random
from utils import clamp


class Crossing:
    def cross_ball(self):
        """A cross: its aim, flight, blocks and the contest for it. True if the attack ends here."""
        self.depth=(self.ball_state.position[0] if self.i==0 else 105-self.ball_state.position[0])/105
        width=(self.ball_state.position[1]-34)/34*(1 if self.i==0 else -1)
        opponents=[k for k in self.defenders if k in self.line[self.j] and self.role(k)!='GK']
        def marking_distance(k,d):
            return math.hypot(105*(1-self.position(k,self.i,'attack')[2]-self.defensive_depth(d,self.j)),34*(-self.attack_width(k,self.i)-self.defensive_width(d,self.j)))
        def space(k):
            return min((marking_distance(k,d) for d in opponents),default=15)
        self.nearest=min((math.hypot(105*(1-self.depth-self.defensive_depth(d,self.j)),34*(-width-self.defensive_width(d,self.j))) for d in opponents),default=5)
        self.pressure=clamp((5-self.nearest)/3,0,1)
        if self.restart is None:
            self.options=[k for k in self.central if self.position(k,self.i,'attack')[2]>=.60]
            if self.options:
                self.shooter=self.choose(self.options,[(1+space(k)/8)*(self.eff(k,'finish')+self.eff(k,'aerial'))*(1+self.eff(self.creator,'decision')/100*space(k)/10) for k in self.options])
        self.marker=min(opponents,key=lambda d:marking_distance(self.shooter,d)/(1+self.eff(d,'decision')/100),default=self.marker)
        target_depth=self.position(self.shooter,self.i,'attack')[2]
        intelligence=(self.eff(self.creator,'decision')/100+self.anticipation(self.creator))/2
        self.kind=self.pass_rng.choices(['lofted_cross','driven_cross','early_cross','whipped_cross','ground_cross','cutback_cross'],[
            40*clamp(1+self.aerial_edge/60,.4,1.6),
            20*(1+self.pressure),
            25*max(0,1-self.depth)*intelligence if self.restart is None else 0,
            15*(1+self.pressure)*self.eff(self.creator,'passing')/75,
            18*(1+space(self.shooter)/10)*intelligence if self.restart is None else 0,
            45*intelligence if self.restart is None and self.depth>.82 and target_depth<self.depth-.04 else 0])[0]
        self.coordinated['cross_attempts']+=1
        self.coordinated['cross_pressure_sum']+=self.pressure
        self.stats[self.creator]['crosses']+=1
        self.stats[self.creator]['open_play_crosses' if self.restart is None else 'set_piece_crosses']+=1
        self.aerial=self.kind in ('lofted_cross','early_cross','whipped_cross')
        if self.restart is None:
            # Predict a reachable meeting point after the ball is kicked.
            pos,_,rd=self.position(self.shooter,self.i,'attack'); rw=self.attack_width(self.shooter,self.i)
            flight=math.hypot(105*(rd-self.depth),34*(rw-width))/(18 if self.aerial else 24)
            advance=min(.98-rd,flight*(3+self.eff(self.shooter,'pace')/20)*self.anticipation(self.shooter)/105)
            if self.kind=='cutback_cross': advance=0
            self.movement_positions[self.i][self.shooter]=(pos,rw,rd+advance)
            self.movement_targets[self.i].pop(self.shooter,None)
            self.coordinated['delivery_runs']+=1
            if self.marker in opponents:
                mp,mw,md=self.position(self.marker,self.j,'defend')
                distance=math.hypot(105*(1-rd-advance-md),34*(-rw-mw))
                reach=min(1,flight*(3+self.eff(self.marker,'pace')/20)*self.anticipation(self.marker)/max(distance,.01))
                self.movement_positions[self.j][self.marker]=(mp,mw+(-rw-mw)*reach,md+(1-rd-advance-md)*reach)
                self.movement_targets[self.j].pop(self.marker,None)
        skill='aerial' if self.aerial else 'decision'
        duel=clamp(.5+(self.eff(self.shooter,skill)-self.eff(self.marker,skill))/140+(space(self.shooter)-3)/35,.12,.88)
        # Delivery pressure is separate from marking the receiver.
        x=self.ball_state.position[0]/105 if self.j==0 else 1-self.ball_state.position[0]/105
        y=(self.ball_state.position[1]-34)/34*(1 if self.j==0 else -1)
        dx=1-self.position(self.shooter,self.i,"attack")[2]-x
        dy=-self.attack_width(self.shooter,self.i)-y
        def cross_contact(k):
            px=self.defensive_depth(k,self.j)-x
            py=self.defensive_width(k,self.j)-y
            t=clamp((105**2*px*dx+34**2*py*dy)/(105**2*dx*dx+34**2*dy*dy+1e-9),0,1)
            distance=math.hypot(105*(px-t*dx),34*(py-t*dy))
            reach=math.exp(-max(0,distance-(2+self.eff(k,'pace')/15)*(1+self.press[self.j]))/(2+self.eff(k,'pace')/20))*(1-.65*t if self.aerial else 1)*(1-.25*t if self.kind in ('driven_cross','whipped_cross') else 1)
            return reach,t
        cross_origin=list(self.ball_state.position[:2])
        sign=1 if self.i==0 else -1
        rd=self.position(self.shooter,self.i,'attack')[2]; rw=self.attack_width(self.shooter,self.i)
        self.target=(105*(rd if self.i==0 else 1-rd),34+sign*34*rw)
        skill=(self.eff(self.creator,'passing')+self.eff(self.creator,'technique'))/200
        cross_launch=None; contact_shadow=None
        if self.shadow_contacts:
            # Copy the strike RNG: a blocked legacy delivery did not consume it.
            self.copied_rng=random.Random()
            self.copied_rng.setstate(self.cross_physics_rng.getstate())
            cross_launch=ball_logic.launch_delivery(cross_origin,self.target,self.kind,skill,self.pressure,self.copied_rng,self.i)
            contact_shadow=self.shadow_execution(cross_launch[0],self.creator,self.i,self.shooter,tuple(dict.fromkeys((self.shooter,self.marker))),action='cross',direct_goal=self.restart!='indirect_free_kick')
        blocker=max((k for k in self.defenders if k in self.line[self.j] and self.role(k)!='GK'),key=lambda k:cross_contact(k)[0]*(self.eff(k,'defend')+self.eff(k,'decision')),default=None)
        if self.restart is None and blocker is not None and self.defense_rng.random()<.35*cross_contact(blocker)[0]*(self.eff(blocker,'defend')+self.eff(blocker,'decision'))/150:
            self.coordinated['cross_stage_blocked']+=1
            self.delivery=self.record_pass(self.creator,self.shooter,self.kind,False,'cross'); self.intervention(blocker,'cross_blocks','delivery stopped')
            if contact_shadow is not None: self.delivery['contact_shadow']=contact_shadow
            t=cross_contact(blocker)[1]
            self.locate(self.j,x+t*dx,y+t*dy,action='shot_block')
            angle=math.atan2(34*dy,105*dx)+self.restart_rng.uniform(-math.pi*.75,math.pi*.75)
            # Under pressure near the byline, a defender can deliberately concede a corner.
            distance=self.restart_rng.uniform(3,35)
            corner_intent=x+t*dx<1/3 and self.defense_rng.random()<self.eff(blocker,'decision')/100
            if corner_intent:
                # Aim beyond the post at the whole-ball exit plane, not into our own goal.
                contact_x=105*(x+t*dx); contact_y=34*(y+t*dy)
                aim_y=math.copysign(max(abs(contact_y),6+self.restart_rng.uniform(0,5)),contact_y or y or 1)
                angle=math.atan2(aim_y-contact_y,-contact_x-ball_logic.BALL_RADIUS)
                distance=max(self.restart_rng.uniform(25,50),math.hypot(contact_x+ball_logic.BALL_RADIUS,aim_y-contact_y)+.2)
            self.origin=list(self.ball_state.position[:2])
            sign=1 if self.j==0 else -1
            self.ball_state,self.terminal=ball_logic.trace_clearance(self.origin,(sign*distance*math.cos(angle),sign*distance*math.sin(angle)),False)
            self.delivery['deflection']=dict(end_xyz=list(self.ball_state.position),terminal=self.terminal,intent='corner' if corner_intent else 'block')
            if self.physical_path(self.j,blocker,self.origin,self.terminal,'deflected cross','cross_deflection') is not None: return True
            self.transition=self.recover_deflection(); return True
        if cross_launch is not None: self.cross_physics_rng.setstate(self.copied_rng.getstate())
        self.ball_state,self.execution=ball_logic.trace_cross(cross_origin,self.target,self.kind,skill,self.pressure,self.cross_physics_rng,self.i,launch=cross_launch)
        if contact_shadow is not None: self.execution['contact_shadow']=contact_shadow
        self.terminal=self.execution['terminal']
        if self.terminal is not None and self.terminal.get('side') is not None:
            self.coordinated['cross_stage_inaccurate']+=1
            self.delivery=self.record_pass(self.creator,self.shooter,self.kind,False,'cross',cross_origin)
            self.delivery['physics']=self.execution
            self.delivery['end_xy']=list(self.ball_state.position[:2])
            self.physical_path(self.i,self.creator,cross_origin,self.terminal,'overhit cross','cross',self.restart!='indirect_free_kick')
            return True
        accurate=self.execution['reachable']
        self.complete=accurate and self.r.random()<=duel
        contested=accurate and self.aerial and self.aerial_rng.random()<clamp(.55+.35*self.coverage(self.marker,-self.zone,False,self.j)-.06*self.overload-space(self.shooter)/40,.25,.95)
        if contested:
            winner,self.event=self.aerial_duel(self.shooter,self.marker,'cross',clamp(.5+(self.aerial_skill(self.shooter)-self.aerial_skill(self.marker))/140,.12,.88))
            if winner is None:
                self.coordinated['cross_stage_interrupted']+=1
                return True
            self.complete=winner==self.shooter
        elif accurate and self.aerial:
            self.complete=self.aerial_rng.random()<.80
            self.coordinated['uncontested_aerial_deliveries']+=1
        self.coordinated['cross_stage_'+('completed' if self.complete else 'reception_failed' if accurate else 'inaccurate')]+=1
        self.delivery=self.record_pass(self.creator,self.shooter,self.kind,self.complete,'cross',cross_origin)
        self.delivery['physics']=self.execution
        if not self.complete:
            self.delivery['end_xy']=list(self.ball_state.position[:2])
            if accurate:
                if contested: self.aerial_losses[self.i]+=1
                if not self.clear_danger(self.marker,-self.zone,.7+max(0,self.overload)/3):
                    self.intervention(self.marker,'cross_recoveries','ball controlled'); self.transition=self.j; return True
                if self.next_restart is not None or self.clearance_recovery!=self.i: self.transition=self.clearance_recovery; return True
            # A clearance or deflection can fall to an attacker, without completing the cross.
            if self.pass_rng.random()>=clamp(.22+.025*self.overload,.08,.38): return True
            self.second_ball=True; self.cross=False; self.restart=None; self.delivery=None
            self.shooter=self.choose(self.attackers,[self.eff(k,'decision')*(2 if self.role(k) in ('ST','AM','CM') else 1) for k in self.attackers]); self.creator=self.shooter
            self.events.append([self.minute,'second_ball',self.sides[self.i],self.p(self.shooter)['name']])
        else:
            self.stats[self.creator]['crosses_completed']+=1
            self.stats[self.creator]['open_play_crosses_completed' if self.restart is None else 'set_piece_crosses_completed']+=1
