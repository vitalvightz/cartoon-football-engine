import math
from utils import clamp, mean

RELEASE_CLEARANCE_TICKS=36  # Batch 1 benchmark selected 36 over the slower 120-tick horizon.

def pass_geometry(ball, i, j, position, attack_width, line, role, defensive_depth, defensive_width, eff, receiver):
    x=ball[0] if i==0 else 105-ball[0]
    y=(ball[1]-34)*(1 if i==0 else -1)
    dx=105*position(receiver,i,'attack')[2]-x
    dy=34*attack_width(receiver,i)-y
    distance=math.hypot(dx,dy)
    obstruction=0
    for d in line[j]:
        if role(d)=='GK': continue
        px=105*(1-defensive_depth(d,j))-x; py=-34*defensive_width(d,j)-y
        t=(px*dx+py*dy)/(distance**2+1e-9)
        if 0<t<=1:
            obstruction=max(obstruction,math.exp(-math.hypot(px-t*dx,py-t*dy)/3)*eff(d,'defend')/100)
    return distance,dx,obstruction

def pass_probability(pass_geometry, pressure_reach, j, line, role, press, eff, difficulty, k,receiver,kind='short',geometry=None):
    distance,forward,obstruction=geometry if geometry is not None else pass_geometry(receiver)
    pressure=max((pressure_reach(d,j) for d in line[j] if role(d)!='GK'),default=0)*press[j]
    return clamp(.96+(eff(k,'passing')-70)/350-.0018*distance-.07*pressure+.4*difficulty.get(kind,0),.35,.99)

def select_receiver(pass_geometry, pass_probability, direct, i, transition, eff, choose, k,options,progressive=False,wide_space=None,pressure=0.,receiver_space=None):
    weights=[]
    if receiver_space is not None:
        geometries={receiver:pass_geometry(receiver) for receiver in options}
        awareness=.5+mean([eff(k,a) for a in ('decision','vision','anticipation')])/100
        scale=max(1,len(options)-1)
    for receiver in options:
        geometry=geometries[receiver] if receiver_space is not None else pass_geometry(receiver)
        distance,forward,_=geometry
        safety=pass_probability(k,receiver,geometry=geometry)-(.12+.18*pressure)*geometry[2]
        ambition=(.4+direct[i]+.35*progressive+.3*(transition==i))*(1-.5*pressure)
        reward=clamp(forward/35,-1,1)*ambition
        if receiver_space is not None:
            # Relative option ranks: proximity and loose marking inform the choice,
            # not the eventual pass success. Coefficients informed by DOI 10.3389/fpsyg.2018.00361.
            closer=sum(g[0]<distance for g in geometries.values())
            freer=sum(space<receiver_space[receiver] for space in receiver_space.values())
            reward+=awareness*(.85*freer-1.28*closer)/scale
        weights.append(math.exp((2+8*eff(k,'decision')/100)*safety+reward+(wide_space(receiver)*eff(k,'decision')/100 if wide_space else 0))*(.7+.3*eff(receiver,'decision')/100))
    return choose(options,weights)



# Karun Singh's open Expected Threat grid (12 columns along the attack x 8 rows),
# https://karun.in/blog/expected-threat.html. Empirical event-data values, used as
# a static positional prior; live geometry decides whether a location is reachable.
XT=(
    (0.00638,0.00780,0.00845,0.00978,0.01126,0.01248,0.01474,0.01745,0.02122,0.02756,0.03485,0.03793),
    (0.00750,0.00879,0.00942,0.01059,0.01215,0.01385,0.01612,0.01870,0.02402,0.02953,0.04067,0.04648),
    (0.00888,0.00978,0.01001,0.01110,0.01269,0.01429,0.01686,0.01935,0.02412,0.02855,0.05491,0.06443),
    (0.00941,0.01083,0.01017,0.01132,0.01263,0.01485,0.01690,0.01997,0.02385,0.03511,0.10805,0.25745),
    (0.00941,0.01083,0.01017,0.01132,0.01263,0.01485,0.01690,0.01997,0.02385,0.03511,0.10805,0.25745),
    (0.00888,0.00978,0.01001,0.01110,0.01269,0.01429,0.01686,0.01935,0.02412,0.02855,0.05491,0.06443),
    (0.00750,0.00879,0.00942,0.01059,0.01215,0.01385,0.01612,0.01870,0.02402,0.02953,0.04067,0.04648),
    (0.00638,0.00780,0.00845,0.00978,0.01126,0.01248,0.01474,0.01745,0.02122,0.02756,0.03485,0.03793))


def pitch_value(point, team):
    """Bilinearly interpolated xT for team attacking +x (team 0) or -x (team 1)."""
    x,y=point
    u=clamp((x if team==0 else 105-x)/105*12-.5,0.,11.)
    v=clamp((y if team==0 else 68-y)/68*8-.5,0.,7.)
    c,r=min(int(u),10),min(int(v),6)
    fu,fv=u-c,v-r
    return ((XT[r][c]*(1-fu)+XT[r][c+1]*fu)*(1-fv)+(XT[r+1][c]*(1-fu)+XT[r+1][c+1]*fu)*fv)


def lead_target(origin, key, player, clock, limits, surface, max_distance=30):
    """Predict a receiving foot at nominal flight time, without moving live state."""
    from ball import routine_ground_pass_speed, standing_contact_zones
    distance=math.dist(origin[:2],player.position)
    for _ in range(3):
        speed=routine_ground_pass_speed(distance,surface)
        time=2*distance/(speed+5+.06*distance)
        future=player.advance(clock,clock+time,**limits)
        feet=[z for z in standing_contact_zones(key,(*future.position,0.),(*future.state[2:],0.),future.facing,future.height)
              if z.zone.endswith('_foot')]
        target=min(feet,key=lambda z:math.dist(z.centre,origin)).centre[:2]
        distance=math.dist(origin[:2],target)
    if distance>max_distance:
        target=tuple(a+(b-a)*max_distance/distance for a,b in zip(origin[:2],target))
    return on_pitch(target)


def on_pitch(point):
    """A ball delivered past a line is out of play: meet the receiver's run at the line."""
    return (clamp(point[0],0.,105.),clamp(point[1],0.,68.))


def lane_margin(origin, velocity, flight, defenders, players, cue, limits, surface):
    """Coarse time-to-lane estimate for a decision, not a physical collision."""
    from ball import ground_motion
    margin=math.inf
    for fraction in (.25,.5,.75,1.):
        at=flight*fraction
        point=ground_motion(origin,velocity,(0.,0.,0.),at,surface)[0][:2]
        clearance=math.inf
        for d in defenders:
            body=players[d]
            gap=math.dist(point,body.position)
            if not gap:
                clearance=min(clearance,-.5);continue
            delay,_=cue(d)
            run=max(0.,at-delay)
            approach=sum(v*(b-a)/gap for v,a,b in zip(body.state[2:],body.position,point))
            own={**limits,**(body.capacity or {})}
            ramp=min(run,max(0.,(own['top']-approach)/own['accel']))
            travel=approach*at+.5*own['accel']*ramp*ramp+own['accel']*ramp*(run-ramp)
            clearance=min(clearance,gap-travel-.5)
        margin=min(margin,clearance)
    return margin


def release_contact(initial, players, passer, receiver, ticks, clock, limits, surface, kicker=None):
    """Physical release clearance: the launched ball traced against nearby bodies on their current motion.

    Body zones, momentum and the actual launch decide contact; nobody reacts. The
    intended receiver is left out (their touch is the reception, raced elsewhere).
    """
    from ball import PHYSICS_DT
    from physics_clock import trace_live_pass
    window=ticks*PHYSICS_DT
    speed=math.hypot(*initial.velocity)
    # Conservative candidate radius, including current speeds above the nominal cap.
    bodies={k:p for k,p in players.items() if k not in (passer,receiver)
            and math.dist(p.position,initial.position[:2])<=4.5+(speed+max((p.capacity or limits)['top'],math.hypot(*p.state[2:])))*window}
    bodies[passer]=kicker or players[passer]
    return trace_live_pass(initial,bodies,limits=limits,time_origin=clock,passer=passer,max_ticks=ticks,surface=surface)


def obstruction(initial, players, passer, receiver, own, opponents, cue, jump_speeds, limits, clock, surface):
    """Passive obstruction: a body already in the ball's line before it can deliberately act.

    The reach search starts at a body's first 60-tick sample after its reaction cue;
    anything the ball meets earlier is found by the release-clearance trace instead.
    A hit is not a loss: the physical contact response deflects the ball and the
    same reach race decides who reaches it. Returns None when the line is clear.
    """
    from ball import PHYSICS_DT, forecast_ball
    from physics_clock import trace_contact_response, earliest_reach
    sample=60*PHYSICS_DT
    horizon=lambda k:max(1,math.ceil(cue(k)[0]/sample))*sample
    ticks=round(max(horizon(k) for k in players if k!=receiver)/PHYSICS_DT)
    state,moved,contact=release_contact(initial,players,passer,receiver,ticks,clock,limits,surface)
    if contact is None or contact.get('kind')!='player_contact': return None
    blocker=contact['player']
    # Past its cue the body acts deliberately, and `contest` already races that.
    # The passer is no exception: a ball struck across their own legs meets them
    # once it has cleared the striking overlap, exactly as in execution.
    if state.elapsed-initial.elapsed>horizon(blocker)+PHYSICS_DT: return None
    continued,after,touch,_=trace_contact_response(state,moved,contact,mass_bound='mid_mass',limits=limits,
        time_origin=clock,exclude=(passer,),max_ticks=120,surface=surface)
    at=clock+continued.elapsed
    bodies={k:after.get(k) or p.advance(clock,at,**limits) for k,p in players.items()}
    side_of={**{k:True for k in own},**{k:False for k in opponents}}
    # A side that cannot reach the ball within the race horizon arrives after it.
    first={True:at+4.,False:at+4.}
    if touch is not None and touch.get('player') in side_of:
        # A further passive touch decides the loose ball outright.
        first[side_of[touch['player']]]=at
        point=tuple(touch.get('position',continued.position))
    else:
        # Race the loose ball until it settles (4 s cap): a slow chaser can still win it.
        path=forecast_ball(continued,960,surface=surface)
        point=continued.position
        for side in (True,False):
            for k in sorted((k for k in bodies if side_of.get(k)==side),key=lambda k:math.dist(bodies[k].position,continued.position[:2]))[:3]:
                gap,t,_=earliest_reach(continued,path,k,bodies[k],cue(k)[0],limits=limits,time_origin=clock,max_ticks=960,
                    jump_speed=jump_speeds.get(k),prune=True,bounded=True)
                if gap<=0 and t<first[side]:
                    first[side]=t
                    if side or t<first[True]: point=path.position_at(min(path.end_time,max(path.initial.elapsed,t-clock)))
    margin=first[False]-first[True]
    # A scramble leaves no time to act: room and onward value follow from closing=0.
    return dict(margin=margin,point=point,closing=0.,controlled=True,obstructed=blocker,obstruction_time=state.elapsed-initial.elapsed)


def physical_pass_options(origin, players, carrier, options, defenders, kicker_target, clock, limits, cue, surface, release_ticks=None, max_distance=30, max_speed=math.inf):
    """Forecast actual target geometry and check nominal release clearance."""
    from ball import BallState, routine_ground_pass_speed, PHYSICS_DT
    ticks=RELEASE_CLEARANCE_TICKS if release_ticks is None else release_ticks
    targets,clear,margins={},[],{}
    kicker=players[carrier].target(kicker_target,players[carrier].facing,clock)
    for option in options:
        target=targets[option]=lead_target(origin,option,players[option],clock,limits,surface,max_distance)
        distance=min(max_distance,math.dist(origin[:2],target))
        if distance<.486: continue
        speed=routine_ground_pass_speed(distance,surface)
        if speed>max_speed: continue
        velocity=tuple(speed*(b-a)/distance for a,b in zip(origin[:2],target))+(0.,)
        _,_,contact=release_contact(BallState(origin,velocity),players,carrier,option,ticks,clock,limits,surface,kicker=kicker)
        if contact is None: clear.append(option)
        flight=2*distance/(speed+5+.06*distance)
        margins[option]=lane_margin(origin,velocity,flight,defenders,players,cue,limits,surface)
    return targets,clear,margins

def contest(initial, path, players, receiver, opponents, cue, jump_speeds, limits, clock, arrival=None):
    """Race one forecast ball path: the intended player's earliest legal touch against opponents'.

    Reuses the pursuit planner's reach search (body zones, movement limits,
    reaction cue, jumps). Returns None if the intended player cannot touch it.
    Time margin: seconds before the first opponent could touch the same path.
    A carrier who keeps the ball supplies their own arrival time instead.
    """
    from physics_clock import earliest_reach
    from ball import PHYSICS_DT
    if arrival is None:
        gap,at,plan=earliest_reach(initial,path,receiver,players[receiver],cue(receiver)[0],limits=limits,time_origin=clock,
            max_ticks=max(60,math.ceil(path.end_time/PHYSICS_DT)),jump_speed=jump_speeds.get(receiver),face_launch=True,prune=True,bounded=True)
        if gap>0: return None
    else:
        at,plan=arrival,players[receiver]
    ticks=max(1,math.ceil((at-clock)/PHYSICS_DT))
    first,closing,rival=math.inf,math.inf,None
    future=plan.advance(clock,at,**limits)
    # Nearest bodies first; each found touch shortens the horizon left to search.
    for k in sorted(opponents,key=lambda k:math.dist(players[k].position,future.position)):
        g,t,_=earliest_reach(initial,path,k,players[k],cue(k)[0],limits=limits,time_origin=clock,max_ticks=ticks,
            jump_speed=jump_speeds.get(k),face_launch=True,prune=True,bounded=True)
        if g<=0 and t<first:
            first,rival=t,k
            ticks=max(1,math.ceil((first-clock)/PHYSICS_DT)-1)
    # Reception pressure: the nearest opponent running at the receiving point.
    for k in sorted(opponents,key=lambda k:math.dist(players[k].position,future.position))[:3]:
        body=players[k]
        chase=body.target(future.position,math.atan2(future.position[1]-body.position[1],future.position[0]-body.position[0]),clock,cue(k)[0])
        gap=math.dist(chase.advance(clock,at,**limits).position,future.position)
        if gap<closing:
            closing=gap
            # The opponent who threatens the route: first to the path, else first to the receiver.
            if first==math.inf: rival=k
    point=path.position_at(min(path.end_time,max(path.initial.elapsed,at-clock)))
    later=path.position_at(min(path.end_time,at-clock+PHYSICS_DT))
    velocity=tuple((b-a)/PHYSICS_DT for a,b in zip(point,later))
    return dict(time=at-clock,margin=first-at,point=point,velocity=velocity,receiver=future,jump=plan.jump is not None,closing=closing,rival=rival)


def receivable(initial, players, receiver, cue, limits, clock, surface):
    """Would the receiver, alone, bring this delivery under control?

    Judged by a touch as far off as theirs usually are. Runs the
    authoritative reception chain (the planned foot, first contact,
    contact response) without other bodies, so it isolates control difficulty
    from interference. The live trace still decides the real outcome.
    """
    from physics_clock import plan_receiving_control, trace_live_pass, trace_contact_response
    delay,usual=cue(receiver)
    planned=plan_receiving_control(initial,players[receiver],receiver,limits=limits,time_origin=clock,
                                   reaction_delay=delay,miss=usual,surface=surface)
    state,solo,contact=trace_live_pass(initial,{receiver:planned},limits=limits,time_origin=clock,surface=surface)
    if contact is None or contact.get('kind')!='player_contact': return False
    _,_,terminal,_=trace_contact_response(state,solo,contact,mass_bound='mid_mass',limits=limits,
                                          time_origin=clock,max_ticks=240,surface=surface)
    return bool(terminal and terminal['kind']=='controlled')


def delivery_routes(origin, players, carrier, options, opponents, ground_targets, clock, limits, cue, jump_speeds, surface, max_speed):
    """Every executable ground and lofted delivery to each option, with its physical contest.

    A lofted target is refined to where the receiver will be when the flight ends;
    feasibility is the receiver's reach of the forecast path, not a height band.
    """
    from ball import BallState, delivery_height, DEFAULT_ATMOSPHERE, aim_speed, routine_ground_pass_speed, trace_pass, forecast_ball, PHYSICS_DT
    routes={}
    team=(*options,carrier)
    for receiver in options:
        target=ground_targets[receiver]
        distance=math.dist(origin[:2],target)
        if distance<.486: continue
        speed=routine_ground_pass_speed(distance,surface)
        if speed<=max_speed:
            velocity=tuple(speed*(b-a)/distance for a,b in zip(origin[:2],target))+(0.,)
            initial=BallState(origin,velocity)
            path=forecast_ball(initial,math.ceil((2*distance/(speed+5+.06*distance)+1.)/PHYSICS_DT),surface=surface)
            race=contest(initial,path,players,receiver,opponents,cue,jump_speeds,limits,clock)
            if race:
                blocked=obstruction(initial,players,carrier,receiver,team,opponents,cue,jump_speeds,limits,clock,surface)
                routes[receiver,None]={**dict(race,target=target,distance=distance,launch=initial,controlled=None,obstructed=None),**(blocked or {})}
        for iteration in range(3):
            dx,dy=target[0]-origin[0],target[1]-origin[1]
            distance=math.hypot(dx,dy)
            if distance<.486: break
            kind='switch' if abs(dy)>25 and distance>30 else 'chipped'
            elevation=math.radians(25 if kind=='switch' else 30)
            speed=aim_speed(distance,math.atan2(dy,dx),elevation,delivery_height(kind,distance,elevation),(0.,0.,0.),DEFAULT_ATMOSPHERE,None)
            if speed>max_speed: break
            horizontal=speed*math.cos(elevation)
            initial=BallState(origin,(horizontal*dx/distance,horizontal*dy/distance,speed*math.sin(elevation)))
            end,event=trace_pass(initial,(dx/distance,dy/distance),distance,surface)
            if not event or event['kind']!='target': break
            predicted=players[receiver].advance(clock,clock+end.elapsed,**limits).position
            if math.dist(predicted,target)<.05 or iteration==2:
                # Include the first bounce: a receiver may take it on the drop.
                path=forecast_ball(initial,math.ceil((end.elapsed+.75)/PHYSICS_DT),surface=surface)
                race=contest(initial,path,players,receiver,opponents,cue,jump_speeds,limits,clock)
                if race:
                    blocked=obstruction(initial,players,carrier,receiver,team,opponents,cue,jump_speeds,limits,clock,surface)
                    routes[receiver,kind]={**dict(race,target=target,distance=distance,launch=initial,controlled=None,obstructed=None),**(blocked or {})}
                break
            target=on_pitch(predicted)
    return routes
