"""Turning possession into a chance."""
import discipline
import math
import random
from utils import clamp, mean
from .constants import DELIBERATE


class Chances:
    def read_chance(self):
        """Where the attack goes, who marks it, and who outnumbers whom there."""
        attack=self.attack
        attack.counterattack=self.transition==self.attacking; self.transition=None
        attack.zone=self.dice.detail.choices([-1,0,1],weights=[(3 if z==self.lane(attack.creator) else 1)*(1+self.eff(attack.creator,'decision')/100*(1-mean([self.coverage(d,-z,False,self.defending) for d in attack.defenders]))) for z in (-1,0,1)])[0]
        attack.wide=attack.zone!=0
        # Opponents face the opposite direction: attacking left meets defensive right.
        local=[self.coverage(k,-attack.zone,False,self.defending) for k in attack.defenders]
        attack.marker=self.choose(attack.defenders,[self.pressure_reach(k,self.defending)*self.eff(k,'decision')*self.eff(k,'defend')*(.5+.5*w) for k,w in zip(attack.defenders,local)])
        attack.support=sum(w*math.exp(-4*(self.defensive_depth(k,self.defending)-.35)**2) for k,w in zip(attack.defenders,local) if k!=attack.marker)
        runners=sum(self.coverage(k,attack.zone,True,self.attacking) for k in attack.attackers if self.role(k) in ('ST','LW','RW','LM','RM','AM','CM'))
        attack.overload=clamp(runners-attack.support-1,-3,3)
        # Count players close enough to combine or challenge on the actual ball-side flank.
        if attack.set_piece is None and abs(self.ball_state.position[1]-34)>=14:
            local_attack=1+sum(math.hypot(105*self.position(k,self.attacking,'attack')[2]-(self.ball_state.position[0] if self.attacking==0 else 105-self.ball_state.position[0]),34*self.attack_width(k,self.attacking)-(self.ball_state.position[1]-34)*(1 if self.attacking==0 else -1))<=15 for k in attack.attackers if k!=attack.creator and self.role(k)!='GK')
            local_defend=sum(math.hypot(105*self.defensive_depth(k,self.defending)-(self.ball_state.position[0] if self.defending==0 else 105-self.ball_state.position[0]),34*self.defensive_width(k,self.defending)-(self.ball_state.position[1]-34)*(1 if self.defending==0 else -1))<=15 for k in attack.defenders if self.role(k)!='GK')
            attack.overload=clamp(local_attack-local_defend,-3,3)
            self.record.counts['wide_overload' if attack.overload>0 else 'wide_underload' if attack.overload<0 else 'wide_even']+=1
        attack.zone_name={-1:'left',0:'centre',1:'right'}[attack.zone]
        self.record.zones[self.attacking][attack.zone_name+'_attacks']+=1
        self.stats[attack.marker]['defensive_contests']+=1
        self.stats[attack.marker][attack.zone_name+'_contests']+=1
        if attack.set_piece is None and (attack.overload>-.9 or attack.counterattack):
            cover=[d for d in attack.defenders if d!=attack.marker and self.defensive_depth(d,self.defending)<=.55]
            if cover:
                helper=max(cover,key=lambda d:self.coverage(d,-attack.zone,False,self.defending)*self.eff(d,'decision')*(.5+.5*self.pressure_reach(d,self.defending)))
                if self.dice.defending.random()<.45*self.coverage(helper,-attack.zone,False,self.defending)*self.eff(helper,'decision')/100:
                    self.intervention(attack.marker,'jockeying','attacker delayed')
                    self.intervention(helper,'covering_runs','space protected')
                    attack.support+=.5; attack.overload=max(-3,attack.overload-.5)

    def try_simulation(self):
        """The creator may dive for a free kick. True if play stops for it."""
        attack=self.attack
        if self.tempted(attack.creator,self.attacking,'simulation',.003):
            self.stats[attack.creator]['dives']+=1
            if discipline.sees('simulation',self.referee,self.dice.discipline.random()):
                self.misconduct(attack.creator,self.attacking,'diving to win a free kick'); self.transition=self.defending; return True
            if self.dice.discipline.random()<.3:
                # Taken in, he gives what he thinks he saw; otherwise play goes on.
                self.stats[attack.creator]['dives_rewarded']+=1
                self.award('penalty' if self.in_box(self.defending) else 'free_kick',self.attacking,'simulation'); return True

    def stray_incidents(self):
        """Off-ball fouls, retaliation and injuries. True if play stops."""
        attack=self.attack
        away=[d for d in attack.defenders if d!=attack.marker and self.role(d)!='GK']; free=[k for k in attack.attackers if k!=attack.creator and self.role(k)!='GK']
        if away and free and self.breach(self.dice.discipline.choice(away),self.dice.discipline.choice(free),self.attacking,self.defending,.003,{'off-ball holding':1}): return True
        if self.tempted(attack.marker,self.defending,'off-ball retaliation',.0002):
            self.stats[attack.marker]['misconduct']+=1
            self.dismiss(attack.marker,self.defending,self.dice.discipline.choices(['off-ball retaliation','punching','headbutting','spitting','biting','abusive language'],[8,4,2,1,.3,4])[0]); return True
        if self.dice.match.random()<.005:
            k=self.choose(self.line[self.attacking],[.6+.04*self.player(k)['injury_proneness'] for k in self.line[self.attacking]]); q=self.player(k); q['injury']=self.dice.match.randint(1,3); self.record.events.append([self.minute,'injury',self.sides[self.attacking],q['name']]); 
            if not self.substitute(self.attacking,k,True): self.line[self.attacking].remove(k)
            self.award('dropped_ball',self.attacking,'injury stoppage')
            return True

    def make_runs(self):
        """Runners attack the box and defenders go with them."""
        attack=self.attack
        if attack.set_piece is None and not attack.rebound and abs(self.ball_state.position[1]-34)>=7 and (self.ball_state.position[0] if self.attacking==0 else 105-self.ball_state.position[0])>=52.5:
            side=math.copysign(1,(self.ball_state.position[1]-34)*(1 if self.attacking==0 else -1))
            runners=[k for k in attack.attackers if k!=attack.creator and self.role(k) in ('ST','LW','RW','LM','RM','AM','CM')]
            used_runners=set(); tracked=set()
            for roles,tw,td in [(('ST',),side*.15,.94),(('LW','RW','LM','RM'),-side*.22,.93),(('AM','CM'),0,.87),(('CM','AM'),0,.79)]:
                options=[k for k in runners if k not in used_runners and self.role(k) in roles and (roles[0]!='LW' or self.attack_width(k,self.attacking)*side<0)]
                if not options: continue
                k=max(options,key=lambda k:self.position(k,self.attacking,'attack')[2]+self.eff(k,'decision')/200)
                pos,_,d=self.position(k,self.attacking,'attack'); width=self.attack_width(k,self.attacking)
                if d<.55 or self.dice.moves.random()>self.anticipation(k): continue
                limit=max((self.ball_state.position[0] if self.attacking==0 else 105-self.ball_state.position[0])/105,1-sorted(self.defensive_depth(op,self.defending) for op in self.line[self.defending])[1]) if len(self.line[self.defending])>=2 else .98
                tw=max((tw-.12,tw,tw+.12),key=lambda x:min((math.hypot(105*(1-td-self.defensive_depth(op,self.defending)),34*(x+self.defensive_width(op,self.defending))) for op in attack.defenders if self.role(op)!='GK'),default=15)-10*abs(x-tw))
                td=min(td,limit-.005)
                distance=math.hypot(105*(td-d),34*(tw-width))
                fraction=min(1,(8+self.eff(k,'pace')/8)/max(distance,.01))
                self.movement_positions[self.attacking][k]=(pos,width+(tw-width)*fraction,d+(td-d)*fraction)
                self.movement_targets[self.attacking].pop(k,None)
                used_runners.add(k)
                self.record.counts['box_runs']+=1
                options=[op for op in attack.defenders if self.role(op)!='GK' and op not in tracked and op!=attack.marker]
                if options:
                    op=min(options,key=lambda op:math.hypot(105*(1-d-self.defensive_depth(op,self.defending)),34*(width+self.defensive_width(op,self.defending))))
                    if self.dice.defending.random()<self.anticipation(op):
                        op_pos,ow,od=self.position(op,self.defending,'defend')
                        _,nw,nd=self.movement_positions[self.attacking][k]
                        self.movement_positions[self.defending][op]=(op_pos,ow+(-nw-ow)*.5,od+(1-nd-od)*.5)
                        self.movement_targets[self.defending].pop(op,None)
                        tracked.add(op)
                        self.record.counts['box_tracking']+=1

    def delivery_chance(self):
        attack=self.attack
        targets=[k for k in attack.attackers if k!=attack.creator and self.role(k) in ('ST','LW','RW','LM','RM','AM','CM') and self.position(k,self.attacking,'attack')[2]>=.60]
        if not targets: return 0
        space=max(1-max((math.exp(-math.hypot(105*(1-self.defensive_depth(d,self.defending)-self.position(k,self.attacking,'attack')[2]),34*(self.defensive_width(d,self.defending)+self.attack_width(k,self.attacking)))/5) for d in attack.defenders if self.role(d)!='GK'),default=0) for k in targets)
        # Stable simulated preferred foot; explicit player data overrides the default.
        foot=self.player(attack.creator).get('foot', 'left' if random.Random(attack.creator+':foot').random()<(.85 if self.player(attack.creator)['pos']=='LB' else .65 if self.player(attack.creator)['pos'] in ('LW','LM') else .15 if self.player(attack.creator)['pos']=='RB' else .25) else 'right')
        natural=(foot=='right')==((self.ball_state.position[1]-34)*(1 if self.attacking==0 else -1)>0)
        bias=(1.35 if self.role(attack.creator) in ('LB','RB') else 1.20) if natural else .85
        return clamp(bias*(.30+.38*self.direct[self.attacking]+.12*self.has(attack.creator,'crosser'))*(1+self.anticipation(attack.creator)*(attack.aerial_edge/100+space-.35))*(1-.35*clamp(self.pressure_reach(attack.marker,self.defending),0,1)),.05,.80)

    def beat_marker(self):
        """Dribble past the marker or pass forward. True if the attack ends here."""
        attack=self.attack
        dribble=not attack.rebound and not attack.early_delivery and attack.set_piece is None and self.dice.match.random()<clamp(.18+.08*self.has(attack.creator,'dribbler')+.05*self.has(attack.creator,'flair')+.025*attack.wide+.10*self.direct[self.attacking]*abs(self.attack_width(attack.creator,self.attacking))*(1-clamp(self.pressure_reach(attack.marker,self.defending),0,1))-.02*max(0,attack.support-2),.08,.42)
        if dribble:
            pace=self.eff(attack.creator,'pace'); technique=(self.eff(attack.creator,'passing')+self.eff(attack.creator,'finish'))/2; power=self.eff(attack.creator,'strength'); self.flair=self.has(attack.creator,'flair')
            moves=['burst','knock_and_run','body_feint','stepover','shield_and_turn','nutmeg','roulette','drag_back','elastico','rainbow_flick']
            move=self.dice.moves.choices(moves,[pace/4*(1+self.direct[self.attacking]),pace/6*(1+attack.wide)*(1+self.direct[self.attacking]),technique/4,technique/7*(1+self.flair),0,2*(1+self.flair),1*(1+self.flair),5, .5*(1+self.flair),.08*(1+self.flair)])[0]
            skill=pace if move in ('burst','knock_and_run') else power if move=='shield_and_turn' else technique
            penalty={'nutmeg':.08,'roulette':.07,'elastico':.12,'rainbow_flick':.22,'stepover':.025}.get(move,0)
        else: skill=0; penalty=0
        attacking=skill if dribble else self.eff(attack.creator,'passing'); defense=self.eff(attack.marker,'defend')+2*self.has(attack.marker,'press')+(.18*(self.eff(attack.marker,'strength')-self.eff(attack.creator,'strength')) if dribble else 0)+2*self.has(attack.marker,'blocker')
        success=clamp(.65+(attacking-defense)/180+.01*self.has(attack.creator,'adaptable')-.06*self.press[self.defending]+.018*attack.overload,.22,.90)
        if dribble:
            if attack.counterattack and not self.in_box(self.defending) and self.eff(attack.creator,'pace')>self.eff(attack.marker,'pace') and self.breach(attack.marker,attack.creator,self.attacking,self.defending,DELIBERATE,{'holding':4,'shirt pull':4,'tactical trip':2,'deliberate handball':.2}): return True
            if move=='body_feint' and self.challenge_foul(attack.marker,attack.creator,'push',self.attacking,self.defending,.04): return True
            tackle=self.tackle_type(attack.marker,attack.creator)
            success=clamp(success-penalty-(0 if tackle=='contain' else self.tackle_adjust(attack.marker,attack.creator,tackle)),.15,.90)
        if not attack.rebound and not attack.early_delivery and not dribble:
            target=self.select_receiver(attack.creator,[k for k in attack.attackers if k!=attack.creator],True) if len(attack.attackers)>1 else attack.creator
            kind=self.pass_type(attack.creator,target,True)
            success=clamp(self.pass_probability(attack.creator,target,kind)+.018*attack.overload+.01*self.has(attack.creator,'adaptable'),.35,.99)
        if not attack.rebound and not attack.early_delivery:
            self.stats[attack.creator]['attempts']+=1
            if not dribble: self.stats[attack.creator]['progressive_passes']+=1
            intercepted=self.read_pass(attack.defenders,target,kind,attack.creator) if not dribble and attack.set_piece is None else None
            if intercepted is not None:
                self.record_pass(attack.creator,target,kind,False,'progression'); self.transition=intercepted; return True
            physical=self.shadow_ground(attack.creator,attack.marker,tackle,move) if dribble else None
            complete=attack.set_piece is not None or self.dice.match.random()<=success
            if dribble:
                start_xy=list(self.ball_state.position[:2])
                outcome='beaten defender' if complete else 'forced wide' if tackle=='contain' else self.dice.moves.choice(['dispossessed','heavy touch','forced wide'])
                if tackle!='contain' and (outcome in ('dispossessed','loose ball retained') or outcome=='beaten defender') and self.challenge_foul(attack.marker,attack.creator,tackle,self.attacking,self.defending): return True
                out=False
                if outcome=='dispossessed':
                    out,recover,winner=self.tackle_recovery(attack.marker,attack.creator,tackle)
                    outcome='dispossessed' if recover else 'loose ball retained'
                self.ground_duel(attack.marker,attack.creator,tackle,{'beaten defender':'missed','dispossessed':'won','heavy touch':'miscontrol','forced wide':'contained','loose ball retained':'lost'}[outcome],physical,recovery_player=winner if outcome in ('dispossessed','loose ball retained') else None)
                self.record.dribbles.append(dict(time_s=self.clock,action_order=len(self.record.passes)+len(self.record.dribbles)+len(self.record.shots),minute=self.minute,player=attack.creator,defender=attack.marker,technique=move,completed=complete,zone=attack.zone,outcome=outcome,start_xy=start_xy,end_xy=list(self.ball_state.position[:2]),team=self.sides[self.attacking]))
                if physical is not None: self.record.dribbles[-1]['contact_shadow']=physical
                self.stats[attack.creator]['dribbles']+=1; self.stats[attack.creator]['dribble_'+move]+=1
            if dribble and out: return True
            if not dribble: self.record_pass(attack.creator,target,kind,complete,'progression')
            if not complete:
                if dribble and outcome in ('forced wide','loose ball retained'): self.transition=self.attacking; return True
                if not dribble:
                    self.transition=self.intercept(attack.defenders,-self.lane(target),target,kind); return True
                self.transition=self.clearance_recovery if outcome=='dispossessed' and self.clear_danger(attack.marker,-attack.zone,.45+max(0,attack.overload)/3) else self.defending; return True
            self.stats[attack.creator]['completed']+=1; self.stats[attack.creator]['dribbles_completed' if dribble else 'progressive_passes_completed']+=1
            if not dribble and attack.set_piece is None: attack.creator=target

    def make_through_run(self):
        """A run in behind before the final ball. True if the attack ends here."""
        attack=self.attack
        eligible=[k for k in attack.attackers if k!=attack.creator and self.role(k) in ('ST','LW','RW','LM','RM','AM','CM','LB','RB')]
        if eligible and self.dice.moves.random()<.45:
            runner=self.dice.moves.choices(eligible,[self.coverage(k,attack.zone,True,self.attacking)*(.5+self.eff(k,'decision')/100)*(1+self.width_preference[self.attacking]*(attack.wide and self.lane(k)==self.lane(attack.creator) and self.lane(k)!=0)) for k in eligible])[0]
            run=self.dice.moves.choices(['blindside','overlap','support','decoy','underlap','in_behind','drop_deep'],[3,3*(1+self.width_preference[self.attacking]+max(0,attack.overload)) if attack.wide and self.lane(runner)==self.lane(attack.creator) and self.lane(runner)!=0 else 0,4,2,2 if attack.wide else 0,3*(1+self.press[self.defending]+attack.counterattack),2])[0]
            self.record.runs.append(dict(minute=self.minute,player=runner,carrier=attack.creator,technique=run,zone=attack.zone))
            self.stats[runner]['run_'+run]+=1
            pos,w,d=self.position(runner,self.attacking,'attack'); w=self.attack_width(runner,self.attacking)
            bx=(self.ball_state.position[0] if self.attacking==0 else 105-self.ball_state.position[0])/105; by=(self.ball_state.position[1]-34)/34*(1 if self.attacking==0 else -1)
            side=1 if by>=0 else -1
            targets={'overlap':(side*.94,max(d,bx)+.10),'underlap':(by*.45,max(d,bx)+.08),'blindside':(w*.65,d+.10),'in_behind':(w,d+.15),'drop_deep':(w,d-.12),'support':(by,bx-.06),'decoy':(-side*.85,d+.08)}
            def shift(k,team,phase,tw,td):
                pos,w,d=self.position(k,team,phase)
                w=self.attack_width(k,team) if phase=='attack' else self.defensive_width(k,team)
                d=self.defensive_depth(k,team) if phase=='defend' else d
                distance=math.hypot(34*(tw-w),105*(td-d))
                fraction=min(1,(4+self.eff(k,'pace')/8)*(.6+self.eff(k,'decision')/200)/max(distance,.01))
                self.movement_positions[team][k]=(pos,clamp(w+(tw-w)*fraction,-.98,.98),clamp(d+(td-d)*fraction,.02,.98))
                self.movement_targets[team].pop(k,None)
            tw,td=targets[run]
            if run in ('blindside','in_behind','overlap','underlap') and len(self.line[self.defending])>=2:
                limit=max(.5,bx,1-sorted(self.defensive_depth(k,self.defending) for k in self.line[self.defending])[1])
                if td>limit and self.dice.moves.random()<self.eff(runner,'decision')/100:
                    td=min(td,limit-.01)
            shift(runner,self.attacking,'attack',tw,td)
            rw=self.attack_width(runner,self.attacking); rd=self.position(runner,self.attacking,'attack')[2]
            available=[k for k in attack.defenders if k!=attack.marker and k in self.line[self.defending]]
            if available:
                tracker=min(available,key=lambda k:math.hypot(105*(self.defensive_depth(k,self.defending)-(1-rd)),34*(self.defensive_width(k,self.defending)+rw))/(.5+self.eff(k,'decision')/100))
                if self.dice.defending.random()<self.eff(tracker,'decision')/100:
                    shift(tracker,self.defending,'defend',-rw,1-rd-.025)
                    self.intervention(tracker,'tracking_runs','runner tracked')
                else:
                    shift(tracker,self.defending,'defend',-by*.55,clamp(1-bx-.06,.05,.8))
                    self.intervention(tracker,'covering_runs','space covered')
            self.record.runs[-1]['end_position']=[rd,rw]
            if run=='overlap' and runner is not None and not attack.early_delivery and self.lane(runner)==self.lane(attack.creator) and self.lane(runner)!=0:
                intercepted=self.read_pass(attack.defenders,runner,'forward',attack.creator)
                complete=intercepted is None and self.dice.passes.random()<self.pass_probability(attack.creator,runner,'forward')
                self.record_pass(attack.creator,runner,'forward',complete,'progression')
                if not complete:
                    self.transition=intercepted if intercepted is not None else self.defending; return True
                self.locate(self.attacking,self.position(runner,self.attacking,"attack")[2],self.attack_width(runner,self.attacking),action='runner_reception')
                self.record.passes[-1]['end_xy']=list(self.ball_state.position[:2])
                attack.creator=runner
                attack.early_delivery=abs(self.ball_state.position[1]-34)>=7 and (self.ball_state.position[0] if self.attacking==0 else 105-self.ball_state.position[0])>=52.5 and self.dice.match.random()<self.delivery_chance()

    def pick_shooter(self):
        """Who the attack is trying to find."""
        attack=self.attack
        attack.cross=attack.early_delivery; candidates=attack.attackers
        attack.shooter=self.choose(candidates,[(3 if self.role(k)=='ST' else 1.6 if self.role(k) in ('LW','RW','AM') else .35 if self.role(k) in ('CB','LB','RB') else .8)*(self.eff(k,'aerial')/65 if attack.cross else self.eff(k,'finish')/65)*(1.15 if attack.cross and self.has(k,'aerial') else 1)*self.coverage(k,attack.zone,True,self.attacking) for k in candidates])
        if attack.cross and attack.set_piece is None:
            attack.central=[k for k in candidates if k!=attack.creator and abs(self.attack_width(k,self.attacking))<.6]
            if attack.central and attack.shooter not in attack.central: attack.shooter=max(attack.central,key=lambda k:self.eff(k,"aerial")*self.coverage(k,0,True,self.attacking))
            if not attack.central: attack.cross=False
        if attack.set_piece in ("penalty","direct_free_kick"): attack.shooter=attack.creator
        attack.delivery=None; attack.second_ball=False
        if attack.rebound: attack.shooter=attack.creator; attack.cross=False; attack.second_ball=True; self.record.counts["rebound_chances" if attack.rebound[2]=="goalkeeper rebound" else "clearance_chances"]+=1

    def final_pass(self):
        """The last pass to the shooter. True if it fails."""
        attack=self.attack
        kind=self.pass_type(attack.creator,attack.shooter,True)
        if self.offside(attack.shooter,attack.creator,kind):
            self.record_pass(attack.creator,attack.shooter,kind,False,'chance_creation').update(outcome='offside',offside_player_id=attack.shooter); self.transition=self.defending; self.award('indirect_free_kick',self.defending,'offside'); return True
        long_shadow=self.long_pass_shadow(attack.creator,attack.shooter,kind,self.press[self.defending])
        intercepted=self.read_pass(attack.defenders,attack.shooter,kind,attack.creator) if attack.set_piece is None else None
        if intercepted is not None:
            self.record_pass(attack.creator,attack.shooter,kind,False,'chance_creation'); self.transition=intercepted
            if long_shadow is not None: self.record.passes[-1]['contact_shadow']=long_shadow
            return True
        complete=self.dice.passes.random()<self.pass_probability(attack.creator,attack.shooter,kind)
        attack.delivery=self.record_pass(attack.creator,attack.shooter,kind,complete,'chance_creation')
        if long_shadow is not None: attack.delivery['contact_shadow']=long_shadow
        if not complete:
            # A deflected final pass can return to the ball carrier.
            if self.dice.passes.random()>=.22:
                self.transition=self.clearance_recovery if self.clear_danger(attack.marker,-attack.zone,.8+max(0,attack.overload)/3,contact=True) else self.defending; return True
            attack.shooter=attack.creator; attack.delivery=None; attack.second_ball=True
