import squads, defending
import ball as ball_logic
import duels, discipline, passing, movement
import random, math
from collections import Counter
from players import BENCHES, PROFILE_KEYS, ROSTERS, add_benches, add_universal_attributes, new
from tactics import ENABLE_INSTRUCTIONS, FORMATIONS, MANAGERS, START_SHAPES, TACTICS, diagnose, formation_slots, player_fit, protect_result
from ratings import match_rating
from utils import clamp, mean
from league import table, fixtures, advance, player_totals

def match(s,h,a,r):
    add_benches(s); P=s['players']; detail=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:detail")
    
    shot_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:shots")
    shot_events=[]; pass_events=[]; dribble_events=[]; movement_events=[]; tackle_events=[]; defensive_events=[]; defense_rng=random.Random(r.getstate()[1][1])
    duel_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:duels")
    aerial_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:aerial")
    aerial_events=[]; goal_kick_team=None; next_restart=None; restart_events=[]; restart_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:restarts"); kickoff_team=restart_rng.randrange(2)
    def award(kind,team,reason):
        nonlocal next_restart
        if next_restart is None: next_restart=(kind,team,reason)
    ball=[52.5,34.0]; ball_events=[]
    ball_position=(52.5,34.0,ball_logic.BALL_RADIUS)
    ball_velocity=(0,0,0); ball_spin=(0,0,0); flight_time=0.0
    def locate(team,depth,wide):
        return ball_logic.locate(ball, team, depth, wide)
    def ball_path(team, dx, dy, reason):
        return ball_logic.ball_path(ball, ball_events, minute, sides, award, team, dx, dy, reason)
    def inaccurate_path(team,depth,wide,reason,skill,pressure,spread):
        return ball_logic.inaccurate_path(ball, restart_rng, ball_path, team, depth, wide, reason, skill, pressure, spread)
    def deflect_path(team,reason,incoming,force,angle,skill,proximity=1):
        return ball_logic.deflect_path(restart_rng, ball_path, team, reason, incoming, force, angle, skill, proximity)
    def tackle_path(team,kind,defender,attacker,contested=False):
        return ball_logic.tackle_path(eff, deflect_path, team, kind, defender, attacker, contested)
    def aerial_skill(k):
        return duels.aerial_skill(eff, k)
    def aerial_duel(x,y,context,chance):
        return duels.aerial_duel(contest_foul, aerial_rng, stats, minute, aerial_events, x, y, context, chance)
    def challenge_foul(marker,victim,kind,i,j,base=.26):
        booked=bool(stats[marker]['yellow']); aggression=eff(marker,'aggression')/100
        risk=base*(1+.20*aggression+.14*(press[j]-.5))*((.25+.4*(20-p(marker)['professionalism'])/20) if booked else 1)
        if kind in ('aerial','second-ball','holding','push','tactical trip','obstruction','attacking holding') and in_box(j): risk*=.35
        if discipline_rng.random()>=risk: return False
        q=p(marker); st=stats[marker]
        st['fouls']+=1; stats[victim]['fouls_won']+=1
        if kind in ('standing','sliding','recovery','shoulder','poke','block'): ground_duel(marker,victim,kind,'foul')
        contact_x=ball[0] if i==0 else 105-ball[0]
        contact_y=ball[1]
        distance=math.hypot(105-contact_x,contact_y-34)
        restart='indirect_free_kick' if kind=='obstruction' else 'penalty' if contact_x>=88.5 and abs(contact_y-34)<=20.16 else 'direct_free_kick' if distance<=28 and abs(contact_y-34)<=15 and detail.random()<eff(victim,'decision')/100 else 'free_kick'
        severity=detail.random()+.025*aggression+.002*(q['dirtiness']-10)+.025*(1-eff(marker,'decision')/100)-(.10+.10*q['professionalism']/20)*booked
        straight=severity>1.022
        caution=kind in ('tactical trip','holding') and transition==i or severity>1-.21*referee or (st['fouls']>=3 and detail.random()<.12*referee*(.25 if booked else 1))
        incident=foul_type(marker,victim,severity,straight,caution) if kind in ('standing','sliding','recovery','shoulder','poke','block') else kind
        events.append([minute,'foul',sides[j],q['name'],incident,p(victim)['name']])
        st['foul_'+incident.replace(' ','_')]+=1
        stats[victim]['set_pieces_won']+=1
        coordinated['located_fouls']+=1
        award(restart,i,'physical foul')
        if straight: dismiss(marker,j,'serious foul play: '+incident,3)
        elif caution: caution_player(marker,j,incident)
        return True
    handball_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:handball")
    def handball(k,team,travel,aerial=False):
        if role(k)=='GK': return False
        # Approximate arm exposure during a block, then assess whether it is punishable.
        if handball_rng.random()>=.035*(1.4 if aerial else 1): return False
        stats[k]['arm_contacts']+=1
        if handball_rng.random()>=clamp(.18*(1.5-eff(k,'decision')/100)*min(1,travel/12),.02,.30): return False
        stats[k]['handballs']+=1; stats[k]['fouls']+=1
        penalty=in_box(team)
        stats[k]['handball_penalties']+=int(penalty)
        events.append([minute,'handball',sides[team],p(k)['name']])
        award('penalty' if penalty else 'free_kick',1-team,'handball')
        return True
    def contest_foul(x,y,kind,base):
        offender,victim,t=(y,x,j) if defense_rng.random()<.5 else (x,y,i)
        return challenge_foul(offender,victim,kind,1-t,t,base)
    def in_box(team):
        return ball_logic.in_box(ball, team)
    def tackle_gap(k,attacker):
        _,x,y=movement_positions[j][k]
        _,ax,ay=movement_positions[i][attacker]
        vx,vy=velocities[k]
        avx,avy=velocities[attacker]
        return math.hypot(x-ax+(vx-avx)*.25,y-ay+(vy-avy)*.25)
    def tackle_contact(k,attacker,kind):
        reach={'standing':1.0,'sliding':1.8,'recovery':1.2,'shoulder':.7,'poke':1.3,'block':1.0}.get(kind,0)
        return tackle_gap(k,attacker)<=reach
    def tackle_type(k,attacker):
        gap=tackle_gap(k,attacker)
        if gap>1.8: return 'contain'
        commitment=ball_logic.challenge_commitment(eff(k,'aggression'),eff(k,'bravery'),eff(k,'decision'),p(k)['temperament'],clamp(1-gap/2,0,1),.65 if in_box(j) else .15)
        if duel_rng.random()<(1-commitment)*(1 if in_box(j) else .25):
            return 'contain'
        kinds=['standing','sliding','recovery','shoulder','poke','block']
        weights=[35,8*(.5+commitment)*(1+has(k,'aggressive'))*(.35 if in_box(j) else 1),8*eff(k,'pace')/100*(1+has(attacker,'rapid'))*(.35 if in_box(j) else 1),8*eff(k,'strength')/100*(1+has(k,'physical'))*(.5 if in_box(j) else 1),15*eff(k,'decision')/100,12*(1+has(k,'blocker'))]
        return duel_rng.choices(kinds,[w if tackle_contact(k,attacker,t) else 0 for t,w in zip(kinds,weights)])[0]
    def tackle_adjust(k,attacker,kind):
        return duels.tackle_adjust(eff, k, attacker, kind) if kind!='contain' else 0
    def ground_duel(k,attacker,kind,outcome):
        return duels.ground_duel(stats, minute, tackle_events, k, attacker, kind, outcome)
    move_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:movement")
    pass_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:passes")
    def pass_type(k,receiver,final=False):
        x,y=lane(k),lane(receiver)
        distance,advance,_=pass_geometry(receiver)
        forward=advance/105
        lateral=abs(34*attack_width(receiver,i)-(ball[1]-34)*(1 if i==0 else -1))
        receiver_depth=position(receiver,i,'attack')[2]
        backline=1-sorted(defensive_depth(d,j) for d in line[j])[1] if len(line[j])>=2 else .98
        behind_line=receiver_depth>=backline-.08 and receiver_depth<=backline+.03
        awareness=(eff(k,'decision')+eff(k,'vision'))/200
        high=clamp((press[j]-.35)*2,0,1)
        crowded=mean([coverage(d,-y,False,j) for d in defenders])
        opposite=mean([coverage(d,-x,False,j) for d in defenders])
        space=clamp((opposite-crowded)*3,0,1)
        direct_option=1+awareness*(high+.6*(transition==i))
        types, weights=(['short','forward','backward','switch','through_ball','chipped','backheel','layoff','cutback'],[45 if distance<=25 else 0,25*direct_option if forward>.05 else 0,20 if forward<-.05 else 0,12*(1+awareness*(high+space)) if lateral>=36.576 else 0,(12 if final else 3)*(1+has(k,'vision'))*direct_option if forward>.1 and behind_line else 0,5*direct_option if distance>25 and (high>.4 or forward>.15) else 0,.10*(1+has(k,'flair')) if abs(forward)<.25 and x*y!=-1 else 0,8 if forward<-.05 and role(k)=='ST' else 0,15*(1+awareness*crowded) if final and x and not y and forward<0 else 0])
        return pass_rng.choices(types,weights)[0] if any(weights) else 'forward' if advance>0 else 'backward' if advance<0 else 'short'
    pass_execution=None
    pass_trajectory=None
    def resolve_pass(k,receiver,kind,rng):
        nonlocal pass_execution, pass_trajectory
        pass_execution=None
        pass_trajectory=None
        if kind=='throw_in':
            return rng.random()<pass_probability(k,receiver,kind)
        distance,_,_=pass_geometry(receiver)
        pressure=max((pressure_reach(d,j) for d in line[j] if role(d)!='GK'),default=0)*press[j]
        skill=(eff(k,'technique')+eff(k,'balance')+eff(k,'composure')+eff(k,'passing' if distance<25 else 'long_passing'))/400
        desired=clamp(4+distance*.08,4,8)
        launch=math.sqrt(desired**2+2*ball_logic.ROLL_DECEL*distance)
        launch*=max(.1,1+rng.gauss(0,.035+.12*(1-skill)+.035*pressure))
        bobble=rng.random()<.025*(1-skill)*(1+pressure)
        angle=rng.gauss(0,.008+.025*(1-skill)+.012*pressure)
        loft=kind=='chipped'
        if loft: launch=max(launch,math.sqrt(distance*ball_logic.GRAVITY)*1.15)
        vertical=launch*.65 if loft else .8 if bobble else 0
        spin=(0,0,rng.gauss(0,2*(1-skill)))
        pos=(0,0,ball_logic.BALL_RADIUS)
        vel=(launch*math.cos(angle),launch*math.sin(angle),vertical)
        elapsed=0
        trajectory=[]
        while pos[0]<distance and math.hypot(*vel)>.01 and elapsed<30:
            pos,vel=ball_logic.step_ball(pos,vel,spin,tick,elapsed)
            elapsed+=tick
            trajectory.append((elapsed,pos))
        _,forward,_=pass_geometry(receiver)
        lateral=34*attack_width(receiver,i)-(ball[1]-34)*(1 if i==0 else -1)
        direction=math.atan2(lateral,forward)
        cs,sn=math.cos(direction),math.sin(direction)
        pass_trajectory=[(t,(x*cs-y*sn,x*sn+y*cs,z)) for t,(x,y,z) in trajectory]
        arrival=math.hypot(*vel)
        control=lambda speed: passing.control_probability(eff(receiver,'first_touch'),eff(receiver,'composure'),eff(receiver,'balance'),speed,pressure)
        probability=control(arrival+2*int(bobble)+max(0,pos[2]-.5))
        pass_execution=dict(direction_error_rad=angle,vertical_speed_ms=vertical,spin=spin,lateral_error_m=round(pos[1],2),arrival_height_m=round(pos[2],2),launch_speed_ms=round(launch,2),arrival_speed_ms=round(arrival,2),flight_seconds=round(elapsed,2),bobble=bobble,underhit=pos[0]<distance,pace='underhit' if pos[0]<distance or arrival<3 else 'overhit' if arrival>desired+2 else 'crisp')
        roll=rng.random()
        _,rx,ry=movement_positions[i][receiver]
        vx,vy=velocities[receiver]
        sign=1 if i==0 else -1
        tx=ball[0]+sign*(pos[0]*cs-pos[1]*sn)
        ty=ball[1]+sign*(pos[0]*sn+pos[1]*cs)
        reaction=.2+.5*(1-eff(receiver,'anticipation')/100)
        for t in range(round(elapsed/tick)):
            if t*tick<reaction:
                rx+=vx*tick; ry+=vy*tick
            else:
                rx,ry,vx,vy=movement.step_player(rx,ry,vx,vy,tx,ty,eff(receiver,'pace'),eff(receiver,'acceleration'),eff(receiver,'agility'),tick)
        reach=math.hypot(rx-tx,ry-ty)
        probability=control(arrival+2*int(bobble)+max(0,pos[2]-.5)+math.hypot(vx,vy)*.6)
        failure='underhit' if pos[0]<distance else 'direction' if reach>.8 else 'height' if not loft and pos[2]>1.5 else 'first_touch' if roll>=probability else None
        pass_execution['failure']=failure
        if failure=='first_touch':
            contact_error=1-eff(receiver,'first_touch')/100
            angle_error=rng.gauss(0,.3+contact_error)
            retained=clamp(.15+contact_error+rng.gauss(0,.12),.05,.85)
            vx,vy,vz=vel
            vel=(retained*(vx*math.cos(angle_error)-vy*math.sin(angle_error)),retained*(vx*math.sin(angle_error)+vy*math.cos(angle_error)),abs(vz)*retained)
        if failure:
            while math.hypot(*vel)>.01 and elapsed<30:
                pos,vel=ball_logic.step_ball(pos,vel,spin,tick,elapsed)
                elapsed+=tick
            pass_execution['flight_seconds']=round(elapsed,2)
        pass_execution['local_end_xy']=pos[:2]
        return failure is None
    def record_pass(k,receiver,kind,complete,stage,origin=None):
        nonlocal holder, ball_position, ball_velocity, ball_spin, flight_time, action_duration, pass_execution
        execution=pass_execution; pass_execution=None
        if stage=='build_up' and active_restart and active_restart[0]=='throw_in' and chain==step==0:
            kind='throw_in'
        e=dict(minute=minute,team=sides[i],player=p(k)['name'],recipient=p(receiver)['name'] if receiver else None,technique=kind,completed=complete,stage=stage)
        e["start_xy"]=ball.copy() if origin is None else origin
        if receiver and kind!='throw_in' and stage!='cross':
            advance=105*position(receiver,i,'attack')[2]-(e['start_xy'][0] if i==0 else 105-e['start_xy'][0])
            lateral=abs(34*attack_width(receiver,i)-(e['start_xy'][1]-34)*(1 if i==0 else -1))
            distance=math.hypot(advance,lateral)
            e.update(distance=round(distance,2),direction='forward' if advance>2 else 'backward' if advance<-2 else 'sideways',length='short' if distance<10 else 'medium' if distance<=30 else 'long',switch=lateral>=36.576,progressive=advance>=10 and position(receiver,i,'attack')[2]>=.5)
            for category in ('direction','length'):
                stats[k]['pass_'+category+'_'+e[category]]+=1
            for category in ('switch','progressive'):
                stats[k]['geometric_'+category]+=int(e[category])
                stats[k]['geometric_'+category+'_completed']+=int(e[category] and complete)
        if execution: e.update(execution)
        if not complete and kind!='throw_in' and stage!='cross':
            e['failure']=e.get('failure') or 'interception_or_contest'
            coordinated['pass_failure_'+e['failure']]+=1
        holder=receiver if complete else None
        if complete and receiver:
            locate(i,position(receiver,i,"attack")[2],attack_width(receiver,i))
            e["end_xy"]=ball.copy()
            if execution and stage!='cross':
                flight_time=execution['flight_seconds']
                extra=max(0,flight_time-action_duration)
                action_duration=max(0,action_duration-flight_time)
                holder=None
                if extra: advance_time(extra)
                holder=receiver
                ball_position=(*ball,ball_logic.BALL_RADIUS)
                ball_velocity=(0,0,0)
            elif kind not in ('chipped','throw_in') and stage!='cross':
                dx,dy=(b-a for a,b in zip(e["start_xy"],e["end_xy"]))
                distance=math.hypot(dx,dy)
                if distance>.1:
                    speed=execution['launch_speed_ms'] if execution else math.sqrt(2*ball_logic.ROLL_DECEL*distance+36)
                    ball_position=(*e["start_xy"],ball_logic.BALL_RADIUS)
                    ball_velocity=(speed*dx/distance,speed*dy/distance,.8 if execution and execution['bobble'] else 0)
                    ball_spin=(0,0,0); flight_time=0.0
                    holder=None
                    while math.hypot(ball_position[0]-e["start_xy"][0],ball_position[1]-e["start_xy"][1])<distance and math.hypot(*ball_velocity)>0:
                        ball_position,ball_velocity=ball_logic.step_ball(ball_position,ball_velocity,ball_spin,tick,flight_time)
                        flight_time+=tick
                    e["flight_seconds"]=round(flight_time,2)
                    e["arrival_speed_ms"]=round(math.hypot(*ball_velocity),2)
                    extra=max(0,flight_time-action_duration)
                    action_duration=max(0,action_duration-flight_time)
                    if extra: advance_time(extra)
                    holder=receiver
                    ball_position=(*ball,ball_logic.BALL_RADIUS)
                    ball_velocity=(0,0,0)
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
                    P[slot]=q
                if 'acceleration' not in P[slot]: add_universal_attributes(P[slot],slot)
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
    movement_positions=[{},{}]; movement_targets=[{},{}]; velocities={}; distance_covered=Counter(); top_speeds=Counter(); sprint_distance=Counter(); workload=Counter()
    def set_position(k,team,pos,wide,depth,reset=False):
        target=(pos,clamp(105*(depth if team==0 else 1-depth),0,105),clamp(34*(1+wide if team==0 else 1-wide),0,68))
        movement_targets[team][k]=target
        if reset or k not in movement_positions[team]:
            movement_positions[team][k]=target
            velocities[k]=(0,0)
    def move_players(ticks):
        for team in (0,1):
            for k in line[team]:
                if k not in movement_positions[team]: continue
                pos,x,y=movement_positions[team][k]
                _,tx,ty=movement_targets[team][k]
                vx,vy=velocities[k]
                pace,accel,agility=(eff(k,a) for a in ('pace','acceleration','agility'))
                load=recovery=0
                for _ in range(ticks):
                    old_vx,old_vy=vx,vy
                    nx,ny,vx,vy=movement.step_player(x,y,vx,vy,tx,ty,pace,accel,agility,tick)
                    distance=math.hypot(nx-x,ny-y)
                    speed=math.hypot(vx,vy)
                    distance_covered[k]+=distance
                    if speed>=7: sprint_distance[k]+=distance
                    load+=tick*.002+distance*(.002+.004*(speed/7)**2)+.004*math.hypot(vx-old_vx,vy-old_vy)
                    recovery+=tick*.004*max(0,1-speed/2)
                    top_speeds[k]=max(top_speeds[k],speed)
                    x,y=nx,ny
                workload[k]+=load
                q=p(k)
                q['fitness']=clamp(q['fitness']-load*(1.35-q['stamina']/150)+recovery*(1-q['fitness']/100),35,100)
                movement_positions[team][k]=(pos,x,y)
                velocities[k]=(vx,vy)
    def position(k,team,phase):
        if k not in movement_positions[team]:
            return phase_assignments[team][phase].get(k,(role(k),0,.5))
        pos,x,y=movement_positions[team][k]
        return pos,(y-34)/34*(1 if team==0 else -1),x/105 if team==0 else 1-x/105
    def defensive_width(k,team): return position(k,team,"defend")[1]
    def defensive_depth(k,team):
        return position(k,team,"defend")[2]
    def coverage(k,z,attacking,team):
        return movement.coverage(position, defensive_depth, eff, press, instructions, transition, k, z, attacking, team)
    def pressure_reach(k,team):
        return movement.pressure_reach(ball, defensive_width, defensive_depth, eff, k, team)
    def pass_geometry(receiver):
        return passing.pass_geometry(ball, i, j, position, attack_width, line, role, defensive_depth, defensive_width, eff, receiver)
    def pass_probability(k,receiver,kind='short',geometry=None):
        return passing.pass_probability(pass_geometry, pressure_reach, j, line, role, press, eff, difficulty, k, receiver, kind, geometry)
    def select_receiver(k,options,progressive=False):
        return passing.select_receiver(pass_geometry, pass_probability, direct, i, transition, eff, choose, k, options, progressive, wide_space=lambda receiver: width_preference[i]*abs(attack_width(receiver,i))*(1-max((math.exp(-math.hypot(105*(1-defensive_depth(d,j)-position(receiver,i,'attack')[2]),34*(defensive_width(d,j)+attack_width(receiver,i)))/8) for d in line[j] if role(d)!='GK'),default=0)))
    def pressure_order(candidates,team):
        return defending.pressure_order(line, pressure_reach, eff, candidates, team)
    def intervention(k,kind,outcome):
        return defending.intervention(stats, defensive_events, minute, k, kind, outcome)
    def recover_deflection():
        return defending.recover_deflection(position, i, defensive_depth, ball, attack_width, defensive_width, eff, coordinated, j, line, defense_rng)
    def read_pass(candidates,receiver,kind,passer,trajectory=None):
        return defending.read_pass(line, j, role, ball, i, position, attack_width, defensive_depth, defensive_width, eff, defense_rng, locate, press, intervention, deflect_path, recover_deflection, candidates, receiver, kind, passer, trajectory)
    def goal_line_deflection(marker):
        return defending.goal_line_deflection(locate, j, restart_rng, deflect_path, eff, recover_deflection, marker)
    def intercept(candidates,z,receiver,kind):
        active=[k for k in candidates if k in line[j]]
        if not active: return j
        k=defense_rng.choices(active,[coverage(k,z,False,j)*(eff(k,'decision')+eff(k,'defend')) for k in active])[0]
        intervention(k,'blocked_passes' if defense_rng.random()<.10 else 'pass_errors_recovered','possession won')
        depth=position(receiver,i,"attack")[2]
        locate(j,defensive_depth(k,j),defensive_width(k,j))
        if depth>=.65 and clear_danger(k,z,press[i],depth): return clearance_recovery
        return j
    clearance_recovery=None
    def clear_danger(k,z,pressure,depth=.85,contact=False):
        # Clear only when a defender reaches a dangerous ball and lacks a safe outlet.
        if k not in line[j]: return False
        # Reject clearances outside the defensive danger area.
        own_depth=defensive_depth(k,j) if contact else ball[0]/105 if j==0 else 1-ball[0]/105
        if own_depth>.55: return False
        cover=[d for d in line[j] if d!=k and role(d)!='GK']
        outlets=sum(coverage(d,z,False,j) for d in cover if .30<defensive_depth(d,j)<=.55)
        urgency=clamp(.12+.48*depth+.32*pressure+.20*(1-eff(k,'decision')/100)-.055*outlets+.12*direct[j],.08,.95)
        if defense_rng.random()>=urgency: return False
        if contact: locate(j,defensive_depth(k,j),defensive_width(k,j))
        pressure=clamp(pressure,0,1)
        facing_goal=defense_rng.random()<clamp(.2+.4*pressure+.2*depth-.2*eff(k,'decision')/100,.1,.8)
        kind=defense_rng.choices(['short clearance','touchline clearance','long clearance'],[3+5*pressure,2+4*facing_goal,3+3*direct[j]+3*(not facing_goal)*(1-pressure)])[0]
        intervention(k,'clearances',kind)
        coordinated['clearance_'+kind.replace(' ','_')]+=1
        nonlocal clearance_recovery, clearance_chance
        clearance_recovery=None; clearance_chance=None
        if kind=='touchline clearance':
            # Under pressure a clearance aimed sideways can also travel behind goal.
            dx=defense_rng.uniform(-.35,.35) if facing_goal else defense_rng.uniform(0,.35)
            wide=(ball[1]-34)/34*(1 if j==0 else -1)
            ball_path(j,dx,1.1 if wide>=0 else -1.1,'emergency clearance'); return True
        a=[d for d in line[i] if role(d)!='GK']; b=[d for d in line[j] if role(d)!='GK']
        if not a or not b: return True
        # Travel to the landing area before resolving the second ball.
        distance=defense_rng.uniform(8,22) if kind=='short clearance' else defense_rng.uniform(30,60)
        dx=distance/105
        if facing_goal: dx*=defense_rng.uniform(-.35,1)
        if ball_path(j,dx,defense_rng.uniform(-distance*.65,distance*.65)/34,kind): return True
        landing=(ball[1]-34)/34*(1 if j==0 else -1)
        def weight(d,t): return coverage(d,landing if t==j else -landing,t==i,t)*(.5+eff(d,'decision')/100)
        x=defense_rng.choices(a,[weight(d,i) for d in a])[0]; y=defense_rng.choices(b,[weight(d,j) for d in b])[0]
        coordinated['second_ball_contests']+=1; coordinated['clearance_contests']+=1
        skill='jumping_reach' if kind=='long clearance' else 'strength'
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
    tick=0.1
    simulation_ticks=0
    clock=0.0
    action_duration=0.0
    def advance_time(seconds):
        nonlocal clock, simulation_ticks, ball_position, ball_velocity, ball_spin, flight_time
        ticks=max(1,round(seconds/tick))
        defending_team=1-possession_team
        if holder in movement_positions[possession_team] and next_restart is None:
            candidates=[k for k in line[defending_team] if k in movement_positions[defending_team] and role(k)!='GK']
            for _ in range(ticks):
                _,x,y=movement_positions[possession_team][holder]
                vx,vy=velocities[holder]
                if candidates:
                    k=min(candidates,key=lambda k:math.hypot(movement_positions[defending_team][k][1]-x,movement_positions[defending_team][k][2]-y)/(3+7*eff(k,'pace')/99))
                    saved=movement_targets[defending_team][k]
                    movement_targets[defending_team][k]=(saved[0],clamp(x+vx*.2,0,105),clamp(y+vy*.2,0,68))
                    move_players(1)
                    movement_targets[defending_team][k]=saved
                else: move_players(1)
        else: move_players(ticks)
        if holder in movement_positions[possession_team] and next_restart is None:
            _,x,y=movement_positions[possession_team][holder]
            ball[:]=[x,y]
            ball_position=(x,y,ball_logic.BALL_RADIUS)
            ball_velocity=(*velocities[holder],0)
            ball_spin=(0,0,0); flight_time=0.0
        else:
            ball_position=(*ball,ball_logic.BALL_RADIUS)
            ball_velocity=(0,0,0); ball_spin=(0,0,0); flight_time=0.0
        simulation_ticks+=ticks
        clock=round(clock+ticks*tick,1)
    timing_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:timing"); sequence_lengths=[]
    for minute in range(1,91):
        for t in (0,1):
            desire=protect_result(minute,score[t]-score[1-t],strength[1-t]-strength[t],ranks[sides[t]]-ranks[sides[1-t]],points[sides[1-t]]-points[sides[t]],s['day'])
            if line[t] and waste_rng.random()<.14*desire:
                k=waste_rng.choices(line[t],weights=[(4 if p(k)['pos'] in ('GK','LB','RB') else 1)*misconduct_risk(k) for k in line[t]])[0]
                reason=waste_rng.choice(['delaying restart','kicking ball away','carrying ball away','delaying throw-in']+(['delaying goal kick']*3 if p(k)['pos']=='GK' else []))
                stats[k]['time_wasting_attempts']+=1
                if waste_rng.random()<.32*min(1,misconduct_risk(k)):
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
                stats[k]['minutes']+=1
        if not line[0] or not line[1]: break
        if minute in (1,46): clock=(minute-1)*60
        phase=0
        while clock<minute*60:
            phase+=1
            advance_time(timing_rng.uniform(.5,1.5))  # Control and orientation between actions.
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
                advance_time(timing_rng.uniform(*{"throw_in":(8,20),"corner":(15,30),"goal_kick":(12,25),"kick_off":(8,18),"free_kick":(10,25),"indirect_free_kick":(10,25)}.get(kind,(10,25))))
                if kind=="kick_off": locate(team,.5,0)
                elif kind=="goal_kick": locate(team,.055,0)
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
                    if k not in line[t]: del movement_positions[t][k]
                for k in line[t]:
                    pos,w,d=phase_assignments[t][phase_name].get(k,(p(k)['pos'],0,.055))
                    if phase_name=='attack' and pos in ('LW','RW','LM','RM','LB','RB') and w: w=math.copysign(.65+.33*width_preference[t],w)
                    if phase_name=='attack' and k!=holder and pos!='GK' and len(line[j])>=2:
                        limit=max(.5,(ball[0] if i==0 else 105-ball[0])/105,1-sorted(defensive_depth(opponent,j) for opponent in line[j])[1])
                        d=min(d,limit+.04*(1-eff(k,'decision')/100))
                    if phase_name=='defend' and pos!='GK' and not active_restart:
                        bx=ball[0]/105 if t==0 else 1-ball[0]/105
                        by=(ball[1]-34)/34*(1 if t==0 else -1)
                        cohesion=(eff(k,'teamwork')+eff(k,'positioning')+eff(k,'anticipation'))/300
                        w=clamp(w*(1-.20*cohesion)+.30*by*cohesion,-.98,.98)
                        d=clamp(d+.18*(bx-.5)*cohesion+.08*(press[t]-.5),.04,.92)
                    if active_restart and active_restart[0]=='kick_off' or k not in movement_positions[t]:
                        set_position(k,t,pos,w,min(d,.49) if active_restart and active_restart[0]=='kick_off' else d,reset=True)
                        continue
                    _,old_w,old_d=position(k,t,phase_name)
                    distance=math.hypot(34*(w-old_w),105*(d-old_d))
                    set_position(k,t,pos,w,d)
                    if distance>.01: coordinated['gradual_repositioning']+=1
            for k in line[j]:
                if p(k)['pos']!='GK' and defensive_depth(k,j)>.30 and defense_rng.random()<.045*(p(k)['fitness']/75)*(p(k)['professionalism']/10)*(1+.6*(score[j]>score[i]))*clamp((defensive_depth(k,j)-.30)/.45,.1,1)*(4 if p(k)['pos'] in ('LW','RW') else 1):
                    tracking.add(k); pos,w,d=position(k,j,'defend'); set_position(k,j,pos,w,max(.30,d-(3+eff(k,'pace')/15)/105)); coordinated['recovery_runs']+=1; coordinated['recovery_runs_'+p(k)['pos']]+=1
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
                if len(line[j])>=2 and depth<=max(.5,(ball[0] if i==0 else 105-ball[0])/105,1-sorted(defensive_depth(d,j) for d in line[j])[1]): return False
                if defense_rng.random()>=risk: return False
                stats[receiver]['offsides']+=1
                intervention(max(back,key=lambda d:eff(d,'decision')),'offsides_provoked','offside')
                return True
            # Each minute contains several short possession chains. A failed pass ends its chain.
            creator=None; restart=None; next_transition=None
            if active_restart and active_restart[0] in ('corner','penalty','direct_free_kick'):
                restart=active_restart[0]; creator=max(attackers,key=lambda k:p(k)['delivery'])
            for chain in range(0 if pending or restart else 1):
                if next_restart is not None: break
                if holder in line[i]:
                    carrier=holder; coordinated['retained_carrier_phases']+=1
                else:
                    bx=ball[0]/105 if i==0 else 1-ball[0]/105
                    by=(ball[1]-34)/34*(1 if i==0 else -1)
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
                    action_duration=timing_rng.uniform(2,6)*(1.15-.3*press[j])
                    advance_time(action_duration)
                    options=[k for k in attackers if k!=carrier]
                    # Nearby teammates create distinct supporting angles around the ball.
                    if not (kick and step==0):
                        bx=ball[0]/105 if i==0 else 1-ball[0]/105
                        by=(ball[1]-34)/34*(1 if i==0 else -1)
                        available=[k for k in options if math.hypot(105*(position(k,i,'attack')[2]-bx),34*(attack_width(k,i)-by))<=30]
                        for dx,dy in ((-10,0),(5,-12),(5,12)):
                            if not available: break
                            td=clamp(bx+dx/105,.03,.97); tw=clamp(by+dy/34,-.95,.95)
                            if len(line[j])>=2: td=min(td,max(bx,.5,1-sorted(defensive_depth(d,j) for d in line[j])[1]))
                            k=min(available,key=lambda k:math.hypot(105*(position(k,i,'attack')[2]-td),34*(attack_width(k,i)-tw))/(.5+(eff(k,'off_the_ball')+eff(k,'teamwork')+eff(k,'anticipation'))/300))
                            available.remove(k)
                            pos,ow,od=position(k,i,'attack')
                            distance=math.hypot(105*(td-od),34*(tw-ow))
                            set_position(k,i,pos,tw,td)
                            coordinated['support_moves']+=int(distance>.5)
                    receiver=select_receiver(carrier,options)
                    nearby=pressure_order(defenders,j)[:2]
                    pressure=press[j]*mean([pressure_reach(k,j)*p(k)['fitness']/100 for k in nearby])
                    trigger=eff(carrier,'decision')<75 or step==0
                    if trigger and len(nearby)>=2: coordinated['press_triggers']+=1
                    # Take-ons during build-up replace a pass, rather than adding free progression.
                    if not (kick and step==0) and role(carrier)!='GK' and nearby and move_rng.random()<0.78*clamp(.048+.035*has(carrier,'dribbler')+.018*has(carrier,'flair')+.012*(role(carrier) in ('LW','RW','LM','RM')),.02,.15):
                        opponent=nearby[0]
                        pace=eff(carrier,'pace'); technique=(.6*eff(carrier,'dribbling')+.2*eff(carrier,'agility')+.2*eff(carrier,'balance'))
                        move=move_rng.choices(['burst','knock_and_run','body_feint','stepover','nutmeg','roulette','drag_back','elastico','rainbow_flick'],[pace/4,pace/6,technique/4,technique/7*(1+has(carrier,'flair')),2,1,5,.5,.08])[0]
                        skill=pace if move in ('burst','knock_and_run') else technique
                        kind=tackle_type(opponent,carrier)
                        won=move_rng.random()<clamp(.53-tackle_adjust(opponent,carrier,kind)+(skill-eff(opponent,'defend'))/180-.05*pressure-{'nutmeg':.08,'roulette':.07,'elastico':.12,'rainbow_flick':.22}.get(move,0),.15,.85)
                        if kind=='contain':
                            continue
                        outcome='beaten defender' if won else move_rng.choices(['dispossessed','heavy touch','forced backwards'],[65,15,20])[0]
                        stats[carrier]['dribbles']+=1; stats[carrier]['dribble_'+move]+=1; stats[carrier]['dribbles_completed']+=int(won)
                        if outcome=='dispossessed' and duel_rng.random()<.16: outcome='loose ball retained'
                        if tackle_contact(opponent,carrier,kind) and challenge_foul(opponent,carrier,kind,i,j): break
                        out=outcome in ('dispossessed','loose ball retained') and tackle_path(j,kind,opponent,carrier,outcome=='loose ball retained')
                        if out: outcome='dispossessed'
                        ground_duel(opponent,carrier,kind,{'dispossessed':'won','loose ball retained':'lost','beaten defender':'missed','forced backwards':'contained','heavy touch':'miscontrol'}[outcome])
                        dribble_events.append(dict(minute=minute,player=carrier,defender=opponent,technique=move,completed=won,zone=lane(carrier),outcome=outcome))
                        if out: break
                        if won:
                            pos,w,d=position(carrier,i,'attack')
                            set_position(carrier,i,pos,w,min(.97,d+.08))
                            advance_time(1.0)
                            locate(i,position(carrier,i,'attack')[2],attack_width(carrier,i))
                        if outcome=='dispossessed' or outcome=='heavy touch' and move_rng.random()<.65:
                            turnovers[i].append((minute,lane(carrier))); next_transition=j; break
                        continue
                    # Pressing challenges can interrupt a pass before it is attempted.
                    if not (kick and step==0) and role(carrier)!='GK' and nearby and duel_rng.random()<.0455*(.7+pressure):
                        opponent=nearby[0]
                        if transition==i and not in_box(j) and eff(carrier,'pace')>eff(opponent,'pace') and challenge_foul(opponent,carrier,'tactical trip',i,j,.12*misconduct_risk(opponent)): break
                        tackle=tackle_type(opponent,carrier)
                        if tackle=='contain':
                            ground_duel(opponent,carrier,tackle,'contained')
                        else:
                            contact=tackle_contact(opponent,carrier,tackle)
                            if contact and challenge_foul(opponent,carrier,tackle,i,j): break
                            if contact:
                                recover=duel_rng.random()<clamp(.70+.12*(pressure-.5),.55,.85)
                                out=tackle_path(j,tackle,opponent,carrier,not recover)
                                ground_duel(opponent,carrier,tackle,'won' if recover or out else 'lost')
                                if out: break
                                coordinated['second_ball_contests']+=1
                                if recover:
                                    turnovers[i].append((minute,lane(carrier))); next_transition=j; break
                                carrier=receiver; holder=carrier
                            else:
                                ground_duel(opponent,carrier,tackle,'missed')
                            continue
                    from_goal_kick=kick and step==0
                    launch=from_goal_kick and aerial_rng.random()<clamp(.40+.45*(direct[i]-.5)+.20*(press[j]-.5),.15,.80)
                    if from_goal_kick:
                        targets=[k for k in options if position(k,i,"attack")[2]>=.5] if launch else [k for k in options if position(k,i,"attack")[2]<.5]
                        if targets: receiver=choose(targets,[eff(k,'jumping_reach') if launch else eff(k,'passing') for k in targets])
                        kind='chipped' if launch else 'short'
                        coordinated['long_goal_kicks']+=int(launch)
                    else: kind=pass_type(carrier,receiver)
                    if not from_goal_kick and not (active_restart and active_restart[0]=='throw_in' and chain==step==0) and offside(receiver,carrier,kind):
                        record_pass(carrier,receiver,kind,False,'build_up'); next_transition=j; award('indirect_free_kick',j,'offside'); break
                    # A dangerous delivery can be reached by a defender before its intended receiver.
                    pass_origin=ball.copy()
                    depth=position(receiver,i,"attack")[2]
                    back=[d for d in defenders if d in line[j] and defensive_depth(d,j)<=.55]
                    if not from_goal_kick and depth>=.65 and kind in ('forward','through_ball','chipped') and back:
                        defender=max(back,key=lambda d:coverage(d,-lane(receiver),False,j)*eff(d,'defend'))
                        danger=clamp((depth-.5)*.85*coverage(defender,-lane(receiver),False,j)*eff(defender,'defend')/75,.02,.30)
                        if defense_rng.random()<danger and clear_danger(defender,-lane(receiver),pressure+.35,depth,contact=True):
                            record_pass(carrier,receiver,kind,False,'build_up',pass_origin)
                            next_transition=clearance_recovery
                            break
                    complete=resolve_pass(carrier,receiver,kind,r)
                    intercepted=read_pass(defenders,receiver,kind,carrier,pass_trajectory) if not from_goal_kick and not (active_restart and active_restart[0]=='throw_in' and chain==step==0) else None
                    if intercepted is not None:
                        if pass_execution: pass_execution['failure']='interception'
                        record_pass(carrier,receiver,kind,False,'build_up',pass_origin); next_transition=intercepted
                        turnovers[i].append((minute,lane(carrier))); break
                    # High deliveries may be contested at their destination, not the passer's location.
                    high_kind = 'goalkeeper launch' if role(carrier)=='GK' and kind=='chipped' else 'chipped pass' if kind=='chipped' else None
                    if high_kind:
                        candidates=[d for d in defenders if d in line[j]]
                        if candidates:
                            weights=[math.exp(-5*(defensive_depth(d,j)-(1-depth))**2-1.8*(lane(d)+lane(receiver))**2) for d in candidates]
                            opponent=aerial_rng.choices(candidates,weights)[0]
                            if aerial_rng.random()<(.95 if launch else .34)*weights[candidates.index(opponent)]*(.7+.6*direct[i]):
                                locate(i,depth,attack_width(receiver,i))
                                winner,event=aerial_duel(receiver,opponent,high_kind,clamp(.5+(aerial_skill(receiver)-aerial_skill(opponent))/140,.12,.88))
                                if winner is None: break
                                complete=winner==receiver
                                event['outcome']='directed header' if aerial_rng.random()<eff(winner,'decision')/100 else 'loose ball'
                                if event['outcome']=='loose ball':
                                    coordinated['second_ball_contests']+=1
                                    event['recovery_team']=sides[i] if aerial_rng.random()<(.65 if complete else .35) else sides[j]
                                else: event['recovery_team']=sides[i] if complete else sides[j]
                                record_pass(carrier,receiver,kind,complete,'build_up',pass_origin)
                                if event['recovery_team']==sides[j]:
                                    next_transition=j; turnovers[i].append((minute,lane(receiver))); break
                                carrier=receiver if complete and event['outcome']=='directed header' else choose(options,[coverage(k,lane(receiver),True,i)*eff(k,'decision') for k in options])
                                holder=carrier
                                continue

                    delivery=record_pass(carrier,receiver,kind,complete,'build_up',pass_origin)
                    if not complete:
                        if 'local_end_xy' in delivery:
                            tx=105*position(receiver,i,'attack')[2] if i==0 else 105*(1-position(receiver,i,'attack')[2])
                            ty=34*(1+attack_width(receiver,i) if i==0 else 1-attack_width(receiver,i))
                            angle=math.atan2(ty-pass_origin[1],tx-pass_origin[0])
                            dx,dy=delivery['local_end_xy']
                            sign=1 if i==0 else -1
                            if ball_path(i,sign*(dx*math.cos(angle)-dy*math.sin(angle))/105,sign*(dx*math.sin(angle)+dy*math.cos(angle))/34,'loose pass'):
                                next_transition=j; break
                            # Chase the loose ball using live movement rather than assigning an instant winner.
                            contenders=[(t,k) for t in (i,j) for k in line[t] if k in movement_positions[t]]
                            contenders.sort(key=lambda pair: math.hypot(movement_positions[pair[0]][pair[1]][1]-ball[0],movement_positions[pair[0]][pair[1]][2]-ball[1]))
                            contenders=contenders[:6]
                            saved={(t,k):movement_targets[t][k] for t,k in contenders}
                            winner=team=None
                            for elapsed in range(150):
                                for t,k in contenders:
                                    if elapsed*tick>=.2+.5*(1-eff(k,'anticipation')/100):
                                        movement_targets[t][k]=(movement_positions[t][k][0],*ball)
                                advance_time(tick)
                                contacts=[(t,k) for t,k in contenders if math.hypot(movement_positions[t][k][1]-ball[0],movement_positions[t][k][2]-ball[1])<=.8]
                                if contacts:
                                    t,k=min(contacts,key=lambda pair: math.hypot(movement_positions[pair[0]][pair[1]][1]-ball[0],movement_positions[pair[0]][pair[1]][2]-ball[1]))
                                    if defense_rng.random()<passing.control_probability(eff(k,'first_touch'),eff(k,'composure'),eff(k,'balance'),math.hypot(*velocities[k]),float(any(other!=t for other,_ in contacts))):
                                        team,winner=t,k
                                        break
                            for (t,k),target in saved.items(): movement_targets[t][k]=target
                            coordinated['loose_ball_ticks']+=elapsed+1
                            if winner is None:
                                coordinated['unresolved_loose_balls']+=1
                                next_transition=j; break
                            coordinated['second_ball_contests']+=1
                            coordinated['loose_pass_recoveries']+=1
                            if team==i:
                                coordinated['loose_pass_retained']+=1
                                carrier=holder=winner
                                continue
                            intervention(winner,'pass_errors_recovered','possession won')
                            turnovers[i].append((minute,lane(carrier)))
                            own_depth=ball[0]/105 if j==0 else 1-ball[0]/105
                            next_transition=clearance_recovery if own_depth<.35 and clear_danger(winner,-lane(receiver),pressure,1-own_depth) else j
                            break
                        if inaccurate_path(i,depth,attack_width(receiver,i),'misplaced pass',eff(carrier,'passing'),pressure,.18 if kind=='short' else .32):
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
                    depth=(ball[0] if i==0 else 105-ball[0])/105
                    pressure=max((pressure_reach(d,j) for d in defenders if d in line[j]),default=0)
                    if depth>.48 and timing_rng.random()<clamp((depth-.48)*eff(carrier,'decision')/80*(1-.45*clamp(pressure,0,1)),0,.45):
                        creator=carrier; break
                else:
                    creator=None; next_transition=i; holder=carrier
                sequence_lengths.append(step+1)
            if pending: creator=pending[1]; holder=creator
            action_duration=0.0
            if creator is not None:
                action_duration=timing_rng.uniform(1,4) if pending else timing_rng.uniform(4,10)
                advance_time(action_duration)
            if next_restart is not None: continue
            if creator is None: transition=next_transition; continue
            q=p(creator)
            if discipline_rng.random()<.0015*misconduct_risk(creator):
                misconduct(creator,i,'diving to win a free kick'); transition=j; continue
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
            if restart is None and abs(ball[1]-34)>=14:
                local_attack=1+sum(math.hypot(105*position(k,i,'attack')[2]-(ball[0] if i==0 else 105-ball[0]),34*attack_width(k,i)-(ball[1]-34)*(1 if i==0 else -1))<=15 for k in attackers if k!=creator and role(k)!='GK')
                local_defend=sum(math.hypot(105*defensive_depth(k,j)-(ball[0] if j==0 else 105-ball[0]),34*defensive_width(k,j)-(ball[1]-34)*(1 if j==0 else -1))<=15 for k in defenders if role(k)!='GK')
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
            if discipline_rng.random()<.00012*misconduct_risk(marker)*(1+has(marker,'aggressive')):
                stats[marker]['misconduct']+=1
                dismiss(marker,j,discipline_rng.choices(['off-ball retaliation','punching','headbutting','spitting','biting','abusive language'],[8,4,2,1,.3,4])[0]); continue
            if r.random()<.005:
                k=choose(line[i],[.6+.04*p(k)['injury_proneness'] for k in line[i]]); q=p(k); q['injury']=r.randint(1,3); events.append([minute,'injury',sides[i],q['name']]); 
                if not substitute(i,k,True): line[i].remove(k)
                award('dropped_ball',i,'injury stoppage')
                continue
            aerial_edge=max(eff(k,'jumping_reach') for k in attackers)-max(eff(k,'jumping_reach') for k in defenders)
            def anticipation(k):
                return eff(k,'anticipation')/100
            if restart is None and not pending and abs(ball[1]-34)>=7 and (ball[0] if i==0 else 105-ball[0])>=52.5:
                side=math.copysign(1,(ball[1]-34)*(1 if i==0 else -1))
                runners=[k for k in attackers if k!=creator and role(k) in ('ST','LW','RW','LM','RM','AM','CM')]
                used_runners=set(); tracked=set()
                for roles,tw,td in [(('ST',),side*.15,.94),(('LW','RW','LM','RM'),-side*.22,.93),(('AM','CM'),0,.87),(('CM','AM'),0,.79)]:
                    options=[k for k in runners if k not in used_runners and role(k) in roles and (roles[0]!='LW' or attack_width(k,i)*side<0)]
                    if not options: continue
                    k=max(options,key=lambda k:position(k,i,'attack')[2]+eff(k,'decision')/200)
                    pos,_,d=position(k,i,'attack'); width=attack_width(k,i)
                    if d<.55 or move_rng.random()>anticipation(k): continue
                    limit=max((ball[0] if i==0 else 105-ball[0])/105,1-sorted(defensive_depth(op,j) for op in line[j])[1]) if len(line[j])>=2 else .98
                    tw=max((tw-.12,tw,tw+.12),key=lambda x:min((math.hypot(105*(1-td-defensive_depth(op,j)),34*(x+defensive_width(op,j))) for op in defenders if role(op)!='GK'),default=15)-10*abs(x-tw))
                    td=min(td,limit-.005)
                    distance=math.hypot(105*(td-d),34*(tw-width))
                    set_position(k,i,pos,tw,td)
                    used_runners.add(k)
                    coordinated['box_runs']+=1
                    options=[op for op in defenders if role(op)!='GK' and op not in tracked and op!=marker]
                    if options:
                        op=min(options,key=lambda op:math.hypot(105*(1-d-defensive_depth(op,j)),34*(width+defensive_width(op,j))))
                        if defense_rng.random()<anticipation(op):
                            op_pos,ow,od=position(op,j,'defend')
                            _,nw,nd=position(k,i,'attack')
                            set_position(op,j,op_pos,ow+(-nw-ow)*.5,od+(1-nd-od)*.5)
                            tracked.add(op)
                            coordinated['box_tracking']+=1
            def delivery_chance():
                targets=[k for k in attackers if k!=creator and role(k) in ('ST','LW','RW','LM','RM','AM','CM') and position(k,i,'attack')[2]>=.60]
                if not targets: return 0
                space=max(1-max((math.exp(-math.hypot(105*(1-defensive_depth(d,j)-position(k,i,'attack')[2]),34*(defensive_width(d,j)+attack_width(k,i)))/5) for d in defenders if role(d)!='GK'),default=0) for k in targets)
                # Stable simulated preferred foot; explicit player data overrides the default.
                foot=p(creator).get('foot', 'left' if random.Random(creator+':foot').random()<(.85 if p(creator)['pos']=='LB' else .65 if p(creator)['pos'] in ('LW','LM') else .15 if p(creator)['pos']=='RB' else .25) else 'right')
                natural=(foot=='right')==((ball[1]-34)*(1 if i==0 else -1)>0)
                bias=(1.35 if role(creator) in ('LB','RB') else 1.20) if natural else .85
                return clamp(bias*(.30+.38*direct[i]+.12*has(creator,'crosser'))*(1+anticipation(creator)*(aerial_edge/100+space-.35))*(1-.35*clamp(pressure_reach(marker,j),0,1)),.05,.80)
            early_delivery=not pending and (restart in ("corner","indirect_free_kick") or (restart is None and abs(ball[1]-34)>=7 and (ball[0] if i==0 else 105-ball[0])>=52.5 and r.random()<delivery_chance()))
            # Each minute samples a possession, then a contest, then a possible shot.
            if not pending and not early_delivery and restart is None and overload<-.5 and pressure_reach(marker,j)>.5:
                holder=creator; transition=i; coordinated["possession_recycles"]+=1; continue
            dribble=not pending and not early_delivery and restart is None and r.random()<clamp(.18+.08*has(creator,'dribbler')+.05*has(creator,'flair')+.025*wide+.10*direct[i]*abs(attack_width(creator,i))*(1-clamp(pressure_reach(marker,j),0,1))-.02*max(0,support-2),.08,.42)
            if dribble:
                pace=eff(creator,'pace'); technique=(.6*eff(creator,'dribbling')+.2*eff(creator,'agility')+.2*eff(creator,'balance')); power=eff(creator,'strength'); flair=eff(creator,'flair')/100
                moves=['burst','knock_and_run','body_feint','stepover','shield_and_turn','nutmeg','roulette','drag_back','elastico','rainbow_flick']
                move=move_rng.choices(moves,[pace/4*(1+direct[i]),pace/6*(1+wide)*(1+direct[i]),technique/4,technique/7*(1+flair),0,2*(1+flair),1*(1+flair),5, .5*(1+flair),.08*(1+flair)])[0]
                skill=pace if move in ('burst','knock_and_run') else power if move=='shield_and_turn' else technique
                penalty={'nutmeg':.08,'roulette':.07,'elastico':.12,'rainbow_flick':.22,'stepover':.025}.get(move,0)
            else: skill=0; penalty=0
            attack=skill if dribble else eff(creator,'passing'); defense=eff(marker,'defend')+2*has(marker,'press')+(.18*(eff(marker,'strength')-eff(creator,'strength')) if dribble else 0)+2*has(marker,'blocker')
            success=clamp(.65+(attack-defense)/180+.01*has(creator,'adaptable')-.06*press[j]+.018*overload,.22,.90)
            if dribble:
                if counterattack and not in_box(j) and eff(creator,'pace')>eff(marker,'pace') and challenge_foul(marker,creator,'holding',i,j,.12*misconduct_risk(marker)): continue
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
                complete=restart is not None or r.random()<=success
                if dribble:
                    if tackle=='contain': complete=False
                    outcome='beaten defender' if complete else 'forced wide' if tackle=='contain' else move_rng.choice(['dispossessed','heavy touch','forced wide'])
                    if outcome=='dispossessed' and duel_rng.random()<.16: outcome='loose ball retained'
                    if tackle_contact(marker,creator,tackle) and challenge_foul(marker,creator,tackle,i,j): continue
                    out=outcome in ('dispossessed','loose ball retained') and tackle_path(j,tackle,marker,creator,outcome=='loose ball retained')
                    if out: outcome='dispossessed'
                    ground_duel(marker,creator,tackle,{'beaten defender':'missed','dispossessed':'won','heavy touch':'miscontrol','forced wide':'contained','loose ball retained':'lost'}[outcome])
                    dribble_events.append(dict(minute=minute,player=creator,defender=marker,technique=move,completed=complete,zone=zone,outcome=outcome))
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
                    runner=move_rng.choices(eligible,[coverage(k,zone,True,i)*(.5+(eff(k,'decision')+eff(k,'off_the_ball')+eff(k,'work_rate'))/300)*(1+width_preference[i]*(wide and lane(k)==lane(creator) and lane(k)!=0)) for k in eligible])[0]
                    run=move_rng.choices(['blindside','overlap','support','decoy','underlap','in_behind','drop_deep','between_lines'],[3,3*(1+width_preference[i]+max(0,overload)) if wide and lane(runner)==lane(creator) and lane(runner)!=0 else 0,4,2,2 if wide else 0,3*(1+press[j]+counterattack),2,3*eff(runner,'off_the_ball')/100])[0]
                    movement_events.append(dict(minute=minute,player=runner,carrier=creator,technique=run,zone=zone))
                    stats[runner]['run_'+run]+=1
                    pos,w,d=position(runner,i,'attack'); w=attack_width(runner,i)
                    bx=(ball[0] if i==0 else 105-ball[0])/105; by=(ball[1]-34)/34*(1 if i==0 else -1)
                    side=1 if by>=0 else -1
                    targets={'overlap':(side*.94,max(d,bx)+.10),'underlap':(by*.45,max(d,bx)+.08),'blindside':(w*.65,d+.10),'in_behind':(w,d+.15),'drop_deep':(w,d-.12),'support':(by,bx-.06),'decoy':(-side*.85,d+.08)}
                    def shift(k,team,phase,tw,td):
                        pos,w,d=position(k,team,phase)
                        w=attack_width(k,team) if phase=='attack' else defensive_width(k,team)
                        d=defensive_depth(k,team) if phase=='defend' else d
                        set_position(k,team,pos,clamp(tw,-.98,.98),clamp(td,.02,.98))
                    if run=='between_lines':
                        backs=[1-defensive_depth(k,j) for k in defenders if role(k) in ('CB','LB','RB','LWB','RWB')]
                        mids=[1-defensive_depth(k,j) for k in defenders if role(k) in ('DM','CM','AM','LM','RM')]
                        pocket=(mean(backs)+mean(mids))/2 if backs and mids else d
                        targets[run]=(w*.5,clamp(pocket,.35,.85))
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
                        if defense_rng.random()<(eff(tracker,'decision')+eff(tracker,'marking')+eff(tracker,'anticipation'))/300:
                            shift(tracker,j,'defend',-tw,1-td-.025)
                            intervention(tracker,'tracking_runs','runner tracked')
                            if run=='between_lines':
                                others=[k for k in eligible if k!=runner]
                                if others:
                                    exploit=max(others,key=lambda k:eff(k,'off_the_ball')+eff(k,'anticipation')-2*math.hypot(105*(position(k,i,'attack')[2]-(1-defensive_depth(tracker,j))),34*(attack_width(k,i)+defensive_width(tracker,j))))
                                    limit=max(bx,.5,1-sorted(defensive_depth(k,j) for k in line[j])[1]) if len(line[j])>=2 else .98
                                    shift(exploit,i,'attack',-defensive_width(tracker,j),min(limit-.005,1-defensive_depth(tracker,j)+.04))
                                    coordinated['space_exploiting_runs']+=1
                        else:
                            shift(tracker,j,'defend',-by*.55,clamp(1-bx-.06,.05,.8))
                            intervention(tracker,'covering_runs','space covered')
                    advance_time(1.5)
                    rw=attack_width(runner,i); rd=position(runner,i,'attack')[2]
                    movement_events[-1]['end_position']=[rd,rw]
                    if run=='overlap' and runner is not None and not early_delivery and lane(runner)==lane(creator) and lane(runner)!=0:
                        intercepted=read_pass(defenders,runner,'forward',creator)
                        complete=intercepted is None and pass_rng.random()<pass_probability(creator,runner,'forward')
                        record_pass(creator,runner,'forward',complete,'progression')
                        if not complete:
                            transition=intercepted if intercepted is not None else j; continue
                        locate(i,position(runner,i,"attack")[2],attack_width(runner,i))
                        pass_events[-1]['end_xy']=ball.copy()
                        creator=runner
                        early_delivery=abs(ball[1]-34)>=7 and (ball[0] if i==0 else 105-ball[0])>=52.5 and r.random()<delivery_chance()
            cross=early_delivery; candidates=attackers
            shooter=choose(candidates,[(3 if role(k)=='ST' else 1.6 if role(k) in ('LW','RW','AM') else .35 if role(k) in ('CB','LB','RB') else .8)*(eff(k,'jumping_reach')/65 if cross else eff(k,'finish')/65)*(1.15 if cross and has(k,'aerial') else 1)*coverage(k,zone,True,i) for k in candidates])
            if cross and restart is None:
                central=[k for k in candidates if k!=creator and abs(attack_width(k,i))<.6]
                if central and shooter not in central: shooter=max(central,key=lambda k:eff(k,"jumping_reach")*coverage(k,0,True,i))
                if not central: cross=False
            if restart in ("penalty","direct_free_kick"): shooter=creator
            delivery=None; second_ball=False
            if pending: shooter=creator; cross=False; second_ball=True; coordinated["rebound_chances" if pending[2]=="goalkeeper rebound" else "clearance_chances"]+=1
            if cross:
                depth=(ball[0] if i==0 else 105-ball[0])/105
                width=(ball[1]-34)/34*(1 if i==0 else -1)
                opponents=[k for k in defenders if k in line[j] and role(k)!='GK']
                def marking_distance(k,d):
                    return math.hypot(105*(1-position(k,i,'attack')[2]-defensive_depth(d,j)),34*(-attack_width(k,i)-defensive_width(d,j)))
                def space(k):
                    return min((marking_distance(k,d) for d in opponents),default=15)
                pressure=max((pressure_reach(d,j) for d in opponents),default=0)
                if restart is None:
                    options=[k for k in central if position(k,i,'attack')[2]>=.60]
                    if options:
                        shooter=choose(options,[(1+space(k)/8)*(eff(k,'finish')+eff(k,'jumping_reach'))*(1+eff(creator,'decision')/100*space(k)/10) for k in options])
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
                stats[creator]['crosses']+=1
                stats[creator]['open_play_crosses' if restart is None else 'set_piece_crosses']+=1
                aerial=kind in ('lofted_cross','early_cross','whipped_cross')
                if restart is None:
                    # Predict a reachable meeting point after the ball is kicked.
                    pos,_,rd=position(shooter,i,'attack'); rw=attack_width(shooter,i)
                    flight=math.hypot(105*(rd-depth),34*(rw-width))/(18 if aerial else 24)
                    advance=min(.98-rd,flight*(3+eff(shooter,'pace')/20)*anticipation(shooter)/105)
                    if kind=='cutback_cross': advance=0
                    set_position(shooter,i,pos,rw,rd+advance)
                    coordinated['delivery_runs']+=1
                    if marker in opponents:
                        mp,mw,md=position(marker,j,'defend')
                        distance=math.hypot(105*(1-rd-advance-md),34*(-rw-mw))
                        reach=min(1,flight*(3+eff(marker,'pace')/20)*anticipation(marker)/max(distance,.01))
                        set_position(marker,j,mp,mw+(-rw-mw)*reach,md+(1-rd-advance-md)*reach)
                skill='jumping_reach' if aerial else 'decision'
                duel=clamp(.5+(eff(shooter,skill)-eff(marker,skill))/140+(space(shooter)-3)/35,.12,.88)
                # Delivery pressure is separate from marking the receiver.
                x=ball[0]/105 if j==0 else 1-ball[0]/105
                y=(ball[1]-34)/34*(1 if j==0 else -1)
                dx=1-position(shooter,i,"attack")[2]-x
                dy=-attack_width(shooter,i)-y
                def cross_contact(k):
                    px=defensive_depth(k,j)-x
                    py=defensive_width(k,j)-y
                    t=clamp((105**2*px*dx+34**2*py*dy)/(105**2*dx*dx+34**2*dy*dy+1e-9),0,1)
                    distance=math.hypot(105*(px-t*dx),34*(py-t*dy))
                    reach=math.exp(-max(0,distance-(2+eff(k,'pace')/15)*(1+press[j]))/(2+eff(k,'pace')/20))*(1-.65*t if aerial else 1)*(1-.25*t if kind in ('driven_cross','whipped_cross') else 1)
                    return reach,t
                blocker=max((k for k in defenders if k in line[j] and role(k)!='GK'),key=lambda k:cross_contact(k)[0]*(eff(k,'defend')+eff(k,'decision')),default=None)
                if restart is None and blocker is not None and defense_rng.random()<.35*cross_contact(blocker)[0]*(eff(blocker,'defend')+eff(blocker,'decision'))/150:
                    record_pass(creator,shooter,kind,False,'cross'); intervention(blocker,'cross_blocks','delivery stopped')
                    t=cross_contact(blocker)[1]
                    locate(j,x+t*dx,y+t*dy)
                    if handball(blocker,j,t*math.hypot(105*dx,34*dy),aerial): continue
                    angle=math.atan2(34*dy,105*dx)+restart_rng.uniform(-math.pi*.75,math.pi*.75)
                    # Under pressure near the byline, a defender can deliberately concede a corner.
                    distance=restart_rng.uniform(3,35)
                    if x+t*dx<1/3 and defense_rng.random()<eff(blocker,'decision')/100:
                        angle=math.pi+restart_rng.uniform(-.35,.35)
                        distance=restart_rng.uniform(25,50)
                    if ball_path(j,distance*math.cos(angle)/105,distance*math.sin(angle)/34,'deflected cross'): continue
                    transition=recover_deflection(); continue
                accuracy=clamp((.48 if restart else .39)+(eff(creator,'delivery')-75)/180+(.03 if has(creator,'crosser') else 0)-.08*pressure+{'driven_cross':-.03,'early_cross':-.05,'whipped_cross':-.04,'ground_cross':.02,'cutback_cross':.03}.get(kind,0),.15,.75)
                accurate=pass_rng.random()<accuracy
                complete=accurate and r.random()<=duel
                contested=accurate and aerial and aerial_rng.random()<clamp(.55+.35*coverage(marker,-zone,False,j)-.06*overload-space(shooter)/40,.25,.95)
                if contested:
                    locate(i,position(shooter,i,'attack')[2],attack_width(shooter,i))
                    winner,event=aerial_duel(shooter,marker,'cross',clamp(.5+(aerial_skill(shooter)-aerial_skill(marker))/140,.12,.88))
                    if winner is None: continue
                    complete=winner==shooter
                elif accurate and aerial:
                    complete=aerial_rng.random()<.80
                    coordinated['uncontested_aerial_deliveries']+=1
                delivery=record_pass(creator,shooter,kind,complete,'cross')
                if not complete:
                    if not accurate and inaccurate_path(i,position(shooter,i,'attack')[2],attack_width(shooter,i),'overhit cross',eff(creator,'delivery'),press[j],.38): continue
                    if accurate:
                        locate(i,position(shooter,i,'attack')[2],attack_width(shooter,i))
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
                complete=resolve_pass(creator,shooter,kind,pass_rng)
                intercepted=read_pass(defenders,shooter,kind,creator,pass_trajectory) if restart is None else None
                if intercepted is not None:
                    if pass_execution: pass_execution['failure']='interception'
                    record_pass(creator,shooter,kind,False,'chance_creation'); transition=intercepted; continue
                delivery=record_pass(creator,shooter,kind,complete,'chance_creation')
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
            flair=1+eff(shooter,'flair')/100
            if cross and aerial:
                technique=shot_rng.choices(['header','diving_header','volley','half_volley','overhead_kick'],[75+eff(shooter,'jumping_reach')/10,2,12,10,flair])[0]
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
            # Shadow trajectory: independent RNG preserves legacy outcome calibration.
            physics_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:trajectory:{len(shot_events)}")
            strike={'placed':'driven','curl':'finesse','tap_in':'driven','panenka':'chip','backheel':'driven','overhead_kick':'volley'}.get(technique,technique)
            if not headed:
                sx,sy=ball
                if restart=='penalty': sx,sy=(94 if i==0 else 11),34
                gx=105 if i==0 else 0
                distance=math.hypot(gx-sx,34-sy)
                placement=eff(shooter,'penalty' if restart=='penalty' else 'free_kicks' if restart=='direct_free_kick' else 'long_shots' if distance>22 else 'finish')
                velocity,spin=ball_logic.strike_velocity(strike,math.atan2(34-sy,gx-sx),eff(shooter,'shot_power'),eff(shooter,'technique'),physics_rng,placement=placement,composure=eff(shooter,'composure'),balance=eff(shooter,'balance'))
                pos=(sx,sy,ball_logic.BALL_RADIUS)
                initial_speed=math.hypot(*velocity)
                crossed=False
                for n in range(200):
                    end,velocity=ball_logic.step_ball(pos,velocity,spin,.02,n*.02)
                    crossed=ball_logic.goal_crossing(pos,end,i)
                    pos=end
                    if crossed or not (-ball_logic.BALL_RADIUS<=pos[0]<=105+ball_logic.BALL_RADIUS and 0<=pos[1]<=68) or math.hypot(*velocity)<.1: break
                shot['physics']=dict(initial_speed_ms=round(initial_speed,2),spin_rad_s=round(math.hypot(*spin),2),end_xyz=[round(v,3) for v in pos],goal_crossing=crossed)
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
            gk=keepers[0] if keepers else None; keeper=(.4*eff(gk,'gk_reflexes')+.35*eff(gk,'gk_positioning')+.25*eff(gk,'gk_diving')) if gk else 25
            chance=clamp(quality*.83*math.exp((eff(shooter,'heading' if headed else 'finish')+2*has(shooter,'power')-75)/85-(keeper-75)/85),.008,.85)
            if restart=='penalty': chance=clamp(.76+(eff(shooter,'penalty')-75)/300-(keeper-75)/400,.55,.9)
            if restart!='penalty' and defense_rng.random()<clamp(.18*(eff(marker,'defend')/75)*coverage(marker,-zone,False,j)*(1+.25*has(marker,'blocker')),.03,.32):
                shot['outcome']='blocked'; stats[shooter]['shots_blocked']+=1; intervention(marker,'shot_blocks','shot stopped')
                # Resolve contact along the shot's path towards goal, not at the shooter.
                sx=ball[0]/105 if j==0 else 1-ball[0]/105
                sy=(ball[1]-34)/34*(1 if j==0 else -1)
                t=clamp((105**2*(defensive_depth(marker,j)-sx)*(-sx)+34**2*(defensive_width(marker,j)-sy)*(-sy))/(105**2*sx*sx+34**2*sy*sy+1e-9),0,1)
                locate(j,sx*(1-t),sy*(1-t))
                if handball(marker,j,t*math.hypot(105*sx,34*sy)): continue
                if deflect_path(j,'blocked shot',35*{'power':1.25,'volley':1.15,'chip':.55,'tap_in':.65}.get(technique,1),25,math.atan2(-(ball[1]-34)*(1 if j==0 else -1),-max(.5,ball[0] if j==0 else 105-ball[0])),eff(marker,'defend')): pass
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
                        control=clamp(eff(gk,'gk_handling')/85,.45,1.2)
                        save_type=restart_rng.choices(['caught','collected','parried_safe','parried_danger','fumble','fingertip'],[32*control/force,15*control/force,24*force,15*force/control,3/control,11*force])[0]
                        shot['save_type']=save_type; stats[gk]['save_'+save_type]+=1
                        transition=j
                        if save_type in ('caught','collected'): locate(j,.025,0)
                        else:
                            dx,dy={'parried_safe':(restart_rng.uniform(-.09,.10),.38),'parried_danger':(restart_rng.uniform(-.04,.07),.12),'fumble':(.025,.04),'fingertip':(-.055,.18)}[save_type]
                            placement=restart_rng.uniform(-.108,.108)  # estimated on-target placement within goal width
                            shot['placement']=placement
                            locate(j,.025,placement)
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
                        locate(j,0,post)  # shot reaches the post before rebounding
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
    team_stats={t:dict(sum((Counter(st) for k,st in stats.items() if k.startswith(t+'/')),Counter())) for t in sides}
    return dict(physical_stats={k:dict(distance_m=round(distance_covered[k],1),top_speed_kmh=round(top_speeds[k]*3.6,2),sprint_distance_m=round(sprint_distance[k],1),workload=round(workload[k],2),fitness=round(p(k)['fitness'],2)) for k in distance_covered},ball_events=ball_events,final_ball_xy=ball,ball_state=dict(position=ball_position,velocity=ball_velocity,spin=ball_spin,flight_time=flight_time,holder=holder),restart_events=restart_events,aerial_events=aerial_events,defensive_events=defensive_events,tackle_events=tackle_events,dribble_events=dribble_events,movement_events=movement_events,pass_events=pass_events,shot_events=shot_events,coordinated=dict(coordinated),tactical_evidence=dict(shots=recent,turnovers=turnovers),phase_formations=dict(zip(sides,phase_shapes)),formations=dict(zip(sides,shapes)),zones={t:dict(zones[i]) for i,t in enumerate(sides)},team_stats=team_stats,day=s['day']+1,home=h,away=a,score=score,xg=[round(x,2) for x in xg],possession=[round(100*x/max(1,sum(poss))) for x in poss],goals=goals,events=events,ratings=ratings,stats={k:dict(v) for k,v in stats.items()})

if __name__=='__main__':
    from main import main
    main()
