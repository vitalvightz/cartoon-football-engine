import statistics
import squads, defending
import ball as ball_logic
import duels, discipline, passing, movement
from physics_clock import PhysicalFrame, plan_receiving_control, plan_pursuit, pursue_loose_ball, trace_contact_response, trace_live_pass, plan_keeper, trace_ground_duel
import random, math
from copy import deepcopy
from collections import Counter
from dataclasses import replace
from types import MappingProxyType

GOAL_HALF_WIDTH=3.66
from players import BENCHES, PROFILE_KEYS, ROSTERS, add_benches, add_universal_attributes, estimate_height, choose_gait_style, new
from tactics import ENABLE_INSTRUCTIONS, FORMATIONS, MANAGERS, START_SHAPES, TACTICS, diagnose, formation_slots, player_fit, protect_result
from ratings import match_rating
from utils import clamp, mean
from league import table, fixtures, advance, player_totals

# How often a beaten marker gets the chance to foul on purpose. Set so that the
# fouls given for it stay as common as before the referee could miss one.
DELIBERATE = .14

def match(s,h,a,r,*,shadow_movement=False, shadow_contacts=False, physical_pass_limit=None, physical_possession_phase=True, physical_scenario=None, physical_mixed_actions=False):
    # Bounded validation only; never enter legacy play after physical execution.
    if physical_mixed_actions and physical_pass_limit is None:
        raise ValueError('Mixed actions require a bounded physical run')
    if physical_pass_limit is not None:
        if type(physical_pass_limit) is not int or physical_pass_limit<=0:
            raise ValueError('Physical pass limit must be a positive integer')
        s=deepcopy(s)
        r=deepcopy(r)
        shadow_movement=True
    if shadow_contacts and not shadow_movement:
        raise ValueError('Contact shadow requires movement shadow')
    add_benches(s); P=s['players']; detail=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:detail")
    
    shot_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:shots")
    shot_physics_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:shot_physics")
    shot_events=[]; pass_events=[]; dribble_events=[]; movement_events=[]; tackle_events=[]; defensive_events=[]; defense_rng=random.Random(r.getstate()[1][1])
    duel_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:duels")
    aerial_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:aerial")
    aerial_events=[]; goal_kick_team=None; next_restart=None; restart_events=[]; restart_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:restarts"); kickoff_team=restart_rng.randrange(2)
    def award(kind,team,reason):
        nonlocal next_restart
        if next_restart is None: next_restart=(kind,team,reason)
    ball_state=ball_logic.BallState(); ball_events=[]; reset_counts=Counter(); reset_details=[]
    def physical_path(team,player,origin,terminal,reason,technique,direct_goal=True):
        edge=None
        boundary=terminal is not None and terminal.get('side') is not None
        if boundary:
            kind,restart_team=ball_logic.boundary_restart(terminal,team,direct_goal)
            edge='side' if terminal['kind']=='touchline' else 'far' if terminal['side']==('x_max' if team==0 else 'x_min') else 'near'
            if kind=='kick_off':
                reason=('pass' if technique=='short' else technique)+' crossed goal line'
                scored=1-restart_team
                score[scored]+=1
                own=scored!=team
                stats[player]['own_goals' if own else 'goals']+=1
                keeper=next((k for k in line[restart_team] if role(k)=='GK'),None)
                if keeper: stats[keeper]['goals_conceded']+=1
                goals.append(dict(minute=minute,team=sides[scored],player=p(player)['name'],type='own_goal' if own else 'open_play',technique=technique,assist=None))
                events.append([minute,'goal',sides[scored],p(player)['name']])
            award(kind,restart_team,reason)
        ball_events.append(dict(minute=minute,reason=reason,start=origin,end=list(ball_state.position[:2]),last_touch=sides[team],boundary=edge,physics=terminal))
        return restart_team if boundary else None
    def reset_ball_state(xy, reason, action=None):
        nonlocal ball_state
        reset_counts[reason]+=1
        if shadow_movement:
            reset_details.append(dict(time=clock,action=action or reason,origin=ball_state.position,destination=(*xy,ball_logic.BALL_RADIUS),velocity=ball_state.velocity,airborne=ball_state.position[2]>ball_logic.BALL_RADIUS+1e-9))
        ball_state=ball_logic.BallState((*xy,ball_logic.BALL_RADIUS))
    def locate(team,depth,wide,reason='legacy_locate',action=None):
        xy=list(ball_state.position[:2])
        ball_logic.locate(xy, team, depth, wide)
        reset_ball_state(xy, reason, action)
    def ball_path(team, dx, dy, reason):
        nonlocal ball_state
        xy=list(ball_state.position[:2])
        out=ball_logic.ball_path(xy, ball_events, minute, sides, award, team, dx, dy, reason)
        reset_ball_state(xy, 'legacy_ball_path', reason)
        return out
    def inaccurate_path(team,depth,wide,reason,skill,pressure,spread):
        return ball_logic.inaccurate_path(ball_state.position[:2], restart_rng, ball_path, team, depth, wide, reason, skill, pressure, spread)
    def deflect_path(team,reason,incoming,force,angle,skill,proximity=1):
        return ball_logic.deflect_path(restart_rng, ball_path, team, reason, incoming, force, angle, skill, proximity)
    def tackle_path(team,kind,defender,attacker,contested=False):
        return ball_logic.tackle_path(eff, deflect_path, team, kind, defender, attacker, contested)
    def aerial_skill(k):
        return duels.aerial_skill(eff, k)
    def aerial_duel(x,y,context,chance):
        return duels.aerial_duel(contest_foul, aerial_rng, stats, minute, aerial_events, x, y, context, chance)
    def tempted(k,t,kind,chance):
        lead=abs(score[t]-score[1-t])
        return discipline_rng.random()<chance*discipline.temptation(p(k),kind,judgement=eff(k,'decision')/100,composure=eff(k,'composure')/100,
            booked=bool(stats[k]['yellow']),stake=clamp((minute-45)/45,0,1)*(1 if lead<=1 else .3),own_box=in_box(t))
    def breach(marker,victim,i,j,chance,options):
        """A foul he means to commit, if he is tempted, and the referee's part in it."""
        kind=discipline_rng.choices(list(options),list(options.values()))[0]
        if not tempted(marker,j,kind,chance): return False
        stats[marker]['deliberate_fouls']+=1
        if discipline.sees(kind,referee,discipline_rng.random()): return challenge_foul(marker,victim,kind,i,j,meant=True)
        stats[marker]['fouls_unseen']+=1
        return False
    def challenge_foul(marker,victim,kind,i,j,base=.26,meant=False):
        booked=bool(stats[marker]['yellow']); aggression=has(marker,'aggressive')
        risk=base*(1+.20*aggression+.14*(press[j]-.5))*((.25+.4*(20-p(marker)['professionalism'])/20) if booked else 1)
        if kind in ('aerial','second-ball','holding','push','tactical trip','obstruction','attacking holding') and in_box(j): risk*=.35
        if not meant and discipline_rng.random()>=risk: return False
        q=p(marker); st=stats[marker]
        st['fouls']+=1; stats[victim]['fouls_won']+=1
        if kind in ('standing','sliding','recovery','shoulder','poke','block'): ground_duel(marker,victim,kind,'foul')
        contact_x=ball_state.position[0] if i==0 else 105-ball_state.position[0]
        contact_y=ball_state.position[1]
        distance=math.hypot(105-contact_x,contact_y-34)
        restart='indirect_free_kick' if kind=='obstruction' else 'penalty' if contact_x>=88.5 and abs(contact_y-34)<=20.16 else 'direct_free_kick' if distance<=28 and abs(contact_y-34)<=15 and detail.random()<eff(victim,'decision')/100 else 'free_kick'
        severity=detail.random()+.025*aggression+.025*(1-eff(marker,'decision')/100)-(.10+.10*q['professionalism']/20)*(booked and not meant)
        straight=severity>1.022
        caution=kind in ('tactical trip','holding','shirt pull','obstruction','deliberate handball') and transition==i or severity>1-.21*referee or (st['fouls']>=3 and detail.random()<.12*referee*(.25 if booked else 1))
        incident=foul_type(marker,victim,severity,straight,caution) if kind in ('standing','sliding','recovery','shoulder','poke','block') else kind
        events.append([minute,'foul',sides[j],q['name'],incident,p(victim)['name']])
        st['foul_'+incident.replace(' ','_')]+=1
        stats[victim]['set_pieces_won']+=1
        coordinated['located_fouls']+=1
        award(restart,i,'physical foul')
        if straight: dismiss(marker,j,'serious foul play: '+incident,3)
        elif caution: caution_player(marker,j,incident)
        return True
    def contest_foul(x,y,kind,base):
        offender,victim,t=(y,x,j) if defense_rng.random()<.5 else (x,y,i)
        return challenge_foul(offender,victim,kind,1-t,t,base)
    def in_box(team):
        return ball_logic.in_box(ball_state.position[:2], team)
    def tackle_type(k,attacker):
        if in_box(j) and duel_rng.random()<.65*eff(k,'decision')/100:
            return 'contain'
        return duel_rng.choices(['standing','sliding','recovery','shoulder','poke','block'],[35,8*(1+has(k,'aggressive'))*(.35 if in_box(j) else 1),8*eff(k,'pace')/100*(1+has(attacker,'rapid'))*(.35 if in_box(j) else 1),8*eff(k,'strength')/100*(1+has(k,'physical'))*(.5 if in_box(j) else 1),15*eff(k,'decision')/100,12*(1+has(k,'blocker'))])[0]
    def tackle_recovery(k,attacker,kind):
        origin=list(ball_state.position[:2])
        out=tackle_path(j,kind,k,attacker,kind in ('sliding','recovery','block'))
        if out: return out,next_restart[1]==j,None
        coordinated['second_ball_contests']+=1
        def arrival(player,team):
            if player==attacker:
                x,y=origin
            elif player==k:
                w,d=position(k,j,'defend')[1:]
                dx,dy=((105*d,34*(1+w)) if j==0 else (105*(1-d),34*(1-w)))
                gap=math.hypot(dx-origin[0],dy-origin[1])
                reach=min(1,gap)/max(gap,1e-9)
                x,y=origin[0]+(dx-origin[0])*reach,origin[1]+(dy-origin[1])*reach
            else:
                w,d=position(player,team,'attack' if team==i else 'defend')[1:]
                x,y=(105*d,34*(1+w)) if team==0 else (105*(1-d),34*(1-w))
            distance=math.hypot(ball_state.position[0]-x,ball_state.position[1]-y)
            speed=3+7*eff(player,'pace')/99
            acceleration=2+4*eff(player,'acceleration')/99
            ramp=speed/acceleration
            travel=math.sqrt(2*distance/acceleration) if distance<=.5*acceleration*ramp*ramp else ramp+(distance-.5*acceleration*ramp*ramp)/speed
            delay=({'sliding':.85,'recovery':.45,'block':.25}.get(kind,.10) if player==k else .35 if player==attacker else .15)
            return travel+delay+.25*(1-eff(player,'decision')/100)
        winner,team=min(((player,team) for team,group in ((i,attackers),(j,defenders)) for player in group if role(player)!='GK'),key=lambda item:arrival(*item))
        return False,team==j,winner
    def tackle_adjust(k,attacker,kind):
        return duels.tackle_adjust(eff, k, attacker, kind)
    def ground_duel(k,attacker,kind,outcome,physical=None):
        duels.ground_duel(stats, minute, tackle_events, k, attacker, kind, outcome)
        if physical is not None: tackle_events[-1]['contact_shadow']=physical
    move_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:movement")
    pass_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:passes")
    physics_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:pass_physics")
    touch_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:touches")
    delivery_shadow_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:delivery_shadow")
    cross_physics_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:cross_physics")
    def short_launch(carrier,distance,direction,nearest):
        skill=(eff(carrier,'long_passing' if distance>30 else 'passing')+eff(carrier,'technique'))/200
        execution_pressure=clamp((5-nearest)/3,0,1)
        desired=4+.08*distance
        speed=ball_logic.routine_ground_pass_speed(distance,replace(ball_logic.DEFAULT_SURFACE,sliding=True)) if physical_pass_limit is not None else ball_logic.ground_launch_speed(distance,desired,ball_logic.DEFAULT_SURFACE)
        launch=speed*max(.1,1+physics_rng.gauss(0,.035+.12*(1-skill)+.035*execution_pressure))
        if physical_mixed_actions: launch=min(launch,ball_logic.striking_speed(eff(carrier,'shot_power')))
        angle=physics_rng.gauss(0,.008+.035*(1-skill)+.012*execution_pressure+.12*execution_pressure**2*(1-skill)*min(1,5/max(distance,.1)))
        bobble=physics_rng.random()<.025*(1-skill)*(1+execution_pressure)
        return (launch*math.cos(direction+angle),launch*math.sin(direction+angle),.8 if bobble else 0),bobble,launch,execution_pressure

    def pass_type(k,receiver,final=False):
        x,y=lane(k),lane(receiver)
        distance,advance,_=pass_geometry(receiver)
        forward=advance/105
        lateral=abs(34*attack_width(receiver,i)-(ball_state.position[1]-34)*(1 if i==0 else -1))
        receiver_depth=position(receiver,i,'attack')[2]
        backline=1-sorted(defensive_depth(d,j) for d in line[j])[1] if len(line[j])>=2 else .98
        behind_line=receiver_depth>=backline-.08 and receiver_depth<=backline+.03
        awareness=eff(k,'decision')/100
        high=clamp((press[j]-.35)*2,0,1)
        crowded=mean([coverage(d,-y,False,j) for d in defenders])
        opposite=mean([coverage(d,-x,False,j) for d in defenders])
        space=clamp((opposite-crowded)*3,0,1)
        direct_option=1+awareness*(high+.6*(transition==i))
        types, weights=(['short','forward','backward','switch','through_ball','chipped','backheel','layoff','cutback'],[45 if distance<=25 else 0,25*direct_option if forward>.05 else 0,20 if forward<-.05 else 0,12*(1+awareness*(high+space)) if lateral>=30 else 0,(12 if final else 3)*(1+has(k,'vision'))*direct_option if forward>.1 and behind_line else 0,5*direct_option if distance>25 and (high>.4 or forward>.15) else 0,.10*(1+has(k,'flair')) if abs(forward)<.25 and x*y!=-1 else 0,8 if forward<-.05 and role(k)=='ST' else 0,15*(1+awareness*crowded) if final and x and not y and forward<0 else 0])
        return pass_rng.choices(types,weights)[0] if any(weights) else 'forward' if advance>0 else 'backward' if advance<0 else 'short'
    def record_pass(k,receiver,kind,complete,stage,origin=None,*,physical_end=None,intended=None):
        nonlocal holder
        if stage=='build_up' and active_restart and active_restart[0]=='throw_in' and chain==step==0:
            kind='throw_in'
        e=dict(minute=minute,team=sides[i],player=p(k)['name'],recipient=p(receiver)['name'] if receiver else None,technique=kind,completed=complete,stage=stage)
        e["start_xy"]=list(ball_state.position[:2]) if origin is None else origin
        if receiver and kind!='throw_in' and stage!='cross':
            # A physical pass is described by where it was aimed, not where it ended.
            aim=intended if intended is not None else physical_end
            advance=105*position(receiver,i,'attack')[2]-(e['start_xy'][0] if i==0 else 105-e['start_xy'][0]) if aim is None else (1 if i==0 else -1)*(aim[0]-e['start_xy'][0])
            lateral=abs(34*attack_width(receiver,i)-(e['start_xy'][1]-34)*(1 if i==0 else -1)) if aim is None else abs(aim[1]-e['start_xy'][1])
            depth=position(receiver,i,'attack')[2] if aim is None else (aim[0] if i==0 else 105-aim[0])/105
            distance=math.hypot(advance,lateral)
            e.update(distance=round(distance,2),direction='forward' if advance>2 else 'backward' if advance<-2 else 'sideways',length='short' if distance<10 else 'medium' if distance<=30 else 'long',switch=lateral>=36.576,progressive=advance>=10 and depth>=.5)
            for category in ('direction','length'):
                stats[k]['pass_'+category+'_'+e[category]]+=1
            for category in ('switch','progressive'):
                stats[k]['geometric_'+category]+=int(e[category])
                stats[k]['geometric_'+category+'_completed']+=int(e[category] and complete)
        if physical_end is None: holder=receiver if complete else None
        if physical_end is not None:
            e['end_xy']=list(physical_end[:2])
        elif complete and receiver:
            locate(i,position(receiver,i,"attack")[2],attack_width(receiver,i),action='reception')
            e["end_xy"]=list(ball_state.position[:2])
        e['player_id']=k
        pass_events.append(e); stats[k]['pass_'+kind]+=1
        if kind!='throw_in' and stage!='cross':
            stats[k]['passes']+=1
            if complete: stats[k]['passes_completed']+=1
        if complete: stats[k]['pass_'+kind+'_completed']+=1
        return e
    difficulty={'through_ball':-.12,'switch':-.07,'chipped':-.08,'backheel':-.12,'cutback':-.05,'backward':.04,'layoff':.02}

    discipline_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:discipline")
    sides=[h,a]; line=[]; benches=[]; used=[0,0]; windows=[set(),set()]; entered={}; reserve={}; stats={}; events=[]; score=[0,0]; xg=[0.,0.]; poss=[0,0]; goals=[]
    for t in sides:
        keys=[]
        bench=[t+'/'+entry.split(':')[0] for entry in BENCHES[t].split(',')]
        available=[]
        for key in bench:
            q=P[key]
            if not q['ban'] and not q['injury']: available.append(key)
            q['ban']=max(0,q['ban']-1); q['injury']=max(0,q['injury']-1); q['fitness']=min(100,q['fitness']+35)
        unavailable_reserves=set()
        for key,q in P.items():
            if key.startswith(t+'/') and '/reserve' in key:
                if q['ban'] or q['injury']: unavailable_reserves.add(key)
                q['ban']=max(0,q['ban']-1); q['injury']=max(0,q['injury']-1)
                q['fitness']=min(100,q['fitness']+35)
        for k in s['teams'][t]:
            p=P[k]; p['fitness']=min(100,p['fitness']+35)
            if p['ban'] or p['injury']:
                p['ban']=max(0,p['ban']-1); p['injury']=max(0,p['injury']-1)
                groups=[('CB','LB','RB'),('CM','DM','AM'),('LW','RW','LM','RM','ST')]
                compatible=[b for b in available if P[b]['pos']==p['pos'] or any(p['pos'] in g and P[b]['pos'] in g for g in groups)]
                if compatible:
                    b=max(compatible,key=lambda b:(P[b]['pos']==p['pos'],P[b]['ovr']))
                    available.remove(b); keys.append(b); stats[b]=Counter(minutes=0); continue
                slot=k+'/reserve' 
                while slot in unavailable_reserves:
                    slot+='/cover'
                if slot not in P:
                    pos=p['pos']; rng=random.Random(slot)
                    q=dict(name=f"Academy {pos} ({p['name']})" + (f" #{slot.count('/cover')+1}" if slot.endswith('/cover') else ''),pos=pos,ovr=55,traits=[],fitness=100,form=0,ban=0,injury=0,yellows=0,goals=0,assists=0,apps=0,rating_sum=0,rated_apps=0)
                    q.update({attr:rng.randint(48,62) for attr in PROFILE_KEYS[:8]})
                    q['keeping']=55 if pos=='GK' else 15
                    q.update({attr:rng.randint(8,12) for attr in PROFILE_KEYS[9:]})
                    q['composure']=round((q['decision']+5*q['temperament'])/2)
                    q['delivery']=round(.65*q['passing']+.35*q['decision'])
                    q['penalty']=round(.65*q['finish']+.35*q['composure'])
                    add_universal_attributes(q,slot)
                    P[slot]=q
                k=slot
            keys.append(k); stats[k]=Counter(minutes=0)
        line.append(keys); benches.append(available)
    shapes=[START_SHAPES[t] for t in sides]; assignments=[{},{}]; phase_assignments=[{},{}]; phase_shapes=[{},{}]; last_change=[0,0]; shape_keys=[None,None]; recent=[[],[]]; turnovers=[[],[]]; instructions=[None,None]; instruction_start=[0,0]; transition=None; coordinated=Counter()
    def assign(keys,name):
        return squads.assign(P, keys, name)
    def refresh(t):
        return squads.refresh(shapes, phase_assignments, assignments, assign, line, P, phase_shapes, t)
    def role(k):
        return assignments[0].get(k,assignments[1].get(k,(P[k]['pos'],0,.1)))[0]
    def p(k): return reserve[k] if k in reserve else P[k]
    # Saved leagues from before stature existed estimate it the same way.
    def stature(k): return p(k).get('height') or estimate_height(p(k),k)
    def gait_style(k): return p(k).get('gait_style') or choose_gait_style(p(k),k)
    def eff(k,attr):
        return squads.eff(p, score, variation, entered, minute, role, k, attr)
    def choose(keys,weights): return r.choices(keys,weights=[max(.01,w) for w in weights],k=1)[0]
    def has(k,t): return t in p(k)['traits']
    variation={k:r.gauss(0, 5.5-.15*p(k)["consistency"]) for keys in line for k in keys}
    referee=detail.uniform(.85,1.15)
    direct=[1-TACTICS[t][0] for t in sides]; press=[TACTICS[t][1] for t in sides]; aerial_losses=[0,0]
    # Independent width preference: neutral until a team-specific tactic is configured.
    width_preference=[.65,.65]
    def substitute(i,k,forced=False):
        return squads.substitute(used, minute, windows, p, sides, benches, score, detail, stats, instructions, line, entered, variation, r, events, i, k, forced)
    zones=[Counter(),Counter()]
    def lane(k):
        pos=role(k)
        return -1 if pos in ('LW','LM','LB') else 1 if pos in ('RW','RM','RB') else 0
    def attack_width(k,team):
        pos,wide,depth=position(k,team,"attack")
        return wide if k in movement_positions[team] else math.copysign(.65+.33*width_preference[team],wide) if pos in ('LW','RW','LM','RM','LB','RB') and wide else wide
    tracking=set(); clearance_chance=None
    movement_positions=[{},{}]
    movement_targets=[{},{}]
    physical_players={}
    physical_states=MappingProxyType(physical_players)
    shadow_time=None; shadow_samples=0; shadow_error=0.; shadow_max_error=0.; shadow_max_speed=0.; shadow_max_excess=0.; shadow_seconds=0.
    shadow_errors=[]; target_jumps=[]; worst=[]; tick_metrics=Counter()
    target_errors=[]
    shadow_limits=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=movement.SIDE_SPEED_SHARE*8.,back_speed=movement.BACK_SPEED_SHARE*8.)
    def advance_shadow(now, action='action_boundary', *, observe=True):
        nonlocal shadow_time, shadow_samples, shadow_error, shadow_max_error, shadow_max_speed, shadow_max_excess, shadow_seconds
        if not shadow_movement: return
        if shadow_time is not None and now>shadow_time:
            duration=now-shadow_time
            shadow_seconds+=duration
            for k, player in physical_states.items():
                try:
                    updated=player.advance(shadow_time,now,metrics=tick_metrics,**shadow_limits)
                except (ValueError, AssertionError) as exc:
                    raise ValueError(f'Player {k}: movement interval {shadow_time:.9f}–{now:.9f}s, start state={player.state!r}: {exc}') from exc
                shadow_max_speed=max(shadow_max_speed,math.hypot(*updated.state[2:]))
                shadow_max_excess=max(shadow_max_excess,math.dist(player.position,updated.position)-max((player.capacity or shadow_limits)['top'],math.hypot(*player.state[2:]))*duration)
                physical_players[k]=updated
        shadow_time=now
        for k in tuple(physical_states):
            if k not in line[0] and k not in line[1]: del physical_players[k]
        if not observe: return
        for t in (0,1):
            for k in line[t]:
                if k not in physical_states or k not in movement_positions[t]: continue
                _,w,d=movement_positions[t][k]
                xy=(105*(d if t==0 else 1-d),34+34*(1 if t==0 else -1)*w)
                player=physical_states[k]
                error=math.dist(player.position,xy)
                shadow_error+=error; shadow_samples+=1; shadow_max_error=max(shadow_max_error,error)
                shadow_errors.append(error)
                old=player.pending or player.active
                target=movement_targets[t].get(k,xy)
                target_errors.append(math.dist(player.position,old.target))
                if target!=old.target: target_jumps.append(math.dist(target,old.target))
                if len(worst)<10 or error>worst[-1]['error_m']:
                    worst.append(dict(error_m=error,time=now,player=k,action=action,position=player.position,legacy_position=xy,target=target,active_target=player.active.target,target_error_m=math.dist(player.position,player.active.target),velocity=player.state[2:],facing=player.facing,pending=player.pending is not None))
                    worst.sort(key=lambda x:x['error_m'],reverse=True); del worst[10:]
                # Players keep an eye on the ball; the body picks backpedal,
                # shuffle or turn-and-run (movement.travel_facing).
                physical_players[k]=player.target(target,player.facing,now,watch=tuple(ball_state.position[:2]))
    def cue(k):
        # Visual reaction floor ~0.18 s (fastest measured pros ~0.19 s).
        w=.6*eff(k,'anticipation')/99+.4*eff(k,'decision')/99
        return .18+.20*(1-min(1.,w)),ball_logic.touch_spread(eff(k,'first_touch'),eff(k,'composure'))
    def attempt(k):
        """The reaction, and how far off its plan this one touch is."""
        rivals=[physical_states[d].position for d in line[k in line[0]] if d in physical_states]
        nearest=min((math.dist(physical_states[k].position,xy) for xy in rivals),default=5.)
        spread=ball_logic.touch_spread(eff(k,'first_touch'),eff(k,'composure'),(5-nearest)/3)
        return cue(k)[0],tuple(touch_rng.gauss(0,s) for s in spread)
    def jump_speeds(keys):
        return {k:math.sqrt(2*ball_logic.GRAVITY*leap(k)['height']) for k in keys}
    # V2 physical attribute contract. Ratings are normalised to 0-1 at 99.
    # Tiredness is left to fatigue() below, which would otherwise count it twice.
    def rated(k,a):
        return min(1.,max(0.,(eff(k,a)+.28*p(k)[a]*(1-p(k)['fitness']/100))/99))
    sprint_load={}; physical_states_at_commit={}; wet={}; air=ball_logic.DEFAULT_ATMOSPHERE
    def fatigue(k,exponent):
        """Fatigue multiplier, applied once per capability (V2 section 8).

        Depletion reuses the per-minute match fitness (100 -> 35). Transient load is
        recent high-speed running: about six maximal efforts (~36 s) saturate it and
        it recovers with the ~45 s time constant of phosphocreatine resynthesis.
        """
        depletion=clamp((100-p(k)['fitness'])/65,0,1)
        combined=.8*depletion+.2*min(1.,sprint_load.get(k,0.)/36)
        max_loss=.42-.32*rated(k,'stamina')
        return 1-max_loss*(1-(1-combined)**exponent)
    def brake_taper(ratio):
        """k such that a full stop from top speed under P*(1-k*(v/top)^2) averages ratio*P."""
        low,high=1e-6,1-1e-9
        for _ in range(60):
            k=(low+high)/2
            if k/-math.log(1-k)>ratio: low=k
            else: high=k
        return k
    def capacity(k):
        """Individual movement limits for the shared integrator (V2 sections 3-5)."""
        pace,acc,agi,bal=(rated(k,a) for a in ('pace','acceleration','agility','balance'))
        top=5.0+5.6*pace**0.85
        a0=2.2+5.0*(3*acc**2-2*acc**3)
        speed,push,stop=fatigue(k,1.4),fatigue(k,1.6),fatigue(k,1.9)
        return dict(top=top*speed,side_speed=top*(.55+.10*agi)*speed,back_speed=top*(.55+.12*agi)*speed,
                    accel=a0*push,lateral_accel=a0*(.85+.25*agi+.10*bal)*push,
                    # Peak braking at low speed, tapering so a full stop from top speed still
                    # averages the V2 sustained value (Harper: ~3.9 m/s^2 over a full stop).
                    brake=1.3*a0*stop,brake_taper=brake_taper((.55+.06*agi+.04*bal)/1.3),
                    # gamma=2 reproduces elite 10 m / 30 m splits with a 0.5 m run-in.
                    falloff=2.,turn_rate=math.radians(180+320*agi),turn_slow=1.90-.50*bal)
    def leap(k):
        """Jump capability at take-off (V2 section 6). Stamina stands in for conditioning."""
        agi,bal=rated(k,'agility'),rated(k,'balance')
        return dict(height=(.25+.60*rated(k,'jumping_reach')**1.10)*fatigue(k,1.7),
                    recovery=.32+.78*(1-(.60*rated(k,'stamina')+.40*bal))**1.20,agility=agi,balance=bal)
    def physique(k):
        """What a match does not change about a body."""
        return dict(height=stature(k),gait_style=gait_style(k),balance=p(k)['balance'],strength=p(k)['strength'])
    def abilities(k):
        """What it does: tired footballers have lost 11-14% of their muscle
        strength by full time (Rampinini 2011, Brownstein 2017)."""
        return dict(capacity=capacity(k),leap=leap(k),reaction=cue(k)[0],freshness=fatigue(k,3.5),wet=wet.get(k,0.),
                    theatre=clamp(discipline.temptation(p(k),'simulation',judgement=eff(k,'decision')/100,composure=1.)-.5,0.,1.),
                    **{name:clamp(eff(k,a)/99,0.,1.) for name,a in (('reading','anticipation'),('judgement','decision'),('bravery','bravery'))})
    def sweat(k,tempo):
        """A minute's play on its kit, from the work that tires it: a tired
        player does less. It comes on damp from warming up, and half-time
        dries it a little."""
        stamina=rated(k,'stamina')
        if k not in wet: wet[k]=movement.wetness(0.,1/3,.6,air,stamina)
        elif minute==46: wet[k]=movement.wetness(wet[k],1/4,0.,replace(air,rain=0.),stamina)
        work=tempo/.28*fatigue(k,1.4)*(1+.5*min(1.,sprint_load.get(k,0.)/36))
        wet[k]=movement.wetness(wet[k],1/60,work,air,stamina)
    def stability(k):
        return .35+.61*(.45*rated(k,'balance')+.55*rated(k,'strength'))
    def physical_shape(team, *, kickoff=False):
        targets={}
        for t in (0,1):
            sign=1 if t==0 else -1
            attack=t==team
            # Provisional compact block dimensions (professional tracking ranges).
            # Move targets with the ball; actual positions still use the shared clock.
            length,width=(40.,48.) if attack else (35.,40.)
            bx=ball_state.position[0] if t==0 else 105-ball_state.position[0]
            centre=51.45-length/2 if kickoff else clamp(bx-(4 if attack else 8),length/2,105-length/2)
            for k in line[t]:
                pos,w,d=phase_assignments[t]['attack' if attack else 'defend'].get(k,(role(k),0,.055))
                if pos=='GK':
                    depth=105*d
                else:
                    depth=centre+length*((d-.25)/.63-.5)
                    if attack: w*= (.65+.33*width_preference[t])/.8645
                y=34+sign*w*width/1.5
                if kickoff and not attack and abs(y-34)<9.15:
                    depth=min(depth,52.5-math.sqrt(9.15**2-(y-34)**2))
                targets[k]=(depth if t==0 else 105-depth,y)
        return targets
    def physical_support(team,carrier,ball_xy):
        """Reuse shared support intelligence; movement still follows physical intents."""
        sign=1 if team==0 else -1
        rel=lambda xy: (xy[0] if team==0 else 105-xy[0],sign*(xy[1]-34))
        available=[k for k in line[team] if k!=carrier and role(k)!='GK']
        defenders=[k for k in line[1-team] if role(k)!='GK']
        if not available or not defenders: return {}
        ball=rel(ball_xy)
        teammates={k:rel(physical_states[k].position) for k in available}
        opponents=[rel(physical_states[k].position) for k in defenders]
        second_last=sorted((rel(physical_states[k].position)[0] for k in line[1-team]),reverse=True)[1]
        offside=max(52.5,ball[0],second_last)
        intelligence={k:mean([eff(k,a) for a in ('decision','anticipation','off_the_ball','teamwork')])/100 for k in available}
        return {k:(x if team==0 else 105-x,34+sign*y) for k,(x,y) in
                movement.support_targets(ball,teammates,opponents,offside,intelligence).items()}

    def press_targets(opponent,ball_xy,start,limits):
        """Instructed pressers close the ball by earliest arrival; the rest hold the defensive shape."""
        duration=1.0
        defenders=[k for k in line[opponent] if role(k)!='GK']
        reachable=[]
        for k in defenders:
            player=physical_states[k]; delay,_=cue(k)
            facing=math.atan2(ball_xy[1]-player.position[1],ball_xy[0]-player.position[0])
            intent=player.target(ball_xy,facing,start,delay)
            try:
                arrival=movement.player_arrival_time(player.state,player.facing,player.active,intent.pending,
                    start,start+duration,ball_xy,1.25,**limits(k))
            except (ValueError,AssertionError):
                arrival=None
            if arrival is not None: reachable.append((arrival,math.dist(player.position,ball_xy),-eff(k,'defend'),k))
        pressers=max(1,min(3,math.ceil(press[opponent]*3)))
        reachable.sort()
        chosen=[item[3] for item in reachable[:pressers]]
        if instructions[opponent] and instructions[opponent][0] in [item[3] for item in reachable]:
            instructed=instructions[opponent][0]
            chosen=[instructed]+[k for k in chosen if k!=instructed]
            chosen=chosen[:pressers]
        targets={}
        cover=physical_shape(opponent)
        targets.update({k:cover[k] for k in defenders if k not in chosen})
        for index,k in enumerate(chosen):
            p=physical_states[k]; angle=math.atan2(p.position[1]-ball_xy[1],p.position[0]-ball_xy[0])+index*math.pi/2
            targets[k]=(clamp(ball_xy[0]+1.15*math.cos(angle),.3,104.7),clamp(ball_xy[1]+1.15*math.sin(angle),.3,67.7))
        return targets

    def assess_physical_possession(frame,team):
        """Advance a controlled hold before the next pass decision on the shared clock."""
        nonlocal clock,ball_state,shadow_time,shadow_seconds,shadow_max_speed,shadow_max_excess
        duration=1.0  # provisional assessment window; benchmarked explicitly in Batch 3A
        start=frame.clock; holder=frame.holder; ball_xy=frame.ball.position[:2]
        if holder is None: return frame
        inherited={k:(capacity(k),math.hypot(*p.state[2:])) for k,p in physical_states.items()}
        def limits(k):
            # Same V2 limits as the mixed mode; momentum above them is braked, not erased.
            own,speed=inherited[k]
            return {**own,'top':max(own['top'],speed)}
        targets=press_targets(1-team,ball_xy,start,limits)
        targets[holder]=ball_xy
        support=physical_support(team,holder,ball_xy)
        targets.update(support)
        shape=physical_shape(team)
        for k in line[team]:
            if k!=holder and k not in support: targets[k]=shape[k]
        for k,target in targets.items():
            player=physical_states[k]
            facing=math.atan2(target[1]-player.position[1],target[0]-player.position[0]) if math.dist(target,player.position)>.05 else player.facing
            delay=0. if k==holder else cue(k)[0]
            physical_players[k]=player.target(target,facing,start,delay)
        now=start; dt=1/60
        while now<start+duration-1e-9:
            end=min(start+duration,now+dt); updated={}
            for k,player in physical_states.items():
                updated[k]=player.advance(now,end,metrics=tick_metrics if shadow_movement else None,**limits(k))
                shadow_max_speed=max(shadow_max_speed,math.hypot(*updated[k].state[2:]))
                shadow_max_excess=max(shadow_max_excess,math.dist(player.position,updated[k].position)-limits(k)['top']*(end-now))
            # Keep possession only while the integrated carrier remains in immediate ball-control range.
            if math.dist(updated[holder].position,ball_xy)>1.2: break
            physical_players.update(updated); now=end
        if now==start: return frame
        clock=shadow_time=now; shadow_seconds+=now-start
        held=replace(frame.ball,ticks=0,tick_fraction=1.)
        ball_state=held
        return PhysicalFrame(held,MappingProxyType(dict(physical_players)),now,holder,frame.last_touch,frame.restart)
    def commit_physical_frame(frame):
        """Atomically hand the bounded physical path to its persistent live snapshot."""
        nonlocal clock,ball_state,shadow_time,holder
        if frame.clock<clock-1e-9:
            raise RuntimeError('Physical frame clock moved backwards')
        if set(frame.players)!=set(physical_states):
            raise RuntimeError('Physical frame roster changed across an action boundary')
        elapsed=frame.clock-clock
        physical_players.clear()
        physical_players.update(frame.players)
        if elapsed>0:
            for k,player in frame.players.items():
                if player.capacity is None: continue
                # Transient load: time spent above 70% of own top speed, recovering meanwhile.
                before=physical_states_at_commit.get(k,player)
                fast=math.dist(before.position,player.position)/elapsed>=.7*player.capacity['top']
                sprint_load[k]=sprint_load.get(k,0.)*math.exp(-elapsed/45)+(elapsed if fast else 0.)
                physical_players[k]=replace(player,**abilities(k))
        physical_states_at_commit.clear(); physical_states_at_commit.update(physical_players)
        clock=shadow_time=frame.clock
        ball_state=frame.ball
        holder=frame.holder
        return frame
    def setup_physical_restart(frame):
        """Run the existing restart delay with live player momentum, then hand back a ready frame."""
        nonlocal clock,ball_state,shadow_time,shadow_seconds
        if frame.restart is None: return frame
        kind,team=frame.restart
        edge=frame.ball.position
        if kind=='kick_off': spot=(52.5,34.)
        elif kind=='goal_kick': spot=(105*.055 if team==0 else 105*(1-.055),34.)
        elif kind=='corner': spot=(.11 if edge[0]<52.5 else 104.89,.11 if edge[1]<34 else 67.89)
        elif kind=='throw_in': spot=(clamp(edge[0],.11,104.89),.11 if edge[1]<34 else 67.89)
        else: return None
        ball_state=ball_logic.BallState((*spot,ball_logic.BALL_RADIUS))
        targets=physical_shape(team,kickoff=kind=='kick_off')
        minimum=9.15 if kind=='kick_off' else 9.15 if kind=='corner' else 2. if kind=='throw_in' else 0.
        takers=[k for k in line[team] if kind=='goal_kick' or role(k)!='GK']
        if not takers: return None
        kicker=(next((k for k in takers if role(k)=='GK'),None) if kind=='goal_kick' else None)
        kicker=kicker or min(takers,key=lambda k:math.dist(physical_states[k].position,spot))
        for k in line[team]:
            x,y=targets[k]
            if kind=='kick_off' and role(k)!='GK':
                x=min(x,52.5) if team==0 else max(x,52.5)
            targets[k]=(x,y)
        targets[kicker]=spot
        for k in line[1-team]:
            x,y=targets[k]
            if minimum and math.dist((x,y),spot)<minimum:
                dx,dy=physical_states[k].position[0]-spot[0],physical_states[k].position[1]-spot[1]
                length=math.hypot(dx,dy) or 1.
                targets[k]=(spot[0]+minimum*dx/length,spot[1]+minimum*dy/length)
        start=frame.clock
        delay=timing_rng.uniform(*{'throw_in':(8,20),'corner':(15,30),'goal_kick':(12,25),'kick_off':(8,18)}[kind])
        deadline=start+delay; now=start; maximum=deadline+20.
        for k,target in targets.items():
            player=physical_states[k]
            facing=math.atan2(target[1]-player.position[1],target[0]-player.position[0]) if math.dist(target,player.position)>.05 else player.facing
            physical_players[k]=player.target(target,facing,start,0. if k==kicker else cue(k)[0])
        while now<maximum-1e-9:
            remaining=maximum-now
            dt=min(1/60,remaining)
            updated={k:player.advance(now,now+dt,metrics=tick_metrics,**shadow_limits)
                     for k,player in physical_states.items()}
            physical_players.update(updated); now+=dt
            ready=now>=deadline and math.dist(physical_states[kicker].position,spot)<=1.
            if kind=='kick_off':
                ready=ready and all(math.dist(physical_states[k].position,spot)>=9.15-.02
                    for k in line[1-team] if role(k)!='GK')
                ready=ready and all((physical_states[k].position[0]<=52.5+.02 if team==0 else physical_states[k].position[0]>=52.5-.02)
                    for k in line[team] if k!=kicker and role(k)!='GK')
            elif minimum:
                ready=ready and all(math.dist(physical_states[k].position,spot)>=minimum-.02
                    for k in line[1-team] if role(k)!='GK')
            if ready: break
        if now>=maximum-1e-9 and (math.dist(physical_states[kicker].position,spot)>1. or
                minimum and any(math.dist(physical_states[k].position,spot)<minimum-.02 for k in line[1-team] if role(k)!='GK')):
            return None
        shadow_seconds+=now-start; clock=shadow_time=now
        return PhysicalFrame(ball_logic.BallState((*spot,ball_logic.BALL_RADIUS)),
            MappingProxyType(dict(physical_players)),now,kicker,kicker,None)
    def shadow_recovery(state,players,bound,team,physical_surface,keeper_teams=None,*,authority=False,previous_touch=None):
        if authority:
            # Keepers chase loose balls like anyone else; hands only through keeper_teams.
            teams={k:t for t in (0,1) for k in line[t] if k in players}
            candidates={k:attempt(k) for k in teams}
            touches=[]
            recovered,recovery_players=state,players
            terminal=None
            windows=0
            deadline=state.elapsed+16.
            # Keep one clock and momentum through each recovery window. The
            # bounded validation stops explicitly if this safety budget expires.
            for windows in range(1,17):
                recovered,recovery_players,terminal=pursue_loose_ball(
                    recovered,recovery_players,candidates,limits=shadow_limits,time_origin=clock,
                    max_ticks=min(960,max(1,math.ceil((deadline-recovered.elapsed)/ball_logic.PHYSICS_DT))),
                    surface=physical_surface,jump_speeds=jump_speeds(teams),teams=teams,previous_touch=previous_touch,shape_targets=physical_shape(team))
                if terminal and terminal['kind']=='player_contact':
                    touches.append(terminal)
                    recovered,recovery_players,terminal,events=trace_contact_response(
                        recovered,recovery_players,terminal,mass_bound=bound,limits=shadow_limits,
                        time_origin=clock,max_ticks=480,surface=physical_surface,keeper_teams=keeper_teams)
                    touches.extend(e for e in events if e['kind']=='player_contact')
                    previous_touch=touches[-1]['player']
                if terminal is not None or recovered.elapsed>=deadline: break
            result=dict(terminal=terminal,elapsed=recovered.elapsed,end_xyz=recovered.position,
                        contacts=tuple(touches),windows=windows)
            if touches: result['last_touch']=touches[-1]['player']
            return recovered,recovery_players,result
        nearest=[min((k for k in line[t] if k in players),
                     key=lambda k:math.dist(players[k].position,state.position[:2]),
                     default=None) for t in (team,1-team)]
        recovered,recovery_players,recovery=pursue_loose_ball(
            state,players,
            {k:attempt(k) for k in nearest if k is not None},
            limits=shadow_limits,time_origin=clock,max_ticks=960,surface=physical_surface,jump_speeds=jump_speeds(k for k in nearest if k is not None))
        result=dict(first_contact=recovery)
        if recovery and recovery['kind']=='player_contact':
            recovered,recovery_players,recovery,recovery_events=trace_contact_response(
                recovered,recovery_players,recovery,mass_bound=bound,
                limits=shadow_limits,time_origin=clock,max_ticks=480,surface=physical_surface,keeper_teams=keeper_teams)
            result['contacts']=tuple(item for item in recovery_events if item['kind']=='player_contact')
            result['last_touch']=result['contacts'][-1]['player'] if result['contacts'] else result['first_contact']['player']
        result.update(terminal=recovery,elapsed=recovered.elapsed,end_xyz=recovered.position)
        return recovered,recovery_players,result
    def shadow_execution(initial,kicker,team,receiver=None,contenders=(),*,action="short_pass",direct_goal=True,authority=False):
        """All launched actions use the same clock, contacts and recovery."""
        advance_shadow(clock,observe=False)
        physical_surface=replace(ball_logic.DEFAULT_SURFACE,sliding=True)
        initial_players=dict(physical_states)
        if kicker not in initial_players: return None
        if authority:
            teams={k:t for t in (0,1) for k in line[t] if k in initial_players and k!=kicker}
            candidates={k:attempt(k) for k in teams}
            shape_targets=physical_shape(team)
            if physical_mixed_actions:
                # Support forms around where the ball is going, not where it was struck.
                hub=receiver if receiver in initial_players else kicker
                shape_targets.update(physical_support(team,hub,initial_players[hub].position))
                if receiver in initial_players:
                    # Instructed pressers close the intended receiver while the ball travels.
                    shape_targets.update(press_targets(1-team,initial_players[receiver].position,clock,lambda k:shadow_limits))
            initial_players=plan_pursuit(initial,initial_players,candidates,limits=shadow_limits,
                time_origin=clock,surface=physical_surface,jump_speeds=jump_speeds(candidates),teams=teams,receiver=receiver,shape_targets=shape_targets)
        elif contenders:
            initial_players=plan_pursuit(initial,initial_players,{k:attempt(k) for k in contenders if k in initial_players},
                limits=shadow_limits,time_origin=clock,surface=physical_surface,jump_speeds=jump_speeds(contenders))
        elif receiver in initial_players:
            delay,miss=attempt(receiver)
            initial_players[receiver]=plan_receiving_control(
                initial,initial_players[receiver],receiver,limits=shadow_limits,
                time_origin=clock,reaction_delay=delay,miss=miss,surface=physical_surface)
        keeper_teams={k:1-team for k in line[1-team] if k in initial_players and role(k)=='GK'}
        # The opposing keeper may handle any ball reaching their box, not only shots and
        # crosses; where no hand plan reaches it, the pursuit plan (feet) stands.
        for k,t in keeper_teams.items():
            initial_players[k]=plan_keeper(initial,initial_players[k],k,t,limits=shadow_limits,time_origin=clock,
                delay=.35-.002*eff(k,'gk_reflexes'),quality=eff(k,'gk_handling')/100,
                dive_speed=math.sqrt(2*ball_logic.GRAVITY*(.2+.4*eff(k,'gk_diving')/100)),surface=physical_surface)
        flight_impacts=[]
        predicted,contact_players,contact=trace_live_pass(initial,initial_players,limits=shadow_limits,time_origin=clock,passer=kicker,surface=physical_surface,impacts=flight_impacts)
        contacted=contact.get('player') if contact is not None else None
        contact_intent=None
        if contacted in line[1-team] and contacted in contact_players:
            contact_intent=defending.pass_contact_intent(
                initial_players[contacted],contact_players[contacted],contact)
        response=(ball_logic.contact_impulse_envelope(predicted,contact)
                  if contact is not None and contact.get('kind')=='player_contact' else None)
        touch_assessment=(ball_logic.first_touch_assessment(
            predicted,contact,min(99,eff(contacted,'first_touch')))
            if contacted is not None and contact is not None
            and contact.get('kind')=='player_contact' else None)
        snapshots={}
        bounds=('mid_mass',) if authority else ('min_mass','max_mass')
        if response is not None:
            continuations={}
            for bound in bounds:
                continued,continued_players,next_contact,impacts=trace_contact_response(
                    predicted,contact_players,contact,
                    mass_bound=bound,
                    limits=shadow_limits,time_origin=clock,
                    exclude=(kicker,),max_ticks=480 if contact.get('action') else 120,surface=physical_surface,keeper_teams=keeper_teams)
                recovery_info=None
                if next_contact is None:
                    final,final_players,recovery_info=shadow_recovery(continued,continued_players,bound,team,physical_surface,keeper_teams,authority=authority,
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
        loose_recoveries={}
        if contact is None:
            for bound in bounds:
                final,final_players,loose_recoveries[bound]=shadow_recovery(predicted,contact_players,bound,team,physical_surface,keeper_teams,authority=authority,previous_touch=kicker)
                snapshots[bound]=(final,final_players)
        outcomes={}
        for bound in bounds:
            branch=response['continuations'][bound] if response else {}
            recovery=branch.get('recovery') or loose_recoveries.get(bound) or {}
            terminal=recovery.get('terminal',branch.get('terminal',contact))
            last_touch=recovery.get('last_touch',branch.get('last_touch',kicker))
            final,final_players=snapshots.get(bound,(predicted,contact_players))
            teams={k:t for t in (0,1) for k in line[t] if k in final_players}
            frame=PhysicalFrame.from_trace(initial,final,initial_players,final_players,terminal,
                                           time_origin=clock,last_touch=last_touch,teams=teams,direct_goal=direct_goal)
            boundary=frame.restart
            touches=tuple(e for e in (contact,*branch.get('contacts',()),recovery.get('first_contact'),*recovery.get('contacts',())) if e and e.get('kind')=='player_contact')
            handling_review=tuple(e for e in touches if e['zone'].endswith(('_hand','_arm')) and
                (e['player'] not in keeper_teams or not ball_logic.in_box(e['position'],keeper_teams[e['player']])))
            outcomes[bound]=dict(terminal=terminal,last_touch=frame.last_touch,restart=boundary,handling_review=handling_review,
                holder=frame.holder,elapsed=frame.ball.elapsed,end_xyz=frame.ball.position,clock=frame.clock,
                active_players=len(frame.players))
            if authority: outcomes[bound].update(touches=touches,recovery_windows=recovery.get('windows',0),
                first_contact_velocity=predicted.velocity if contacted is not None else None)
        if action=='shot' and contacted in keeper_teams:
            _,_,unopposed=trace_live_pass(initial,{},limits=shadow_limits,time_origin=clock,surface=physical_surface)
            for outcome in outcomes.values():
                end=outcome['terminal']
                outcome['save_candidate']=bool(unopposed and unopposed['kind']=='goal' and end and end['kind']!='goal')
                if end and end.get('mode')=='held': outcome['keeper_outcome']='caught'
                elif end and end['kind']=='goal': outcome['keeper_outcome']='goal'
                else: outcome['keeper_outcome']='deflected'
        terminals=[item['terminal'] for item in outcomes.values()]
        controller=terminals[0]['player'] if terminals and all(
            event and event['kind']=='controlled' and event['player']==terminals[0]['player']
            for event in terminals) else None
        diagnostic=dict(action=action,terminal=contact,elapsed=predicted.elapsed,end_xyz=predicted.position,
                            launch_xyz=initial.position,launch_velocity=initial.velocity,launch_spin=initial.spin,
                            flight_impacts=tuple(flight_impacts),outcomes=outcomes,
                            keeper_contact=contacted if contacted is not None and role(contacted)=='GK' else None,
                            keeper_dives={k:dict(takeoff=player.dive.launched_at-clock,landing=player.dive.landing_at-clock,
                                recovery=player.dive.recovery,vertical_speed=player.dive.speed,direction=player.dive.direction)
                                for k,player in initial_players.items() if player.dive is not None},
                            intent=contact_intent,response_envelope=response,
                            first_touch_assessment=touch_assessment,
                            loose_recoveries=loose_recoveries,
                            controlled_by=controller,
                            completion_candidate=controller in line[team] if controller is not None else None,
                            classification=defending.classify_pass_contact(contact,line[1-team],intent=contact_intent,controlled=controller==contacted and controller is not None))
        return (frame,diagnostic) if authority else diagnostic
    def execute_ground(frame, carrier, team, intention, surface):
        action,target,defender=intention
        initial=replace(frame.ball,ticks=0,tick_fraction=1.)
        keys=(carrier,defender)
        players=dict(frame.players)
        targets=physical_shape(team)
        targets.update(press_targets(1-team,initial.position[:2],frame.clock,lambda k:shadow_limits))
        for k,xy in targets.items():
            if k not in keys:
                player=players[k]
                players[k]=player.target(xy,player.facing,frame.clock,cue(k)[0],watch=tuple(initial.position[:2]))
        final,players,result=trace_ground_duel(initial,players,carrier,defender,target=target,
            technique='standing',quality={carrier:eff(carrier,'dribbling')/100,defender:eff(defender,'defend')/100},
            delays={k:cue(k)[0] for k in keys},limits=shadow_limits,time_origin=frame.clock,
            mass_bound='mid_mass',surface=surface,stability={k:stability(k) for k in keys},
            controlled_start=True)
        last=result['last_touch'] or frame.last_touch
        end=result['terminal']
        owner=result['controlled_by']
        touches=list(result['contacts'])
        if owner:
            end=dict(kind='controlled',player=owner,time=final.elapsed,position=final.position)
        elif end is None:
            final,players,recovery=shadow_recovery(final,players,'mid_mass',team,surface,authority=True,previous_touch=last)
            last=recovery.get('last_touch',last)
            touches.extend(recovery['contacts'])
            end=recovery['terminal']
        teams={k:t for t in (0,1) for k in line[t]}
        proposed=PhysicalFrame.from_trace(initial,final,frame.players,players,end,time_origin=frame.clock,
            last_touch=last,teams=teams)
        event=dict(action=action,carrier=carrier,role=role(carrier),defender=defender,target=target,
            start_clock=frame.clock,physical_clock=proposed.clock,physical_start=initial.position,
            physical_end=final.position,actual_holder=proposed.holder,terminal=end,touches=touches,
            attacker_start=frame.players[carrier].state,attacker_end=players[carrier].state,
            defender_start=frame.players[defender].state,defender_end=players[defender].state,
            incidents=result['incidents'],segments=result['samples'],possession=result['possession'])
        event['outcome']=physical_outcome(event,team,carrier)
        if action=='dribble' and event['outcome']=='retained':
            # A take-on succeeds only if the carrier finishes past the opponent along the route.
            heading=(target[0]-initial.position[0],target[1]-initial.position[1])
            ahead=lambda state:state[0]*heading[0]+state[1]*heading[1]
            event['outcome']='beaten' if ahead(players[carrier].state)>ahead(players[defender].state) else 'not_beaten'
        return proposed,event

    def physical_outcome(event,team,intended):
        """Classify what the physics produced, without changing it."""
        holder=event['actual_holder']
        touches=[t for t in event['touches'] if t.get('player')]
        terminal=event.get('terminal') or {}
        if holder==intended: return 'intended' if event.get('action')=='pass' else 'retained'
        if holder in line[team]: return 'teammate'
        if any(t['player']==intended for t in touches) and event.get('action')=='pass': return 'miscontrolled'
        if holder is not None: return 'intercepted' if any(t['player'] in line[1-team] for t in touches) else 'opponent'
        if terminal.get('side'): return 'out_of_play'
        return 'loose'

    def shadow_ground(carrier,defender,technique,move=None):
        if not shadow_contacts: return None
        advance_shadow(clock,observe=False)
        if carrier not in physical_states or defender not in physical_states: return None
        initial=replace(ball_state,ticks=0,tick_fraction=1.)
        # Existing tactical attack direction; a knock-and-run requests a longer movement.
        sign=1 if i==0 else -1
        x,y=physical_states[carrier].position
        target=(clamp(x+sign*(8 if move=='knock_and_run' else 4),0,105),y)
        quality={carrier:eff(carrier,'dribbling')/100,defender:eff(defender,'defend')/100}
        delays={k:.15+.25*(1-eff(k,'decision')/100) for k in (carrier,defender)}
        surface=replace(ball_logic.DEFAULT_SURFACE,sliding=True)
        results={}
        for bound in ('min_mass','max_mass'):
            final,updated,result=trace_ground_duel(initial,physical_states,carrier,defender,target=target,
                technique=technique,quality=quality,delays=delays,limits=shadow_limits,time_origin=clock,
                mass_bound=bound,surface=surface,stability={k:(eff(k,'strength')+eff(k,'balance'))/200 for k in (carrier,defender)})
            trace_final=final
            end=result['terminal'];owner=result['controlled_by'];touch=result['last_touch']
            foul=next((foul for incident in result['incidents']
                        if (foul:=discipline.physical_challenge(incident,result['contacts'],time_origin=clock,defending_team=j)) is not None),None)
            advantage=bool(foul and discipline.physical_advantage(foul,result,final,line[i],i))
            # Continue only if play would remain live. A foul restart takes precedence.
            if end is None and owner is None and foul is None:
                final,updated,recovery=shadow_recovery(final,updated,bound,i,surface)
                end=recovery['terminal'];touch=recovery.get('last_touch',touch)
                owner=end['player'] if end and end['kind']=='controlled' else None
                result.update(recovery=recovery,terminal=end,controlled_by=owner,last_touch=touch)
            restart=ball_logic.boundary_restart(end,i if touch in line[i] else j) if touch is not None and end and end.get('side') else None
            first_tackle=result['tackle_contacts'][0]['time'] if result['tackle_contacts'] else None
            foul_review=bool(foul)
            if foul and not advantage:
                restart=foul['restart']
                owner=None
                result.update(controlled_by=None,terminal=dict(kind='foul',time=foul['time'],position=foul['position']))
            result.update(foul=foul,advantage_candidate=advantage,trace_elapsed=trace_final.elapsed,trace_end_xyz=trace_final.position)
            before_ball=any(event['time']-clock<(first_tackle if first_tackle is not None else math.inf) for event in result['incidents'])
            ahead=sign*(updated[carrier].position[0]-updated[defender].position[0])>0
            result.update(end_xyz=foul['ball_position'] if foul and not advantage else result.get('recovery',{}).get('end_xyz',final.position),elapsed=foul['time'] if foul and not advantage else result.get('recovery',{}).get('elapsed',final.elapsed),restart=restart,foul_review=foul_review,player_contact_before_ball=before_ball,
                dribble_candidate=('fouled' if foul else 'completed' if owner==carrier and ahead else 'lost' if owner in line[j] else 'unresolved') if move else None,
                tackle_candidate=('foul' if foul_review else 'won' if owner in line[j] or (restart and restart[1]==j) else 'lost' if owner in line[i] else 'unresolved') if foul_review or first_tackle is not None else None)
            if not foul:
                terminal=end or (dict(kind='controlled',player=owner,time=final.elapsed,position=final.position) if owner is not None else None)
                frame=PhysicalFrame.from_trace(initial,final,physical_states,updated,terminal,time_origin=clock,
                      last_touch=touch,teams={k:t for t in (0,1) for k in line[t] if k in updated})
                result['physical_frame']=dict(holder=frame.holder,last_touch=frame.last_touch,restart=frame.restart,
                    elapsed=frame.ball.elapsed,end_xyz=frame.ball.position,clock=frame.clock,active_players=len(frame.players))
            results[bound]=result
        return results
    def long_pass_shadow(k,receiver,kind,pressure):
        if not shadow_contacts or kind=='throw_in': return None
        origin=ball_state.position[:2]
        sign=1 if i==0 else -1
        depth=position(receiver,i,'attack')[2]
        target=(105*(depth if i==0 else 1-depth),34+sign*34*attack_width(receiver,i))
        if kind not in ('chipped','switch') and math.dist(origin,target)<=30: return None
        skill=(eff(k,'long_passing')+eff(k,'technique'))/200
        initial,_=ball_logic.launch_delivery(origin,target,kind,skill,pressure,delivery_shadow_rng,i)
        advance_shadow(clock,observe=False)
        opponent=min((d for d in line[j] if d in physical_states and role(d)!='GK'),
                     key=lambda d:math.dist(physical_states[d].position,target),default=None)
        return shadow_execution(initial,k,i,receiver,tuple(d for d in (receiver,opponent) if d is not None),action='long_pass')
    def position(k,team,phase):
        if physical_pass_limit is not None and k in physical_states:
            x,y=physical_states[k].position
            return role(k),(y-34)/34*(1 if team==0 else -1),(x if team==0 else 105-x)/105
        return movement_positions[team].get(k,phase_assignments[team][phase].get(k,(role(k),0,.5)))
    def defensive_width(k,team): return position(k,team,"defend")[1]
    def defensive_depth(k,team):
        return position(k,team,"defend")[2]
    def coverage(k,z,attacking,team):
        return movement.coverage(position, defensive_depth, eff, press, instructions, transition, k, z, attacking, team)
    def pressure_reach(k,team):
        return movement.pressure_reach(ball_state.position[:2], defensive_width, defensive_depth, eff, k, team)
    def pass_geometry(receiver):
        return passing.pass_geometry(ball_state.position[:2], i, j, position, attack_width, line, role, defensive_depth, defensive_width, eff, receiver)
    def pass_probability(k,receiver,kind='short',geometry=None):
        return passing.pass_probability(pass_geometry, pressure_reach, j, line, role, press, eff, difficulty, k, receiver, kind, geometry)
    def select_receiver(k,options,progressive=False,pressure=0.):
        return passing.select_receiver(pass_geometry, pass_probability, direct, i, transition, eff, choose, k, options, progressive, wide_space=lambda receiver: width_preference[i]*abs(attack_width(receiver,i))*(1-max((math.exp(-math.hypot(105*(1-defensive_depth(d,j)-position(receiver,i,'attack')[2]),34*(defensive_width(d,j)+attack_width(receiver,i)))/8) for d in line[j] if role(d)!='GK'),default=0)),pressure=pressure)
    def pressure_order(candidates,team):
        return defending.pressure_order(line, pressure_reach, eff, candidates, team)
    def intervention(k,kind,outcome):
        return defending.intervention(stats, defensive_events, minute, k, kind, outcome)
    def recover_deflection():
        return defending.recover_deflection(position, i, defensive_depth, ball_state.position[:2], attack_width, defensive_width, eff, coordinated, j, line, defense_rng)
    def read_pass(candidates,receiver,kind,passer):
        return defending.read_pass(line, j, role, ball_state.position[:2], i, position, attack_width, defensive_depth, defensive_width, eff, defense_rng, lambda *args: locate(*args,action='pass_interception'), press, intervention, deflect_path, recover_deflection, candidates, receiver, kind, passer)
    def goal_line_deflection(marker):
        return defending.goal_line_deflection(lambda *args: locate(*args,action='goal_line_deflection'), j, restart_rng, deflect_path, eff, recover_deflection, marker)
    def intercept(candidates,z,receiver,kind):
        active=[k for k in candidates if k in line[j]]
        if not active: return j
        k=defense_rng.choices(active,[coverage(k,z,False,j)*(eff(k,'decision')+eff(k,'defend')) for k in active])[0]
        intervention(k,'blocked_passes' if defense_rng.random()<.10 else 'pass_errors_recovered','possession won')
        depth=position(receiver,i,"attack")[2]
        locate(j,defensive_depth(k,j),defensive_width(k,j),action='defensive_contact')
        if depth>=.65 and clear_danger(k,z,press[i],depth): return clearance_recovery
        return j
    clearance_recovery=None
    def clear_danger(k,z,pressure,depth=.85,contact=False):
        nonlocal clearance_recovery, clearance_chance, ball_state
        # Clear only when a defender reaches a dangerous ball and lacks a safe outlet.
        if k not in line[j]: return False
        # Reject clearances outside the defensive danger area.
        own_depth=defensive_depth(k,j) if contact else ball_state.position[0]/105 if j==0 else 1-ball_state.position[0]/105
        if own_depth>.55: return False
        cover=[d for d in line[j] if d!=k and role(d)!='GK']
        outlets=sum(coverage(d,z,False,j) for d in cover if .30<defensive_depth(d,j)<=.55)
        urgency=clamp(.12+.48*depth+.32*pressure+.20*(1-eff(k,'decision')/100)-.055*outlets+.12*direct[j],.08,.95)
        if defense_rng.random()>=urgency: return False
        if contact: locate(j,defensive_depth(k,j),defensive_width(k,j),action='defensive_contact')
        pressure=clamp(pressure,0,1)
        facing_goal=defense_rng.random()<clamp(.2+.4*pressure+.2*depth-.2*eff(k,'decision')/100,.1,.8)
        kind=defense_rng.choices(['short clearance','touchline clearance','long clearance'],[3+5*pressure,2+4*facing_goal,3+3*direct[j]+3*(not facing_goal)*(1-pressure)])[0]
        intervention(k,'clearances',kind)
        coordinated['clearance_'+kind.replace(' ','_')]+=1
        clearance_recovery=None; clearance_chance=None
        if kind=='touchline clearance':
            # Under pressure a clearance aimed sideways can also travel behind goal.
            dx=defense_rng.uniform(-.35,.35) if facing_goal else defense_rng.uniform(0,.35)
            wide=(ball_state.position[1]-34)/34*(1 if j==0 else -1)
            dy=1.1 if wide>=0 else -1.1
            reason='emergency clearance'
        else:
            distance=defense_rng.uniform(8,22) if kind=='short clearance' else defense_rng.uniform(30,60)
            dx=distance/105
            if facing_goal: dx*=defense_rng.uniform(-.35,1)
            dy=defense_rng.uniform(-distance*.65,distance*.65)/34
            reason=kind
        origin=list(ball_state.position[:2])
        sign=1 if j==0 else -1
        displacement=(sign*105*dx,sign*34*dy)
        initial=ball_logic.launch_clearance(origin,displacement,kind=='long clearance')
        contact_shadow=shadow_execution(initial,k,j,action='clearance') if shadow_contacts else None
        ball_state,terminal=ball_logic.trace_clearance(origin,displacement,kind=='long clearance',initial=initial)
        restart_team=physical_path(j,k,origin,terminal,reason,'clearance')
        if contact_shadow is not None: ball_events[-1]['contact_shadow']=contact_shadow
        if restart_team is not None: return True
        a=[d for d in line[i] if role(d)!='GK']; b=[d for d in line[j] if role(d)!='GK']
        if not a or not b: return True
        # Contest the actual landing or rollout endpoint.
        landing=(ball_state.position[1]-34)/34*(1 if j==0 else -1)
        def weight(d,t): return coverage(d,landing if t==j else -landing,t==i,t)*(.5+eff(d,'decision')/100)
        x=defense_rng.choices(a,[weight(d,i) for d in a])[0]; y=defense_rng.choices(b,[weight(d,j) for d in b])[0]
        coordinated['second_ball_contests']+=1; coordinated['clearance_contests']+=1
        skill='aerial' if kind=='long clearance' else 'strength'
        chance=clamp(.5+(eff(x,skill)-eff(y,skill))/180+.12*(weight(x,i)-weight(y,j)),.15,.85)
        if kind=='long clearance' and aerial_rng.random()<.75:
            winner,event=aerial_duel(x,y,'long clearance',clamp(.5+(aerial_skill(x)-aerial_skill(y))/140,.12,.88))
            if winner is None: return True
            chance=clamp(chance+(.20 if winner==x else -.20),.10,.90)
            clearance_recovery=i if defense_rng.random()<chance else j
            event['possession']=sides[clearance_recovery]
        else:
            clearance_recovery=i if defense_rng.random()<chance else j
        if kind=='short clearance' and clearance_recovery==i and defense_rng.random()<.35*pressure:
            clearance_chance=(i,x,'poor clearance')
        elif kind=='long clearance' and clearance_recovery==j and defense_rng.random()<.22*eff(y,'pace')/100:
            clearance_chance=(j,y,'long clearance counter')
        if contest_foul(x,y,'second-ball',.09):
            clearance_chance=None
            clearance_recovery=None
            coordinated['clearance_fouls']+=1
        return True
    def caution_player(k,t,reason):
        return discipline.caution_player(stats, p, events, minute, sides, line, k, t, reason)
    def dismiss(k,t,reason,ban=3):
        return discipline.dismiss(stats, p, events, minute, sides, line, k, t, reason, ban)
    def misconduct(k,t,reason):
        stats[k]['misconduct']+=1
        return caution_player(k,t,reason)
    def misconduct_risk(k):
        return discipline.misconduct_risk(p, stats, k)
    def foul_type(k,v,severity,straight,caution):
        return discipline.foul_type(has, discipline_rng, eff, p, k, v, severity, straight, caution)
    standings=table(s)
    ranks={row['club']:i for i,row in enumerate(standings)}
    points={row['club']:row['Pts'] for row in standings}
    strength=[mean([int(x.rsplit(':',1)[1]) for x in ROSTERS[t].split(',')]) for t in sides]
    waste_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:game_management")
    possession_team=kickoff_team; holder=None
    clock=0.0; timing_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:timing"); sequence_lengths=[]
    for minute in range(1,91):
        for t in (0,1):
            desire=protect_result(minute,score[t]-score[1-t],strength[1-t]-strength[t],ranks[sides[t]]-ranks[sides[1-t]],points[sides[1-t]]-points[sides[t]],s['day'])
            if line[t] and waste_rng.random()<.14*desire:
                k=waste_rng.choices(line[t],weights=[(4 if p(k)['pos'] in ('GK','LB','RB') else 1)*discipline.temptation(p(k),'time wasting',judgement=eff(k,'decision')/100,composure=eff(k,'composure')/100,booked=bool(stats[k]['yellow'])) for k in line[t]])[0]
                reason=waste_rng.choice(['delaying restart','kicking ball away','carrying ball away','delaying throw-in']+(['delaying goal kick']*3 if p(k)['pos']=='GK' else []))
                stats[k]['time_wasting_attempts']+=1
                if waste_rng.random()<.2*referee:
                    misconduct(k,t,reason)
                else:
                    events.append([minute,'time_wasting',sides[t],p(k)['name'],reason])
            if instructions[t] and (instructions[t][0] not in line[t]): instructions[t]=None
            if instructions[t] and minute-instruction_start[t]==15:
                _,problem,zone=instructions[t]; start=instruction_start[t]
                def evidence(lo,hi):
                    if problem=='limited_attack': return sum(q for m,z,q in recent[t] if lo<=m<hi)
                    if problem=='central_control': return -sum(z==0 for m,z in turnovers[t] if lo<=m<hi)
                    return -sum(q for m,z,q in recent[1-t] if lo<=m<hi and -z==zone)
                before=evidence(start-15,start); after=evidence(start,minute)
                events.append([minute,'instruction_review',sides[t],problem,round(before,3),round(after,3)])
                if after<before: instructions[t]=None
            if minute in (46,61,76) and minute-last_change[t]>=25 and len(line[t])==11:
                problem,zone=diagnose(recent[t],recent[1-t],minute,score[t]-score[1-t],turnovers[t])
                if problem and sum(e[1]=='formation' and e[2]==sides[t] for e in events)<2:
                    tactical,judgement,adaptability,risk,decisiveness=MANAGERS[sides[t]]
                    # Evaluate each candidate once, using the diagnosed area rather than the score alone.
                    def merit(name):
                        a=assign(line[t],name); fit=mean([player_fit(P[k],v[0]) for k,v in a.items()])
                        if problem=='exposed_zone':
                            support=sum(math.exp(-2*(v[1]-zone*.75)**2-5*(v[2]-.35)**2) for v in a.values())
                            return fit+.055*support
                        if problem=='central_control':
                            return fit+.045*sum(math.exp(-3*v[1]**2-8*(v[2]-.55)**2) for v in a.values())
                        return fit+.045*sum(v[2]>.7 for v in a.values())
                    merits={name:merit(name) for name in FORMATIONS}
                    candidate=max(merits,key=merits.get)
                    gain=merits[candidate]-merits[shapes[t]]
                    events.append([minute,'diagnosis',sides[t],problem,zone,round(gain,3)])
                    if instructions[t] is None and ENABLE_INSTRUCTIONS:
                        roles=('CM','DM','LM','RM','LB','RB') if problem!='limited_attack' else ('AM','CM','LW','RW')
                        options=[k for k in line[t] if role(k) in roles]
                        if options:
                            k=max(options,key=lambda k:(lane(k)==zone,eff(k,'decision')))
                            instructions[t]=(k,problem,zone); instruction_start[t]=minute; last_change[t]=minute
                            events.append([minute,'instruction',sides[t],P[k]['name'],problem,zone])
                            continue
                    if candidate!=shapes[t] and gain>.025+(20-tactical)*.002 and detail.random()<judgement/20:
                        events.append([minute,'formation',sides[t],shapes[t],candidate]); shapes[t]=candidate; last_change[t]=minute; shape_keys[t]=None
            if shape_keys[t]!=(tuple(line[t]),shapes[t]):
                assignments[t]=assign(line[t],shapes[t]); refresh(t); shape_keys[t]=(tuple(line[t]),shapes[t])
        if minute==46 or 50<=minute<=88:
            for i in (0,1):
                if used[i]>= (2 if minute<65 else 3 if minute<75 else 5): continue
                if minute!=46 and (windows[i] and minute-max(windows[i])<8 or detail.random()>.32): continue
                candidates=sorted((k for k in line[i] if p(k)['pos']!='GK' and stats[k]['minutes']>=15),key=lambda k:p(k)['fitness']+8*(match_rating(stats[k],p(k)['pos'],score[i],score[1-i])-6.5)-5*bool(stats[k]['yellow']))
                for k in candidates:
                    if substitute(i,k):
                        if minute<60 or used[i]>=5: break
                        # At most two planned changes per window.
                        if sum(e[0]==minute and e[1]=='substitution' and e[2]==sides[i] for e in events)>=2: break

        for t in (0,1):
            if shape_keys[t]!=(tuple(line[t]),shapes[t]):
                assignments[t]=assign(line[t],shapes[t]); refresh(t); shape_keys[t]=(tuple(line[t]),shapes[t])
        if minute in (30,60,75):
            for z in (0,1):
                if aerial_losses[z]>=3: direct[z]=max(.15,direct[z]-.15)
                press[z]=clamp(TACTICS[sides[z]][1]+(.12 if score[z]<score[1-z] else -.10 if score[z]>score[1-z] else 0),.15,.9)
        for i,keys in enumerate(line):
            for k in keys:
                stats[k]['minutes']+=1; q=p(k); sweat(k,.20+.16*press[i]); q['fitness']=max(35,q['fitness']-(.20+.16*press[i])*(1.35-q['stamina']/150)*(.90 if has(k,'tireless') else 1.08 if has(k,'press') else 1))
        if not line[0] or not line[1]: break
        if minute in (1,46):
            clock=(minute-1)*60
            shadow_time=None
        phase=0
        while clock<minute*60:
            phase+=1
            advance_shadow(clock)
            clock+=timing_rng.uniform(.5,1.5)  # Control and orientation between actions.
            for t in (0,1): assignments[t]=assignments[t] if shape_keys[t] is None else phase_assignments[t]['base']
            previous_team=possession_team
            if transition is not None: possession_team=transition
            if possession_team!=previous_team: holder=None
            i=possession_team; j=1-i; poss[i]+=1
            if goal_kick_team is not None: award('goal_kick',goal_kick_team,'missed shot')
            goal_kick_team=None
            if phase==1 and minute in (1,46):
                next_restart=None
                award('kick_off',kickoff_team if minute==1 else 1-kickoff_team,'start of half')
            active_restart=next_restart; next_restart=None
            goal_kick=active_restart[1] if active_restart and active_restart[0]=='goal_kick' else None
            if active_restart:
                holder=None
                kind,team,reason=active_restart
                clock+=timing_rng.uniform(*{"throw_in":(8,20),"corner":(15,30),"goal_kick":(12,25),"kick_off":(8,18),"free_kick":(10,25),"indirect_free_kick":(10,25)}.get(kind,(10,25)))
                if kind=="kick_off": locate(team,.5,0,reason="kick_off")
                elif kind=="goal_kick": locate(team,.055,0,reason="goal_kick")
                elif kind in ('throw_in','corner'):
                    x,y=ball_state.position[:2]
                    reset_ball_state((clamp(x,0,105),clamp(y,0,68)), kind)
                restart_events.append(dict(minute=minute,type=kind,team=sides[team],reason=reason)); coordinated[kind+'_restarts']+=1
                if goal_kick is None: poss[i]-=1; i=team; j=1-i; poss[i]+=1; transition=None
            if goal_kick is not None:
                poss[i]-=1; i=goal_kick; j=1-i; poss[i]+=1; transition=None
            pending=clearance_chance; clearance_chance=None
            if active_restart: pending=None
            if pending and pending[1] in line[pending[0]]:
                poss[i]-=1; i=pending[0]; j=1-i; poss[i]+=1; transition=i
            else: pending=None
            possession_team=i
            tracking.clear()
            for t in (i,j):
                phase_name='attack' if t==i else 'defend'
                for k in list(movement_positions[t]):
                    if k not in line[t]: del movement_positions[t][k]; movement_targets[t].pop(k,None)
                for k in line[t]:
                    pos,w,d=phase_assignments[t][phase_name].get(k,(p(k)['pos'],0,.055))
                    if phase_name=='attack' and pos in ('LW','RW','LM','RM','LB','RB') and w: w=math.copysign(.65+.33*width_preference[t],w)
                    if phase_name=='attack' and k!=holder and pos!='GK' and len(line[j])>=2:
                        limit=max(.5,(ball_state.position[0] if i==0 else 105-ball_state.position[0])/105,1-sorted(defensive_depth(opponent,j) for opponent in line[j])[1])
                        d=min(d,limit+.04*(1-eff(k,'decision')/100))
                    if active_restart and active_restart[0]=='kick_off' or k not in movement_positions[t]:
                        movement_positions[t][k]=(pos,w,min(d,.49) if active_restart and active_restart[0]=='kick_off' else d)
                        movement_targets[t].pop(k,None)
                        continue
                    _,old_w,old_d=movement_positions[t][k]
                    distance=math.hypot(34*(w-old_w),105*(d-old_d))
                    fraction=min(1,(2+eff(k,'pace')/20)*(.5+eff(k,'stamina')/200)/max(distance,.01))
                    movement_positions[t][k]=(pos,old_w+(w-old_w)*fraction,old_d+(d-old_d)*fraction)
                    if shadow_movement: movement_targets[t][k]=(105*(d if t==0 else 1-d),34+34*(1 if t==0 else -1)*w)
                    if distance>.01: coordinated['gradual_repositioning']+=1
            advance_shadow(clock,observe=False)
            # Initialise entrants and legal kickoff resets only; never copy tactical moves.
            for t in (0,1):
                for k in line[t]:
                    if k not in physical_states or (active_restart and active_restart[0]=='kick_off'):
                        _,w,d=movement_positions[t][k]
                        physical_players[k]=movement.PhysicalPlayer.stationary(t,w,d,clock,**physique(k))
            for k in line[j]:
                if p(k)['pos']!='GK' and defensive_depth(k,j)>.30 and defense_rng.random()<.045*(eff(k,'stamina')/75)*(p(k)['professionalism']/10)*(1+.6*(score[j]>score[i]))*clamp((defensive_depth(k,j)-.30)/.45,.1,1)*(4 if p(k)['pos'] in ('LW','RW') else 1):
                    tracking.add(k); pos,w,d=position(k,j,'defend'); movement_targets[j].pop(k,None); movement_positions[j][k]=(pos,w,max(.30,d-(3+eff(k,'pace')/15)/105)); coordinated['recovery_runs']+=1; coordinated['recovery_runs_'+p(k)['pos']]+=1
            advance_shadow(clock,'kickoff' if active_restart and active_restart[0]=='kick_off' else 'formation_and_recovery')
            if transition==i and i!=previous_team: coordinated['counterattacks']+=1
            else: transition=None
            assignments[i]=phase_assignments[i]['attack']; assignments[j]=phase_assignments[j]['defend']
            for t in (i,j):
                for k in line[t]:
                    minutes=P[k].setdefault('role_minutes',{}); pos=role(k); minutes[pos]=minutes.get(pos,0)+(1 if phase==1 else 0)
            attackers=[k for k in line[i] if role(k)!='GK']; defenders=[k for k in line[j] if role(k)!='GK']; keepers=[k for k in line[j] if role(k)=='GK']
            if not attackers or not defenders: continue
            def offside(receiver,carrier,kind):
                if kind not in ('through_ball','chipped','forward') or role(receiver) not in ('ST','LW','RW','AM','LM','RM'): return False
                back=[d for d in defenders if defensive_depth(d,j)<=.40 and d in line[j]]
                if not back: return False
                depth=position(receiver,i,"attack")[2]
                if depth<.65: return False
                organisation=mean([eff(d,'decision') for d in back])/100
                height=clamp(.25+.55*press[j]-.15*(transition==i),.1,.9)
                timing=(eff(receiver,'decision')+eff(carrier,'decision'))/200
                risk=clamp((.035+.18*height)*organisation*(1.5-timing)*(1.4 if kind=='through_ball' else .55),.005,.25)
                if len(line[j])>=2 and depth<=max(.5,(ball_state.position[0] if i==0 else 105-ball_state.position[0])/105,1-sorted(defensive_depth(d,j) for d in line[j])[1]): return False
                if defense_rng.random()>=risk: return False
                stats[receiver]['offsides']+=1
                intervention(max(back,key=lambda d:eff(d,'decision')),'offsides_provoked','offside')
                return True
            if physical_pass_limit is not None:
                if physical_scenario is None:
                    if not active_restart or active_restart[0]!='kick_off':
                        raise RuntimeError('Physical validation requires kickoff')
                    i=active_restart[1]
                    for k,(x,y) in physical_shape(i,kickoff=True).items():
                        t=0 if k in line[0] else 1; sign=1 if t==0 else -1
                        physical_players[k]=movement.PhysicalPlayer.stationary(
                            t,(y-34)/34*sign,(x if t==0 else 105-x)/105,clock,**physique(k))
                else:
                    zones={'deep_build_up':15.,'midfield_possession':52.5,'high_press':52.5,'attacking_third':82.,'box_possession':94.}
                    if physical_scenario not in zones: raise ValueError(f'Unknown physical diagnostic scenario: {physical_scenario}')
                    # Explicit diagnostic-only open-play start; standard kickoff path remains unchanged.
                    ball_state=ball_logic.BallState((zones[physical_scenario],34.,ball_logic.BALL_RADIUS))
                    i=0
                    for t in (0,1):
                        sign=1 if t==0 else -1
                        for k,(x,y) in physical_shape(i if physical_mixed_actions else t).items():
                            if physical_mixed_actions and k not in line[t]: continue
                            physical_players[k]=movement.PhysicalPlayer.stationary(
                                t,(y-34)/34*sign,(x if t==0 else 105-x)/105,clock,**physique(k))
                holder=min((k for k in line[i] if role(k)!='GK'),key=lambda k:math.dist(physical_states[k].position,ball_state.position[:2]))
                sign=1 if i==0 else -1; x,y=ball_state.position[:2]
                # Stand the holder's left foot (stature units .095 across, .05 ahead) at the ball.
                tall=stature(holder)
                physical_players[holder]=movement.PhysicalPlayer.stationary(i,(y-34)/34*sign-.095*tall/34,(x if i==0 else 105-x)/105-.05*tall/105,clock,**physique(holder))
                if physical_scenario=='high_press':
                    for n,k in enumerate(sorted((k for k in line[1] if role(k)!='GK'),key=lambda k:math.dist(physical_states[k].position,(x,y)))[:3]):
                        px,py=x+2+n,y+(n-1)*3
                        physical_players[k]=movement.PhysicalPlayer.stationary(1,(34-py)/34,(105-px)/105,clock,**physique(k))
                for k,player in physical_players.items():
                    if player.capacity is None: physical_players[k]=replace(player,**abilities(k))
                frame=PhysicalFrame(ball_state,MappingProxyType(dict(physical_players)),clock,holder,holder,None)
                if physical_mixed_actions:
                    for k,target in physical_support(i,holder,frame.ball.position[:2]).items():
                        player=physical_states[k]
                        physical_players[k]=player.target(target,player.facing,clock,cue(k)[0],
                                                          watch=tuple(frame.ball.position[:2]))
                    frame=PhysicalFrame(frame.ball,MappingProxyType(dict(physical_players)),clock,holder,holder,None)
                chain=step=0
                stop='action_limit' if physical_mixed_actions else 'pass_limit';actions=[];restart_setups=[]
                for _ in range(physical_pass_limit):
                    # The first kick must preserve the statutory centre-circle exclusion.
                    # Begin the hold/press phase after kickoff has put the ball in play.
                    if not physical_mixed_actions and physical_possession_phase and (actions or physical_scenario is not None):
                        frame=assess_physical_possession(frame,0 if frame.holder in line[0] else 1)
                        frame=commit_physical_frame(frame)
                    carrier=frame.holder
                    i=0 if carrier in line[0] else 1;j=1-i
                    origin=frame.ball.position
                    defenders=[k for k in line[j] if role(k)!='GK']
                    # The keeper races passes and carries like any opponent (shots model them apart).
                    rivals=[k for k in line[j] if k in physical_states]
                    # Do not choose a teammate occupying the carrier's body.
                    # Approach to an overlapping body is not a pass option.
                    options=[k for k in line[i] if k!=carrier and role(k)!='GK'
                             and math.dist(physical_states[carrier].position,physical_states[k].position)>=.486
                             and .486<=math.dist(origin[:2],physical_states[k].position)<=(math.inf if physical_mixed_actions else 30)]
                    live_choice=physical_mixed_actions and (actions or physical_scenario is not None) and not (restart_setups and restart_setups[-1]['restart_clock']==clock)
                    if not options and not live_choice: stop='no_short_receiver';break
                    marker=min(defenders,key=lambda k:math.dist(origin[:2],frame.players[k].position),default=None)
                    nearest=math.dist(origin[:2],frame.players[marker].position) if marker else 5.
                    surface=replace(ball_logic.DEFAULT_SURFACE,sliding=True)
                    delivery=selected=preferences=None;decision_scores=[];target=None;intention=None;shooting=False
                    if physical_mixed_actions:
                        # One choice over every physical opportunity, valued on identical terms.
                        max_speed=ball_logic.striking_speed(eff(carrier,'shot_power'))
                        jumps=jump_speeds([*options,*rivals])
                        ground_targets={k:passing.lead_target(origin,k,physical_states[k],clock,shadow_limits,surface,math.inf) for k in options}
                        routes=passing.delivery_routes(origin,physical_states,carrier,options,rivals,ground_targets,
                            clock,shadow_limits,cue,jumps,surface,max_speed)
                        on_ground=frame.ball.position[2]<=ball_logic.BALL_RADIUS+1e-8
                        if live_choice and marker and on_ground:
                            touch_xy=ball_logic.ground_motion(origin,frame.ball.velocity,frame.ball.spin,cue(carrier)[0],surface)[0][:2]
                            routes.update(duels.carry_routes(frame,carrier,rivals,marker,touch_xy,eff(carrier,'dribbling'),
                                cue,jumps,shadow_limits,clock))
                        pressure=clamp((5-nearest)/3,0,1)
                        def route_value(route,c,neutral=False):
                            """Expected change in possession value (EPV form): success gain against turnover cost."""
                            receiver,kind=route
                            rate=(lambda k,a:70.) if neutral else eff
                            carry=kind in ('carry','dribble')
                            if carry: receiver=carrier
                            skill=(rate(carrier,'dribbling') if carry else
                                   (rate(carrier,'long_passing' if kind or c['distance']>30 else 'passing')+rate(carrier,'technique'))/2)/100
                            # Anticipated execution error (metres) is time an opponent gains.
                            error=0. if carry else c['distance']*((.025+.10*(1-skill)+.06*pressure) if kind else (.008+.035*(1-skill)+.012*pressure))
                            # Metres of error become time for the opponent who threatens this route.
                            rival_top=capacity(c['rival'])['top'] if c.get('rival') else shadow_limits['top']
                            margin=c['margin']-error/rival_top
                            # Vision recognises threats; composure keeps that recognition under pressure.
                            vision=rate(carrier,'vision')/100*(1-.5*pressure*(1-rate(carrier,'composure')/100))
                            # Danger the passer misses scales a losing margin towards zero (safe for infinities).
                            if margin<0: margin*=1-.75*(1-vision)
                            # Seconds, compared on the pursuit planner's 60-tick cue resolution.
                            win=1/(1+math.exp(-clamp(margin/.25,-30,30)))
                            # Reception difficulty comes from the physical receiving chain; vision is
                            # how much of it the passer recognises (the unaware assume it will be controlled).
                            control=1-vision if c['controlled'] is False else 1.
                            # Time to act: the closing opponent must outlast the receiver's reaction.
                            # Arriving into a challenge is part of keeping the ball, for every route.
                            room=1/(1+math.exp(-clamp((c['closing']/rival_top-cue(receiver)[0])/.25,-30,30)))
                            safety=win*control*room
                            point=c['point'][:2]
                            onward=c['receiver'].state[2:]
                            continuation=passing.pitch_value((clamp(point[0]+onward[0],0,105),clamp(point[1]+onward[1],0,68)),i)-passing.pitch_value(point,i)
                            # Turnover cost: opponent threat at the loss, scaled by goal-side numbers.
                            behind=lambda team:sum((p.position[0]-point[0])*(1 if i==0 else -1)<0 for k,p in physical_states.items()
                                                   if k in line[team] and k not in (carrier,receiver) and role(k)!='GK')
                            exposure=1/(1+math.exp(behind(i)-behind(j)))
                            risk=1.5-(.5 if neutral else direct[i])
                            return (safety*(passing.pitch_value(point,i)+max(0.,continuation))
                                    -(1-safety)*risk*passing.pitch_value(point,j)*exposure-passing.pitch_value(origin[:2],i))
                        def shot_value(neutral=False):
                            """Goal value of shooting now on route_value's scale (xT: a goal is 1).

                            Spread comes from the strike's own execution error; the keeper and
                            blockers are raced with the same movement estimates as a pass."""
                            rate=(lambda k,a:70.) if neutral else eff
                            goal=(105. if i==0 else 0.,34.)
                            distance=math.dist(origin[:2],goal)
                            speed=ball_logic.STRIKES['placed'][0]*max_speed
                            flight=distance/speed
                            sd_y,sd_z=ball_logic.strike_error(rate(carrier,'technique'),rate(carrier,'finish'),rate(carrier,'balance'),
                                                              rate(carrier,'composure'),clamp((5-nearest)/4,0,1))
                            keeper=next((k for k in line[j] if role(k)=='GK'),None)
                            reach=capacity(keeper)['top']*max(0.,flight-cue(keeper)[0]) if keeper else 0.
                            keeper_y=physical_states[keeper].position[1] if keeper else 34.
                            normal=lambda x:.5*(1+math.erf(x/math.sqrt(2)))
                            # launch_shot aims uniformly .4-3.2 m either side of centre, .25-2.1 m high.
                            scored=0.
                            for offset in (.4,1.8,3.2):
                                for side in (-1,1):
                                    aim=34+side*offset
                                    wide=normal((34+GOAL_HALF_WIDTH-aim)/(distance*sd_y+1e-9))-normal((34-GOAL_HALF_WIDTH-aim)/(distance*sd_y+1e-9))
                                    high=mean([normal((2.44-z)/(distance*math.radians(sd_z)+1e-9)) for z in (.25,1.18,2.1)])
                                    scored+=wide*high*(abs(aim-keeper_y)>reach)/6
                            direction=((goal[0]-origin[0])/distance,(goal[1]-origin[1])/distance)
                            lane=passing.lane_margin(origin,(direction[0]*speed,direction[1]*speed,0.),flight,defenders,
                                                     physical_states,cue,shadow_limits,surface) if defenders else math.inf
                            scored*=1/(1+math.exp(-clamp(lane/.25,-30,30)))
                            risk=1.5-(.5 if neutral else direct[i])
                            return scored-(1-scored)*risk*passing.pitch_value(origin[:2],j)-passing.pitch_value(origin[:2],i)
                        SHOT=('shot',None)
                        shooting_possible=live_choice and role(carrier)!='GK' and on_ground
                        if routes:
                            keys=list(routes)
                            optimistic=[route_value(route,routes[route]) for route in keys]
                            # Decision sharpens the choice relative to how distinct the options are;
                            # poorer deciders sample more widely. Scale-free across pitch zones.
                            spread=statistics.pstdev(optimistic) if len(optimistic)>1 else 0.
                            temperature=.5*(1.5-eff(carrier,'decision')/100)*spread+1e-9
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
                                    c['controlled']=passing.receivable(c['launch'],physical_states,route[0],cue,shadow_limits,clock,surface)
                                values=[route_value(route,routes[route]) for route in keys]
                            # Shooting competes on the same terms as every pass and carry.
                            choices=keys+[SHOT] if shooting_possible else keys
                            scores=values+[shot_value()] if shooting_possible else values
                            top=max(scores)
                            weights=[math.exp((v-top)/temperature) for v in scores]
                            # Temperature already sets how widely a decider samples; no floor weight
                            # for routes the softmax rules out.
                            selected=r.choices(choices,weights=weights,k=1)[0]
                            shooting=selected==SHOT
                            neutral=[route_value(route,routes[route],True) for route in keys]
                            for route,v,nv,w in zip(keys,values,neutral,weights):
                                c=routes[route]
                                decision_scores.append(dict(receiver=route[0],delivery=route[1] or 'ground',value=v,neutral_value=nv,weight=w,
                                    margin=c['margin'],closing=c['closing'],distance=c['distance'],jump=c['jump'],controlled=c['controlled'],obstructed=c.get('obstructed')))
                            preferences=dict(preferred=choices[scores.index(top)],preferred_neutral=keys[neutral.index(max(neutral))])
                            if shooting:
                                receiver=delivery=None
                                decision_scores.append(dict(receiver=None,delivery='shot',value=scores[-1],neutral_value=shot_value(True),weight=weights[-1]))
                            else:
                                receiver,delivery=selected
                                target=routes[selected]['target']
                            if shooting: pass
                            elif delivery in ('carry','dribble'):
                                intention=(delivery,target,routes[selected]['defender']);receiver=delivery=None
                        else:
                            receiver=None
                    else:
                        targets,clear,margins=passing.physical_pass_options(
                            origin,physical_states,carrier,options,defenders,physical_shape(i)[carrier],clock,shadow_limits,cue,surface)
                        viable=list(dict.fromkeys([*clear,*margins]))
                        route_margins={k:margins[k] if k in clear else min(0.,margins[k]) for k in viable}
                        safe=[k for k in viable if route_margins[k]>0]
                        if viable and not safe:
                            # No unthreatened route: keep the least exposed options.
                            best=max(route_margins.values())
                            safe=[k for k in viable if route_margins[k]>=best-1.]
                        receiver_space={k:1-max((math.exp(-math.dist(physical_states[k].position,physical_states[d].position)/8)
                            for d in defenders),default=0) for k in (safe or viable)}
                        receiver=passing.select_receiver(pass_geometry,pass_probability,direct,i,transition,eff,choose,
                            carrier,safe or viable,pressure=clamp((5-nearest)/3,0,1),receiver_space=receiver_space) if viable else None
                        target=targets.get(receiver)
                    if receiver is None and intention is None and marker is None and not shooting:
                        stop='no_short_receiver';break
                    if shooting:
                        initial,aim=ball_logic.launch_shot(origin,i,'placed',eff(carrier,'shot_power'),
                            eff(carrier,'technique'),eff(carrier,'finish'),eff(carrier,'composure'),eff(carrier,'balance'),
                            clamp((5-nearest)/4,0,1),shot_physics_rng,incoming=frame.ball.velocity)
                        proposed,diagnostic=shadow_execution(initial,carrier,i,action='shot',authority=True)
                        outcome=diagnostic['outcomes']['mid_mass']
                        event=dict(action='shot',carrier=carrier,role=role(carrier),target=aim,
                            start_clock=clock,physical_clock=proposed.clock,physical_start=origin,
                            physical_end=proposed.ball.position,actual_holder=proposed.holder,
                            terminal=outcome['terminal'],touches=outcome['touches'])
                        frame=commit_physical_frame(proposed)
                    elif intention:
                        proposed,event=execute_ground(frame,carrier,i,intention,surface)
                        frame=commit_physical_frame(proposed)
                    elif target is None:
                        stop='no_short_receiver';break
                    else:
                        distance=math.dist(origin[:2],target)
                        direction=math.atan2(target[1]-origin[1],target[0]-origin[0])
                        if delivery:
                            skill=(eff(carrier,'long_passing')+eff(carrier,'technique'))/200
                            launch,_=ball_logic.launch_delivery(origin[:2],target,delivery,skill,clamp((5-nearest)/3,0,1),delivery_shadow_rng,i,
                                                                 max_speed=ball_logic.striking_speed(eff(carrier,'shot_power')))
                            initial,launch_time=frame.launch(carrier,launch.velocity,launch.spin)
                        else:
                            velocity,_,_,_=short_launch(carrier,distance,direction,nearest)
                            initial,launch_time=frame.launch(carrier,velocity)
                        if abs(launch_time-clock)>1e-8: raise RuntimeError('Physical clocks diverged')
                        proposed,diagnostic=shadow_execution(initial,carrier,i,receiver,authority=True)
                        outcome=diagnostic['outcomes']['mid_mass']
                        if outcome['handling_review'] and not physical_mixed_actions:
                            stop='handling_review';break
                        # Commit actual endpoint together, without legacy reception placement.
                        frame=commit_physical_frame(proposed)
                        complete=holder in line[i] and holder!=carrier and not any(e['player'] in line[j] for e in outcome['touches'])
                        # Technique from the actual delivery and aimed direction, not from length alone.
                        progress=(1 if i==0 else -1)*(target[0]-origin[0])
                        technique=delivery or ('forward' if progress>2 else 'backward' if progress<-2 else 'short')
                        event=record_pass(carrier,holder if complete else receiver,technique,complete,'build_up',
                                          list(origin[:2]),physical_end=frame.ball.position,intended=target)
                        event.update(delivery=delivery or 'ground',intended_receiver=receiver,actual_holder=holder,physical_start=origin,
                                     physical_end=frame.ball.position,start_clock=launch_time,physical_clock=clock,
                                     last_touch=frame.last_touch,restart=frame.restart,terminal=outcome['terminal'],
                                     touches=outcome['touches'],recovery_windows=outcome['recovery_windows'],
                                     intended_target=target,intended_distance=distance,launch_velocity=initial.velocity,
                                     passer_nearest_defender=nearest,first_contact=diagnostic['terminal'],
                                     first_contact_velocity=outcome['first_contact_velocity'])
                        if physical_mixed_actions:
                            event.update(action='pass',carrier=carrier,role=role(carrier))
                            event['outcome']=physical_outcome(event,i,receiver)
                    if physical_mixed_actions:
                        event.update(nearest_defender=nearest,directness=direct[i],opponent_press=press[j],decision_scores=decision_scores,selected_route=selected,preferences=preferences)
                    actions.append(event)
                    if physical_mixed_actions and event['action'] in ('pass','shot') and outcome['handling_review']:
                        stop='handling_review';break
                    if frame.restart:
                        restart=frame.restart; stopped_at=frame.clock
                        physical_path(0 if frame.last_touch in line[0] else 1,frame.last_touch,origin[:2],
                                      event['terminal'],'physical action boundary' if physical_mixed_actions else 'physical pass boundary',
                                      event.get('action','short'))
                        ready=setup_physical_restart(frame)
                        if ready is None:
                            stop='restart_unresolved';break
                        restart_setups.append(dict(kind=restart[0],team=restart[1],
                            whistle_clock=stopped_at,restart_clock=ready.clock,
                            taker=ready.holder,spot=ready.ball.position[:2]))
                        frame=commit_physical_frame(ready)
                        continue
                    if holder is None:
                        stop='recovery_horizon';break
                return dict(mode='physical_mixed_actions' if physical_mixed_actions else 'physical_pass_validation',stop_reason=stop,actions=actions,
                    clock=frame.clock,holder=frame.holder,last_touch=frame.last_touch,restart=frame.restart,
                    physical_frame=frame,ball=frame.ball.snapshot(),
                    players={k:dict(state=p.state,facing=p.facing) for k,p in frame.players.items()},
                    restart_setups=restart_setups,score=score,ball_events=ball_events,reset_counts=dict(reset_counts))

            # Each minute contains several short possession chains. A failed pass ends its chain.
            creator=None; restart=None; next_transition=None
            if active_restart and active_restart[0] in ('corner','penalty','direct_free_kick'):
                restart=active_restart[0]; creator=max(attackers,key=lambda k:p(k)['delivery'])
            for chain in range(0 if pending or restart else 1):
                if next_restart is not None: break
                if holder in line[i]:
                    carrier=holder; coordinated['retained_carrier_phases']+=1
                else:
                    bx=ball_state.position[0]/105 if i==0 else 1-ball_state.position[0]/105
                    by=(ball_state.position[1]-34)/34*(1 if i==0 else -1)
                    carrier=min(line[i],key=lambda k:math.hypot(105*(position(k,i,"attack")[2]-bx),34*(attack_width(k,i)-by))/(.5+eff(k,"decision")/100))
                holder=carrier
                kick=goal_kick==i and chain==0
                if kick:
                    carrier=next((k for k in line[i] if role(k)=='GK'),carrier)
                    holder=carrier
                    coordinated['goal_kicks']+=1
                step=-1
                while clock<minute*60:
                    step+=1
                    advance_shadow(clock)
                    clock+=timing_rng.uniform(2,6)*(1.15-.3*press[j])
                    options=[k for k in attackers if k!=carrier]
                    # Keep close support players spread across distinct passing angles.
                    if not (kick and step==0):
                        bx=ball_state.position[0]/105 if i==0 else 1-ball_state.position[0]/105
                        by=(ball_state.position[1]-34)/34*(1 if i==0 else -1)
                        available=[k for k in options if math.hypot(105*(position(k,i,'attack')[2]-bx),34*(attack_width(k,i)-by))<=30]
                        for dx,dy in ((-10,0),(5,-12),(5,12)):
                            if not available: break
                            td=clamp(bx+dx/105,.03,.97); tw=clamp(by+dy/34,-.95,.95)
                            if len(line[j])>=2: td=min(td,max(bx,.5,1-sorted(defensive_depth(d,j) for d in line[j])[1]))
                            k=min(available,key=lambda k:math.hypot(105*(position(k,i,'attack')[2]-td),34*(attack_width(k,i)-tw)))
                            available.remove(k)
                            pos,ow,od=position(k,i,'attack')
                            distance=math.hypot(105*(td-od),34*(tw-ow))
                            fraction=min(1,(2+eff(k,'acceleration')/20)*(eff(k,'off_the_ball')+eff(k,'teamwork'))/200/max(distance,.01))
                            movement_positions[i][k]=(pos,ow+(tw-ow)*fraction,od+(td-od)*fraction)
                            coordinated['support_moves']+=int(distance>.5)
                    receiver=select_receiver(carrier,options)
                    nearby=pressure_order(defenders,j)[:2]
                    pressure=press[j]*mean([eff(k,'stamina')/100 for k in nearby])
                    trigger=eff(carrier,'decision')<75 or step==0
                    if trigger and len(nearby)>=2: coordinated['press_triggers']+=1
                    # Take-ons during build-up replace a pass, rather than adding free progression.
                    if not (kick and step==0) and role(carrier)!='GK' and nearby and move_rng.random()<0.78*clamp(.048+.035*has(carrier,'dribbler')+.018*has(carrier,'flair')+.012*(role(carrier) in ('LW','RW','LM','RM')),.02,.15):
                        opponent=nearby[0]
                        pace=eff(carrier,'pace'); technique=(eff(carrier,'passing')+eff(carrier,'finish'))/2
                        move=move_rng.choices(['burst','knock_and_run','body_feint','stepover','nutmeg','roulette','drag_back','elastico','rainbow_flick'],[pace/4,pace/6,technique/4,technique/7*(1+has(carrier,'flair')),2,1,5,.5,.08])[0]
                        skill=pace if move in ('burst','knock_and_run') else technique
                        kind=tackle_type(opponent,carrier)
                        physical=shadow_ground(carrier,opponent,kind,move)
                        if kind=='contain':
                            ground_duel(opponent,carrier,kind,'contained',physical); continue
                        won=move_rng.random()<clamp(.53-tackle_adjust(opponent,carrier,kind)+(skill-eff(opponent,'defend'))/180-.05*pressure-{'nutmeg':.08,'roulette':.07,'elastico':.12,'rainbow_flick':.22}.get(move,0),.15,.85)
                        outcome='beaten defender' if won else move_rng.choices(['dispossessed','heavy touch','forced backwards'],[65,15,20])[0]
                        stats[carrier]['dribbles']+=1; stats[carrier]['dribble_'+move]+=1; stats[carrier]['dribbles_completed']+=int(won)
                        if (outcome in ('dispossessed','loose ball retained') or outcome=='beaten defender') and challenge_foul(opponent,carrier,kind,i,j): break
                        out=False
                        if outcome=='dispossessed':
                            out,recover,winner=tackle_recovery(opponent,carrier,kind)
                            outcome='dispossessed' if recover else 'loose ball retained'
                            if not out and not recover: carrier=winner; holder=winner
                        ground_duel(opponent,carrier,kind,{'dispossessed':'won','loose ball retained':'lost','beaten defender':'missed','forced backwards':'contained','heavy touch':'miscontrol'}[outcome],physical)
                        dribble_events.append(dict(minute=minute,player=carrier,defender=opponent,technique=move,completed=won,zone=lane(carrier),outcome=outcome))
                        if physical is not None: dribble_events[-1]['contact_shadow']=physical
                        if out: break
                        if outcome=='dispossessed' or outcome=='heavy touch' and move_rng.random()<.65:
                            turnovers[i].append((minute,lane(carrier))); next_transition=j; break
                        continue
                    # Pressing challenges can interrupt a pass before it is attempted.
                    if not (kick and step==0) and role(carrier)!='GK' and nearby and duel_rng.random()<.0455*(.7+pressure):
                        opponent=nearby[0]
                        if transition==i and not in_box(j) and eff(carrier,'pace')>eff(opponent,'pace') and breach(opponent,carrier,i,j,DELIBERATE,{'tactical trip':5,'shirt pull':3,'obstruction':1.5,'deliberate handball':.2}): break
                        tackle=tackle_type(opponent,carrier)
                        physical=shadow_ground(carrier,opponent,tackle)
                        if tackle=='contain':
                            ground_duel(opponent,carrier,tackle,'contained',physical); continue
                        contact=duel_rng.random()<clamp(.55+(eff(opponent,'defend')-eff(carrier,'decision'))/180+tackle_adjust(opponent,carrier,tackle),.25,.8)
                        if (contact or not in_box(j)) and challenge_foul(opponent,carrier,tackle,i,j): break
                        if contact:
                            out,recover,winner=tackle_recovery(opponent,carrier,tackle)
                            ground_duel(opponent,carrier,tackle,'won' if recover else 'lost',physical)
                            if out: break
                            if recover:
                                turnovers[i].append((minute,lane(carrier))); next_transition=j; break
                            carrier=winner; holder=carrier
                        else:
                            ground_duel(opponent,carrier,tackle,'missed',physical)
                        continue
                    from_goal_kick=kick and step==0
                    launch=from_goal_kick and aerial_rng.random()<clamp(.40+.45*(direct[i]-.5)+.20*(press[j]-.5),.15,.80)
                    if from_goal_kick:
                        targets=[k for k in options if position(k,i,"attack")[2]>=.5] if launch else [k for k in options if position(k,i,"attack")[2]<.5]
                        if targets: receiver=choose(targets,[eff(k,'aerial') if launch else eff(k,'passing') for k in targets])
                        kind='chipped' if launch else 'short'
                        coordinated['long_goal_kicks']+=int(launch)
                    else: kind=pass_type(carrier,receiver)
                    if not from_goal_kick and not (active_restart and active_restart[0]=='throw_in' and chain==step==0) and offside(receiver,carrier,kind):
                        record_pass(carrier,receiver,kind,False,'build_up'); next_transition=j; award('indirect_free_kick',j,'offside'); break
                    # A dangerous delivery can be reached by a defender before its intended receiver.
                    pass_origin=list(ball_state.position[:2])
                    depth=position(receiver,i,"attack")[2]
                    back=[d for d in defenders if d in line[j] and defensive_depth(d,j)<=.55]
                    if not from_goal_kick and depth>=.65 and kind in ('forward','through_ball','chipped') and back:
                        defender=max(back,key=lambda d:coverage(d,-lane(receiver),False,j)*eff(d,'defend'))
                        danger=clamp((depth-.5)*.85*coverage(defender,-lane(receiver),False,j)*eff(defender,'defend')/75,.02,.30)
                        if defense_rng.random()<danger and clear_danger(defender,-lane(receiver),pressure+.35,depth,contact=True):
                            record_pass(carrier,receiver,kind,False,'build_up',pass_origin)
                            next_transition=clearance_recovery
                            break
                    long_shadow=long_pass_shadow(carrier,receiver,kind,pressure) if kind!='short' and not (active_restart and active_restart[0]=='throw_in' and chain==step==0) else None
                    intercepted=read_pass(defenders,receiver,kind,carrier) if not from_goal_kick and not (active_restart and active_restart[0]=='throw_in' and chain==step==0) else None
                    if intercepted is not None:
                        record_pass(carrier,receiver,kind,False,'build_up',pass_origin); next_transition=intercepted
                        if long_shadow is not None: pass_events[-1]['contact_shadow']=long_shadow
                        turnovers[i].append((minute,lane(carrier))); break
                    complete=r.random()<=pass_probability(carrier,receiver,kind)
                    execution=None
                    terminal=None
                    if kind=='short' and not from_goal_kick and not (active_restart and active_restart[0]=='throw_in' and chain==step==0):
                        distance,_,_=pass_geometry(receiver)
                        nearest=min((math.hypot(105*defensive_depth(d,j)-(pass_origin[0] if j==0 else 105-pass_origin[0]),34*defensive_width(d,j)-(pass_origin[1]-34)*(1 if j==0 else -1)) for d in defenders if d in line[j] and role(d)!='GK'),default=5)
                        sign=1 if i==0 else -1
                        direction=math.atan2(34+sign*34*attack_width(receiver,i)-pass_origin[1],105*(depth if i==0 else 1-depth)-pass_origin[0])
                        ux,uy=math.cos(direction),math.sin(direction)
                        velocity,bobble,launch,execution_pressure=short_launch(carrier,distance,direction,nearest)
                        ball_state=ball_logic.BallState((*pass_origin,ball_logic.BALL_RADIUS),velocity)
                        contact_shadow=None
                        if shadow_contacts:
                            contact_shadow=shadow_execution(ball_state,carrier,i,receiver)
                        ball_state,terminal=ball_logic.trace_pass(ball_state,(ux,uy),distance)
                        x,y,z=ball_state.position
                        lateral=-(x-pass_origin[0])*uy+(y-pass_origin[1])*ux
                        arrival=math.hypot(*ball_state.velocity)
                        reachable=(distance<=0 or terminal is not None and terminal['kind']=='target') and abs(lateral)<=.8 and z<=1.5
                        complete=reachable
                        elapsed=ball_state.elapsed
                        execution=dict(launch_speed_ms=round(launch,2),arrival_speed_ms=round(arrival,2),flight_seconds=round(elapsed,2),lateral_error_m=round(lateral,2),bobble=bobble,reachable=reachable,end_xyz=list(ball_state.position),terminal=terminal)
                        if contact_shadow is not None: execution['contact_shadow']=contact_shadow
                    # High deliveries may be contested at their destination, not the passer's location.
                    high_kind = 'goalkeeper launch' if role(carrier)=='GK' and kind=='chipped' else 'chipped pass' if kind=='chipped' else None
                    if high_kind:
                        candidates=[d for d in defenders if d in line[j]]
                        if candidates:
                            weights=[math.exp(-5*(defensive_depth(d,j)-(1-depth))**2-1.8*(lane(d)+lane(receiver))**2) for d in candidates]
                            opponent=aerial_rng.choices(candidates,weights)[0]
                            if aerial_rng.random()<(.95 if launch else .34)*weights[candidates.index(opponent)]*(.7+.6*direct[i]):
                                locate(i,depth,attack_width(receiver,i),action='pass_reception')
                                winner,event=aerial_duel(receiver,opponent,high_kind,clamp(.5+(aerial_skill(receiver)-aerial_skill(opponent))/140,.12,.88))
                                if winner is None: break
                                complete=winner==receiver
                                event['outcome']='directed header' if aerial_rng.random()<eff(winner,'decision')/100 else 'loose ball'
                                if event['outcome']=='loose ball':
                                    coordinated['second_ball_contests']+=1
                                    event['recovery_team']=sides[i] if aerial_rng.random()<(.65 if complete else .35) else sides[j]
                                else: event['recovery_team']=sides[i] if complete else sides[j]
                                record_pass(carrier,receiver,kind,complete,'build_up',pass_origin)
                                if long_shadow is not None: pass_events[-1]['contact_shadow']=long_shadow
                                if event['recovery_team']==sides[j]:
                                    next_transition=j; turnovers[i].append((minute,lane(receiver))); break
                                carrier=receiver if complete and event['outcome']=='directed header' else choose(options,[coverage(k,lane(receiver),True,i)*eff(k,'decision') for k in options])
                                holder=carrier
                                continue

                    record_pass(carrier,receiver,kind,complete,'build_up',pass_origin)
                    if long_shadow is not None: pass_events[-1]['contact_shadow']=long_shadow
                    if execution is not None: pass_events[-1]['physics']=execution
                    if not complete:
                        if execution is not None:
                            pass_events[-1]['end_xy']=list(ball_state.position[:2])
                            if terminal is not None and terminal['side'] is not None:
                                next_transition=physical_path(i,carrier,pass_origin,terminal,'misplaced pass','short')
                                break
                        elif inaccurate_path(i,depth,attack_width(receiver,i),'misplaced pass',eff(carrier,'passing'),pressure,.18 if kind=='short' else .32):
                            next_transition=j; break
                        turnovers[i].append((minute,lane(carrier))); zones[i][{-1:"left",0:"centre",1:"right"}[lane(carrier)]+"_turnovers"]+=1
                        depth=position(receiver,i,"attack")[2]
                        back=[d for d in defenders if d in line[j] and defensive_depth(d,j)<=.55]
                        if depth>=.65 and kind in ('forward','through_ball','chipped') and back and defense_rng.random()<.48:
                            defender=max(back,key=lambda d:coverage(d,-lane(receiver),False,j)*eff(d,'defend'))
                            if not clear_danger(defender,-lane(receiver),pressure): next_transition=intercept(defenders,-lane(receiver),receiver,kind); break
                            else: next_transition=clearance_recovery; break
                        else: next_transition=intercept(defenders,-lane(receiver),receiver,kind)
                        break
                    carrier=receiver
                    # Advance to chance creation when the carrier sees an attacking opening.
                    holder=carrier
                    depth=(ball_state.position[0] if i==0 else 105-ball_state.position[0])/105
                    pressure=max((pressure_reach(d,j) for d in defenders if d in line[j]),default=0)
                    if depth>.48 and timing_rng.random()<clamp((depth-.48)*eff(carrier,'decision')/80*(1-.45*clamp(pressure,0,1)),0,.45):
                        creator=carrier; break
                else:
                    creator=None; next_transition=i; holder=carrier
                sequence_lengths.append(step+1)
            if pending: creator=pending[1]; holder=creator
            if creator is not None: clock+=timing_rng.uniform(1,4) if pending else timing_rng.uniform(4,10)
            advance_shadow(clock)
            if next_restart is not None: continue
            if creator is None: transition=next_transition; continue
            q=p(creator)
            if tempted(creator,i,'simulation',.003):
                stats[creator]['dives']+=1
                if discipline.sees('simulation',referee,discipline_rng.random()):
                    misconduct(creator,i,'diving to win a free kick'); transition=j; continue
                if discipline_rng.random()<.3:
                    # Taken in, he gives what he thinks he saw; otherwise play goes on.
                    stats[creator]['dives_rewarded']+=1
                    award('penalty' if in_box(j) else 'free_kick',i,'simulation'); continue
            counterattack=transition==i; transition=None
            zone=detail.choices([-1,0,1],weights=[(3 if z==lane(creator) else 1)*(1+eff(creator,'decision')/100*(1-mean([coverage(d,-z,False,j) for d in defenders]))) for z in (-1,0,1)])[0]
            wide=zone!=0
            # Opponents face the opposite direction: attacking left meets defensive right.
            local=[coverage(k,-zone,False,j) for k in defenders]
            marker=choose(defenders,[pressure_reach(k,j)*eff(k,'decision')*eff(k,'defend')*(.5+.5*w) for k,w in zip(defenders,local)])
            support=sum(w*math.exp(-4*(defensive_depth(k,j)-.35)**2) for k,w in zip(defenders,local) if k!=marker)
            runners=sum(coverage(k,zone,True,i) for k in attackers if role(k) in ('ST','LW','RW','LM','RM','AM','CM'))
            overload=clamp(runners-support-1,-3,3)
            # Count players close enough to combine or challenge on the actual ball-side flank.
            if restart is None and abs(ball_state.position[1]-34)>=14:
                local_attack=1+sum(math.hypot(105*position(k,i,'attack')[2]-(ball_state.position[0] if i==0 else 105-ball_state.position[0]),34*attack_width(k,i)-(ball_state.position[1]-34)*(1 if i==0 else -1))<=15 for k in attackers if k!=creator and role(k)!='GK')
                local_defend=sum(math.hypot(105*defensive_depth(k,j)-(ball_state.position[0] if j==0 else 105-ball_state.position[0]),34*defensive_width(k,j)-(ball_state.position[1]-34)*(1 if j==0 else -1))<=15 for k in defenders if role(k)!='GK')
                overload=clamp(local_attack-local_defend,-3,3)
                coordinated['wide_overload' if overload>0 else 'wide_underload' if overload<0 else 'wide_even']+=1
            zone_name={-1:'left',0:'centre',1:'right'}[zone]
            zones[i][zone_name+'_attacks']+=1
            stats[marker]['defensive_contests']+=1
            stats[marker][zone_name+'_contests']+=1
            if restart is None and (overload>-.9 or counterattack):
                cover=[d for d in defenders if d!=marker and defensive_depth(d,j)<=.55]
                if cover:
                    helper=max(cover,key=lambda d:coverage(d,-zone,False,j)*eff(d,'decision')*(.5+.5*pressure_reach(d,j)))
                    if defense_rng.random()<.45*coverage(helper,-zone,False,j)*eff(helper,'decision')/100:
                        intervention(marker,'jockeying','attacker delayed')
                        intervention(helper,'covering_runs','space protected')
                        support+=.5; overload=max(-3,overload-.5)
            away=[d for d in defenders if d!=marker and role(d)!='GK']; free=[k for k in attackers if k!=creator and role(k)!='GK']
            if away and free and breach(discipline_rng.choice(away),discipline_rng.choice(free),i,j,.003,{'off-ball holding':1}): continue
            if tempted(marker,j,'off-ball retaliation',.0002):
                stats[marker]['misconduct']+=1
                dismiss(marker,j,discipline_rng.choices(['off-ball retaliation','punching','headbutting','spitting','biting','abusive language'],[8,4,2,1,.3,4])[0]); continue
            if r.random()<.005:
                k=choose(line[i],[.6+.04*p(k)['injury_proneness'] for k in line[i]]); q=p(k); q['injury']=r.randint(1,3); events.append([minute,'injury',sides[i],q['name']]); 
                if not substitute(i,k,True): line[i].remove(k)
                award('dropped_ball',i,'injury stoppage')
                continue
            aerial_edge=max(eff(k,'aerial') for k in attackers)-max(eff(k,'aerial') for k in defenders)
            def anticipation(k):
                return (.6*p(k)['decision']+.4*p(k)['passing'])/100
            if restart is None and not pending and abs(ball_state.position[1]-34)>=7 and (ball_state.position[0] if i==0 else 105-ball_state.position[0])>=52.5:
                side=math.copysign(1,(ball_state.position[1]-34)*(1 if i==0 else -1))
                runners=[k for k in attackers if k!=creator and role(k) in ('ST','LW','RW','LM','RM','AM','CM')]
                used_runners=set(); tracked=set()
                for roles,tw,td in [(('ST',),side*.15,.94),(('LW','RW','LM','RM'),-side*.22,.93),(('AM','CM'),0,.87),(('CM','AM'),0,.79)]:
                    options=[k for k in runners if k not in used_runners and role(k) in roles and (roles[0]!='LW' or attack_width(k,i)*side<0)]
                    if not options: continue
                    k=max(options,key=lambda k:position(k,i,'attack')[2]+eff(k,'decision')/200)
                    pos,_,d=position(k,i,'attack'); width=attack_width(k,i)
                    if d<.55 or move_rng.random()>anticipation(k): continue
                    limit=max((ball_state.position[0] if i==0 else 105-ball_state.position[0])/105,1-sorted(defensive_depth(op,j) for op in line[j])[1]) if len(line[j])>=2 else .98
                    tw=max((tw-.12,tw,tw+.12),key=lambda x:min((math.hypot(105*(1-td-defensive_depth(op,j)),34*(x+defensive_width(op,j))) for op in defenders if role(op)!='GK'),default=15)-10*abs(x-tw))
                    td=min(td,limit-.005)
                    distance=math.hypot(105*(td-d),34*(tw-width))
                    fraction=min(1,(8+eff(k,'pace')/8)/max(distance,.01))
                    movement_positions[i][k]=(pos,width+(tw-width)*fraction,d+(td-d)*fraction)
                    movement_targets[i].pop(k,None)
                    used_runners.add(k)
                    coordinated['box_runs']+=1
                    options=[op for op in defenders if role(op)!='GK' and op not in tracked and op!=marker]
                    if options:
                        op=min(options,key=lambda op:math.hypot(105*(1-d-defensive_depth(op,j)),34*(width+defensive_width(op,j))))
                        if defense_rng.random()<anticipation(op):
                            op_pos,ow,od=position(op,j,'defend')
                            _,nw,nd=movement_positions[i][k]
                            movement_positions[j][op]=(op_pos,ow+(-nw-ow)*.5,od+(1-nd-od)*.5)
                            movement_targets[j].pop(op,None)
                            tracked.add(op)
                            coordinated['box_tracking']+=1
            def delivery_chance():
                targets=[k for k in attackers if k!=creator and role(k) in ('ST','LW','RW','LM','RM','AM','CM') and position(k,i,'attack')[2]>=.60]
                if not targets: return 0
                space=max(1-max((math.exp(-math.hypot(105*(1-defensive_depth(d,j)-position(k,i,'attack')[2]),34*(defensive_width(d,j)+attack_width(k,i)))/5) for d in defenders if role(d)!='GK'),default=0) for k in targets)
                # Stable simulated preferred foot; explicit player data overrides the default.
                foot=p(creator).get('foot', 'left' if random.Random(creator+':foot').random()<(.85 if p(creator)['pos']=='LB' else .65 if p(creator)['pos'] in ('LW','LM') else .15 if p(creator)['pos']=='RB' else .25) else 'right')
                natural=(foot=='right')==((ball_state.position[1]-34)*(1 if i==0 else -1)>0)
                bias=(1.35 if role(creator) in ('LB','RB') else 1.20) if natural else .85
                return clamp(bias*(.30+.38*direct[i]+.12*has(creator,'crosser'))*(1+anticipation(creator)*(aerial_edge/100+space-.35))*(1-.35*clamp(pressure_reach(marker,j),0,1)),.05,.80)
            early_delivery=not pending and (restart in ("corner","indirect_free_kick") or (restart is None and abs(ball_state.position[1]-34)>=7 and (ball_state.position[0] if i==0 else 105-ball_state.position[0])>=52.5 and r.random()<delivery_chance()))
            # Each minute samples a possession, then a contest, then a possible shot.
            if not pending and not early_delivery and restart is None and overload<-.5 and pressure_reach(marker,j)>.5:
                holder=creator; transition=i; coordinated["possession_recycles"]+=1; continue
            dribble=not pending and not early_delivery and restart is None and r.random()<clamp(.18+.08*has(creator,'dribbler')+.05*has(creator,'flair')+.025*wide+.10*direct[i]*abs(attack_width(creator,i))*(1-clamp(pressure_reach(marker,j),0,1))-.02*max(0,support-2),.08,.42)
            if dribble:
                pace=eff(creator,'pace'); technique=(eff(creator,'passing')+eff(creator,'finish'))/2; power=eff(creator,'strength'); flair=has(creator,'flair')
                moves=['burst','knock_and_run','body_feint','stepover','shield_and_turn','nutmeg','roulette','drag_back','elastico','rainbow_flick']
                move=move_rng.choices(moves,[pace/4*(1+direct[i]),pace/6*(1+wide)*(1+direct[i]),technique/4,technique/7*(1+flair),0,2*(1+flair),1*(1+flair),5, .5*(1+flair),.08*(1+flair)])[0]
                skill=pace if move in ('burst','knock_and_run') else power if move=='shield_and_turn' else technique
                penalty={'nutmeg':.08,'roulette':.07,'elastico':.12,'rainbow_flick':.22,'stepover':.025}.get(move,0)
            else: skill=0; penalty=0
            attack=skill if dribble else eff(creator,'passing'); defense=eff(marker,'defend')+2*has(marker,'press')+(.18*(eff(marker,'strength')-eff(creator,'strength')) if dribble else 0)+2*has(marker,'blocker')
            success=clamp(.65+(attack-defense)/180+.01*has(creator,'adaptable')-.06*press[j]+.018*overload,.22,.90)
            if dribble:
                if counterattack and not in_box(j) and eff(creator,'pace')>eff(marker,'pace') and breach(marker,creator,i,j,DELIBERATE,{'holding':4,'shirt pull':4,'tactical trip':2,'deliberate handball':.2}): continue
                if move=='body_feint' and challenge_foul(marker,creator,'push',i,j,.04): continue
                tackle=tackle_type(marker,creator)
                success=clamp(success-penalty-(0 if tackle=='contain' else tackle_adjust(marker,creator,tackle)),.15,.90)
            if not pending and not early_delivery and not dribble:
                target=select_receiver(creator,[k for k in attackers if k!=creator],True) if len(attackers)>1 else creator
                kind=pass_type(creator,target,True)
                success=clamp(pass_probability(creator,target,kind)+.018*overload+.01*has(creator,'adaptable'),.35,.99)
            if not pending and not early_delivery:
                stats[creator]['attempts']+=1; stats[creator]['dribbles' if dribble else 'progressive_passes']+=1
                intercepted=read_pass(defenders,target,kind,creator) if not dribble and restart is None else None
                if intercepted is not None:
                    record_pass(creator,target,kind,False,'progression'); transition=intercepted; continue
                physical=shadow_ground(creator,marker,tackle,move) if dribble else None
                complete=restart is not None or r.random()<=success
                if dribble:
                    outcome='beaten defender' if complete else 'forced wide' if tackle=='contain' else move_rng.choice(['dispossessed','heavy touch','forced wide'])
                    if tackle!='contain' and (outcome in ('dispossessed','loose ball retained') or outcome=='beaten defender') and challenge_foul(marker,creator,tackle,i,j): continue
                    out=False
                    if outcome=='dispossessed':
                        out,recover,winner=tackle_recovery(marker,creator,tackle)
                        outcome='dispossessed' if recover else 'loose ball retained'
                    ground_duel(marker,creator,tackle,{'beaten defender':'missed','dispossessed':'won','heavy touch':'miscontrol','forced wide':'contained','loose ball retained':'lost'}[outcome],physical)
                    dribble_events.append(dict(minute=minute,player=creator,defender=marker,technique=move,completed=complete,zone=zone,outcome=outcome))
                    if physical is not None: dribble_events[-1]['contact_shadow']=physical
                    stats[creator]['dribble_'+move]+=1
                if dribble and out: continue
                if not dribble: record_pass(creator,target,kind,complete,'progression')
                if not complete:
                    if dribble and outcome in ('forced wide','loose ball retained'): transition=i; continue
                    if not dribble:
                        transition=intercept(defenders,-lane(target),target,kind); continue
                    transition=clearance_recovery if outcome=='dispossessed' and clear_danger(marker,-zone,.45+max(0,overload)/3) else j; continue
                stats[creator]['completed']+=1; stats[creator]['dribbles_completed' if dribble else 'progressive_passes_completed']+=1
                if not dribble and restart is None: creator=target
            if next_restart is not None: continue
            if restart:
                creator=max(attackers,key=lambda k:p(k)["penalty" if restart=="penalty" else "delivery"]); stats[creator][restart+"s_taken"]+=1
            run=None; runner=None
            if not pending and restart is None and len(attackers)>1:
                eligible=[k for k in attackers if k!=creator and role(k) in ('ST','LW','RW','LM','RM','AM','CM','LB','RB')]
                if eligible and move_rng.random()<.45:
                    runner=move_rng.choices(eligible,[coverage(k,zone,True,i)*(.5+eff(k,'decision')/100)*(1+width_preference[i]*(wide and lane(k)==lane(creator) and lane(k)!=0)) for k in eligible])[0]
                    run=move_rng.choices(['blindside','overlap','support','decoy','underlap','in_behind','drop_deep'],[3,3*(1+width_preference[i]+max(0,overload)) if wide and lane(runner)==lane(creator) and lane(runner)!=0 else 0,4,2,2 if wide else 0,3*(1+press[j]+counterattack),2])[0]
                    movement_events.append(dict(minute=minute,player=runner,carrier=creator,technique=run,zone=zone))
                    stats[runner]['run_'+run]+=1
                    pos,w,d=position(runner,i,'attack'); w=attack_width(runner,i)
                    bx=(ball_state.position[0] if i==0 else 105-ball_state.position[0])/105; by=(ball_state.position[1]-34)/34*(1 if i==0 else -1)
                    side=1 if by>=0 else -1
                    targets={'overlap':(side*.94,max(d,bx)+.10),'underlap':(by*.45,max(d,bx)+.08),'blindside':(w*.65,d+.10),'in_behind':(w,d+.15),'drop_deep':(w,d-.12),'support':(by,bx-.06),'decoy':(-side*.85,d+.08)}
                    def shift(k,team,phase,tw,td):
                        pos,w,d=position(k,team,phase)
                        w=attack_width(k,team) if phase=='attack' else defensive_width(k,team)
                        d=defensive_depth(k,team) if phase=='defend' else d
                        distance=math.hypot(34*(tw-w),105*(td-d))
                        fraction=min(1,(4+eff(k,'pace')/8)*(.6+eff(k,'decision')/200)/max(distance,.01))
                        movement_positions[team][k]=(pos,clamp(w+(tw-w)*fraction,-.98,.98),clamp(d+(td-d)*fraction,.02,.98))
                        movement_targets[team].pop(k,None)
                    tw,td=targets[run]
                    if run in ('blindside','in_behind','overlap','underlap') and len(line[j])>=2:
                        limit=max(.5,bx,1-sorted(defensive_depth(k,j) for k in line[j])[1])
                        if td>limit and move_rng.random()<eff(runner,'decision')/100:
                            td=min(td,limit-.01)
                    shift(runner,i,'attack',tw,td)
                    rw=attack_width(runner,i); rd=position(runner,i,'attack')[2]
                    available=[k for k in defenders if k!=marker and k in line[j]]
                    if available:
                        tracker=min(available,key=lambda k:math.hypot(105*(defensive_depth(k,j)-(1-rd)),34*(defensive_width(k,j)+rw))/(.5+eff(k,'decision')/100))
                        if defense_rng.random()<eff(tracker,'decision')/100:
                            shift(tracker,j,'defend',-rw,1-rd-.025)
                            intervention(tracker,'tracking_runs','runner tracked')
                        else:
                            shift(tracker,j,'defend',-by*.55,clamp(1-bx-.06,.05,.8))
                            intervention(tracker,'covering_runs','space covered')
                    movement_events[-1]['end_position']=[rd,rw]
                    if run=='overlap' and runner is not None and not early_delivery and lane(runner)==lane(creator) and lane(runner)!=0:
                        intercepted=read_pass(defenders,runner,'forward',creator)
                        complete=intercepted is None and pass_rng.random()<pass_probability(creator,runner,'forward')
                        record_pass(creator,runner,'forward',complete,'progression')
                        if not complete:
                            transition=intercepted if intercepted is not None else j; continue
                        locate(i,position(runner,i,"attack")[2],attack_width(runner,i),action='runner_reception')
                        pass_events[-1]['end_xy']=list(ball_state.position[:2])
                        creator=runner
                        early_delivery=abs(ball_state.position[1]-34)>=7 and (ball_state.position[0] if i==0 else 105-ball_state.position[0])>=52.5 and r.random()<delivery_chance()
            cross=early_delivery; candidates=attackers
            shooter=choose(candidates,[(3 if role(k)=='ST' else 1.6 if role(k) in ('LW','RW','AM') else .35 if role(k) in ('CB','LB','RB') else .8)*(eff(k,'aerial')/65 if cross else eff(k,'finish')/65)*(1.15 if cross and has(k,'aerial') else 1)*coverage(k,zone,True,i) for k in candidates])
            if cross and restart is None:
                central=[k for k in candidates if k!=creator and abs(attack_width(k,i))<.6]
                if central and shooter not in central: shooter=max(central,key=lambda k:eff(k,"aerial")*coverage(k,0,True,i))
                if not central: cross=False
            if restart in ("penalty","direct_free_kick"): shooter=creator
            delivery=None; second_ball=False
            if pending: shooter=creator; cross=False; second_ball=True; coordinated["rebound_chances" if pending[2]=="goalkeeper rebound" else "clearance_chances"]+=1
            if cross:
                depth=(ball_state.position[0] if i==0 else 105-ball_state.position[0])/105
                width=(ball_state.position[1]-34)/34*(1 if i==0 else -1)
                opponents=[k for k in defenders if k in line[j] and role(k)!='GK']
                def marking_distance(k,d):
                    return math.hypot(105*(1-position(k,i,'attack')[2]-defensive_depth(d,j)),34*(-attack_width(k,i)-defensive_width(d,j)))
                def space(k):
                    return min((marking_distance(k,d) for d in opponents),default=15)
                nearest=min((math.hypot(105*(1-depth-defensive_depth(d,j)),34*(-width-defensive_width(d,j))) for d in opponents),default=5)
                pressure=clamp((5-nearest)/3,0,1)
                if restart is None:
                    options=[k for k in central if position(k,i,'attack')[2]>=.60]
                    if options:
                        shooter=choose(options,[(1+space(k)/8)*(eff(k,'finish')+eff(k,'aerial'))*(1+eff(creator,'decision')/100*space(k)/10) for k in options])
                marker=min(opponents,key=lambda d:marking_distance(shooter,d)/(1+eff(d,'decision')/100),default=marker)
                target_depth=position(shooter,i,'attack')[2]
                intelligence=(eff(creator,'decision')/100+anticipation(creator))/2
                kind=pass_rng.choices(['lofted_cross','driven_cross','early_cross','whipped_cross','ground_cross','cutback_cross'],[
                    40*clamp(1+aerial_edge/60,.4,1.6),
                    20*(1+pressure),
                    25*max(0,1-depth)*intelligence if restart is None else 0,
                    15*(1+pressure)*eff(creator,'passing')/75,
                    18*(1+space(shooter)/10)*intelligence if restart is None else 0,
                    45*intelligence if restart is None and depth>.82 and target_depth<depth-.04 else 0])[0]
                coordinated['cross_attempts']+=1
                coordinated['cross_pressure_sum']+=pressure
                stats[creator]['crosses']+=1
                stats[creator]['open_play_crosses' if restart is None else 'set_piece_crosses']+=1
                aerial=kind in ('lofted_cross','early_cross','whipped_cross')
                if restart is None:
                    # Predict a reachable meeting point after the ball is kicked.
                    pos,_,rd=position(shooter,i,'attack'); rw=attack_width(shooter,i)
                    flight=math.hypot(105*(rd-depth),34*(rw-width))/(18 if aerial else 24)
                    advance=min(.98-rd,flight*(3+eff(shooter,'pace')/20)*anticipation(shooter)/105)
                    if kind=='cutback_cross': advance=0
                    movement_positions[i][shooter]=(pos,rw,rd+advance)
                    movement_targets[i].pop(shooter,None)
                    coordinated['delivery_runs']+=1
                    if marker in opponents:
                        mp,mw,md=position(marker,j,'defend')
                        distance=math.hypot(105*(1-rd-advance-md),34*(-rw-mw))
                        reach=min(1,flight*(3+eff(marker,'pace')/20)*anticipation(marker)/max(distance,.01))
                        movement_positions[j][marker]=(mp,mw+(-rw-mw)*reach,md+(1-rd-advance-md)*reach)
                        movement_targets[j].pop(marker,None)
                skill='aerial' if aerial else 'decision'
                duel=clamp(.5+(eff(shooter,skill)-eff(marker,skill))/140+(space(shooter)-3)/35,.12,.88)
                # Delivery pressure is separate from marking the receiver.
                x=ball_state.position[0]/105 if j==0 else 1-ball_state.position[0]/105
                y=(ball_state.position[1]-34)/34*(1 if j==0 else -1)
                dx=1-position(shooter,i,"attack")[2]-x
                dy=-attack_width(shooter,i)-y
                def cross_contact(k):
                    px=defensive_depth(k,j)-x
                    py=defensive_width(k,j)-y
                    t=clamp((105**2*px*dx+34**2*py*dy)/(105**2*dx*dx+34**2*dy*dy+1e-9),0,1)
                    distance=math.hypot(105*(px-t*dx),34*(py-t*dy))
                    reach=math.exp(-max(0,distance-(2+eff(k,'pace')/15)*(1+press[j]))/(2+eff(k,'pace')/20))*(1-.65*t if aerial else 1)*(1-.25*t if kind in ('driven_cross','whipped_cross') else 1)
                    return reach,t
                cross_origin=list(ball_state.position[:2])
                sign=1 if i==0 else -1
                rd=position(shooter,i,'attack')[2]; rw=attack_width(shooter,i)
                target=(105*(rd if i==0 else 1-rd),34+sign*34*rw)
                skill=(eff(creator,'passing')+eff(creator,'technique'))/200
                cross_launch=None; contact_shadow=None
                if shadow_contacts:
                    # Copy the strike RNG: a blocked legacy delivery did not consume it.
                    copied_rng=random.Random()
                    copied_rng.setstate(cross_physics_rng.getstate())
                    cross_launch=ball_logic.launch_delivery(cross_origin,target,kind,skill,pressure,copied_rng,i)
                    contact_shadow=shadow_execution(cross_launch[0],creator,i,shooter,tuple(dict.fromkeys((shooter,marker))),action='cross',direct_goal=restart!='indirect_free_kick')
                blocker=max((k for k in defenders if k in line[j] and role(k)!='GK'),key=lambda k:cross_contact(k)[0]*(eff(k,'defend')+eff(k,'decision')),default=None)
                if restart is None and blocker is not None and defense_rng.random()<.35*cross_contact(blocker)[0]*(eff(blocker,'defend')+eff(blocker,'decision'))/150:
                    coordinated['cross_stage_blocked']+=1
                    delivery=record_pass(creator,shooter,kind,False,'cross'); intervention(blocker,'cross_blocks','delivery stopped')
                    if contact_shadow is not None: delivery['contact_shadow']=contact_shadow
                    t=cross_contact(blocker)[1]
                    locate(j,x+t*dx,y+t*dy,action='shot_block')
                    angle=math.atan2(34*dy,105*dx)+restart_rng.uniform(-math.pi*.75,math.pi*.75)
                    # Under pressure near the byline, a defender can deliberately concede a corner.
                    distance=restart_rng.uniform(3,35)
                    corner_intent=x+t*dx<1/3 and defense_rng.random()<eff(blocker,'decision')/100
                    if corner_intent:
                        # Aim beyond the post at the whole-ball exit plane, not into our own goal.
                        contact_x=105*(x+t*dx); contact_y=34*(y+t*dy)
                        aim_y=math.copysign(max(abs(contact_y),6+restart_rng.uniform(0,5)),contact_y or y or 1)
                        angle=math.atan2(aim_y-contact_y,-contact_x-ball_logic.BALL_RADIUS)
                        distance=max(restart_rng.uniform(25,50),math.hypot(contact_x+ball_logic.BALL_RADIUS,aim_y-contact_y)+.2)
                    origin=list(ball_state.position[:2])
                    sign=1 if j==0 else -1
                    ball_state,terminal=ball_logic.trace_clearance(origin,(sign*distance*math.cos(angle),sign*distance*math.sin(angle)),False)
                    delivery['deflection']=dict(end_xyz=list(ball_state.position),terminal=terminal,intent='corner' if corner_intent else 'block')
                    if physical_path(j,blocker,origin,terminal,'deflected cross','cross_deflection') is not None: continue
                    transition=recover_deflection(); continue
                if cross_launch is not None: cross_physics_rng.setstate(copied_rng.getstate())
                ball_state,execution=ball_logic.trace_cross(cross_origin,target,kind,skill,pressure,cross_physics_rng,i,launch=cross_launch)
                if contact_shadow is not None: execution['contact_shadow']=contact_shadow
                terminal=execution['terminal']
                if terminal is not None and terminal.get('side') is not None:
                    coordinated['cross_stage_inaccurate']+=1
                    delivery=record_pass(creator,shooter,kind,False,'cross',cross_origin)
                    delivery['physics']=execution
                    delivery['end_xy']=list(ball_state.position[:2])
                    physical_path(i,creator,cross_origin,terminal,'overhit cross','cross',restart!='indirect_free_kick')
                    continue
                accurate=execution['reachable']
                complete=accurate and r.random()<=duel
                contested=accurate and aerial and aerial_rng.random()<clamp(.55+.35*coverage(marker,-zone,False,j)-.06*overload-space(shooter)/40,.25,.95)
                if contested:
                    winner,event=aerial_duel(shooter,marker,'cross',clamp(.5+(aerial_skill(shooter)-aerial_skill(marker))/140,.12,.88))
                    if winner is None:
                        coordinated['cross_stage_interrupted']+=1
                        continue
                    complete=winner==shooter
                elif accurate and aerial:
                    complete=aerial_rng.random()<.80
                    coordinated['uncontested_aerial_deliveries']+=1
                coordinated['cross_stage_'+('completed' if complete else 'reception_failed' if accurate else 'inaccurate')]+=1
                delivery=record_pass(creator,shooter,kind,complete,'cross',cross_origin)
                delivery['physics']=execution
                if not complete:
                    delivery['end_xy']=list(ball_state.position[:2])
                    if accurate:
                        if contested: aerial_losses[i]+=1
                        if not clear_danger(marker,-zone,.7+max(0,overload)/3):
                            intervention(marker,'cross_recoveries','ball controlled'); transition=j; continue
                        if next_restart is not None or clearance_recovery!=i: transition=clearance_recovery; continue
                    # A clearance or deflection can fall to an attacker, without completing the cross.
                    if pass_rng.random()>=clamp(.22+.025*overload,.08,.38): continue
                    second_ball=True; cross=False; restart=None; delivery=None
                    shooter=choose(attackers,[eff(k,'decision')*(2 if role(k) in ('ST','AM','CM') else 1) for k in attackers]); creator=shooter
                    events.append([minute,'second_ball',sides[i],p(shooter)['name']])
                else:
                    stats[creator]['crosses_completed']+=1
                    stats[creator]['open_play_crosses_completed' if restart is None else 'set_piece_crosses_completed']+=1
            if not pending and restart not in ("penalty","direct_free_kick") and r.random()>(.72 if restart=='corner' else .84)+.04*has(shooter,'longshot'): continue
            if not cross and not second_ball and creator!=shooter:
                kind=pass_type(creator,shooter,True)
                if offside(shooter,creator,kind):
                    record_pass(creator,shooter,kind,False,'chance_creation'); transition=j; award('indirect_free_kick',j,'offside'); continue
                long_shadow=long_pass_shadow(creator,shooter,kind,press[j])
                intercepted=read_pass(defenders,shooter,kind,creator) if restart is None else None
                if intercepted is not None:
                    record_pass(creator,shooter,kind,False,'chance_creation'); transition=intercepted
                    if long_shadow is not None: pass_events[-1]['contact_shadow']=long_shadow
                    continue
                complete=pass_rng.random()<pass_probability(creator,shooter,kind)
                delivery=record_pass(creator,shooter,kind,complete,'chance_creation')
                if long_shadow is not None: delivery['contact_shadow']=long_shadow
                if not complete:
                    # A deflected final pass can return to the ball carrier.
                    if pass_rng.random()>=.22:
                        transition=clearance_recovery if clear_danger(marker,-zone,.8+max(0,overload)/3,contact=True) else j; continue
                    shooter=creator; delivery=None; second_ball=True
            # Shot quality is separate from finishing and goalkeeper ability.
            quality=r.choices([.035,.085,.16,.32,.52],[30,36,23,9,2])[0]; quality=clamp(quality*(.8+eff(creator,'decision')/250)*(1.1-eff(marker,'defend')/500),.015,.65)
            error=restart is None and detail.random()<.035*(1.5-eff(marker,'decision')/100)*clamp(1+.12*overload+.25*(1-player_fit(P[marker],role(marker))),.6,1.6)
            if error: quality=min(.65,quality*1.5); stats[marker]['errors_to_shot']+=1; events.append([minute,'defensive_error',sides[j],p(marker)['name']])
            if second_ball: quality*=.85
            if delivery and not restart: quality=clamp(quality*{'through_ball':1.55,'cutback':1.40,'backheel':1.08,'early_cross':.9}.get(delivery['technique'],1),.015,.65)
            if restart: quality={'penalty':.76,'direct_free_kick':.065,'corner':.105,'indirect_free_kick':.13}[restart]
            if restart is None and has(shooter,'longshot') and r.random()<.35: quality*=.55
            # Technique is chosen before resolution; cross represents an aerial delivery.
            flair=1+has(shooter,'flair')
            if cross and aerial:
                technique=shot_rng.choices(['header','diving_header','volley','half_volley','overhead_kick'],[75+eff(shooter,'aerial')/10,2,12,10,flair])[0]
            elif restart=='penalty':
                technique=shot_rng.choices(['placed','power','panenka'],[65,34,flair])[0]
            elif restart=='direct_free_kick':
                technique=shot_rng.choices(['curl','power','placed'],[55,30,15])[0]
            else:
                technique=shot_rng.choices(['placed','power','curl','tap_in','half_volley','volley','chip','backheel'],[35+8*has(shooter,'composed'),25+15*has(shooter,'power'),12*flair,15 if quality>=.30 else 0,14,5,2*flair if quality>=.16 else 0,.4*flair if quality>=.16 else 0])[0]
            headed=technique in ('header','diving_header')
            factor={'header':.92,'diving_header':.82,'volley':.90,'half_volley':.95,'overhead_kick':.65,'chip':.90,'backheel':.75,'panenka':.95,'tap_in':1.10}.get(technique,1.0)
            if restart!='penalty': quality=clamp(quality*factor,.008,.76)
            shot=dict(minute=minute,team=sides[i],player=p(shooter)['name'],technique=technique,body_part='head' if headed else 'foot',type=restart or 'open_play',xg=round(quality,4),first_time=cross or technique in ('tap_in','volley','half_volley','backheel'),zone=zone_name,origin=pending[2] if pending else 'second_ball' if second_ball else 'delivery' if delivery else 'individual')
            holder=None
            shot_events.append(shot)
            if creator!=shooter:
                stats[creator]['key_passes']+=1; stats[creator]['xa']+=quality
                if delivery: delivery['shot_index']=len(shot_events)-1; shot['delivery']=delivery['technique']
            if quality>=.30: stats[shooter]['big_chances']+=1
            if restart=='penalty': stats[marker]['penalties_conceded']+=1
            if headed: stats[shooter]['headed_shots']+=1
            stats[shooter]['shots_'+technique]+=1
            zones[i][zone_name+'_shots']+=1; zones[i][zone_name+'_xg']+=quality
            recent[i].append((minute,zone,quality)); xg[i]+=quality; stats[shooter]['shots']+=1; stats[shooter]['xg']+=quality
            gk=keepers[0] if keepers else None; keeper=eff(gk,'keeping') if gk else 25
            # Shadow only: existing chance resolution remains authoritative until calibrated.
            cross_flight=delivery.get('physics') if cross and delivery else None
            origin=tuple(cross_flight['end_xyz']) if cross_flight else ball_state.position
            incoming=tuple(cross_flight['arrival_velocity']) if cross_flight else ball_state.velocity
            if restart=='penalty': origin=(94. if i==0 else 11.,34.,ball_logic.BALL_RADIUS)
            strike=technique
            if technique=='power':
                strike=shot_physics_rng.choices(('power','driven','knuckleball','topspin','dipping'),(55,20,5,12,8))[0]
            elif technique=='curl':
                strike=shot_physics_rng.choices(('curl','finesse','trivela'),(55,40,5*flair))[0]
            elif technique=='placed':
                strike=shot_physics_rng.choices(('placed','driven','backspin'),(80,18,2))[0]
            foot=-1 if p(shooter).get('foot','left' if random.Random(shooter+':foot').random()<(.85 if p(shooter)['pos']=='LB' else .65 if p(shooter)['pos'] in ('LW','LM') else .15 if p(shooter)['pos']=='RB' else .25) else 'right')=='left' else 1
            distance_to_marker=math.hypot(origin[0]-(105*defensive_depth(marker,j) if j==0 else 105*(1-defensive_depth(marker,j))),origin[1]-(34+34*(1 if j==0 else -1)*defensive_width(marker,j)))
            pressure=0 if restart=='penalty' else clamp((5-distance_to_marker)/4,0,1)
            placement=eff(shooter,'penalty' if restart=='penalty' else 'free_kicks' if restart=='direct_free_kick' else 'heading' if headed else 'finish')
            initial,aim=ball_logic.launch_shot(origin,i,strike,eff(shooter,'shot_power'),eff(shooter,'heading' if headed else 'technique'),placement,
                eff(shooter,'composure'),eff(shooter,'balance'),pressure,shot_physics_rng,foot,incoming)
            keeper_attrs=(34+34*(1 if j==0 else -1)*defensive_width(gk,j),*(eff(gk,attr) for attr in ('gk_reflexes','gk_diving','gk_handling','gk_positioning'))) if gk else None
            shadow=ball_logic.shot_shadow(initial,aim,i,shot_physics_rng,keeper_attrs)
            shadow.update(strike=strike,pressure=pressure,contact_height_m=origin[2],incoming_velocity=incoming)
            shot['physics_shadow']=shadow
            if shadow_contacts: shot['contact_shadow']=shadow_execution(initial,shooter,i,action='shot',direct_goal=restart!='indirect_free_kick')
            chance=clamp(quality*math.exp((eff(shooter,'finish')+2*has(shooter,'power')-75)/85-(keeper-75)/85),.008,.85)
            if restart=='penalty': chance=clamp(.76+(p(shooter)['penalty']-75)/300-(keeper-75)/400,.55,.9)
            if restart!='penalty':
                chance=min(.85,chance/((1-clamp(.18*(eff(marker,'defend')/75)*coverage(marker,-zone,False,j)*(1+.25*has(marker,'blocker')),.03,.32))*(1-.025*eff(marker,'decision')/75)))
            if restart!='penalty' and defense_rng.random()<clamp(.18*(eff(marker,'defend')/75)*coverage(marker,-zone,False,j)*(1+.25*has(marker,'blocker')),.03,.32):
                shot['outcome']='blocked'; stats[shooter]['shots_blocked']+=1; intervention(marker,'shot_blocks','shot stopped')
                # Resolve contact along the shot's path towards goal, not at the shooter.
                sx=ball_state.position[0]/105 if j==0 else 1-ball_state.position[0]/105
                sy=(ball_state.position[1]-34)/34*(1 if j==0 else -1)
                t=clamp((105**2*(defensive_depth(marker,j)-sx)*(-sx)+34**2*(defensive_width(marker,j)-sy)*(-sy))/(105**2*sx*sx+34**2*sy*sy+1e-9),0,1)
                locate(j,sx*(1-t),sy*(1-t),action='shot_contact')
                if deflect_path(j,'blocked shot',35*{'power':1.25,'volley':1.15,'chip':.55,'tap_in':.65}.get(technique,1),25,math.atan2(-(ball_state.position[1]-34)*(1 if j==0 else -1),-max(.5,ball_state.position[0] if j==0 else 105-ball_state.position[0])),eff(marker,'defend')): pass
                else: transition=clearance_recovery if clear_danger(marker,-zone,.85) else j
            elif r.random()<chance:
                if restart!='penalty' and defense_rng.random()<.025*eff(marker,'decision')/75:
                    shot['outcome']='goal_line_block'; stats[shooter]['on_target']+=1; intervention(marker,'goal_line_clearances','goal prevented'); transition=goal_line_deflection(marker); continue
                shot['outcome']='goal'; stats[shooter]['goals_'+technique]+=1
                zones[i][zone_name+'_goals']+=1
                score[i]+=1; stats[shooter]['goals']+=1;
                if error: stats[marker]['errors_to_goal']+=1
                if gk: stats[gk]['goals_conceded']+=1
                if restart: stats[shooter][restart+'_goals']+=1
                stats[shooter]['on_target']+=1; assist=creator if creator!=shooter else None
                if assist:
                    stats[assist]['assists']+=1
                    if delivery: delivery['goal_assist']=True; stats[assist]['assists_'+delivery['technique']]+=1
                goals.append(dict(minute=minute,team=sides[i],player=p(shooter)['name'],type=restart or 'open_play',technique=technique,assist=p(assist)['name'] if assist else None)); events.append([minute,'goal',sides[i],p(shooter)['name']])
                award('kick_off',j,'goal scored')
                q=p(shooter)
                if discipline_rng.random()<.006*(1+.6*has(shooter,'flair'))*misconduct_risk(shooter)*(1+.5*(minute>=75 and score[i]-score[j]==1)):
                    misconduct(shooter,i,discipline_rng.choices(['removing shirt during celebration','provocative celebration','mask celebration','climbing perimeter fence'],[12,4,1,1])[0])
            else:
                if quality>=.30: stats[shooter]['big_chances_missed']+=1
                if restart=='penalty': stats[shooter]['penalties_missed']+=1
                if r.random()<.34:
                    shot['outcome']='saved' if gk else 'goal_line_block'
                    stats[shooter]['on_target']+=1
                    if gk: stats[gk]['saves']+=1
                    if gk:
                        force={'power':1.4,'volley':1.25,'half_volley':1.1,'chip':.55,'tap_in':.65}.get(technique,1)
                        control=clamp(keeper/85,.45,1.2)
                        save_type=restart_rng.choices(['caught','collected','parried_safe','parried_danger','fumble','fingertip'],[32*control/force,15*control/force,24*force,15*force/control,3/control,11*force])[0]
                        shot['save_type']=save_type; stats[gk]['save_'+save_type]+=1
                        transition=j
                        if save_type in ('caught','collected'): locate(j,.025,0,action='keeper_catch')
                        else:
                            dx,dy={'parried_safe':(restart_rng.uniform(-.09,.10),.38),'parried_danger':(restart_rng.uniform(-.04,.07),.12),'fumble':(.025,.04),'fingertip':(-.055,.18)}[save_type]
                            placement=restart_rng.uniform(-.108,.108)  # estimated on-target placement within goal width
                            shot['placement']=placement
                            locate(j,.025,placement,action='keeper_parry')
                            if not ball_path(j,dx*force*restart_rng.uniform(.5,1.5),dy*force*restart_rng.uniform(-1,1),'save '+save_type):
                                x=max(attackers,key=lambda k:coverage(k,zone,True,i)*eff(k,'decision'))
                                y=max(defenders,key=lambda k:coverage(k,-zone,False,j)*eff(k,'decision'))
                                attack=coverage(x,zone,True,i)*eff(x,'decision'); defend=coverage(y,-zone,False,j)*eff(y,'decision')
                                if restart_rng.random()<attack/(attack+defend*(2 if save_type=='parried_safe' else 1)):
                                    transition=i; clearance_chance=(i,x,'goalkeeper rebound'); shot['recovery']=sides[i]
                                else:
                                    shot['recovery']=sides[j]
                                    if clear_danger(y,-zone,.95): transition=clearance_recovery if clearance_recovery is not None else j
                    else:
                        intervention(marker,'goal_line_clearances','goal prevented'); transition=goal_line_deflection(marker)
                else:
                    shot['outcome']=shot_rng.choices(['blocked','wide','over','woodwork','mishit'],[0,35,24,5,6])[0]
                    stats[shooter]['shots_'+shot['outcome']]+=1
                    if shot['outcome'] in ('wide','over'): award('goal_kick',j,'missed shot')
                    elif shot['outcome']=='mishit':
                        if not inaccurate_path(i,1,0,'mishit shot',eff(shooter,'finish'),press[j],.55): transition=j
                    else: # Woodwork: the ball rebounds into the field, not automatic keeper possession.
                        post=restart_rng.choice([-.108,.108])
                        locate(j,0,post,action='woodwork')  # shot reaches the post before rebounding
                        if not ball_path(j,restart_rng.uniform(.03,.18),restart_rng.uniform(-.25,.25),'woodwork rebound'):
                            x=max(attackers,key=lambda k:coverage(k,zone,True,i)*eff(k,'decision'))
                            y=max(defenders,key=lambda k:coverage(k,-zone,False,j)*eff(k,'decision'))
                            attack=coverage(x,zone,True,i)*eff(x,'decision'); defend=coverage(y,-zone,False,j)*eff(y,'decision')
                            if restart_rng.random()<attack/(attack+defend):
                                transition=i; clearance_chance=(i,x,'woodwork rebound')
                            else: transition=clearance_recovery if clear_danger(y,-zone,.85) else j
            if gk: stats[gk]['xg_faced']+=quality
    coordinated["max_build_up_actions"]=max(sequence_lengths,default=0)
    coordinated["long_build_up_sequences"]=sum(n>=10 for n in sequence_lengths)
    ratings={}
    for k,st in stats.items():
        st['shots_off_target']=st['shots']-st['on_target']-st['shots_blocked']
        if p(k)['pos']=='GK': st['clean_sheet']=int(st['goals_conceded']==0 and st['minutes']>=60)
    for k,st in stats.items():
        q=p(k); i=0 if k.startswith(h+'/') else 1
        rating=match_rating(st,q['pos'],score[i],score[1-i])
        ratings[k]=round(rating,1)
        if st['yellow']==1 and not st['second_yellow'] and q['yellows']>=5:
            q['ban']=max(q['ban'],1); q['yellows']-=5
        if k in P:
            q['apps']+=1; q['rated_apps']+=1; q['rating_sum']+=ratings[k]; q['goals']+=st['goals']; q['assists']+=st['assists']; q['form']=clamp(.60*q['form']+(1.0+.01*q['ambition'])*(rating-6.8),-3,3)
    advance_shadow(clock,'match_end')
    def distribution(values):
        if not values: return {}
        ordered=sorted(values)
        return {str(q):ordered[round((len(ordered)-1)*q)] for q in (.5,.95,.99,1.)}
    team_stats={t:dict(sum((Counter(st) for k,st in stats.items() if k.startswith(t+'/')),Counter())) for t in sides}
    return dict(physics_shadow=dict(reset_counts=dict(reset_counts),movement_enabled=shadow_movement,movement_samples=shadow_samples,mean_position_error_m=shadow_error/max(1,shadow_samples),max_position_error_m=shadow_max_error,max_speed_ms=shadow_max_speed,max_displacement_excess_m=shadow_max_excess,simulated_seconds=shadow_seconds,tick_metrics=dict(tick_metrics),position_error_distribution=distribution(shadow_errors),active_or_pending_target_error_distribution=distribution(target_errors),target_jump_distribution=distribution(target_jumps),target_changes=len(target_jumps),worst_discrepancies=worst,reset_details=reset_details),ball_events=ball_events,final_ball_xy=list(ball_state.position[:2]),restart_events=restart_events,aerial_events=aerial_events,defensive_events=defensive_events,tackle_events=tackle_events,dribble_events=dribble_events,movement_events=movement_events,pass_events=pass_events,shot_events=shot_events,coordinated=dict(coordinated),tactical_evidence=dict(shots=recent,turnovers=turnovers),phase_formations=dict(zip(sides,phase_shapes)),formations=dict(zip(sides,shapes)),zones={t:dict(zones[i]) for i,t in enumerate(sides)},team_stats=team_stats,day=s['day']+1,home=h,away=a,score=score,xg=[round(x,2) for x in xg],possession=[round(100*x/max(1,sum(poss))) for x in poss],goals=goals,events=events,ratings=ratings,stats={k:dict(v) for k,v in stats.items()})

if __name__=='__main__':
    from main import main
    main()
