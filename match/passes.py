"""Choosing, recording, reading and cutting out passes."""
import ball as ball_logic
import defending
import math
import passing
from dataclasses import replace
from utils import clamp, mean
from .constants import PASS_DIFFICULTY


def offside_extent(zones, attacking_team):
    """Goal-facing x of the eligible engine body surface (Law 11).

    Read the existing collision zones at the actual touch. Arms/hands are
    excluded even for keepers; caps are proxies for anatomical surfaces, not
    a certified VAR mesh. The caller supplies off-field legal positions if
    necessary, not an invented body location here.
    """
    way=1 if attacking_team==0 else -1
    eligible=('head','neck','torso','chest','thigh','shin','foot')
    values=(way*z.centre[0]+z.radius+(abs(way*z.axis[0]+z.taper) if z.axis is not None else 0.)
            for z in zones if z.zone.split('_')[-1] in eligible)
    return way*max(values)


def offside_positions(team, ball_x, attackers, opponents, *, toucher, direct_restart=None):
    """Freeze offside candidates at the first teammate contact (keeper throw: release).

    Each player mapping contains their goal-facing eligible x in world metres.
    The ball x is its centre; use its goal-facing surface (FIFA SAOT guidance).
    No position is itself an offence, and no further movement changes this set.
    A new teammate touch takes a new snapshot. Direct goal kicks, throw-ins
    and corners are exempt; other restarts are not. No role/rating involved.
    """
    if direct_restart in ('goal_kick','throw_in','corner'): return frozenset()
    way=1 if team==0 else -1
    depth=lambda x: way*(x-52.5)
    back=sorted((depth(x) for x in opponents.values()),reverse=True)
    if len(back)<2: raise ValueError('Offside requires effective opponent positions')
    line=max(0.,depth(ball_x)+ball_logic.BALL_RADIUS,back[1])
    # Numerical roundoff alone: no artificial 20 cm advantage or probability.
    return frozenset(k for k,x in attackers.items() if k!=toucher and depth(x)>line+1e-9)


def offside_after_opponent_play(candidates, play):
    """Apply an established Law 11 classification, not a guessed intention.

    A deliberate play (including deliberate handball) resets the old snapshot;
    a deflection/rebound or deliberate save does not. The referee must judge
    the actual evidence of control/time to coordinate before labelling play.
    """
    if play in ('deliberate_play','deliberate_handball'): return frozenset()
    if play in ('deflection','rebound','save'): return candidates
    raise ValueError(f'Unknown opponent play: {play}')


def offside_involvement(candidates, player, *, touched=False, interfered=False):
    """Offence only once the flagged player touches or actually interferes."""
    return player in candidates and (touched or interfered)


def completed_physical_pass(passer, holder, teammates, opponents, touches):
    """A different teammate controls the delivery with no opponent touch.

    A recovery after an opponent's touch is possession retained, not a clean
    pass completion. Same-player recovery and unresolved balls are not passes.
    This is the existing bounded-match completion convention.
    """
    return holder in teammates and holder != passer and not any(e['player'] in opponents for e in touches)


class Passes:
    def short_launch(self,carrier,distance,direction,nearest):
        skill=(self.eff(carrier,'long_passing' if distance>30 else 'passing')+self.eff(carrier,'technique'))/200
        execution_pressure=clamp((5-nearest)/3,0,1)
        speed=ball_logic.routine_ground_pass_speed(distance,replace(ball_logic.DEFAULT_SURFACE,sliding=True))
        launch=speed*max(.1,1+self.dice.pass_physics.gauss(0,.035+.12*(1-skill)+.035*execution_pressure))
        if self.physical_mixed_actions: launch=min(launch,ball_logic.striking_speed(self.eff(carrier,'shot_power')))
        angle=self.dice.pass_physics.gauss(0,.008+.035*(1-skill)+.012*execution_pressure+.12*execution_pressure**2*(1-skill)*min(1,5/max(distance,.1)))
        bobble=self.dice.pass_physics.random()<.025*(1-skill)*(1+execution_pressure)
        return (launch*math.cos(direction+angle),launch*math.sin(direction+angle),.8 if bobble else 0),bobble,launch,execution_pressure

    def _pass_pos(self,k,team,phase):
        if k in self.physical_states:
            x,y=self.physical_states[k].position
            return self.role(k),(y-34)/34*(1 if team==0 else -1),(x if team==0 else 105-x)/105
        return self.position(k,team,phase)

    def pass_type(self,k,receiver,final=False):
        attack=self.attack
        x,y=self.lane(k),self.lane(receiver)
        distance,advance,_=self.pass_geometry(receiver)
        forward=advance/105
        lateral=abs(34*self._pass_pos(receiver,self.attacking,'attack')[1]-(self.ball_state.position[1]-34)*(1 if self.attacking==0 else -1))
        receiver_depth=self._pass_pos(receiver,self.attacking,'attack')[2]
        backline=1-sorted(self._pass_pos(d,self.defending,'defend')[2] for d in self.line[self.defending])[1] if len(self.line[self.defending])>=2 else .98
        behind_line=receiver_depth>=backline-.08 and receiver_depth<=backline+.03
        awareness=self.eff(k,'decision')/100
        high=clamp((self.press[self.defending]-.35)*2,0,1)
        crowded=mean([self.coverage(d,-y,False,self.defending) for d in attack.defenders])
        opposite=mean([self.coverage(d,-x,False,self.defending) for d in attack.defenders])
        space=clamp((opposite-crowded)*3,0,1)
        direct_option=1+awareness*(high+.6*(self.transition==self.attacking))
        types, weights=(['short','forward','backward','switch','through_ball','chipped','backheel','layoff','cutback'],[45 if distance<=25 else 0,25*direct_option if forward>.05 else 0,20 if forward<-.05 else 0,12*(1+awareness*(high+space)) if lateral>=30 else 0,(12 if final else 3)*(1+self.has(k,'vision'))*direct_option if forward>.1 and behind_line else 0,5*direct_option if distance>25 and (high>.4 or forward>.15) else 0,.10*(1+self.has(k,'flair')) if abs(forward)<.25 and x*y!=-1 else 0,8 if forward<-.05 and self.role(k)=='ST' else 0,15*(1+awareness*crowded) if final and x and not y and forward<0 else 0])
        return self.dice.passes.choices(types,weights)[0] if any(weights) else 'forward' if advance>0 else 'backward' if advance<0 else 'short'

    def record_pass(self,k,receiver,kind,complete,stage,origin=None,*,physical_end=None,intended=None,restart=None):
        e=dict(minute=self.minute,team=self.sides[self.attacking],player=self.player(k)['name'],recipient=self.player(receiver)['name'] if receiver else None,technique=kind,completed=complete,stage=stage)
        restart = restart or (self.attack.set_piece if stage in ('cross','progression','chance_creation') and not getattr(self.attack, 'restart_pass_recorded', False) else None)
        if restart or kind=='throw_in':
            self.attack.restart_pass_recorded=True
        if restart or kind=='throw_in':
            e['wyscout_event_name']='Pass' if restart=='kick_off' else 'Free Kick'
            e['restart_type']=restart or 'throw_in'
        e["start_xy"]=list(self.ball_state.position[:2]) if origin is None else origin
        if receiver and kind!='throw_in' and stage!='cross':
            # A physical pass is described by where it was aimed, not where it ended.
            aim=intended if intended is not None else physical_end
            advance=105*self.position(receiver,self.attacking,'attack')[2]-(e['start_xy'][0] if self.attacking==0 else 105-e['start_xy'][0]) if aim is None else (1 if self.attacking==0 else -1)*(aim[0]-e['start_xy'][0])
            lateral=abs(34*self.attack_width(receiver,self.attacking)-(e['start_xy'][1]-34)*(1 if self.attacking==0 else -1)) if aim is None else abs(aim[1]-e['start_xy'][1])
            depth=self.position(receiver,self.attacking,'attack')[2] if aim is None else (aim[0] if self.attacking==0 else 105-aim[0])/105
            distance=math.hypot(advance,lateral)
            e.update(distance=round(distance,2),direction='forward' if advance>2 else 'backward' if advance<-2 else 'sideways',length='short' if distance<10 else 'medium' if distance<=30 else 'long',switch=lateral>=36.576,progressive=False)
            goal_x=105 if self.attacking==0 else 0
            end=physical_end if physical_end is not None else aim if aim is not None else (e['start_xy'][0]+advance*(1 if self.attacking==0 else -1),34+34*self.attack_width(receiver,self.attacking)*(1 if self.attacking==0 else -1))
            e['progressive']=math.hypot(goal_x-e['start_xy'][0],34-e['start_xy'][1])-math.hypot(goal_x-end[0],34-end[1]) >= (30 if abs(goal_x-e['start_xy'][0])>52.5 and abs(goal_x-end[0])>52.5 else 10 if abs(goal_x-e['start_xy'][0])<=52.5 and abs(goal_x-end[0])<=52.5 else 15)
            for category in ('direction','length'):
                self.stats[k]['pass_'+category+'_'+e[category]]+=1
            for category in ('switch','progressive'):
                self.stats[k]['geometric_'+category]+=int(e[category])
                self.stats[k]['geometric_'+category+'_completed']+=int(e[category] and complete)
        if physical_end is None: self.holder=receiver if complete else None
        if physical_end is not None:
            e['end_xy']=list(physical_end[:2])
        elif complete and receiver:
            self.locate(self.attacking,self.position(receiver,self.attacking,"attack")[2],self.attack_width(receiver,self.attacking),action='reception')
            e["end_xy"]=list(self.ball_state.position[:2])
        e['position']=self.role(k)
        if kind=='chipped':
            e['delivery_height']='high'
            if self.role(k)=='GK': e['wyscout_pass_subtype']='Launch'
        e['time_s']=self.clock
        e['action_order']=len(self.record.passes)+len(self.record.dribbles)+len(self.record.shots)
        e['player_id']=k
        e['recipient_id']=receiver
        self.record.passes.append(e); self.stats[k]['pass_'+kind]+=1
        if kind!='throw_in' and stage!='cross':
            self.stats[k]['passes']+=1
            if complete: self.stats[k]['passes_completed']+=1
        if complete: self.stats[k]['pass_'+kind+'_completed']+=1
        return e

    def pass_geometry(self,receiver):
        return passing.pass_geometry(self.ball_state.position[:2], self.attacking, self.defending, self._pass_pos, lambda k,t: self._pass_pos(k,t,'attack')[1], self.line, self.role, lambda k,t: self._pass_pos(k,t,'defend')[2], lambda k,t: self._pass_pos(k,t,'defend')[1], self.eff, receiver)

    def pass_probability(self,k,receiver,kind='short',geometry=None):
        return passing.pass_probability(self.pass_geometry, self.pressure_reach, self.defending, self.line, self.role, self.press, self.eff, PASS_DIFFICULTY, k, receiver, kind, geometry)

    def select_receiver(self,k,options,progressive=False,pressure=0.):
        return passing.select_receiver(self.pass_geometry, self.pass_probability, self.direct, self.attacking, self.transition, self.eff, self.choose, k, options, progressive, wide_space=lambda receiver: self.width_preference[self.attacking]*abs(self._pass_pos(receiver,self.attacking,'attack')[1])*(1-max((math.exp(-math.hypot(105*(1-self._pass_pos(d,self.defending,'defend')[2]-self._pass_pos(receiver,self.attacking,'attack')[2]),34*(self._pass_pos(d,self.defending,'defend')[1]+self._pass_pos(receiver,self.attacking,'attack')[1]))/8) for d in self.line[self.defending] if self.role(d)!='GK'),default=0)),pressure=pressure)

    def pressure_order(self,candidates,team):
        return defending.pressure_order(self.line, self.pressure_reach, self.eff, candidates, team)

    def read_pass(self,candidates,receiver,kind,passer):
        return defending.read_pass(self.line, self.defending, self.role, self.ball_state.position[:2], self.attacking, self.position, self.attack_width, self.defensive_depth, self.defensive_width, self.eff, self.dice.defending, lambda *args: self.locate(*args,action='pass_interception'), self.press, self.intervention, self.deflect_path, self.recover_deflection, candidates, receiver, kind, passer)

    def intercept(self,candidates,z,receiver,kind):
        active=[k for k in candidates if k in self.line[self.defending]]
        if not active: return self.defending
        k=self.dice.defending.choices(active,[self.coverage(k,z,False,self.defending)*(self.eff(k,'decision')+self.eff(k,'defend')) for k in active])[0]
        self.intervention(k,'blocked_passes' if self.dice.defending.random()<.10 else 'pass_errors_recovered','possession won')
        depth=self.position(receiver,self.attacking,"attack")[2]
        self.locate(self.defending,self.defensive_depth(k,self.defending),self.defensive_width(k,self.defending),action='defensive_contact')
        if depth>=.65 and self.clear_danger(k,z,self.press[self.attacking],depth): return self.clearance_recovery
        return self.defending

    def offside(self,receiver,carrier,kind):
        attack=self.attack
        if kind not in ('through_ball','chipped','forward') or self.role(receiver) not in ('ST','LW','RW','AM','LM','RM'): return False
        back=[d for d in attack.defenders if self.defensive_depth(d,self.defending)<=.40 and d in self.line[self.defending]]
        if not back: return False
        depth=self.position(receiver,self.attacking,"attack")[2]
        if depth<.65: return False
        organisation=mean([self.eff(d,'decision') for d in back])/100
        height=clamp(.25+.55*self.press[self.defending]-.15*(self.transition==self.attacking),.1,.9)
        timing=(self.eff(receiver,'decision')+self.eff(carrier,'decision'))/200
        risk=clamp((.035+.18*height)*organisation*(1.5-timing)*(1.4 if kind=='through_ball' else .55),.005,.25)
        if len(self.line[self.defending])>=2 and depth<=max(.5,(self.ball_state.position[0] if self.attacking==0 else 105-self.ball_state.position[0])/105,1-sorted(self.defensive_depth(d,self.defending) for d in self.line[self.defending])[1]): return False
        if self.dice.defending.random()>=risk: return False
        self.stats[receiver]['offsides']+=1
        self.intervention(max(back,key=lambda d:self.eff(d,'decision')),'offsides_provoked','offside')
        return True
