"""Crosses."""
import ball as ball_logic
import math
import random
from utils import clamp


class Crossing:
    def cross_ball(self):
        """A cross: its aim, flight, blocks and the contest for it. True if the attack ends here."""
        attack=self.attack
        depth=(self.ball_state.position[0] if self.attacking==0 else 105-self.ball_state.position[0])/105
        width=(self.ball_state.position[1]-34)/34*(1 if self.attacking==0 else -1)
        opponents=[k for k in attack.defenders if k in self.line[self.defending] and self.role(k)!='GK']
        def marking_distance(k,d):
            return math.hypot(105*(1-self.position(k,self.attacking,'attack')[2]-self.defensive_depth(d,self.defending)),34*(-self.attack_width(k,self.attacking)-self.defensive_width(d,self.defending)))
        def space(k):
            return min((marking_distance(k,d) for d in opponents),default=15)
        nearest=min((math.hypot(105*(1-depth-self.defensive_depth(d,self.defending)),34*(-width-self.defensive_width(d,self.defending))) for d in opponents),default=5)
        pressure=clamp((5-nearest)/3,0,1)
        if attack.set_piece is None:
            options=[k for k in attack.central if self.position(k,self.attacking,'attack')[2]>=.60]
            if options:
                attack.shooter=self.choose(options,[(1+space(k)/8)*(self.eff(k,'finish')+self.eff(k,'aerial'))*(1+self.eff(attack.creator,'decision')/100*space(k)/10) for k in options])
        attack.marker=min(opponents,key=lambda d:marking_distance(attack.shooter,d)/(1+self.eff(d,'decision')/100),default=attack.marker)
        target_depth=self.position(attack.shooter,self.attacking,'attack')[2]
        intelligence=(self.eff(attack.creator,'decision')/100+self.anticipation(attack.creator))/2
        kind=self.dice.passes.choices(['lofted_cross','driven_cross','early_cross','whipped_cross','ground_cross','cutback_cross'],[
            40*clamp(1+attack.aerial_edge/60,.4,1.6),
            20*(1+pressure),
            25*max(0,1-depth)*intelligence if attack.set_piece is None else 0,
            15*(1+pressure)*self.eff(attack.creator,'passing')/75,
            18*(1+space(attack.shooter)/10)*intelligence if attack.set_piece is None else 0,
            45*intelligence if attack.set_piece is None and depth>.82 and target_depth<depth-.04 else 0])[0]
        self.record.counts['cross_attempts']+=1
        self.record.counts['cross_pressure_sum']+=pressure
        self.stats[attack.creator]['crosses']+=1
        self.stats[attack.creator]['open_play_crosses' if attack.set_piece is None else 'set_piece_crosses']+=1
        attack.aerial=kind in ('lofted_cross','early_cross','whipped_cross')
        if attack.set_piece is None:
            self.meet_cross(attack, depth, kind, opponents, width)
        skill='aerial' if attack.aerial else 'decision'
        duel=clamp(.5+(self.eff(attack.shooter,skill)-self.eff(attack.marker,skill))/140+(space(attack.shooter)-3)/35,.12,.88)
        # Delivery pressure is separate from marking the receiver.
        x=self.ball_state.position[0]/105 if self.defending==0 else 1-self.ball_state.position[0]/105
        y=(self.ball_state.position[1]-34)/34*(1 if self.defending==0 else -1)
        dx=1-self.position(attack.shooter,self.attacking,"attack")[2]-x
        dy=-self.attack_width(attack.shooter,self.attacking)-y
        def cross_contact(k):
            px=self.defensive_depth(k,self.defending)-x
            py=self.defensive_width(k,self.defending)-y
            t=clamp((105**2*px*dx+34**2*py*dy)/(105**2*dx*dx+34**2*dy*dy+1e-9),0,1)
            distance=math.hypot(105*(px-t*dx),34*(py-t*dy))
            reach=math.exp(-max(0,distance-(2+self.eff(k,'pace')/15)*(1+self.press[self.defending]))/(2+self.eff(k,'pace')/20))*(1-.65*t if attack.aerial else 1)*(1-.25*t if kind in ('driven_cross','whipped_cross') else 1)
            return reach,t
        cross_origin=list(self.ball_state.position[:2])
        sign=1 if self.attacking==0 else -1
        rd=self.position(attack.shooter,self.attacking,'attack')[2]; rw=self.attack_width(attack.shooter,self.attacking)
        target=(105*(rd if self.attacking==0 else 1-rd),34+sign*34*rw)
        skill=(self.eff(attack.creator,'passing')+self.eff(attack.creator,'technique'))/200
        cross_launch=None; contact_shadow=None
        if self.shadow_contacts:
            # Copy the strike RNG: a blocked legacy delivery did not consume it.
            copied_rng=random.Random()
            copied_rng.setstate(self.dice.cross_physics.getstate())
            cross_launch=ball_logic.launch_delivery(cross_origin,target,kind,skill,pressure,copied_rng,self.attacking)
            contact_shadow=self.shadow_execution(cross_launch[0],attack.creator,self.attacking,attack.shooter,tuple(dict.fromkeys((attack.shooter,attack.marker))),action='cross',direct_goal=attack.set_piece!='indirect_free_kick',restart_kind=attack.set_piece if attack.set_piece in ('corner','indirect_free_kick') else None)
        blocker=max((k for k in attack.defenders if k in self.line[self.defending] and self.role(k)!='GK'),key=lambda k:cross_contact(k)[0]*(self.eff(k,'defend')+self.eff(k,'decision')),default=None)
        if attack.set_piece is None and blocker is not None and self.dice.defending.random()<.35*cross_contact(blocker)[0]*(self.eff(blocker,'defend')+self.eff(blocker,'decision'))/150:
            return self.block_cross(attack, blocker, contact_shadow, cross_contact, dx, dy, kind, x, y)
        if cross_launch is not None: self.dice.cross_physics.setstate(copied_rng.getstate())
        self.ball_state,execution=ball_logic.trace_cross(cross_origin,target,kind,skill,pressure,self.dice.cross_physics,self.attacking,launch=cross_launch)
        if contact_shadow is not None: execution['contact_shadow']=contact_shadow
        terminal=execution['terminal']
        if terminal is not None and terminal.get('side') is not None:
            self.record.counts['cross_stage_inaccurate']+=1
            attack.delivery=self.record_pass(attack.creator,attack.shooter,kind,False,'cross',cross_origin)
            attack.delivery['physics']=execution
            attack.delivery['end_xy']=list(self.ball_state.position[:2])
            self.physical_path(self.attacking,attack.creator,cross_origin,terminal,'overhit cross','cross',attack.set_piece!='indirect_free_kick',untouched_restart=attack.set_piece if attack.set_piece in ('corner','indirect_free_kick') else None)
            return True
        accurate=execution['reachable']
        complete=accurate and self.dice.match.random()<=duel
        contested=accurate and attack.aerial and self.dice.aerials.random()<clamp(.55+.35*self.coverage(attack.marker,-attack.zone,False,self.defending)-.06*attack.overload-space(attack.shooter)/40,.25,.95)
        if contested:
            winner,event=self.aerial_duel(attack.shooter,attack.marker,'cross',clamp(.5+(self.aerial_skill(attack.shooter)-self.aerial_skill(attack.marker))/140,.12,.88))
            if winner is None:
                self.record.counts['cross_stage_interrupted']+=1
                # The cross has already flown. Do not lose the attempt or
                # change the holder/restart when the aerial foul interrupts it.
                attack.delivery=self.record_pass(attack.creator,attack.shooter,kind,False,'cross',cross_origin,
                                                 physical_end=self.ball_state.position)
                attack.delivery.update(physics=execution,outcome='interrupted_by_foul')
                return True
            complete=winner==attack.shooter
        elif accurate and attack.aerial:
            complete=self.dice.aerials.random()<.80
            self.record.counts['uncontested_aerial_deliveries']+=1
        self.record.counts['cross_stage_'+('completed' if complete else 'reception_failed' if accurate else 'inaccurate')]+=1
        attack.delivery=self.record_pass(attack.creator,attack.shooter,kind,complete,'cross',cross_origin)
        attack.delivery['physics']=execution
        return self.end_cross(accurate, attack, complete, contested)

    def end_cross(self, accurate, attack, complete, contested):
        """A cross met, or cleared, recovered or dropping loose. True if the attack ends here."""
        if not complete:
            attack.delivery['end_xy']=list(self.ball_state.position[:2])
            if accurate:
                if contested: self.aerial_losses[self.attacking]+=1
                if not self.clear_danger(attack.marker,-attack.zone,.7+max(0,attack.overload)/3):
                    self.intervention(attack.marker,'cross_recoveries','ball controlled'); self.transition=self.defending; return True
                if self.next_restart is not None or self.clearance_recovery!=self.attacking: self.transition=self.clearance_recovery; return True
            # A clearance or deflection can fall to an attacker, without completing the cross.
            if self.dice.passes.random()>=clamp(.22+.025*attack.overload,.08,.38): return True
            attack.second_ball=True; attack.cross=False; attack.set_piece=None; attack.delivery=None
            attack.shooter=self.choose(attack.attackers,[self.eff(k,'decision')*(2 if self.role(k) in ('ST','AM','CM') else 1) for k in attack.attackers]); attack.creator=attack.shooter
            self.record.events.append([self.minute,'second_ball',self.sides[self.attacking],self.player(attack.shooter)['name']])
        else:
            self.stats[attack.creator]['crosses_completed']+=1
            self.stats[attack.creator]['open_play_crosses_completed' if attack.set_piece is None else 'set_piece_crosses_completed']+=1

    def block_cross(self, attack, blocker, contact_shadow, cross_contact, dx, dy, kind, x, y):
        """A defender gets in the way of the cross, sometimes to concede a corner on purpose. True: the attack ends."""
        self.record.counts['cross_stage_blocked']+=1
        attack.delivery=self.record_pass(attack.creator,attack.shooter,kind,False,'cross'); self.intervention(blocker,'cross_blocks','delivery stopped')
        if contact_shadow is not None: attack.delivery['contact_shadow']=contact_shadow
        t=cross_contact(blocker)[1]
        self.locate(self.defending,x+t*dx,y+t*dy,action='shot_block')
        angle=math.atan2(34*dy,105*dx)+self.dice.restarts.uniform(-math.pi*.75,math.pi*.75)
        # Under pressure near the byline, a defender can deliberately concede a corner.
        distance=self.dice.restarts.uniform(3,35)
        corner_intent=x+t*dx<1/3 and self.dice.defending.random()<self.eff(blocker,'decision')/100
        if corner_intent:
            # Aim beyond the post at the whole-ball exit plane, not into our own goal.
            contact_x=105*(x+t*dx); contact_y=34*(y+t*dy)
            aim_y=math.copysign(max(abs(contact_y),6+self.dice.restarts.uniform(0,5)),contact_y or y or 1)
            angle=math.atan2(aim_y-contact_y,-contact_x-ball_logic.BALL_RADIUS)
            distance=max(self.dice.restarts.uniform(25,50),math.hypot(contact_x+ball_logic.BALL_RADIUS,aim_y-contact_y)+.2)
        origin=list(self.ball_state.position[:2])
        sign=1 if self.defending==0 else -1
        self.ball_state,terminal=ball_logic.trace_clearance(origin,(sign*distance*math.cos(angle),sign*distance*math.sin(angle)),False)
        attack.delivery['deflection']=dict(end_xyz=list(self.ball_state.position),terminal=terminal,intent='corner' if corner_intent else 'block')
        if self.physical_path(self.defending,blocker,origin,terminal,'deflected cross','cross_deflection') is not None: return True
        self.transition=self.recover_deflection(); return True

    def meet_cross(self, attack, depth, kind, opponents, width):
        """Shooter and marker run to a reachable meeting point after the ball is kicked."""
        # Predict a reachable meeting point after the ball is kicked.
        pos,_,rd=self.position(attack.shooter,self.attacking,'attack'); rw=self.attack_width(attack.shooter,self.attacking)
        flight=math.hypot(105*(rd-depth),34*(rw-width))/(18 if attack.aerial else 24)
        advance=min(.98-rd,flight*(3+self.eff(attack.shooter,'pace')/20)*self.anticipation(attack.shooter)/105)
        if kind=='cutback_cross': advance=0
        self.movement_positions[self.attacking][attack.shooter]=(pos,rw,rd+advance)
        self.movement_targets[self.attacking].pop(attack.shooter,None)
        self.record.counts['delivery_runs']+=1
        if attack.marker in opponents:
            mp,mw,md=self.position(attack.marker,self.defending,'defend')
            distance=math.hypot(105*(1-rd-advance-md),34*(-rw-mw))
            reach=min(1,flight*(3+self.eff(attack.marker,'pace')/20)*self.anticipation(attack.marker)/max(distance,.01))
            self.movement_positions[self.defending][attack.marker]=(mp,mw+(-rw-mw)*reach,md+(1-rd-advance-md)*reach)
            self.movement_targets[self.defending].pop(attack.marker,None)
