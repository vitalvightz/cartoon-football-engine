"""Going down, tumbling and getting up."""
import math
import random
from body import _rate, gait_foot, left_at, pelvis_drop
from dataclasses import replace
from utils import GRAVITY, clamp
from .pose import body_frame, ease
from .dive import (
    ACHES, ACTS, ACT_PUSH, ACT_SPIN, ARM_LATENCY, CURLS, DRAGS_ASIDE, Dive, FALL_DROP, GET_UP, GOES_WITH, HOLDS_BACK, HURTS, LEGS_BEAR,
    LIES_ON, LOG, MIDDLE, ON_HEAD, ON_SIDE, OVER, OVER_INERTIA, ROLLS, ROUND, ROUNDER, SHOULDER_UNDER, SLIDE_FRICTION, SPRINT_FALL,
    SWINGS, TAPER, TWIST, TWIST_LATENCY)
from .traits import BRACE, REACTION, STRENGTH, TURN_INERTIA


class Falling:
    """Part of PhysicalPlayer: going down, tumbling and getting up."""

    @property
    def aches(self):
        """Seconds it stays down holding what was hit, longer for show."""
        return ACHES*self.hurt[1]*(1+2*self.theatre) if self.hurt and self.dive is not None and self.hurt[2]>self.dive.launched_at-HURTS else 0.

    def _fall(self,direction,time,over=0.):
        """Go down ``direction`` (x, y) from now, sliding as fast as it moved, and
        turning ``over`` (rad/s) faster than it needs to."""
        length=math.hypot(*direction)
        unit=tuple(d/length for d in direction) if length else (math.cos(self.facing),math.sin(self.facing))
        decel,speed=SLIDE_FRICTION*GRAVITY,math.hypot(*self.state[2:])
        # With a foot still down its legs give way under it; with none it drops.
        gait=self.gait
        stands=gait is None or any(foot.lift is None and foot.caught is None for foot in (gait.left,gait.right))
        bears=LEGS_BEAR*min(1.5,self.bracing/(BRACE[0]+BRACE[1]*STRENGTH)) if stands else 0.
        takes=math.sqrt(2*FALL_DROP*self.height/GRAVITY/(1-bears))
        slow=self.step_slowness/self.freshness
        feet=()
        if gait is not None:
            body=self.position,self.stride_velocity,self.facing,self.height,time
            # A foot the body has already left out of reach has come along.
            gait=replace(gait,**{side:replace(getattr(gait,side),anchor=left_at(gait,side,*body)) for side in ('left','right') if getattr(gait,side).lift is None})
            def ankle(side,gait): return gait_foot(gait,side,*body,pelvis_drop(gait,*body))[0]
            for side in ('left','right'):
                at,swings=ankle(side,gait),None
                if getattr(gait,side).lift is not None:
                    rate=_rate(gait,math.hypot(*self.stride_velocity),self.height,side)
                    before=ankle(side,replace(gait,phase=gait.phase-.004))
                    swings=tuple((a-b)/.004*rate for a,b in zip(at,before))
                    at=(at[0]-self.position[0],at[1]-self.position[1],at[2])
                feet+=((at,swings),)
        fall=Dive(time,0.,unit,math.pi/2/takes,time+takes,takes/2+speed/decel+GET_UP*slow,decel,fall=True,
                  alert=max(time,self.upset_at+ARM_LATENCY*self.reaction/REACTION),slow=slow,
                  tip_rate=over,acts=math.tau*(ACTS*self.theatre*min(1.,speed/SPRINT_FALL)+GOES_WITH*clamp((speed-ROLLS[1])/(SPRINT_FALL-ROLLS[1]),0.,1.))*random.Random(repr((time,self.state))).uniform(.5,1.5),get_up=GET_UP*slow,
                  bent=1. if gait is not None and gait.left.lift is not None else -1.,feet=feet)
        if gait is not None:
            # The trunk goes on over as fast as it was leaning that way.
            fall=replace(fall,tips=max(0.,sum(rate*sum(u*v for u,v in zip(unit,way)) for rate,way in zip(gait.lean_rate,body_frame(self.facing)))))
        control=self.control if self.control is not None and self.control.ready_at<=time else None
        return replace(self,sway=None,dive=fall,control=control,gait=gait)

    def _tumble(self, start, end):
        """A falling body's own way from ``start`` to ``end``: over the turf,
        then down on it, sliding, swinging round and rolling as its momentum
        has it, until it gets up. Rolling is turning about its long axis."""
        dive=self.dive
        x,y,vx,vy=self.state
        facing,spin=self.facing,self.spin
        (ux,uy),turning=dive.direction,dive.turning
        steps=max(1,math.ceil((end-start)*120-1e-6)); dt=(end-start)/steps
        tipped,tip_rate,curl,acts=dive.tipped,dive.tip_rate,dive.curl,dive.acts
        impact=2*FALL_DROP*self.height/(dive.landing_at-dive.launched_at)/GRAVITY/(dive.settled_at-dive.landing_at)
        for n in range(steps):
            now=start+(n+.5)*dt
            roll=math.remainder(facing-math.atan2(uy,ux),math.tau)
            thick,head,middle,end_over=((a+(b-a)*curl)*self.height for a,b in (OVER,ON_HEAD,MIDDLE,OVER_INERTIA))
            inertia,radius=TURN_INERTIA*self.height**2*(ROUND[0]+(ROUND[1]-ROUND[0])*curl),LOG*self.height+(thick-LOG*self.height)*curl
            end_over*=self.height
            hurry=max(math.hypot(vx,vy),radius*abs(spin),thick*abs(tip_rate))
            fast=ease(clamp((hurry-ROLLS[0])/(ROLLS[1]-ROLLS[0]),0.,1.)) if now>dive.alert and now<dive.rising_at else 0.
            # It does not open up on its way over its head, nor before it has slowed.
            stays=max(min(1.,2*abs(math.sin(tipped))),clamp(hurry/ROLLS[0]-.5,0.,1.)*(now<dive.rising_at))
            curl+=clamp(max(fast,curl*stays)-curl,-dt/CURLS/dive.slow,dt/CURLS/dive.slow)
            # The way it already turns, or over the leg that was left behind.
            # Stood on its head it cannot roll like a log (level: 1 lying, 0 on its head).
            across,level=vy*ux-vx*uy,math.cos(tipped)
            over=math.copysign(1.,-across*level if abs(across*level)>.5 and now>=dive.landing_at else spin if abs(spin)>.5 else math.sin(roll) if abs(math.sin(roll))>.05 else dive.bent)
            if now<dive.landing_at:
                # It turns to meet the turf with its front, or its back if that is nearer.
                if now>dive.alert+(TWIST_LATENCY-ARM_LATENCY)*self.reaction/REACTION:
                    aim=over*fast*SHOULDER_UNDER if abs(roll)<=math.radians(100) else math.copysign(math.pi,roll)
                    wanted=clamp((aim-roll)*8,-TWIST/dive.slow,TWIST/dive.slow)
                    spin+=clamp(wanted-spin,-30*dt,30*dt)
            else:
                along=vx*ux+vy*uy
                slip=across+spin*radius*level
                # It comes down with more than its weight on the turf.
                load=1+impact*(now<dive.settled_at)
                skid=along-thick*tip_rate
                size=math.hypot(skid,slip)
                if size:
                    # Friction works against the way its surface slides, no
                    # further than to a stop, or to rolling without sliding.
                    drag=load*dive.ground_decel*dt/size
                    a=-skid*min(drag,1/(1+thick*thick/end_over)); b=-slip*min(drag,1/(1+(radius*level)**2/inertia))
                    vx+=a*ux-b*uy; vy+=a*uy+b*ux; spin+=b*radius*level/inertia
                    tip_rate-=a*thick/end_over
                    turning+=a*DRAGS_ASIDE*self.height*math.sin(roll)*level/(OVER_INERTIA[0]*self.height**2)
                # Lying on its side it is higher than on its front or back.
                spin-=GRAVITY*ON_SIDE*(ROUNDER[0]+(ROUNDER[1]-ROUNDER[0])*curl)*self.height*level**2*math.sin(2*roll)/inertia*dt
                if acts and hurry<ROLLS[1] and abs(level)>.5 and now>dive.settled_at:
                    if over*math.sin(2*roll)>=0:
                        # Slowing down, it swings itself up onto its side and lets
                        # go over it, more lazily the nearer it is to done.
                        aim=ACT_SPIN*min(1.,.5+acts/math.tau/2)/dive.slow
                        spin+=over*clamp(aim-over*spin,0.,ACT_PUSH/dive.slow*dt)
                    acts=max(0.,acts-abs(spin)*dt)
                # Knees and elbows make it no rounder a drum curled up.
                holds=HOLDS_BACK*radius/LOG*GRAVITY*dt
                spin-=clamp(spin,-holds/inertia,holds/inertia)
                # It lies on its length, less of it curled up, and must be
                # lifted over the end of that: dragging on the turf does not
                # do it, only a hit that sent it over hard enough.
                flat=GRAVITY*(LIES_ON[0]+(LIES_ON[1]-LIES_ON[0])*curl)*self.height*abs(level)*dt
                # Curled up it still has to be lifted to come up over its feet.
                if tipped<0: head=ON_HEAD[0]*self.height
                tip_rate-=(GRAVITY*head*math.sin(2*tipped)*dt+math.copysign(flat,tipped)*(tipped!=0))/end_over
                holds=(2*holds*abs(level)+flat*(tipped==0))/end_over
                tip_rate-=clamp(tip_rate,-holds,holds)
                was,tipped=tipped,tipped+tip_rate*dt
                if was*tipped<0: tip_rate*=curl; tipped*=curl>.5
                # Its middle goes on, and the hips go round that.
                x+=middle*math.sin(tipped)*tip_rate*dt*ux; y+=middle*math.sin(tipped)*tip_rate*dt*uy
                if abs(tipped)>math.radians(135):
                    # The same body, told from its other end.
                    ux,uy=-ux,-uy; tipped=math.copysign(math.pi,tipped)-tipped; tip_rate=-tip_rate
                # What drags sideways ahead of its middle swings it round; once it
                # rolls nothing does.
                if size: turning-=slip/size*SWINGS*load*min(1.,size)*dt
                # Friction along a sliding rod slows its turning at decel/speed,
                # sooner once it rolls, down to the curve it rolls round.
                curve=-spin*TAPER*(1-curl)*level
                turning=curve+(turning-curve)*math.exp(-dive.ground_decel/max(size,abs(turning)*self.height/3,.05)*dt)
            c,s=math.cos(turning*dt),math.sin(turning*dt)
            ux,uy=c*ux-s*uy,s*ux+c*uy
            facing+=(spin+turning)*dt
            x,y=clamp(x+vx*dt,0,105),clamp(y+vy*dt,0,68)
        size=math.hypot(ux,uy)
        return replace(self,state=(x,y,vx,vy),facing=math.remainder(facing,math.tau),spin=spin,
                       dive=replace(dive,direction=(ux/size,uy/size),turning=turning,tipped=tipped,tip_rate=tip_rate,curl=curl,acts=acts))
