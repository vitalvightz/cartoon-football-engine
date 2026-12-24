"""What a player sees, knows and steers clear of."""
import math
from body import ANKLE_FROM_HEEL, BALL_BREADTH, FOOT, HIP, KNEE_FLEXION, LEG_FORCE, SHIN, SIDES, _rate, gait_timing, hop_share, meeting_rise, spring_time, stance_left, steered
from dataclasses import replace
from utils import GRAVITY, clamp
from .pose import body_frame
from .jump import HOP_SPARE
from .stepping import BACK_ACCEL_SHARE, PlayerIntent
from .traits import BODY_WIDTH, DREAD, FIELD_OF_VIEW, HOP_BALANCE, HOP_BERTH, HOP_TUCK, LIGHT_TOUCH, MEMORY, READY, ROUND_AGAIN, ROUND_AHEAD, ROUND_BERTH, ROUND_SPEEDS, ROUND_WAYS, STEP_TIME, STEPS_ASIDE, SWERVES, SWERVE_BERTH


def _off(point, a, b):
    """How far a turf point is from the line between two others."""
    along=[v-u for u,v in zip(a,b)]; long=sum(v*v for v in along)
    s=clamp(sum((p-u)*v for p,u,v in zip(point,a,along))/long,0.,1.) if long else 0.
    return math.dist(point,[u+s*v for u,v in zip(a,along)])


class Awareness:
    """Part of PhysicalPlayer: what a player sees, knows and steers clear of."""

    def sees(self, other):
        ahead=[b-a for a,b in zip(self.position,other.position)]
        return ahead[0]*math.cos(self.facing)+ahead[1]*math.sin(self.facing)>math.hypot(*ahead)*math.cos(FIELD_OF_VIEW)

    def notices(self, key, time):
        """This player, having seen or felt ``key`` at ``time``."""
        since=next((s for k,s,last in self.aware if k==key and time-last<MEMORY),time)
        return replace(self,aware=(*(a for a in self.aware if a[0]!=key and time-a[2]<MEMORY),(key,since,time)))

    def sure_of(self, key, time):
        """How surely (0-1) it knows, unseen, where ``key`` is: what it saw or
        felt takes its reaction time to tell it anything, and fades."""
        return next((max(0.,1-(time-last)/MEMORY) for k,since,last in self.aware if k==key and time-since>=self.reaction),0.)

    def foresees(self, other, sure=0.):
        """The push it gets ready for from ``other`` if it sees them about to
        collide (Santos et al. 2010), or is ``sure`` of them unseen, or None."""
        gap=[b-a for a,b in zip(self.position,other.position)]
        travel=[b-a for a,b in zip(self.state[2:],other.state[2:])]
        apart,speed=math.hypot(*gap),math.hypot(*travel)
        if self.swerve is not None and self.swerve[0].arrival and apart>STEP_TIME*speed:
            # Going round something, it is where that takes it that counts, while a step can still change it.
            travel=[b-a for a,b in zip(self.swerve[0].arrival,other.state[2:])]; speed=math.hypot(*travel)
        if self.sway is not None and math.hypot(*self.sway[:2])>LIGHT_TOUCH or self.dive is not None or not apart or not speed: return None
        until=-(gap[0]*travel[0]+gap[1]*travel[1])/speed**2
        miss=abs(gap[0]*travel[1]-gap[1]*travel[0])/speed
        if until<=0 or miss>=BODY_WIDTH: return None
        until-=math.sqrt(BODY_WIDTH**2-miss**2)/speed
        if self.sees(other): sure=1.
        # It has the time a step takes to set its feet, too.
        if not sure or until>READY+STEP_TIME*self.step_slowness+.28-self.reaction: return None
        # Along the line between them when they meet.
        meet=[-(g+t*max(0.,until)) for g,t in zip(gap,travel)]
        size=math.hypot(*meet)
        closing=sum(m*t for m,t in zip(meet,travel))/size
        # Standing off its feet by v*sqrt(l/g), it would be balanced once the
        # hit has changed its speed by v: what a lasting v*sqrt(g/l) asks.
        knock=closing*other.mass/(self.mass+other.mass)
        push=sure*min(self.bracing,knock*math.sqrt(GRAVITY/self.centre))
        return tuple(m/size*push for m in meet)

    def boot(self, at, yaw):
        """The (heel, toe, half width) of its boot on the turf with the ankle over ``at``."""
        size=FOOT*self.height; way=math.cos(yaw),math.sin(yaw); wide=BALL_BREADTH*size/2
        return (*(tuple(p+far*w for p,w in zip(at,way)) for far in (wide-ANKLE_FROM_HEEL*size,(1-ANKLE_FROM_HEEL)*size-wide)),wide)

    def steps_clear(self, lies):
        """This player with a foot in the air that would come down on what
        ``lies`` (time ahead, place) there going to the nearest spot free of
        it that the time left lets it reach; with none, it goes on and meets it.

        ``lies`` gives the (end, end, radius) of each thing low enough to step on."""
        pose=self.position,self.state[2:],self.facing,self.height; speed=math.hypot(*pose[1])
        busy=getattr(self.control,'sweep',self.control)   # (a chest or thigh control has no sweep)
        for side,_ in SIDES:
            foot=getattr(self.gait,side)
            if foot.lift is None or foot.caught is not None or busy is not None and busy.zone in (side+'_foot',side+'_thigh'): continue
            rate=_rate(self.gait,speed,self.height,side); left=max(0.,foot.land-self.gait.phase)/rate if rate else 0.
            _,at,_=steered(self.gait,side,foot.aside,*pose)
            things=lies(left,at) if left else ()
            def free(place):
                heel,toe,wide=self.boot(place,self.facing)
                return all(min(_off(p,a,b) for p in (heel,tuple((h+t)/2 for h,t in zip(heel,toe)),toe))>=wide+r for a,b,r in things)
            if free(at): continue
            # Shorter or longer first, then out to the foot's own side, then in.
            ahead=tuple(v/speed for v in pose[1]) if speed>.3 else body_frame(self.facing)[0][:2]
            out=(-ahead[1],ahead[0]) if side=='left' else (ahead[1],-ahead[0])
            for far in STEPS_ASIDE:
                goes=None
                for on,to in ((1,0),(-1,0),(0,1),(0,-1),(.7,.7),(-.7,.7)):
                    gait,to,gets=steered(self.gait,side,tuple(o+far*(on*a+to*b) for o,a,b in zip(foot.aside,ahead,out)),*pose)
                    # One slow on its feet brings it less far round in the time.
                    gets=min(1.,gets/self.step_slowness)
                    if free(tuple(a+gets*(b-a) for a,b in zip(at,to))): goes=gait; break
                if goes is not None: self=replace(self,gait=goes); break
        return self

    def avoids(self, other, parts, since, time, limits):
        """This player, set to keep clear of ``other``, who is in its way and
        whom it has seen there ``since`` then, or None.

        ``parts`` gives the (centre, radius) of ``other``'s body as it will be
        laid out so long from now. It goes round, speeds up, holds back or
        hops over: whichever changes its velocity least of those it thinks of
        and that the foot it is on and the time left allow. If that is more
        than its bravery grants the hit it sees coming, it takes the hit.
        """
        gait,(x,y),(vx,vy)=self.gait,self.position,self.state[2:]
        if gait is None or gait.rise is None or gait.hop or self.dive is not None or self.jump is not None or self.control is not None: return None
        if time-since<self.reaction or self.imbalance>HOP_BALANCE or self.swerve is not None and time<self.swerve[1]: return None
        (ux,uy),decel=other.state[2:],other.dive.ground_decel if other.dive is not None else None; pace=math.hypot(ux,uy)
        # Read badly, a slide goes on as it is now: as fast and no more laid out.
        shapes=[parts(self.reading*t) for t in (.1,.3,.6)]
        def under(t,berth=HOP_BERTH,off=(0.,0.)):
            # How high what lies under it then is.
            gone=t-self.reading*(t-min(t,pace/decel)+decel*min(t,pace/decel)**2/2/pace) if pace and decel else t
            at=(x+vx*t+off[0]-ux*gone,y+vy*t+off[1]-uy*gone)
            return max((c[2]+r for c,r in shapes[(t>.2)+(t>.45)] if math.dist(at,c[:2])<r+berth*self.height),default=0.)
        times=[n*.02 for n in range(1,41)]; high=[under(t) for t in times]
        way=[t for t,h in zip(times,high) if h]
        if not way: return None
        slows=max(0.,1-self.reading*(decel or 0.)*way[0]/pace) if pace else 0.
        hit=math.hypot(vx-ux*slows,vy-uy*slows)
        most=hit*(DREAD[0]+(DREAD[1]-DREAD[0])*self.bravery)
        up,clears,over=self._over(times,high,way) if other.dive is not None else (math.inf,False,None)
        around=self._round(under,times,way,time,{**limits,**(self.capacity or {})},min(most,up) if clears else most)
        if around is not None: return replace(self,swerve=around)
        return over if up<=most else None

    def goes_round(self, others, time, limits):
        """This player, set to keep clear of ``others`` (their x, y and
        velocity) on the way to where it is going, or as it was.

        It takes the velocity nearest the one it wants that its feet can bring
        it to in time to pass them all, or else the one that keeps it furthest
        from them, and looks again a step later."""
        gait,(x,y),(vx,vy)=self.gait,self.position,self.state[2:]
        if gait is None or gait.hop or self.dive is not None or self.jump is not None or self.control is not None or self.imbalance>HOP_BALANCE: return self
        if self.swerve is not None and time<self.swerve[1]: return self
        limits={**limits,**(self.capacity or {})}; speed=math.hypot(vx,vy)
        tx,ty=(b-a for a,b in zip(self.position,self.active.target)); far=math.hypot(tx,ty)
        if far<.1 or self.active.ready_at>time: return self
        pace=min(max(speed,1.),far/STEP_TIME); wants=tx/far*pace,ty/far*pace
        _,_,duty=gait_timing(speed,self.height,gait.style)
        # Its feet push only while they are down, and to the side only the outer one does.
        aside=min(limits['accel'],limits.get('lateral_accel') or limits['accel'])*min(1.,duty)
        along=limits['brake']*min(1.,2*duty)
        ux,uy=(vx/speed,vy/speed) if speed>.3 else (tx/far,ty/far)
        berth=ROUND_BERTH*self.height
        near=[(ox-x,oy-y,wx,wy,min(berth,math.hypot(ox-x,oy-y)-.02)) for ox,oy,wx,wy in others]
        times=[n*.1 for n in range(1,1+round(min(ROUND_AHEAD,far/pace)*10))]
        def spare(gx,gy):
            # The least it passes them by, past what it means to.
            cx,cy=gx-vx,gy-vy; takes=max(1e-6,math.hypot((cx*ux+cy*uy)/along,(cx*uy-cy*ux)/aside)); least=math.inf
            for t in times:
                gone=t*t/2/takes if t<takes else t-takes/2
                px,py=vx*t+cx*gone,vy*t+cy*gone
                for ox,oy,wx,wy,room in near: least=min(least,math.hypot(ox+wx*t-px,oy+wy*t-py)-room)
            return least
        if spare(*wants)>=0: return replace(self,swerve=None) if self.swerve is not None else self
        ways=[(0.,0.)]+[(share*(wants[0]*math.cos(a)-wants[1]*math.sin(a)),share*(wants[0]*math.sin(a)+wants[1]*math.cos(a)))
                        for share in ROUND_SPEEDS for way in ROUND_WAYS for a in {math.radians(way),-math.radians(way)}]
        best=None
        for goes in sorted(ways,key=lambda way: math.dist(way,wants)):
            room=spare(*goes)
            if best is None or room>best[0]: best=room,goes
            if room>=0: break
        gx,gy=best[1]; size=math.hypot(gx,gy)
        # Running on, it curves round; sideways on or going back it stays so.
        facing=math.atan2(gy,gx) if size and gx*math.cos(self.facing)+gy*math.sin(self.facing)>.5*size else self.facing
        stop=speed/2/along
        target=(x+2*gx,y+2*gy) if size else (x+vx*stop,y+vy*stop)
        return replace(self,swerve=(PlayerIntent(tuple(min(most,max(0.,p)) for p,most in zip(target,(105.,68.))),facing,time,0.,arrival=(gx,gy) if size else None),time+ROUND_AGAIN))

    def _round(self, under, times, way, time, limits, most):
        """(intent, until when) of the least change of velocity that keeps it
        clear of what is ``under`` its path, no more than ``most``, or None."""
        gait,(x,y),(vx,vy)=self.gait,self.position,self.state[2:]; speed=math.hypot(vx,vy)
        _,period,duty=gait_timing(speed,self.height,gait.style)
        def pushes(side):
            # When that foot can next push: a step is steered as it lands.
            foot=getattr(gait,side); down=foot.lift is None
            if not speed: return 0.
            if down and ((dict(SIDES)[side]+duty-gait.phase)%1)>duty/2: return 0.
            land=foot.land if not down else dict(SIDES)[side]+math.ceil(gait.phase-dict(SIDES)[side])
            return max(0.,land-gait.phase)*period
        when={side:pushes(side) for side,_ in SIDES}
        (fx,fy),(rx,ry)=(a[:2] for a in body_frame(self.facing)[:2])
        # On and back come to mind first, then to the side it can go sooner.
        thinks=((0,4,2,6,1,3,7,5) if when['left']<=when['right'] else (0,4,6,2,7,5,1,3))[:2+round(6*self.judgement)]
        for change in SWERVES:
            if change>most: break
            best=None
            for n in thinks:
                ahead,right=math.cos(n*math.pi/4),math.sin(n*math.pi/4)
                # Holding back it stops at the most, unless it stood already.
                along=vx*fx+vy*fy; size=min(change,along) if n==4 and along>1. else change
                wx,wy=vx+size*(ahead*fx+right*rx),vy+size*(ahead*fy+right*ry); goes=math.hypot(wx,wy)
                if goes>limits['top']: continue
                # Off the right foot to the left, off the left foot to the right.
                delay=when['left'] if right>.1 else when['right'] if right<-.1 else min(when.values())
                if delay>=way[0]: continue
                brake=limits['brake']*(1-(limits.get('brake_taper') or 0.)*min(1.,speed/limits['top'])**2)
                drive=limits['accel']*max(.05,1-(speed/limits['top'])**(limits.get('falloff') or 2.))
                back=brake if along>-size*ahead-1e-9 else limits['accel']*BACK_ACCEL_SHARE
                hard=1/math.hypot(ahead/(drive if ahead>0 else back),right/min(limits['accel'],limits.get('lateral_accel') or limits['accel']))
                def off(t,delay=delay,hard=hard,size=size,ahead=ahead,right=right):
                    gone=max(0.,t-delay); took=min(gone,size/hard); far=hard*took*took/2+size*(gone-took)
                    return far*(ahead*fx+right*rx),far*(ahead*fy+right*ry)
                if any(under(t,SWERVE_BERTH,off(t)) for t in times): continue
                # Of those that do, the soonest begun.
                if best is None or delay<best[0]: best=delay,(wx,wy),goes
            if best is not None:
                delay,went,goes=best
                target=(x+went[0]*2,y+went[1]*2) if goes>.3 else (x,y)
                return PlayerIntent(target,self.facing,time,delay,arrival=went if goes>.3 else None),time+way[-1]+.02
        return None

    def _over(self, times, high, way):
        """(the speed it must leave the turf with to go over what is ``high``
        in its ``way``, whether that clears it, this player set to, or None if
        it is not time yet)."""
        no=math.inf,False,None
        gait,(x,y),(vx,vy)=self.gait,self.position,self.state[2:]
        down=sum(f.lift is None for f in (gait.left,gait.right))
        if not down: return no
        left=leaves=stance_left(gait,(vx,vy),(x,y),self.facing,self.height); springs=leaves is None
        if springs:
            # Standing or walking, it dips and springs, as long as that takes.
            takes=lambda up: spring_time(up,down,self.height,math.hypot(vx,vy))
        elif way[0]<=leaves: return no
        _,period,_=gait_timing(math.hypot(vx,vy),self.height,gait.style)
        # There is another step to take first.
        waits=not springs and leaves+period/2<way[0]-.06
        # That one leaves the turf last before it.
        if waits: left=leaves=leaves+math.floor((way[0]-.02-leaves)/(period/2))*period/2
        most=self.spring_speed(down)
        # What its leg can still give before that foot leaves (a half sine's mean).
        if not springs: most=min(most,gait.rise[1]+(LEG_FORCE*2/math.pi-1)*GRAVITY*leaves)
        if most<=.3: return no
        end=next((t for t,h in zip(times,high) if t>way[0] and not h),way[-1]); tall=max(high)+.03
        fold=(HIP-SHIN*math.sin(KNEE_FLEXION))*self.height
        up,clear,over=most,fold,False; meets=meeting_rise(gait,'left',(x,y),(vx,vy),self.facing,self.height)-gait.rise[0]
        def raised(t,rises):
            # How far its feet are up then.
            leaves=takes(rises*GRAVITY) if springs else left
            flight=rises+math.sqrt(2*max(0.,GRAVITY*rises**2/2-meets)/GRAVITY)
            return hop_share(t-leaves,leaves+flight-t)
        for n in range(4,int(most*10)+1):
            rises=n/10/GRAVITY; share=min(raised(t,rises) for t in (way[0],end))
            # As low as it can, its feet drawn up no more than is easy.
            if share>0 and tall/share<=HOP_TUCK*self.height+n*n/200/GRAVITY: up,clear,over=n/10,tall/share,True; break
        if springs:
            if takes(up)>=way[0]: return no
            waits=takes(up)<way[0]-HOP_SPARE
        # One that will not clear it is a last resort.
        return up,over,None if waits else replace(self,gait=replace(gait,hop=(up,clear)))
