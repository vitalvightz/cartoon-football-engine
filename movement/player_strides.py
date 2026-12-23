"""Carrying the stride and arms along with the movement."""
import math
from body import HIP, THIGH, _rate, _settle, foot_point, jump_arms, landed_short, pelvis_drop, steady_gait, step_gait, within_reach
from dataclasses import replace
from utils import GRAVITY, clamp
from .pose import body_frame
from .jump import AIR_FULL, HOP_ARMS
from .dive import ARM_LATENCY, STRIDE_FADE
from .traits import HIP_HEIGHT, LIMB_SUPPORT, REACTION, STEP_TIME


# How short its feet may be of the push it means to give, over its grip, before
# it steps as fast as to save itself (estimate).
SHORT=.5


class Striding:
    """Part of PhysicalPlayer: carrying the stride and arms along with the movement."""

    def _step_gait(self, after, start, end, heading=None, wants=None):
        """Carry the gait, if any, with the movement model's own state."""
        if after.gait is None or end-start < 1e-12:     # nothing but rounding left
            return after
        after=self._gait_stepped(after,start,end,heading,wants)
        for side in ('left','right'):
            # A swinging boot comes round with the body, the way that turned.
            foot=getattr(after.gait,side)
            if foot.lift is None or foot.yaw is None: continue
            behind=math.remainder(foot.yaw-after.facing,math.tau)
            if abs(behind)>math.pi/2: after=replace(after,gait=replace(after.gait,**{side:replace(foot,yaw=after.facing+math.copysign(math.pi/2,behind))}))
        if after.dive is not None and after.dive.fall:
            from physics import hands_led
            after=replace(after,dive=replace(after.dive,hands=hands_led(after,end,end-start)))
        return replace(after,gait=self._throw_arms(after.gait,start,end))

    def _turns_with_travel(self, intent, heading, wants):
        """(the heading a runner's hips have for now,) as it turns to run another
        way, or None if it does not mean to face the way it goes. Legs drive a
        body ahead, not sideways: the hips come round with its travel, as far on
        as the next step is to take that."""
        ahead=[b-a for a,b in zip(self.position,intent.target)]; speed=math.hypot(*self.state[2:])
        if speed<1. or not any(ahead) or math.cos(math.atan2(ahead[1],ahead[0])-heading)<.7: return None
        vx,vy=(v+a*STEP_TIME for v,a in zip(self.state[2:],wants))
        turn=math.remainder(heading-self.facing,math.tau); led=math.remainder(math.atan2(vy,vx)-self.facing,math.tau)
        # Never away from where it means to face, nor past it.
        return (self.facing+(max(0.,min(turn,led)) if turn>0 else min(0.,max(turn,led))),)

    def _throw_arms(self, gait, start, end):
        """``gait`` with its arms answering how far the body is off balance."""
        wanted=(0.,0.,0.)
        falling=self.dive if self.dive is not None and self.dive.fall else None
        if falling is not None: off,size=falling.direction,float(end<falling.landing_at)
        elif self.sway is not None:
            off,size=self.sway[:2],min(1.,self.imbalance)
            tripped=[side for side in ('left','right') if getattr(gait,side).caught is not None or getattr(gait,side).slip]
            if tripped and any(off):
                # A leg taken from it, or sliding away, brings the arms out however little it
                # tips, the one on the other side most (Pijnappels et al. 2010).
                size=max(size,HOP_ARMS)
                if len(tripped)==1:
                    right=body_frame(self.facing)[1]; lost=(.5 if tripped[0]=='right' else -.5)*math.hypot(*off)
                    off=[o+lost*r for o,r in zip(off,right)]
            elif gait.hop:
                # Knocked in the air, its arms stay up, and answer the knock as far as it tips.
                tips=size/(math.hypot(*off) or 1.)
                off,size=[(1-size)*f+tips*o for f,o in zip(body_frame(self.facing)[0],off)],1. if self.jump else HOP_ARMS
        elif gait.hop:
            # Jumping it swings them back as it dips, then up.
            off,size=body_frame(self.facing)[0][:2],HOP_ARMS if self.jump is None else 1.
            if len(gait.hop)==2 and gait.rise is not None and gait.rise[1]<=0 and math.hypot(*self.state[2:])<2.: off=[-o for o in off]
        elif any(self.awaited): off,size=[-a for a in self.awaited],HOP_ARMS*min(1.,math.hypot(*self.awaited)/self.bracing)
        else:
            # Its own posture and speed put it off balance as a knock does.
            off,size=self.teeters,min(1.,self.imbalance)
        if size and (gait.hop or end-self.upset_at>=ARM_LATENCY*self.reaction/REACTION):
            forward,right,_=body_frame(self.facing); length=math.hypot(*off)
            # Each arm goes on the way its swing had it, against the leg on its side
            # (one in the air is as far ahead as the other is behind).
            split=[sum((a-p)*f for a,p,f in zip(foot.anchor,self.position,forward)) if foot.lift is None else None for foot in (gait.left,gait.right)]
            left,other=(a if a is not None else -(b or 0.) for a,b in (split,split[::-1]))
            wanted=(*(size*(off[0]*a[0]+off[1]*a[1])/length for a in (forward,right)),
                    size*clamp((other-left)/(HIP*self.height),-1.,1.))
        was=self.gait
        # From a jump's arms to a fall's and back in about .1 s.
        aloft=was.aloft+(bool(gait.hop)-was.aloft)*min(1.,(end-start)/.1)
        if not (any(wanted) or any(was.thrown) or any(was.thrown_rate)): return replace(gait,aloft=0.,air=None) if gait.aloft or gait.air else gait
        air=was.air
        if self.jump is not None and air is None:
            # Steady, fresh and well within itself it holds them as it likes to.
            most=math.sqrt(2*GRAVITY*self.leap['height']) if self.leap else AIR_FULL
            air=jump_arms(was.style,self.jump.launched_at,(self.balance/99 if self.balance is not None else .7)*self.freshness*(1-.2*min(1.,self.jump.speed/most)))
        moved=[_settle(t-w,r,end-start) for t,w,r in zip(was.thrown,wanted,was.thrown_rate)]
        thrown,rate=tuple(w+o for w,(o,_) in zip(wanted,moved)),tuple(r for _,r in moved)
        if not any(wanted) and math.hypot(*thrown)<1e-3 and math.hypot(*rate)<1e-2: thrown=rate=(0.,0.,0.)
        return replace(gait,thrown=thrown,thrown_rate=rate,aloft=aloft,air=air)

    def _gait_stepped(self, after, start, end, heading=None, wants=None):
        dive=self.dive
        if dive is not None and end>dive.launched_at and start<dive.ready_at:
            # Off its feet, the body comes to carry its legs along; the
            # stride they were in runs on as it dies away.
            free=math.exp(-max(0.,(start+end)/2-dive.launched_at)/STRIDE_FADE)
            moved=tuple((1-free)*(b-a) for a,b in zip(self.position,after.position))
            phase=self.gait.phase+free*_rate(self.gait,math.hypot(*self.state[2:]),self.height)*(end-start)
            phase=min([phase,*(foot.land for foot in (self.gait.left,self.gait.right) if foot.lift is not None)])
            feet={side:replace(foot,anchor=tuple(a+m for a,m in zip(foot.anchor,moved)))
                  for side in ('left','right') for foot in (getattr(self.gait,side),)}
            pose=self.gait.velocity,after.facing,after.height
            drop=pelvis_drop(self.gait,after.position,*pose,end)
            for side,foot in feet.items():
                # A foot left behind is dragged once its leg is straight.
                if foot.lift is None or foot.caught is not None:
                    high=foot_point(self.gait,side,after.position,*pose,0.,end)[2]
                    feet[side]=replace(foot,anchor=within_reach(self.gait,side,foot.anchor,after.position,*pose,drop+high))
            falling=dive.fall and after.dive is not None
            if falling and dive.settled_at<end<dive.rising_at and (math.hypot(*after.state[2:])>.3 or max(abs(after.spin),abs(after.dive.tip_rate))>1. or after.dive.curl>.05 or end<dive.settled_at+self.aches):
                # It does not get up before it has come to rest.
                after=replace(after,dive=replace(after.dive,recovery=max(after.dive.recovery,end+.05+dive.get_up-dive.landing_at)))
            rises=falling and start<after.dive.rising_at<=end
            if rises:
                roll=after.facing-math.atan2(after.dive.direction[1],after.dive.direction[0])
                after=replace(after,dive=replace(after.dive,front=math.cos(roll)))
            if (dive.fall or dive.lead) and start<dive.settled_at<=end or rises:
                # Laid out on the turf its legs are straight whatever the
                # stride was, and it gets up onto both feet from there.
                standing=steady_gait(after.position,(0.,0.),after.facing,after.height,self.gait.phase,end,self.gait.style)
                return replace(after,gait=replace(standing,arms=self.gait.arms,pelvis=self.gait.pelvis,
                                               arm_rate=(0.,)*4,pelvis_rate=(0.,)*2))
            fade=((1-dive.laid_out(end))/max(1e-9,1-dive.laid_out(start)) if (dive.fall or dive.lead) and end<dive.settled_at
                  else math.exp(-(end-start)/STRIDE_FADE))
            gait=replace(self.gait,phase=phase,velocity=tuple(v*fade for v in self.gait.velocity),**feet)
            if dive.fall or dive.lead:
                # Trunk and arms come to lie along the body too.
                gait=replace(gait,lean=tuple(x*fade for x in gait.lean),chest=tuple(x*fade for x in gait.chest),arms=gait.arms and tuple(x*fade for x in gait.arms),
                             posture=tuple(x*fade for x in gait.posture),brace=tuple(x*fade for x in gait.brace))
            return replace(after, gait=gait)
        pose=after.position,after.state[2:],after.facing,after.height
        was=self.gait
        # It steps as fast against a body it feels or sees coming as to save itself.
        startled=self.sway is not None and end-self.upset_at<self.latency
        hurry=1. if any(self.awaited) or self.sway is not None and not startled else 0.
        if wants is not None and not startled:
            # And to have a foot where it can push the way it means to go, by as
            # much of that as those it has down do not give it.
            load=was.rise[2]
            gives=tuple((v-u)/(end-start)/load if load else 0. for u,v in zip(self.state[2:],after.state[2:]))
            hurry=max(hurry,min(1.,math.dist(wants,gives)/(self.trusts*GRAVITY)/SHORT))
        gait=step_gait(was, *pose, start, end, self._met, self._posture(end), hurry,
                       pressed=self.sway is not None, startled=startled, slow=self.step_slowness, heading=heading,
                       turning=math.remainder(after.facing-self.facing,math.tau)/(end-start),
                       floats=self._floats(start),pace=self._gathers(start)[0],wants=wants,
                       moves_to=tuple(o+v/self.topples[0] for o,v in zip(self.offset or (0.,0.),after.state[2:])))
        after=replace(after, gait=gait)
        if after.jump is not None and start<after.jump.launched_at and was.hop and len(was.hop)==2 and (gait.hop is None or len(gait.hop)>2):
            # Its feet are off the turf: the jump is what they gave it.
            after=replace(after,jump=replace(after.jump,launched_at=end,speed=gait.rise[1],push=(0.,0.),given=(0.,)*4) if gait.hop else None)
        _,rate=self.topples
        tripped=any(getattr(was,side).caught is not None and getattr(gait,side).lift is None for side in ('left','right'))
        short=landed_short(was,gait,*pose,end,rate) if tripped or after.sway is not None else None
        if tripped:
            # Landing short of where it was to hold the body up is so much
            # velocity still to get under (XcoM, Hof 2005).
            rest=after.sway[2:] if after.sway is not None else (0.,)*4
            after=replace(after,sway=(*(w+s*rate for w,s in zip(rest,short)),*rest))
            # With both legs taken from under it, the hips drop meanwhile, and
            # that and its balance decide together whether the step holds it.
            dropping=0.
            if was.rise is not None and was.left.caught is not None and was.right.caught is not None:
                dropping=max(0.,-was.rise[1])/math.sqrt(GRAVITY*self.height)/((HIP_HEIGHT*self.height+was.rise[0])/self.height)/LIMB_SUPPORT
            if after.imbalance+dropping>1: return after._fall(after.sway[:2],end)
        elif short is not None:
            # A step taken for the velocity a knock gave puts the feet back
            # under it, but for what the trunk still turns and as far as the
            # leg could not go where it was needed (Hof et al. 2010).
            ux,uy,*rest=after.sway
            size=math.hypot(ux,uy)
            if size:
                left=max(0.,sum((w+s*rate)*u for w,s,u in zip(rest,short,(ux,uy)))/size**2)
                if after.imbalance>1: return after._fall((ux,uy),end)
                if left<1: after=replace(after,sway=(ux*left,uy*left,*rest))
        if gait.rise is not None and gait.rise[1]<0 and gait.rise[0]<-THIGH*after.height:
            # Its hips sinking past its knees (stumbling over someone, say),
            # or knocked down as it dips to jump, it has fallen: a foot put down by then finds the knee on the turf.
            # The way it was being turned over, if it was.
            turned=after.sway[:2] if after.sway is not None and math.hypot(*after.sway[:2])>.3 else after.state[2:]
            return after._fall(turned,end)
        return after
