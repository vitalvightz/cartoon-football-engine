"""Turning possession into a chance."""
import math
import random
from utils import clamp, mean
from .constants import DELIBERATE


class Chances:
    def read_chance(self):
        """Where the attack goes, who marks it, and who outnumbers whom there."""
        self.counterattack=self.transition==self.i; self.transition=None
        self.zone=self.detail.choices([-1,0,1],weights=[(3 if z==self.lane(self.creator) else 1)*(1+self.eff(self.creator,'decision')/100*(1-mean([self.coverage(d,-z,False,self.j) for d in self.defenders]))) for z in (-1,0,1)])[0]
        self.wide=self.zone!=0
        # Opponents face the opposite direction: attacking left meets defensive right.
        local=[self.coverage(k,-self.zone,False,self.j) for k in self.defenders]
        self.marker=self.choose(self.defenders,[self.pressure_reach(k,self.j)*self.eff(k,'decision')*self.eff(k,'defend')*(.5+.5*w) for k,w in zip(self.defenders,local)])
        self.support=sum(w*math.exp(-4*(self.defensive_depth(k,self.j)-.35)**2) for k,w in zip(self.defenders,local) if k!=self.marker)
        runners=sum(self.coverage(k,self.zone,True,self.i) for k in self.attackers if self.role(k) in ('ST','LW','RW','LM','RM','AM','CM'))
        self.overload=clamp(runners-self.support-1,-3,3)
        # Count players close enough to combine or challenge on the actual ball-side flank.
        if self.restart is None and abs(self.ball_state.position[1]-34)>=14:
            local_attack=1+sum(math.hypot(105*self.position(k,self.i,'attack')[2]-(self.ball_state.position[0] if self.i==0 else 105-self.ball_state.position[0]),34*self.attack_width(k,self.i)-(self.ball_state.position[1]-34)*(1 if self.i==0 else -1))<=15 for k in self.attackers if k!=self.creator and self.role(k)!='GK')
            local_defend=sum(math.hypot(105*self.defensive_depth(k,self.j)-(self.ball_state.position[0] if self.j==0 else 105-self.ball_state.position[0]),34*self.defensive_width(k,self.j)-(self.ball_state.position[1]-34)*(1 if self.j==0 else -1))<=15 for k in self.defenders if self.role(k)!='GK')
            self.overload=clamp(local_attack-local_defend,-3,3)
            self.coordinated['wide_overload' if self.overload>0 else 'wide_underload' if self.overload<0 else 'wide_even']+=1
        self.zone_name={-1:'left',0:'centre',1:'right'}[self.zone]
        self.zones[self.i][self.zone_name+'_attacks']+=1
        self.stats[self.marker]['defensive_contests']+=1
        self.stats[self.marker][self.zone_name+'_contests']+=1
        if self.restart is None and (self.overload>-.9 or self.counterattack):
            cover=[d for d in self.defenders if d!=self.marker and self.defensive_depth(d,self.j)<=.55]
            if cover:
                helper=max(cover,key=lambda d:self.coverage(d,-self.zone,False,self.j)*self.eff(d,'decision')*(.5+.5*self.pressure_reach(d,self.j)))
                if self.defense_rng.random()<.45*self.coverage(helper,-self.zone,False,self.j)*self.eff(helper,'decision')/100:
                    self.intervention(self.marker,'jockeying','attacker delayed')
                    self.intervention(helper,'covering_runs','space protected')
                    self.support+=.5; self.overload=max(-3,self.overload-.5)

    def stray_incidents(self):
        """Off-ball fouls, retaliation and injuries. True if play stops."""
        away=[d for d in self.defenders if d!=self.marker and self.role(d)!='GK']; free=[k for k in self.attackers if k!=self.creator and self.role(k)!='GK']
        if away and free and self.breach(self.discipline_rng.choice(away),self.discipline_rng.choice(free),self.i,self.j,.003,{'off-ball holding':1}): return True
        if self.tempted(self.marker,self.j,'off-ball retaliation',.0002):
            self.stats[self.marker]['misconduct']+=1
            self.dismiss(self.marker,self.j,self.discipline_rng.choices(['off-ball retaliation','punching','headbutting','spitting','biting','abusive language'],[8,4,2,1,.3,4])[0]); return True
        if self.r.random()<.005:
            k=self.choose(self.line[self.i],[.6+.04*self.p(k)['injury_proneness'] for k in self.line[self.i]]); q=self.p(k); q['injury']=self.r.randint(1,3); self.events.append([self.minute,'injury',self.sides[self.i],q['name']]); 
            if not self.substitute(self.i,k,True): self.line[self.i].remove(k)
            self.award('dropped_ball',self.i,'injury stoppage')
            return True

    def make_runs(self):
        """Runners attack the box and defenders go with them."""
        if self.restart is None and not self.pending and abs(self.ball_state.position[1]-34)>=7 and (self.ball_state.position[0] if self.i==0 else 105-self.ball_state.position[0])>=52.5:
            side=math.copysign(1,(self.ball_state.position[1]-34)*(1 if self.i==0 else -1))
            runners=[k for k in self.attackers if k!=self.creator and self.role(k) in ('ST','LW','RW','LM','RM','AM','CM')]
            used_runners=set(); tracked=set()
            for roles,tw,td in [(('ST',),side*.15,.94),(('LW','RW','LM','RM'),-side*.22,.93),(('AM','CM'),0,.87),(('CM','AM'),0,.79)]:
                self.options=[k for k in runners if k not in used_runners and self.role(k) in roles and (roles[0]!='LW' or self.attack_width(k,self.i)*side<0)]
                if not self.options: continue
                k=max(self.options,key=lambda k:self.position(k,self.i,'attack')[2]+self.eff(k,'decision')/200)
                pos,_,d=self.position(k,self.i,'attack'); width=self.attack_width(k,self.i)
                if d<.55 or self.move_rng.random()>self.anticipation(k): continue
                limit=max((self.ball_state.position[0] if self.i==0 else 105-self.ball_state.position[0])/105,1-sorted(self.defensive_depth(op,self.j) for op in self.line[self.j])[1]) if len(self.line[self.j])>=2 else .98
                tw=max((tw-.12,tw,tw+.12),key=lambda x:min((math.hypot(105*(1-td-self.defensive_depth(op,self.j)),34*(x+self.defensive_width(op,self.j))) for op in self.defenders if self.role(op)!='GK'),default=15)-10*abs(x-tw))
                td=min(td,limit-.005)
                distance=math.hypot(105*(td-d),34*(tw-width))
                fraction=min(1,(8+self.eff(k,'pace')/8)/max(distance,.01))
                self.movement_positions[self.i][k]=(pos,width+(tw-width)*fraction,d+(td-d)*fraction)
                self.movement_targets[self.i].pop(k,None)
                used_runners.add(k)
                self.coordinated['box_runs']+=1
                self.options=[op for op in self.defenders if self.role(op)!='GK' and op not in tracked and op!=self.marker]
                if self.options:
                    op=min(self.options,key=lambda op:math.hypot(105*(1-d-self.defensive_depth(op,self.j)),34*(width+self.defensive_width(op,self.j))))
                    if self.defense_rng.random()<self.anticipation(op):
                        op_pos,ow,od=self.position(op,self.j,'defend')
                        _,nw,nd=self.movement_positions[self.i][k]
                        self.movement_positions[self.j][op]=(op_pos,ow+(-nw-ow)*.5,od+(1-nd-od)*.5)
                        self.movement_targets[self.j].pop(op,None)
                        tracked.add(op)
                        self.coordinated['box_tracking']+=1

    def delivery_chance(self):
        targets=[k for k in self.attackers if k!=self.creator and self.role(k) in ('ST','LW','RW','LM','RM','AM','CM') and self.position(k,self.i,'attack')[2]>=.60]
        if not targets: return 0
        space=max(1-max((math.exp(-math.hypot(105*(1-self.defensive_depth(d,self.j)-self.position(k,self.i,'attack')[2]),34*(self.defensive_width(d,self.j)+self.attack_width(k,self.i)))/5) for d in self.defenders if self.role(d)!='GK'),default=0) for k in targets)
        # Stable simulated preferred foot; explicit player data overrides the default.
        foot=self.p(self.creator).get('foot', 'left' if random.Random(self.creator+':foot').random()<(.85 if self.p(self.creator)['pos']=='LB' else .65 if self.p(self.creator)['pos'] in ('LW','LM') else .15 if self.p(self.creator)['pos']=='RB' else .25) else 'right')
        natural=(foot=='right')==((self.ball_state.position[1]-34)*(1 if self.i==0 else -1)>0)
        bias=(1.35 if self.role(self.creator) in ('LB','RB') else 1.20) if natural else .85
        return clamp(bias*(.30+.38*self.direct[self.i]+.12*self.has(self.creator,'crosser'))*(1+self.anticipation(self.creator)*(self.aerial_edge/100+space-.35))*(1-.35*clamp(self.pressure_reach(self.marker,self.j),0,1)),.05,.80)

    def beat_marker(self):
        """Dribble past the marker or pass forward. True if the attack ends here."""
        dribble=not self.pending and not self.early_delivery and self.restart is None and self.r.random()<clamp(.18+.08*self.has(self.creator,'dribbler')+.05*self.has(self.creator,'flair')+.025*self.wide+.10*self.direct[self.i]*abs(self.attack_width(self.creator,self.i))*(1-clamp(self.pressure_reach(self.marker,self.j),0,1))-.02*max(0,self.support-2),.08,.42)
        if dribble:
            pace=self.eff(self.creator,'pace'); self.technique=(self.eff(self.creator,'passing')+self.eff(self.creator,'finish'))/2; power=self.eff(self.creator,'strength'); self.flair=self.has(self.creator,'flair')
            moves=['burst','knock_and_run','body_feint','stepover','shield_and_turn','nutmeg','roulette','drag_back','elastico','rainbow_flick']
            self.move=self.move_rng.choices(moves,[pace/4*(1+self.direct[self.i]),pace/6*(1+self.wide)*(1+self.direct[self.i]),self.technique/4,self.technique/7*(1+self.flair),0,2*(1+self.flair),1*(1+self.flair),5, .5*(1+self.flair),.08*(1+self.flair)])[0]
            skill=pace if self.move in ('burst','knock_and_run') else power if self.move=='shield_and_turn' else self.technique
            penalty={'nutmeg':.08,'roulette':.07,'elastico':.12,'rainbow_flick':.22,'stepover':.025}.get(self.move,0)
        else: skill=0; penalty=0
        attack=skill if dribble else self.eff(self.creator,'passing'); defense=self.eff(self.marker,'defend')+2*self.has(self.marker,'press')+(.18*(self.eff(self.marker,'strength')-self.eff(self.creator,'strength')) if dribble else 0)+2*self.has(self.marker,'blocker')
        success=clamp(.65+(attack-defense)/180+.01*self.has(self.creator,'adaptable')-.06*self.press[self.j]+.018*self.overload,.22,.90)
        if dribble:
            if self.counterattack and not self.in_box(self.j) and self.eff(self.creator,'pace')>self.eff(self.marker,'pace') and self.breach(self.marker,self.creator,self.i,self.j,DELIBERATE,{'holding':4,'shirt pull':4,'tactical trip':2,'deliberate handball':.2}): return True
            if self.move=='body_feint' and self.challenge_foul(self.marker,self.creator,'push',self.i,self.j,.04): return True
            self.tackle=self.tackle_type(self.marker,self.creator)
            success=clamp(success-penalty-(0 if self.tackle=='contain' else self.tackle_adjust(self.marker,self.creator,self.tackle)),.15,.90)
        if not self.pending and not self.early_delivery and not dribble:
            self.target=self.select_receiver(self.creator,[k for k in self.attackers if k!=self.creator],True) if len(self.attackers)>1 else self.creator
            self.kind=self.pass_type(self.creator,self.target,True)
            success=clamp(self.pass_probability(self.creator,self.target,self.kind)+.018*self.overload+.01*self.has(self.creator,'adaptable'),.35,.99)
        if not self.pending and not self.early_delivery:
            self.stats[self.creator]['attempts']+=1; self.stats[self.creator]['dribbles' if dribble else 'progressive_passes']+=1
            intercepted=self.read_pass(self.defenders,self.target,self.kind,self.creator) if not dribble and self.restart is None else None
            if intercepted is not None:
                self.record_pass(self.creator,self.target,self.kind,False,'progression'); self.transition=intercepted; return True
            physical=self.shadow_ground(self.creator,self.marker,self.tackle,self.move) if dribble else None
            self.complete=self.restart is not None or self.r.random()<=success
            if dribble:
                self.outcome='beaten defender' if self.complete else 'forced wide' if self.tackle=='contain' else self.move_rng.choice(['dispossessed','heavy touch','forced wide'])
                if self.tackle!='contain' and (self.outcome in ('dispossessed','loose ball retained') or self.outcome=='beaten defender') and self.challenge_foul(self.marker,self.creator,self.tackle,self.i,self.j): return True
                self.out=False
                if self.outcome=='dispossessed':
                    self.out,recover,winner=self.tackle_recovery(self.marker,self.creator,self.tackle)
                    self.outcome='dispossessed' if recover else 'loose ball retained'
                self.ground_duel(self.marker,self.creator,self.tackle,{'beaten defender':'missed','dispossessed':'won','heavy touch':'miscontrol','forced wide':'contained','loose ball retained':'lost'}[self.outcome],physical)
                self.dribble_events.append(dict(minute=self.minute,player=self.creator,defender=self.marker,technique=self.move,completed=self.complete,zone=self.zone,outcome=self.outcome))
                if physical is not None: self.dribble_events[-1]['contact_shadow']=physical
                self.stats[self.creator]['dribble_'+self.move]+=1
            if dribble and self.out: return True
            if not dribble: self.record_pass(self.creator,self.target,self.kind,self.complete,'progression')
            if not self.complete:
                if dribble and self.outcome in ('forced wide','loose ball retained'): self.transition=self.i; return True
                if not dribble:
                    self.transition=self.intercept(self.defenders,-self.lane(self.target),self.target,self.kind); return True
                self.transition=self.clearance_recovery if self.outcome=='dispossessed' and self.clear_danger(self.marker,-self.zone,.45+max(0,self.overload)/3) else self.j; return True
            self.stats[self.creator]['completed']+=1; self.stats[self.creator]['dribbles_completed' if dribble else 'progressive_passes_completed']+=1
            if not dribble and self.restart is None: self.creator=self.target

    def make_through_run(self):
        """A run in behind before the final ball. True if the attack ends here."""
        eligible=[k for k in self.attackers if k!=self.creator and self.role(k) in ('ST','LW','RW','LM','RM','AM','CM','LB','RB')]
        if eligible and self.move_rng.random()<.45:
            runner=self.move_rng.choices(eligible,[self.coverage(k,self.zone,True,self.i)*(.5+self.eff(k,'decision')/100)*(1+self.width_preference[self.i]*(self.wide and self.lane(k)==self.lane(self.creator) and self.lane(k)!=0)) for k in eligible])[0]
            run=self.move_rng.choices(['blindside','overlap','support','decoy','underlap','in_behind','drop_deep'],[3,3*(1+self.width_preference[self.i]+max(0,self.overload)) if self.wide and self.lane(runner)==self.lane(self.creator) and self.lane(runner)!=0 else 0,4,2,2 if self.wide else 0,3*(1+self.press[self.j]+self.counterattack),2])[0]
            self.movement_events.append(dict(minute=self.minute,player=runner,carrier=self.creator,technique=run,zone=self.zone))
            self.stats[runner]['run_'+run]+=1
            pos,w,d=self.position(runner,self.i,'attack'); w=self.attack_width(runner,self.i)
            bx=(self.ball_state.position[0] if self.i==0 else 105-self.ball_state.position[0])/105; by=(self.ball_state.position[1]-34)/34*(1 if self.i==0 else -1)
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
            if run in ('blindside','in_behind','overlap','underlap') and len(self.line[self.j])>=2:
                limit=max(.5,bx,1-sorted(self.defensive_depth(k,self.j) for k in self.line[self.j])[1])
                if td>limit and self.move_rng.random()<self.eff(runner,'decision')/100:
                    td=min(td,limit-.01)
            shift(runner,self.i,'attack',tw,td)
            rw=self.attack_width(runner,self.i); rd=self.position(runner,self.i,'attack')[2]
            available=[k for k in self.defenders if k!=self.marker and k in self.line[self.j]]
            if available:
                tracker=min(available,key=lambda k:math.hypot(105*(self.defensive_depth(k,self.j)-(1-rd)),34*(self.defensive_width(k,self.j)+rw))/(.5+self.eff(k,'decision')/100))
                if self.defense_rng.random()<self.eff(tracker,'decision')/100:
                    shift(tracker,self.j,'defend',-rw,1-rd-.025)
                    self.intervention(tracker,'tracking_runs','runner tracked')
                else:
                    shift(tracker,self.j,'defend',-by*.55,clamp(1-bx-.06,.05,.8))
                    self.intervention(tracker,'covering_runs','space covered')
            self.movement_events[-1]['end_position']=[rd,rw]
            if run=='overlap' and runner is not None and not self.early_delivery and self.lane(runner)==self.lane(self.creator) and self.lane(runner)!=0:
                intercepted=self.read_pass(self.defenders,runner,'forward',self.creator)
                self.complete=intercepted is None and self.pass_rng.random()<self.pass_probability(self.creator,runner,'forward')
                self.record_pass(self.creator,runner,'forward',self.complete,'progression')
                if not self.complete:
                    self.transition=intercepted if intercepted is not None else self.j; return True
                self.locate(self.i,self.position(runner,self.i,"attack")[2],self.attack_width(runner,self.i),action='runner_reception')
                self.pass_events[-1]['end_xy']=list(self.ball_state.position[:2])
                self.creator=runner
                self.early_delivery=abs(self.ball_state.position[1]-34)>=7 and (self.ball_state.position[0] if self.i==0 else 105-self.ball_state.position[0])>=52.5 and self.r.random()<self.delivery_chance()

    def pick_shooter(self):
        """Who the attack is trying to find."""
        self.cross=self.early_delivery; candidates=self.attackers
        self.shooter=self.choose(candidates,[(3 if self.role(k)=='ST' else 1.6 if self.role(k) in ('LW','RW','AM') else .35 if self.role(k) in ('CB','LB','RB') else .8)*(self.eff(k,'aerial')/65 if self.cross else self.eff(k,'finish')/65)*(1.15 if self.cross and self.has(k,'aerial') else 1)*self.coverage(k,self.zone,True,self.i) for k in candidates])
        if self.cross and self.restart is None:
            self.central=[k for k in candidates if k!=self.creator and abs(self.attack_width(k,self.i))<.6]
            if self.central and self.shooter not in self.central: self.shooter=max(self.central,key=lambda k:self.eff(k,"aerial")*self.coverage(k,0,True,self.i))
            if not self.central: self.cross=False
        if self.restart in ("penalty","direct_free_kick"): self.shooter=self.creator
        self.delivery=None; self.second_ball=False
        if self.pending: self.shooter=self.creator; self.cross=False; self.second_ball=True; self.coordinated["rebound_chances" if self.pending[2]=="goalkeeper rebound" else "clearance_chances"]+=1

    def final_pass(self):
        """The last pass to the shooter. True if it fails."""
        self.kind=self.pass_type(self.creator,self.shooter,True)
        if self.offside(self.shooter,self.creator,self.kind):
            self.record_pass(self.creator,self.shooter,self.kind,False,'chance_creation'); self.transition=self.j; self.award('indirect_free_kick',self.j,'offside'); return True
        self.long_shadow=self.long_pass_shadow(self.creator,self.shooter,self.kind,self.press[self.j])
        intercepted=self.read_pass(self.defenders,self.shooter,self.kind,self.creator) if self.restart is None else None
        if intercepted is not None:
            self.record_pass(self.creator,self.shooter,self.kind,False,'chance_creation'); self.transition=intercepted
            if self.long_shadow is not None: self.pass_events[-1]['contact_shadow']=self.long_shadow
            return True
        self.complete=self.pass_rng.random()<self.pass_probability(self.creator,self.shooter,self.kind)
        self.delivery=self.record_pass(self.creator,self.shooter,self.kind,self.complete,'chance_creation')
        if self.long_shadow is not None: self.delivery['contact_shadow']=self.long_shadow
        if not self.complete:
            # A deflected final pass can return to the ball carrier.
            if self.pass_rng.random()>=.22:
                self.transition=self.clearance_recovery if self.clear_danger(self.marker,-self.zone,.8+max(0,self.overload)/3,contact=True) else self.j; return True
            self.shooter=self.creator; self.delivery=None; self.second_ball=True
