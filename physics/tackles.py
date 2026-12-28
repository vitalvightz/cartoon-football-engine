"""Slides and standing challenges."""
import math
from ball import (
    BALL_RADIUS, DEFAULT_SURFACE, FootControl, LimbSweep, PHYSICS_DT, ROLLING_SHARE, air_drag, forecast_ball, room, swept_contact)
from body import FOOT, HIP
from movement import Dive, body_frame
from utils import GRAVITY, clamp, replace
from .falling import HOOK_DRAW, HOOK_PART, HOOK_ROOM, HOOK_SIDE, HOOK_TURN, HOOK_WIDE, HURDLE_FROM, LUNGE_PUSH, SLIDE_SIT, SLIDE_TRUNK, SLIDE_WAIT
from .zones import body_zones, foot_points, grounded_shift
from .contacts import parts_meet
from .sweeps import left_with, limb_sweep_towards, ticks_on

def slide_hook(key,player,path,*,now,stop,time_origin,quality,action,speed,limits):
    """``player``, sliding from ``now`` until it stops at ``stop``, with the
    foot action that takes the ball along, or None.

    The foot passes a ball that runs with the slide on its player's side of
    it, turns towards it and stays in front, drawn in a little: the outer leg
    toe first, the near one heel first. Turf slows the slider more than the
    ball, so the ball settles against the foot and stops with them.
    """
    side=player.dive.lead; name=side+'_foot'; boot=.04*player.height
    turn=math.copysign(1,player.dive.turn); step=HOOK_PART/5; track=[player]
    for i in range(math.ceil((stop-now)/step)): track.append(ticks_on(track[-1],now+i*step,now+(i+1)*step,limits))
    where=lambda i: path.position_at(min(path.end_time,now+i*step-time_origin))
    def touches(p,i): return {z.zone for z in body_zones(key,p,now+i*step) if room(z,where(i))<BALL_RADIUS}
    for i in range(10,len(track)-15,2):
        # It starts before anything has touched the ball.
        if touches(track[i-10],i-10): return None
        p,at,point=track[i],now+i*step,where(i)
        pace=math.hypot(*p.state[2:])
        if at-2*HOOK_PART<p.dive.launched_at or point[2]>BALL_RADIUS+1e-8 or pace<.5: continue
        along=tuple(v/pace for v in p.state[2:]); out=(turn*along[1],-turn*along[0])
        ball=tuple((b-a)/step for a,b in zip(point[:2],where(i+1)[:2]))
        (ahead,across),(gap,_)=([sum(v*x for v,x in zip(vector,axis)) for axis in (along,out)] for vector in (ball,tuple(b-q for b,q in zip(point,p.position))))
        # Slower than the slide it falls back towards the body first; there has
        # to be room for that, and for its drift across, before it settles.
        settle=p.dive.ground_decel-DEFAULT_SURFACE.rolling_decel-ROLLING_SHARE*air_drag(ahead)*ahead**2
        if not HOOK_ROOM*p.height<gap-max(0.,pace-ahead)**2/(2*settle)<HIP*p.height or abs(across)*(stop-at)>FOOT*p.height: continue
        place=lambda forth,wide: tuple(c+forth*a+wide*o for c,a,o in zip(point,(*along,0.),(*out,0.)))
        fits=False; goal=place(BALL_RADIUS+boot,HOOK_SIDE)
        def offset(q,when,to):
            sweep=limb_sweep_towards(key,q,to,name,when,1.,99.)
            return sweep and sweep.waypoints[0]
        # Where its foot has to go for the boot to be there.
        for _ in range(6):
            fits,reach=False,offset(p,at,goal)
            if reach is None: break
            try: trial=FootControl(LimbSweep(name,(0.,0.,0.),(0.,0.,0.),4*HOOK_PART,speed,(reach,)),at-2*HOOK_PART,quality,action)
            except ValueError: break
            foot=[z.centre for z in body_zones(key,replace(p,control=trial),at) if z.zone==name]
            # Its forefoot goes in front, the ankle and shin stay beside.
            sides=[(sum((c-b)*o for c,b,o in zip(z,point,out)),sum((c-b)*a for c,b,a in zip(z,point,along))) for z in foot]
            wide=sum(x for x,_ in sides)/len(sides)-HOOK_SIDE
            front=min(y for _,y in sorted(sides,key=lambda x: abs(x[0]))[:3])
            high=sum(z[2] for z in foot)/len(foot)-point[2]
            if fits:=abs(BALL_RADIUS+boot-front)<.02 and abs(wide)<.03 and high<.03: break
            goal=tuple(g+(BALL_RADIUS+boot-front)*a-wide*o-u for g,a,o,u in zip(goal,(*along,0.),(*out,0.),(0.,0.,high)))
        if not fits: continue
        forth=sum((g-c)*a for g,c,a in zip(goal,point,along))
        way=[offset(track[i-5],at-HOOK_PART,place(forth-HOOK_PART*ahead-.1,HOOK_WIDE))]
        for n,q in enumerate(track[i::5]):
            drawn=HOOK_DRAW*p.height*n*5/(len(track)-i)
            way.append(offset(q,at+n*HOOK_PART,(*(g+u-v-drawn*a for g,u,v,a in zip(goal,q.position,p.position,along)),goal[2])))
        if None in way: continue
        way.append(tuple(v/2 for v in way[-1]))
        try: command=FootControl(LimbSweep(name,(0.,0.,0.),(0.,0.,0.),HOOK_PART*(len(way)+1),speed,tuple(way)),at-2*HOOK_PART,quality,action)
        except ValueError: continue
        # Its foot is the first of it to meet the ball, once it is in front.
        first=next(((j,z) for j in range(i-9,len(track)) if (z:=touches(replace(track[j],control=command),j))),None)
        if first and first[0]>=i and first[1]=={name}: return replace(player,control=command)
    return None


def plan_slide(ball,player,key,direction,*,action,quality,delay,duration,limits,time_origin,surface,trail='fold',drive=0.,leap=0.,studs=0.,keep=False):
    """Go down so that a foot meets the ball wherever along the slide it can.

    Either leg leads, from the stride that has it in the air, and the other
    folds; the body lies back as far as the leg has to stretch. The slide
    that gets to the ball first is taken, and none if no foot gets there.

    How rash it is belongs to the player: the other leg may go in ``trail``
    'along' (two-footed) or 'apart' (scissors) instead, and ``drive``, 0 to 1,
    is how hard it throws itself in off the standing leg; ``leap`` (m/s) is how
    much of that goes up, and ``studs``, 0 to 1, how far its toes are up.

    To ``keep`` the ball it hooks a foot round it where it can (slide_hook),
    so that the ball stops where it gets up, and else plays it as it would.
    """
    now=time_origin+ball.elapsed
    decel=.5*GRAVITY # provisional player/turf kinetic friction; not ball friction
    speed=limits['top']*(.4+.6*quality)
    leg=HIP*player.height
    path=forecast_ball(ball,math.ceil((delay+SLIDE_WAIT+1.+math.hypot(*player.state[2:])/decel+duration)/PHYSICS_DT),surface=surface)
    where=lambda at: path.position_at(min(path.end_time,at-time_origin))
    def going_down(entry,launch,away,lead,**pose):
        # The faster it already runs, the less a push still adds.
        push=drive*LUNGE_PUSH*player.grip*GRAVITY*max(0.,1-math.hypot(*entry.state[2:])/limits['top'])
        push=tuple(-push*x for x in away)
        run=math.hypot(*(v+p for v,p in zip(entry.state[2:],push)))
        other=getattr(entry.gait,'left' if lead=='right' else 'right')
        left=sum((p-a)*f for p,a,f in zip(entry.position,other.anchor,body_frame(entry.facing)[0]))/player.height
        down=Dive(launch,leap,away,math.pi/2,launch+1.,1.7,decel,push=push,lead=lead,recline=SLIDE_TRUNK[0],trail=trail,
                  tuck=clamp((left-HURDLE_FROM[0])/(HURDLE_FROM[1]-HURDLE_FROM[0]),0.,1.),**pose)
        # The hips drop to the turf no faster than they would fall, from
        # as fast as the stride was lifting them.
        fall=-grounded_shift(replace(entry,dive=down,jump=None),launch+1.)
        up=leap+(entry.gait.rise[1] if entry.gait.rise is not None else 0.)
        lower=(up+math.sqrt(up*up+2*GRAVITY*fall))/GRAVITY
        stops=max(duration,run/decel)
        return replace(player,dive=replace(down,rotation_rate=math.pi/(2*lower),landing_at=launch+lower,recovery=stops-min(stops,math.sqrt(2*SLIDE_SIT*player.height/decel))+down.rising),jump=None),launch+lower+stops
    def leading(entry):
        up=[side for side in ('left','right') if getattr(entry.gait,side).lift is not None]
        return up[0] if up else None
    step,launch,entry=PHYSICS_DT,now+delay,ticks_on(player,now,now+delay,limits)
    best,nearest=player,player.height     # a step from where it stands up
    if keep:
        for wait in range(math.ceil(SLIDE_WAIT/HOOK_PART)):
            start=launch+wait*HOOK_PART
            waited=entry if not wait else ticks_on(waited,start-HOOK_PART,start,limits)
            pace,lead=math.hypot(*waited.state[2:]),leading(waited)
            if pace<1. or not lead: continue
            # Its feet go past the ball, not at it, on whichever side it is.
            along=tuple(v/pace for v in waited.state[2:]); point=where(start)
            beside=along[0]*(point[1]-waited.position[1])-along[1]*(point[0]-waited.position[0])
            sliding,stop=going_down(waited,start,tuple(-x for x in along),lead,toes=1.,turn=math.copysign(HOOK_TURN,beside or (1 if lead=='right' else -1)))
            kept=slide_hook(key,sliding,path,now=now,stop=stop,time_origin=time_origin,quality=quality,action=action,speed=speed,limits=limits)
            left=kept and left_with(ball,key,kept,time_origin,limits,surface)
            if kept and left<nearest: best,nearest=kept,left
        if best is not player: return best
    met,tried=math.inf,set()
    while launch<=now+delay+SLIDE_WAIT and launch<met and len(tried)<2:
        lead=leading(entry) or (None if tried else 'right')
        if lead and lead not in tried:
            tried.add(lead)
            delta=tuple(b-a for a,b in zip(entry.position,where(launch)[:2])); distance=math.hypot(*delta)
            away=tuple(-x/distance for x in delta) if distance else tuple(-x for x in direction)
            sliding,stop=going_down(entry,launch,away,lead,toes=studs)
            slide,future,at=sliding.dive,sliding,now
            while at<launch+duration/2: future=future.advance(at,at+step,**limits); at+=step
            while at<min(met,stop):
                point=where(at)
                gap=math.dist(future.position,point[:2])
                if point[2]<=BALL_RADIUS+1e-8 and gap<leg+2*BALL_RADIUS:
                    stretch=min(1.,max(0.,2*gap/leg-1))
                    laid=replace(slide,recline=SLIDE_TRUNK[0]+stretch*(SLIDE_TRUNK[1]-SLIDE_TRUNK[0]))
                    there=replace(future,dive=laid)
                    foot=min(foot_points(body_zones(key,there,at,include_control=False),lead+'_foot'),key=lambda z:math.dist(z.centre,point))
                    target=tuple(b-d*(BALL_RADIUS+foot.radius-.015) for b,d in zip(point,(*direction,0.)))
                    sweep=limb_sweep_towards(key,there,target,foot.zone,at,duration,speed)
                    command=sweep and FootControl(sweep,at-duration/2,quality,action)
                    if command and any(z.zone==sweep.zone and room(z,point)<=BALL_RADIUS
                                       for z in body_zones(key,replace(there,control=command),at)):
                        best,met=replace(sliding,dive=laid,control=command),at
                        break
                for _ in range(4): future=future.advance(at,at+step,**limits); at+=step
        entry=entry.advance(launch,launch+step,**limits); launch+=step
    return best


def _swept_bounds(start,end):
    """Box enclosing the interpolated part, including the swept test's contact threshold."""
    radius=max(start.radius+abs(start.taper),end.radius+abs(end.taper))+1e-9
    axes=(0.,0.,0.)
    limits=[(min(a-abs(u),b-abs(v))-radius,max(a+abs(u),b+abs(v))+radius)
            for a,b,u,v in zip(start.centre,end.centre,start.axis or axes,end.axis or axes)]
    return tuple(x for x,_ in limits),tuple(y for _,y in limits)


def challenge_contact(tackler,attacker,before,after,start,end,technique=None,*,limits=None):
    """Swept foot-to-leg contact evidence; referee severity remains a separate decision."""
    if end<=start or technique=='contain': return None
    command=before[tackler].control
    shoulder=technique=='shoulder'
    dive=before[tackler].dive
    sliding=technique=='sliding' and dive and dive.ground_decel
    if not shoulder and (not isinstance(command,FootControl) or command.action!='tackle_contact'):
        return None
    ready=dive.launched_at if sliding else command.ready_at if not shoulder else start
    finish=dive.ready_at if sliding else command.end_at if not shoulder else end
    if ready>=end or finish<=start: return None
    if not shoulder and limits is not None:
        lo=max(start,ready);hi=min(end,finish)
        segments=len(command.sweep.waypoints)+1
        cuts=[lo,hi,*(t for i in range(segments+1) if lo<(t:=command.ready_at+i*command.sweep.duration/segments)<hi)]
        if sliding: cuts.extend(t for t in (dive.landing_at,dive.ready_at-dive.rising) if lo<t<hi)
        cuts=sorted(set(cuts))
        if cuts!=[start,end]:
            for a,b in zip(cuts,cuts[1:]):
                first=challenge_contact(tackler,attacker,
                    {k:before[k].advance(start,a,**limits) for k in (tackler,attacker)},
                    {k:before[k].advance(start,b,**limits) for k in (tackler,attacker)},a,b,technique)
                if first: return first
            return None
    a0=body_zones(tackler,before[tackler],start);a1=body_zones(tackler,after[tackler],end)
    b0=body_zones(attacker,before[attacker],start);b1=body_zones(attacker,after[attacker],end)
    target=[(b,d,_swept_bounds(b,d)) for b,d in zip(b0,b1)
            if (b.zone in ('torso','chest') if shoulder else b.zone.endswith(('_foot','_shin','_thigh')))]
    first=None
    for a,c in zip(a0,a1):
        if (a.zone not in ('torso','chest') if shoulder else not a.zone.endswith(('_foot','_shin','_thigh')) if sliding else a.zone!=command.sweep.zone): continue
        low,high=_swept_bounds(a,c)
        for b,d,(left,right) in target:
            if any(h<l or r<u for u,h,l,r in zip(low,high,left,right)): continue
            p=tuple(x-y for x,y in zip(a.centre,b.centre));q=tuple(x-y for x,y in zip(c.centre,d.centre))
            if a.axis is not None or b.axis is not None:
                met=parts_meet(a,c,b,d)
                if met is None: continue
                f,(a,b),(c,d)=met
                p=tuple(x-y for x,y in zip(a.centre,b.centre));q=tuple(x-y for x,y in zip(c.centre,d.centre))
            elif sum((y-x)*x for x,y in zip(p,q))>=0: continue
            else: f=swept_contact(p,q,(0,0,0),a.radius+b.radius)
            if f is not None:
                separation=tuple(x+f*(y-x) for x,y in zip(p,q))
                distance=math.hypot(*separation)
                closing=-sum((y-x)*n for x,y,n in zip(p,q,separation))/(end-start)/distance if distance else 0.
                if closing<=0: continue
                position=tuple(x+f*(y-x) for x,y in zip(b.centre,d.centre))
                at=start+f*(end-start)
                if first is None or at<first['time']:
                    first=dict(kind='challenge_contact',time=at,player=tackler,victim=attacker,
                               zone=b.zone,technique=technique,relative_speed=math.dist(p,q)/(end-start),
                               closing_speed=closing,position=position,normal=tuple(n/distance for n in separation),
                               swing_start=ready,
                               lateral=abs(math.sin(math.atan2(separation[1],separation[0])-before[attacker].facing)))
    return first
