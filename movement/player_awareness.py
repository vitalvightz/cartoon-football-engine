"""What a player sees, knows and steers clear of."""
import math
from body import HIP, KNEE_FLEXION, LEG_FORCE, SHIN, SIDES, gait_timing, hop_share, meeting_rise, spring_time, stance_left
from utils import GRAVITY, replace
from .pose import body_frame
from .jump import HOP_SPARE
from .stepping import BACK_ACCEL_SHARE, PlayerIntent
from .traits import BODY_WIDTH, DREAD, FIELD_OF_VIEW, HOP_BALANCE, HOP_BERTH, HOP_TUCK, LIGHT_TOUCH, MEMORY, READY, SWERVES, SWERVE_BERTH


class Awareness:
    """Part of PhysicalPlayer: what a player sees, knows and steers clear of."""

    def sees(self, other):
        """Whether ``other`` is in view of its eyes, which go with its head."""
        ahead=[b-a for a,b in zip(self.position,other.position)]; way=self.facing if self.gaze is None else self.gaze[0]
        return ahead[0]*math.cos(way)+ahead[1]*math.sin(way)>math.hypot(*ahead)*math.cos(FIELD_OF_VIEW)

    def notices(self, key, time, state):
        """This player, having seen or felt ``key`` at ``time``, where and going as ``state`` has it."""
        since=next((s for k,s,last,_ in self.aware if k==key and time-last<MEMORY),time)
        return replace(self,aware=(*(a for a in self.aware if a[0]!=key and time-a[2]<MEMORY),(key,since,time,state)))

    def takes_in(self, me, players, time):
        """This player, ``me``, having noticed all it sees of ``players``."""
        old={a[0]:a for a in self.aware if time-a[2]<MEMORY}
        for key,other in players.items():
            if key!=me and self.sees(other): old[key]=(key,old[key][1] if key in old else time,time,other.state)
        return replace(self,aware=tuple(old.values()))

    def pictures(self, key, other, time):
        """``other`` where this player has it in mind: as it is, in view; else
        gone on as when last seen or felt; or None, not known or not there
        where it looks for it."""
        if self.sees(other): return other
        last,(x,y,vx,vy)=next(((last,state) for k,_,last,state in self.aware if k==key),(-math.inf,other.state))
        if time-last>=MEMORY: return None
        other=replace(other,state=(x+vx*(time-last),y+vy*(time-last),vx,vy))
        return None if self.sees(other) else other

    def sure_of(self, key, time):
        """How surely (0-1) it knows, unseen, where ``key`` is: what it saw or
        felt takes its reaction time to tell it anything, and fades."""
        return next((max(0.,1-(time-last)/MEMORY) for k,since,last,_ in self.aware if k==key and time-since>=self.reaction),0.)

    def foresees(self, other, sure=0.):
        """The push it gets ready for from ``other``, as it ``pictures`` it, if it sees them about to
        collide (Santos et al. 2010), or is ``sure`` of them unseen, or None."""
        gap=[b-a for a,b in zip(self.position,other.position)]
        travel=[b-a for a,b in zip(self.state[2:],other.state[2:])]
        apart,speed=math.hypot(*gap),math.hypot(*travel)
        if self.sway is not None and math.hypot(*self.sway[:2])>LIGHT_TOUCH or self.dive is not None or not apart or not speed: return None
        until=-(gap[0]*travel[0]+gap[1]*travel[1])/speed**2
        miss=abs(gap[0]*travel[1]-gap[1]*travel[0])/speed
        if until<=0 or miss>=BODY_WIDTH: return None
        until-=math.sqrt(BODY_WIDTH**2-miss**2)/speed
        if self.sees(other): sure=1.
        if not sure or until>READY+.28-self.reaction: return None
        # Along the line between them when they meet.
        meet=[-(g+t*max(0.,until)) for g,t in zip(gap,travel)]
        size=math.hypot(*meet)
        closing=sum(m*t for m,t in zip(meet,travel))/size
        # Standing off its feet by v*sqrt(l/g), it would be balanced once the
        # hit has changed its speed by v: what a lasting v*sqrt(g/l) asks.
        knock=closing*other.mass/(self.mass+other.mass)
        push=sure*min(self.bracing,knock*math.sqrt(GRAVITY/self.centre))
        return tuple(m/size*push for m in meet)

    def avoids(self, other, parts, since, time, limits):
        """This player, set to keep clear of ``other``, who lies or slides in
        its way and whom it has seen there ``since`` then, or None.

        ``parts`` gives the (centre, radius) of ``other``'s body as it will be
        laid out so long from now. It goes round, speeds up, holds back or
        hops over: whichever changes its velocity least of those it thinks of
        and that the foot it is on and the time left allow. If that is more
        than its bravery grants the hit it sees coming, it takes the hit.
        """
        gait,(x,y),(vx,vy)=self.gait,self.position,self.state[2:]
        if gait is None or gait.rise is None or gait.hop or self.dive is not None or self.jump is not None or self.control is not None: return None
        if time-since<self.reaction or self.imbalance>HOP_BALANCE or self.swerve is not None and time<self.swerve[1]: return None
        (ux,uy),decel=other.state[2:],other.dive.ground_decel; pace=math.hypot(ux,uy)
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
        up,clears,over=self._over(times,high,way)
        around=self._round(under,times,way,time,{**limits,**(self.capacity or {})},min(most,up) if clears else most)
        if around is not None: return replace(self,swerve=around)
        return over if up<=most else None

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
