"""Getting to the ball: receiving, pursuing."""
import math
from ball import (
    BALL_RADIUS, BodyControl, DEFAULT_SURFACE, FootControl, LimbSweep, PHYSICS_DT, forecast_ball, nearest_part, room,
    standing_contact_zones)
from body import STUD_TIP
from dataclasses import replace
from movement import TAKEOFF, body_frame, jump_height
from utils import GRAVITY, clamp
from . import settings
from .zones import body_zones
from .dives import takeoff_jump
from .possession import resolve_contact, trace_live_pass

# A foot receives a rolling ball this far above its middle (m; Liu 2025, 7.1 cm
# for advanced players), or the ball's own spin climbs it. It draws back over
# this much ground (stature; estimated).
TOUCH_ABOVE,TOUCH_GIVE=.07,.11


def foot_out_and_back(key,player,zone,out,home,ready,step,speed,action):
    """A foot that goes ``out``, waits, then draws back ``home``, a ``step`` for
    each; less far where the leg is too short or too slow."""
    for _ in range(16):
        try:
            sweep=LimbSweep(zone,(0.,0.,0.),(0.,0.,0.),4*step,speed,(out,out,home))
            if player.gait is None:
                for at in (ready,ready+2.5*step,ready+4*step):
                    z,vz=player.jump.sample(at) if player.jump else (0.,0.)
                    standing_contact_zones(key,(*player.position,z),(0.,0.,vz),player.facing,player.height,limb=sweep)
            return FootControl(sweep,ready,1.,action)
        except ValueError:
            out,home=(tuple(.8*v for v in vector) for vector in (out,home))
    return None


def plan_receiving_control(ball, player, key, *, limits, time_origin, reaction_delay, miss=(0.,0.,0.,0.), surface=DEFAULT_SURFACE):
    """Meet a ball with a foot, thigh or chest that gives way as it arrives.

    The ball answers as it would to any other surface, so the touch is only as
    good as the movement. ``miss`` is how far that is from the plan
    (ball.touch_spread). Predict only the receiver's potential contact, not the
    result of the actual contested pass. The real shared trace may hit someone
    else or miss the intended zone.
    """
    if player.dive and time_origin+ball.elapsed<player.dive.ready_at: return player
    predicted,players,contact=trace_live_pass(
        ball,{key:player},limits=limits,time_origin=time_origin,
        stop_at_rest=any(ball.velocity) or ball.position[2]>BALL_RADIUS,surface=surface)
    if contact is None or contact['kind']!='player_contact' or contact['zone'].split('_')[-1] not in ('foot','thigh','chest','head'):
        return player
    arrival=time_origin+predicted.elapsed
    available=predicted.elapsed-ball.elapsed-reaction_delay
    if available<=0: return player
    late,aside,high,firm=miss
    at_contact,point,body=players[key],predicted.position,contact['body_velocity']
    foot=contact['zone'].endswith('_foot')
    rolling=foot and point[2]<=BALL_RADIUS and not predicted.velocity[2]
    closing=tuple(v-u for v,u in zip(predicted.velocity,body))
    if rolling: closing=(*closing[:2],0.)
    if not foot:
        # A trunk or thigh leans, so it gives way along the turf only.
        n=contact['normal']; flat=math.hypot(*n[:2])
        if not flat: return player
        pace=-sum(v*x for v,x in zip(closing,n[:2]))/flat
        closing=(-pace*n[0]/flat,-pace*n[1]/flat,0.)
        if pace<=0: return player
    pace=math.hypot(*closing)
    if not pace: return player
    course=tuple(v/pace for v in closing)
    if foot:
        down=TOUCH_ABOVE/BALL_RADIUS if rolling else 0.
        normal=(*(-math.sqrt(1-down*down)*v for v in course[:2]),-down) if rolling else tuple(-v for v in course)
    else: normal=contact['normal']
    # How fast it has to give way for the ball to be left moving with the
    # player: the rebound falls off evenly with that speed.
    def rebound_at(share):
        touch=dict(contact,normal=normal,surface_velocity=tuple(u+share*v for u,v in zip(body,closing)))
        after=resolve_contact(predicted,touch,'mid_mass',surface,players,arrival).velocity
        return -sum((v-u)*c for v,u,c in zip(after,body,course))
    still,half=rebound_at(0.),rebound_at(.5)
    share=clamp(.5*still/(still-half),0.,1.) if still>half else 0.
    swing=tuple(share*(1-firm)*v for v in closing)
    speed=math.hypot(*swing)
    forward,right,_=body_frame(at_contact.facing)
    now=time_origin+ball.elapsed+reaction_delay
    if foot:
        local=lambda v: (sum(a*b for a,b in zip(v,forward)),sum(a*b for a,b in zip(v,right)),v[2])
        flat=math.hypot(*course[:2]) or 1.
        off=(-aside*course[1]/flat,aside*course[0]/flat,high)
        # Out to meet it, a wait there, then back with it: the ball is due half-way back.
        step=min(available/2.5,TOUCH_GIVE*at_contact.height/speed if speed else math.inf)
        ready=arrival-2.5*step; back=tuple(step/2*v for v in swing); ends=[(0.,0.,0.)]*2; command=None
        jointed=settings.CONNECTED_LEG_GEOMETRY and at_contact.gait is not None
        for left in range(4 if jointed else 1,0,-1):
            # Where the foot has to be for the nearest of it to be squarely behind the ball.
            was=tuple(ends)
            for i,(at,way) in enumerate(((ready+1.5*step,-1),(ready+3*step,1))):
                spot=tuple(b+way*d for b,d in zip(point,back))
                part=min((nearest_part(z,spot) for z in body_zones(key,replace(at_contact,control=command),at) if z.zone==contact['zone'] and z.radius!=STUD_TIP),
                         key=lambda z:math.dist(z.centre,spot)-z.radius)
                ends[i]=tuple(m+d for m,d in zip(ends[i],local(tuple(b-(BALL_RADIUS+part.radius)*n+o-c for b,n,o,c in zip(spot,normal,off,part.centre)))))
            command=foot_out_and_back(key,at_contact,contact['zone'],*ends,ready,step,limits['top'],'ground_receive' if rolling else 'foot_control')
            # A jointed leg that still is not there cannot get there: the ball is past it.
            if command is None or jointed and left==1 and max(map(math.dist,was,ends))>BALL_RADIUS/2: return player
        return replace(player,control=replace(command,ready_at=max(now,ready+late)))
    speed=min(limits['top'],speed)
    zone=min((zone for zone in body_zones(key,at_contact,arrival) if zone.zone==contact['zone']),key=lambda zone:room(zone,point))
    half=min(available/1.5,zone.radius/speed) if speed else available/1.5
    offset=tuple(-speed*half*sum(a*b for a,b in zip(course,axis)) for axis in (forward,right))
    lever=abs(zone.centre[2]-(at_contact.jump.sample(arrival)[0] if at_contact.jump else 0.)-.55*at_contact.height)
    if not lever:
        return player
    # Existing hip-centred geometry turns the linear speed budget into an
    # angular excursion. Thigh rotation moves the whole leg, not one sphere.
    sign=-1 if contact['zone'].endswith('_thigh') else 1
    lean=tuple(sign*v/lever for v in offset)
    base=math.hypot(*at_contact.pose.lean) if at_contact.pose and sign==1 else 0.
    if math.hypot(*lean)>=math.pi/2-base:
        return player
    return replace(player,control=BodyControl(contact['zone'],max(now,arrival-1.5*half+late),2*half,1.,lean))


# Existing callers of foot-only planning share the generalized receiving logic.
plan_foot_control=plan_receiving_control


def earliest_reach(ball, path, key, player, delay, *, limits, time_origin, max_ticks=1920, jump_speed=None, face_launch=False, prune=False, bounded=False):
    """Closest legal-zone approach of one player to a forecast ball path: (gap, absolute time, intent).

    gap<=0 means the player's executable movement (and optional jump) can
    touch the path. A coarse 60-tick cue search; the shared sweep still decides contact.
    bounded skips sample times the body provably cannot reach, without integrating
    movement: the first touch is unchanged, the closest miss is not reported.
    """
    now=time_origin+ball.elapsed
    if player.capacity: limits={**limits,**player.capacity}
    def target_at(point):
        # Receive facing the incoming delivery rather than running through it.
        look=ball.position if face_launch else point
        facing=math.atan2(look[1]-player.position[1],look[0]-player.position[0])
        oriented=replace(player,facing=facing,control=None)
        zones=body_zones(key,oriented,now)
        legal=[zone for zone in zones if zone.zone.split('_')[-1] in ('foot','thigh','chest','head')]
        zone=min((nearest_part(zone,point) for zone in legal),key=lambda zone:math.dist(zone.centre,point))
        target=tuple(b-(c-p) for b,c,p in zip(point[:2],zone.centre[:2],player.position))
        target=(min(105,max(0,target[0])),min(68,max(0,target[1])))
        return replace(player,control=None).target(target,facing,now,delay)
    chosen=target_at(ball.position)
    if path is None:
        return math.dist(player.position,ball.position[:2]),now,chosen
    # Compare actual predicted body geometry, rather than a virtual interception radius.
    best,at_best=math.inf,now
    end=path.end_time
    times=[ball.elapsed+step*PHYSICS_DT for step in range(60,max_ticks+1,60)
           if ball.elapsed+step*PHYSICS_DT<end]
    if end>ball.elapsed: times.append(end)
    # Coarse samples can step over a body standing on the path: also test the
    # moment the path passes closest to this player (path positions only, cheap).
    fine=[ball.elapsed+step*PHYSICS_DT for step in range(0,max_ticks+1,6) if ball.elapsed+step*PHYSICS_DT<=end]
    if fine:
        nearest=min(fine,key=lambda t:math.dist(path.position_at(t)[:2],player.position))
        if nearest not in times: times=sorted([*times,nearest])
    for at in times:
        # Before the cue the body has not reacted, but it still occupies space:
        # the ball can meet it passively on its current motion.
        passive=at-ball.elapsed<delay
        point=path.position_at(at)
        if prune and math.dist(player.position,point[:2])>max(limits['top'],math.hypot(*player.state[2:]))*(at-ball.elapsed)+3.6:
            continue
        if bounded:
            # step_player_si never exceeds max(top, current speed) nor changes
            # velocity faster than max(accel, brake); 1.5 m encloses every legal
            # zone's horizontal offset (upright lean included) plus ball radius.
            speed=math.hypot(*player.state[2:]); tau=at-ball.elapsed
            rate=max(limits['accel'],limits['brake'],limits.get('lateral_accel') or 0.)
            if math.dist(player.position,point[:2])>min(speed*tau+.5*rate*tau*tau,max(limits['top'],speed)*tau)+1.5:
                continue
        proposed=player if passive else target_at(point)
        future=proposed.advance(now,time_origin+at,**limits)
        def separation(snapshot):
            return min(room(zone,point)-BALL_RADIUS
                       for zone in body_zones(key,snapshot,time_origin+at)
                       if zone.zone.split('_')[-1] in ('foot','thigh','chest','head'))
        gap=separation(future)
        # Choose a reachable jump from the same predicted trajectory.
        # Take-off is a cue; actual contact still uses the shared sweep.
        if gap>0 and not passive and (jump_speed or player.leap):
            head=next(z for z in body_zones(key,future,time_origin+at) if z.zone=='head')
            rise=point[2]-head.centre[2]
            recovery=.25
            if player.leap:
                # Capability is set at take-off by the approach speed; momentum carries through.
                ceiling=math.sqrt(2*GRAVITY*max(0.,jump_height(player.leap,math.hypot(*future.state[2:]),limits['top'])))
                recovery=player.leap['recovery']
            else:
                ceiling=jump_speed
            ground=proposed
            # One-foot and two-foot take-offs; physics decides which reaches.
            for foot in TAKEOFF:
                # A V2 ceiling already includes the approach speed: no second run-up gain.
                jump=takeoff_jump(ground,now,time_origin+at,rise,ceiling,foot,limits,runup=not player.leap)
                if jump is None or jump.launched_at<now+delay+player.jump_lead(jump.speed) or player.jump and jump.launched_at<player.jump.ready_at:
                    continue
                candidate=replace(ground,jump=replace(jump,recovery=recovery))
                airborne=separation(candidate.advance(now,time_origin+at,**limits))
                if airborne<gap:
                    proposed,gap=candidate,airborne
        if gap<best:
            chosen,best,at_best=proposed,gap,time_origin+at
        if gap<=0:
            break
    return best,at_best,chosen


def plan_pursuit(ball, players, candidates, *, limits, time_origin, max_ticks=1920, surface=DEFAULT_SURFACE, jump_speeds=None, teams=None, receiver=None, shape_targets=None):
    """Give nominated players a delayed cue to a forecast intercept point.

    Candidates map IDs to (reaction delay, how far off their touch is). Planning uses
    spaced forecasts, but the shared 240 Hz sweep resolves the actual first touch.
    """
    players=dict(players)
    jump_speeds=jump_speeds or {}
    now=time_origin+ball.elapsed
    moving=any(ball.velocity) or ball.position[2]>BALL_RADIUS or any(ball.spin[:2])
    path=forecast_ball(ball,max_ticks,surface=surface) if moving else None

    plans={}
    for key,(delay,miss) in candidates.items():
        player=players[key]
        best,at_best,chosen=earliest_reach(ball,path,key,player,delay,limits=limits,time_origin=time_origin,
            max_ticks=max_ticks,jump_speed=jump_speeds.get(key),face_launch=teams is not None and moving,prune=teams is not None)
        if teams is None:
            players[key]=plan_receiving_control(ball,chosen,key,limits=limits,time_origin=time_origin,
                                                 reaction_delay=delay,miss=miss,surface=surface)
        else:
            if path is None:
                # Rank a resting-ball pursuit by travel time using existing
                # movement capabilities, not distance alone.
                horizon=max_ticks*PHYSICS_DT
                future=chosen.advance(now,now+horizon,**limits)
                best=math.dist(future.position,chosen.pending.target if chosen.pending else chosen.active.target)
                # Earliest arrival of the actual movement command.
                target=(chosen.pending or chosen.active).target
                from movement import player_arrival_time
                arrival=player_arrival_time(chosen.state,chosen.facing,chosen.active,chosen.pending,now,now+horizon,target,.01,**limits)
                at_best=arrival if arrival is not None else now+horizon
                if arrival is not None: best=0.
            plans[key]=(best,at_best,math.dist(player.position,ball.position[:2]),chosen,delay,miss)
    if teams is not None:
        selected={receiver} if receiver in plans else set()
        for team in set(teams.values()):
            eligible=[k for k in plans if teams[k]==team and k!=receiver]
            if not eligible: continue
            # The receiver's side leaves the ball to them, unless they cannot reach it:
            # then the pass is a loose ball for that side too (keeper included).
            if receiver in plans and teams[receiver]==team and plans[receiver][0]<=0: continue
            if path is not None and receiver in plans and teams[receiver]!=team:
                deadline=plans[receiver][1] if plans[receiver][0]<=0 else time_origin+path.end_time
                # All defenders with a reachable interception before the
                # receiver's projected contact can challenge; others hold shape.
                selected.update(k for k in eligible if plans[k][0]<=0 and plans[k][1]<=deadline)
            else:
                # A ball nobody on this side can reach before it leaves play is
                # not chased: they hold shape for the restart instead.
                if path is not None and any(e['kind'] not in ('ground','goal_frame') for e in path.events) and not any(plans[k][0]<=0 for k in eligible):
                    continue
                # Each team sends its best available pursuer; all other bodies
                # still participate in the real chronological collision trace.
                selected.add(min(eligible,key=lambda k:(plans[k][0]>0,plans[k][1] if plans[k][0]<=0 else plans[k][0],plans[k][2],k)))
        for key,xy in (shape_targets or {}).items():
            if key in players and key not in selected:
                player=players[key]
                players[key]=player.target(xy,player.facing,now,yields=True)
        for key in sorted(selected):
            _,at,_,chosen,delay,miss=plans[key]
            if receiver in plans and key!=receiver:
                # Approach on the near side of the projected receiver instead
                # of targeting the same body centre. Nominal chest width is
                # 2 * (.045 + .09) = .27 of stature; this is a movement cue,
                # not a player collision solver.
                receiving=plans[receiver][3].advance(now,at,**limits)
                clear=.27*receiving.height
                receiving=receiving.position
                intent=chosen.pending or chosen.active
                if math.dist(intent.target,receiving)<clear:
                    dx,dy=(a-b for a,b in zip(players[key].position,receiving))
                    separation=math.hypot(dx,dy)
                    if separation:
                        target=(receiving[0]+clear*dx/separation,receiving[1]+clear*dy/separation)
                        chosen=chosen.target((min(105,max(0,target[0])),min(68,max(0,target[1]))),
                                             intent.facing,now,delay)
            players[key]=plan_receiving_control(ball,chosen,key,limits=limits,time_origin=time_origin,
                                                 reaction_delay=delay,miss=miss,surface=surface)
    return players


def pursue_loose_ball(ball, players, candidates, *, limits, time_origin, max_ticks=1920, surface=DEFAULT_SURFACE, jump_speeds=None, teams=None, previous_touch=None, shape_targets=None):
    players=plan_pursuit(ball,players,candidates,limits=limits,time_origin=time_origin,
                         max_ticks=max_ticks,surface=surface,jump_speeds=jump_speeds,teams=teams,shape_targets=shape_targets)
    return trace_live_pass(ball,players,limits=limits,time_origin=time_origin,
                           max_ticks=max_ticks,stop_at_rest=False,surface=surface,passer=previous_touch)
