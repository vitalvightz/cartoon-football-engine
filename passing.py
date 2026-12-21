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

def select_receiver(pass_geometry, pass_probability, direct, i, transition, eff, choose, k,options,progressive=False,wide_space=None,pressure=0.,receiver_space=None,tactical_value=None):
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
        reward=(clamp(forward/35,-1,1) if tactical_value is None else tactical_value(receiver,safety))*ambition
        if receiver_space is not None:
            # Relative option ranks: proximity and loose marking inform the choice,
            # not the eventual pass success. Coefficients informed by DOI 10.3389/fpsyg.2018.00361.
            closer=sum(g[0]<distance for g in geometries.values())
            freer=sum(space<receiver_space[receiver] for space in receiver_space.values())
            reward+=awareness*(.85*freer-1.28*closer)/scale
        weights.append(math.exp((2+8*eff(k,'decision')/100)*safety+reward+(wide_space(receiver)*eff(k,'decision')/100 if wide_space else 0))*(.7+.3*eff(receiver,'decision')/100))
    return choose(options,weights)



def pitch_value(point, team):
    """Continuous positional threat proxy, not a calibrated xT model."""
    x,y=point
    depth=clamp((x if team==0 else 105-x)/105,0.,1.)
    centrality=1-abs(y-34)/34
    return depth*(.5+.5*centrality)*depth


def lead_target(origin, key, player, clock, limits, surface, max_distance=30):
    """Predict a receiving foot at nominal flight time, without moving live state."""
    from ball import routine_ground_pass_speed, standing_contact_zones
    distance=math.dist(origin[:2],player.position)
    for _ in range(3):
        speed=routine_ground_pass_speed(distance,surface)
        time=2*distance/(speed+5+.06*distance)
        future=player.advance(clock,clock+time,**limits)
        feet=[z for z in standing_contact_zones(key,(*future.position,0.),(*future.state[2:],0.),future.facing)
              if z.zone.endswith('_foot')]
        target=min(feet,key=lambda z:math.dist(z.centre,origin)).centre[:2]
        distance=math.dist(origin[:2],target)
    if distance>max_distance:
        target=tuple(a+(b-a)*max_distance/distance for a,b in zip(origin[:2],target))
    return target


def lane_margin(origin, velocity, flight, defenders, players, cue, limits, surface, arrival_margin=None):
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
            ramp=min(run,max(0.,(limits['top']-approach)/limits['accel']))
            travel=approach*at+.5*limits['accel']*ramp*ramp+limits['accel']*ramp*(run-ramp)
            clearance=min(clearance,gap-travel-.5)
        margin=min(margin,clearance)
    if arrival_margin is not None: arrival_margin.append(clearance)
    return margin


def physical_pass_options(origin, players, carrier, options, defenders, kicker_target, clock, limits, cue, surface, release_ticks=None, max_distance=30, max_speed=math.inf, arrivals=None):
    """Forecast actual target geometry and check nominal release clearance."""
    from ball import BallState, routine_ground_pass_speed, PHYSICS_DT, ground_motion
    from physics_clock import trace_live_pass
    ticks=RELEASE_CLEARANCE_TICKS if release_ticks is None else release_ticks
    window=ticks*PHYSICS_DT
    targets,clear,margins={},[],{}
    kicker=players[carrier].target(kicker_target,players[carrier].facing,clock)
    for option in options:
        target=targets[option]=lead_target(origin,option,players[option],clock,limits,surface,max_distance)
        distance=min(max_distance,math.dist(origin[:2],target))
        if distance<.486: continue
        speed=routine_ground_pass_speed(distance,surface)
        if speed>max_speed: continue
        velocity=tuple(speed*(b-a)/distance for a,b in zip(origin[:2],target))+(0.,)
        # Conservative candidate radius, including current speeds above the nominal cap.
        blockers={k:p for k,p in players.items() if k not in (carrier,option)
                  and math.dist(p.position,origin[:2])<=4.5+(speed+max(limits['top'],math.hypot(*p.state[2:])))*window}
        blockers[carrier]=kicker
        _,_,contact=trace_live_pass(BallState(origin,velocity),blockers,limits=limits,
            time_origin=clock,passer=carrier,max_ticks=ticks,surface=surface)
        if contact is None: clear.append(option)
        flight=2*distance/(speed+5+.06*distance)
        arrival_margin=[] if arrivals is not None else None
        margins[option]=lane_margin(origin,velocity,flight,defenders,players,cue,limits,surface,arrival_margin)
        if arrivals is not None:
            arrivals[option]=(ground_motion(origin,velocity,(0.,0.,0.),flight,surface)[1],origin[2],players[option].advance(clock,clock+flight,**limits),arrival_margin[0])
    return targets,clear,margins

def physical_aerial_options(origin, targets, max_speed, surface, *, defenders=(), players=None,
                            cue=None, limits=None, skill=1., pressure=0., margins=None, clock=0., aerial_targets=None, arrivals=None):
    """Offer lofted deliveries only when the existing flight physics can reach a playable height."""
    from ball import BallState, BALL_RADIUS, DEFAULT_ATMOSPHERE, aim_speed, trace_pass, predict_trajectory, PHYSICS_DT
    feasible={}
    for receiver,target in targets.items():
        # Reuse the same flight calculation for prediction and final evaluation.
        for iteration in range(3 if aerial_targets is not None else 1):
            dx,dy=target[0]-origin[0],target[1]-origin[1]
            distance=math.hypot(dx,dy)
            event=None
            if distance<.486: break
            kind='switch' if abs(dy)>25 and distance>30 else 'chipped'
            elevation=math.radians(25 if kind=='switch' else 30)
            direction=math.atan2(dy,dx)
            speed=aim_speed(distance,direction,elevation,1.6,(0.,0.,0.),DEFAULT_ATMOSPHERE,None)
            if speed>max_speed: break
            horizontal=speed*math.cos(elevation)
            initial=BallState(origin,(horizontal*dx/distance,horizontal*dy/distance,speed*math.sin(elevation)))
            end,event=trace_pass(initial,(dx/distance,dy/distance),distance,surface)
            if aerial_targets is None or iteration==2 or not event or event['kind']!='target': break
            predicted=players[receiver].advance(clock,clock+end.elapsed,**limits).position
            if math.dist(predicted,target)<.05: break
            target=predicted
        if event and event['kind']=='target' and .5<=end.position[2]<=2.6:
            feasible[receiver]=kind
            if aerial_targets is not None: aerial_targets[receiver]=target
            if margins is not None:
                margin=math.inf
                # Sample the actual flight, including the rising and descending phases.
                stride=max(1,round(.08/PHYSICS_DT))
                for tick,(state,_) in enumerate(predict_trajectory(initial,math.ceil(end.elapsed/PHYSICS_DT),surface=surface)):
                    if tick%stride and state.elapsed<end.elapsed-PHYSICS_DT: continue
                    if state.elapsed>=end.elapsed: state=end
                    # Provisional jumping reach, not a collision or guaranteed interception.
                    if state.position[2]>2.6: continue
                    at=state.elapsed
                    point=state.position[:2]
                    for d in defenders:
                        body=players[d]
                        gap=math.dist(point,body.position)
                        delay,_=cue(d)
                        run=max(0.,at-delay)
                        approach=sum(v*(b-a)/gap for v,a,b in zip(body.state[2:],body.position,point)) if gap else 0.
                        ramp=min(run,max(0.,(limits['top']-approach)/limits['accel']))
                        travel=approach*at+.5*limits['accel']*ramp*ramp+limits['accel']*ramp*(run-ramp)
                        # Match launch_delivery's angular error scale in metres.
                        uncertainty=math.dist(origin[:2],point)*(.025+.10*(1-skill)+.06*pressure)
                        margin=min(margin,gap-travel-.5-uncertainty)
                margins[receiver]=margin
            if arrivals is not None:
                arrivals[receiver]=(end.velocity,end.position[2],players[receiver].advance(clock,clock+end.elapsed,**limits),margin if margins is not None else math.inf)
    return feasible
