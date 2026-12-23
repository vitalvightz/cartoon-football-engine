"""Getting to the ball: where to stand, jumping for it, receiving it."""
import math
from ball import (
    BALL_RADIUS, BodyControl, DEFAULT_SURFACE, FootControl, LimbSweep, PHYSICS_DT, effective_mass_range, nearest_part, room, standing_contact_zones)
from body import STUD_TIP
from movement import TAKEOFF, body_frame, jump_height
from utils import GRAVITY, clamp, replace
from . import settings
from .zones import body_zones, with_gait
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


def plan_receiving_control(ball, player, key, *, limits, time_origin, reaction_delay, miss=(0.,0.,0.,0.), surface=DEFAULT_SURFACE, max_ticks=1920):
    """Meet a ball with a foot, thigh or chest that gives way as it arrives.

    The ball answers as it would to any other surface, so the touch is only as
    good as the movement. ``miss`` is how far that is from the plan
    (ball.touch_spread). Predict only the receiver's potential contact, not the
    result of the actual contested pass. The real shared trace may hit someone
    else or miss the intended zone.
    """
    if player.dive and time_origin+ball.elapsed<player.dive.ready_at: return player
    foresee=lambda ball,players,ticks: trace_live_pass(
        ball,players,limits=limits,time_origin=time_origin,max_ticks=ticks,
        stop_at_rest=any(ball.velocity) or ball.position[2]>BALL_RADIUS,surface=surface)
    jointed=settings.CONNECTED_LEG_GEOMETRY and player.gait is not None
    if not jointed: predicted,players,contact=foresee(ball,{key:player},max_ticks)
    else:
        # It may go between his legs, or on to a shin: then he puts out the foot it comes nearest.
        now,players,contact,nearest=ball,{key:player},None,None
        for _ in range(0,max_ticks,4):
            was=now; now,players,contact=foresee(now,players,4)
            if contact is None and now.elapsed==was.elapsed: break
            if math.dist(now.position[:2],players[key].position)<player.height:
                for zone in body_zones(key,players[key],time_origin+now.elapsed):
                    if zone.zone.endswith('_foot') and (nearest is None or room(zone,now.position)<nearest[0]): nearest=room(zone,now.position),now,players,zone.zone
            if contact is not None: break
        predicted=now
        if (contact is None or contact.get('zone','').endswith('_shin')) and nearest:
            _,predicted,players,zone=nearest
            contact=dict(kind='player_contact',player=key,zone=zone,body_velocity=(*players[key].state[2:],0.),body_mass_range=effective_mass_range(zone))
    if contact is None or contact['kind']!='player_contact' or contact['zone'].split('_')[-1] not in ('foot','thigh','chest','head'):
        return player
    arrival=time_origin+predicted.elapsed
    available=predicted.elapsed-ball.elapsed-reaction_delay
    if available<=0: return player
    late,aside,high,firm=miss
    at_contact,point,body=players[key],predicted.position,contact['body_velocity']
    if at_contact.dive and arrival<at_contact.dive.ready_at: return player      # he will be falling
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


def stands_at(key, player, point, facing, time):
    """Where it stands for the nearest part it may play a ball with to be at ``point``."""
    still=replace(player,facing=facing,control=None)
    # As he will stand, not as he is in the middle of a stride.
    if player.gait is not None: still=with_gait(key,replace(still,state=(*player.position,0.,0.),gait=None),time)
    zone=min((nearest_part(zone,point) for zone in body_zones(key,still,time)
              if zone.zone.split('_')[-1] in ('foot','thigh','chest','head')),key=lambda zone:math.dist(zone.centre,point))
    x,y=(b-(c-p) for b,c,p in zip(point[:2],zone.centre[:2],player.position))
    return min(105,max(0,x)),min(68,max(0,y))


def leaps(ground, now, at, rise, delay, limits, jump_speed=None):
    """The one- and two-footed jumps, if any, that take its head up by ``rise`` at ``at``,
    left for no sooner than ``delay`` and the time its legs need."""
    recovery,ceiling=.25,jump_speed
    if ground.leap:
        # Capability is set at take-off by the approach speed; momentum carries through.
        ceiling=math.sqrt(2*GRAVITY*max(0.,jump_height(ground.leap,math.hypot(*ground.advance(now,at,**limits).state[2:]),limits['top'])))
        recovery=ground.leap['recovery']
    for foot in TAKEOFF if ceiling else ():
        # A V2 ceiling already includes the approach speed: no second run-up gain.
        jump=takeoff_jump(ground,now,at,rise,ceiling,foot,limits,runup=not ground.leap)
        if jump is not None and jump.launched_at>=now+delay+ground.jump_lead(jump.speed) and not (ground.jump and jump.launched_at<ground.jump.ready_at):
            yield replace(jump,recovery=recovery)


def earliest_reach(ball, path, key, player, delay, *, limits, time_origin, max_ticks=1920, jump_speed=None):
    """Closest legal-zone approach of one player to a forecast ball path: (gap, absolute time, intent).

    gap<=0 means the player's executable movement (and optional jump) can
    touch the path. A coarse 60-tick cue search, without the times the body
    provably cannot reach: the first touch is right, the closest miss is not.
    For weighing up a pass only; who chases a ball decides in ``chase``.
    """
    now=time_origin+ball.elapsed
    if player.capacity: limits={**limits,**player.capacity}
    # Receive facing the incoming delivery rather than running through it.
    facing=math.atan2(ball.position[1]-player.position[1],ball.position[0]-player.position[0])
    def target_at(point):
        return replace(player,control=None).target(stands_at(key,player,point,facing,now),facing,now,delay)
    chosen=player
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
    # step_player_si never exceeds max(top, current speed) nor changes
    # velocity faster than max(accel, brake); 1.5 m encloses every legal
    # zone's horizontal offset (upright lean included) plus ball radius.
    speed=math.hypot(*player.state[2:])
    rate=max(limits['accel'],limits['brake'],limits.get('lateral_accel') or 0.)
    for at in times:
        # Before the cue the body has not reacted, but it still occupies space:
        # the ball can meet it passively on its current motion.
        tau=at-ball.elapsed; passive=tau<delay
        point=path.position_at(at)
        if math.dist(player.position,point[:2])>min(speed*tau+.5*rate*tau*tau,max(limits['top'],speed)*tau)+1.5: continue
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
            for jump in leaps(proposed,now,time_origin+at,point[2]-head.centre[2],delay,limits,jump_speed):
                candidate=replace(proposed,jump=jump)
                airborne=separation(candidate.advance(now,time_origin+at,**limits))
                if airborne<gap: proposed,gap=candidate,airborne
        if gap<best:
            chosen,best,at_best=proposed,gap,time_origin+at
        if gap<=0:
            break
    return best,at_best,chosen




