"""What the boots can push and hold, and answering a push."""
import math
from body import HIP, LEG_FORCE, SHOULDER_JOINT, SIDES, catch_foot, foothold, knocked, leg_bears, _on_the_spot
from dataclasses import replace
from utils import GRAVITY
from .pose import TICK, body_frame
from .stepping import turf_grip
from .traits import ARMS_LAG, EASES, EFFORT, HIP_HEIGHT, LEGS, SLIP_SPEED, STRENGTH, TIPS, TORN, TRUNK_INERTIA, TURNING_GRIP


# Where under a sole a foot is tried to press, from under the ankle (0) to its edge.
SOLE_SPOTS=1.,.5,0.


SLANTS=(1.,.8,.65,.5,.4)


class Footing:
    """Part of PhysicalPlayer: what the boots can push and hold, and answering a push."""

    @property
    def _met(self):
        """The lasting push of another body its feet mean to meet, over g:
        the next step goes where that can come from. (A knock is stepped
        under by the stride itself, at the velocity it gave.)"""
        ax,ay=max(self.sway[4:],self.awaited,key=lambda v: math.hypot(*v)) if self.sway else self.awaited
        size=math.hypot(ax,ay)
        ahead=[b-a for a,b in zip(self.position,self.active.target)]
        far=math.hypot(*ahead)
        if self.sway and size>1. and far:
            # Meaning to go through it, the feet go where its hardest push can come from.
            drive=max(0.,-(ahead[0]*ax+ahead[1]*ay)/size/max(far,.3))
            more=max(1.,drive*EFFORT*self.bracing/size)
            ax*=more; ay*=more
        met=-ax/GRAVITY,-ay/GRAVITY
        if self.sway and self.gait is not None:
            # Pressed from the side, it stays set as the push comes and goes, and eases off slowly.
            was=self.gait.brace; right=body_frame(self.facing)[1]; size=math.hypot(*was)
            side=((was[0]*right[0]+was[1]*right[1])/size)**2 if size else 0.
            held=side*size*math.exp(-TICK/EASES); now=math.hypot(*met)
            if held>now and met[0]*was[0]+met[1]*was[1]>=0: met=tuple(b*held/math.hypot(*was) for b in was)
        return met

    def _answer(self, gait, load):
        """(direction its feet answer its sway in, how hard they mean to,
        how hard they can from where they stand), m/s^2."""
        ux,uy,_,_,ax,ay=self.sway
        rx,ry=ax+2*self.balance_rate*ux,ay+2*self.balance_rate*uy
        size=math.hypot(rx,ry)
        if not size: return (0.,0.),0.,0.
        along=(rx/size,ry/size)
        most=self.bracing*min(1.,load)
        if gait is not None:
            most=min(most,self._gives(gait,load,along))
        return along,size,most

    @property
    def leant_on(self):
        """Whether it is answering another body's push."""
        return self.sway is not None and math.hypot(*self.sway[4:])>.1

    def _gives(self, gait, load, along, trusts=None, beyond=0.):
        """The hardest its planted feet can push it back against going ``along``
        (a unit x, y), m/s^2: each as far as it stands out that way, as it
        grips, and as much of the body's weight as its joints bear so. It
        presses where under its sole that gives most: at the edge the push
        slants furthest, further in it is easier on the ankle. ``trusts`` is the
        grip it goes by, if not what the turf there holds; ``beyond`` how much
        flatter than through its centre of mass it may push for now."""
        pose=self.position,self.state[2:],self.facing,self.height
        strong=self.freshness*(LEGS[0]+LEGS[1]*(STRENGTH if self.strength is None else min(1.,max(0.,self.strength/99))))
        most=0.
        for side,_ in SIDES:
            if getattr(gait,side).lift is not None: continue
            grip=trusts or self.holds(gait,side)
            for out in SOLE_SPOTS:
                reach=foothold(gait,side,along,self.position,self.facing,self.height,self.offset,out)
                for steeper in SLANTS:
                    hold=steeper*min(grip,reach+beyond)
                    if hold*load<=most: break
                    most=max(most,hold*min(load,leg_bears(gait,side,along,hold,reach,*pose,strong,self.offset)))
        return GRAVITY*most

    def _shifted(self, after, dt):
        """``after`` this tick, pressing off a foot it is about to lift, to come over the other."""
        side=self.gait.shifts
        if side is None: return after
        here,there=(getattr(self.gait,s).anchor for s in (side,'right' if side=='left' else 'left'))
        wide=math.dist(here,there); way=[(t-h)/wide for h,t in zip(here,there)]
        push=self.trusts*GRAVITY*self.gait.rise[2]*dt-sum((v-u)*w for u,v,w in zip(self.state[2:],after.state[2:],way))
        return replace(after,state=(*after.position,*(v+push*w for v,w in zip(after.state[2:],way))))

    def _tips(self, gait, load, along):
        """How hard its own weight moves a body ``along`` (a unit x, y), m/s^2,
        its planted feet all short of its centre of mass that way: below 0 they
        reach past it, and it can stand."""
        return -GRAVITY*load*max(foothold(gait,side,along,self.position,self.facing,self.height,self.offset) for side,_ in SIDES)

    def _pushed_off(self, after, dt):
        """``after`` this tick's own movement, moved no harder than the planted
        feet can push from where they stand: along its travel, and across it.
        (Whether the turf holds that, it finds out: _slipped.)
        What they cannot give is not made up for later. Nor can feet that all
        stand to one side of it hold it still: it goes the other way (a stride's
        steps, one after the other, take that out of a body on the move)."""
        gait=self.gait; load=gait.rise[2]
        push=[v-u for u,v in zip(self.state[2:],after.state[2:])]; size=math.hypot(*push)
        if after.dive is not None or load<=0: return after
        speed=math.hypot(*self.state[2:])
        x,y=(v/speed for v in self.state[2:]) if speed>1. else (p/size for p in push) if size else body_frame(self.facing)[0][:2]
        stood=_on_the_spot(speed) if any(getattr(gait,side).lift is None for side,_ in SIDES) else 0.
        short=[0.,0.]; tipping=(0.,0.) if self.leant_on else self.tipping; high=HIP*self.height+gait.rise[0]; most=TIPS*TRUNK_INERTIA*self.height**2
        for axis in ((x,y),(-y,x)):
            part=push[0]*axis[0]+push[1]*axis[1]
            against=(-axis[0],-axis[1]) if part>0 else axis
            over=abs(part)-self._gives(gait,load,against,self.trusts,0. if self.leant_on else max(0.,most-sum(t*a for t,a in zip(tipping,against)))/(high*load*GRAVITY*dt))*dt if abs(part)>1e-9 else 0.
            if over>0: short=[s+over*w for s,w in zip(short,against)]; part-=math.copysign(over,part)
            # The spot under its soles it presses on keeps it from tipping, as far as they reach.
            ends=[max(foothold(gait,side,way,self.position,self.facing,self.height,self.offset) for side,_ in SIDES) for way in (axis,(-axis[0],-axis[1]))]
            tips=sum(t*a for t,a in zip(tipping,axis)); even=(tips/(high*dt)-part/dt)/(load*GRAVITY)
            now=max(-most,min(most,tips-dt*high*(load*GRAVITY*max(-ends[1],min(ends[0],even))+part/dt)))
            tipping=tuple(t+(now-tips)*a for t,a in zip(tipping,axis))
            if stood:
                for way in (axis,(-axis[0],-axis[1])):
                    tips=self._tips(gait,load,way)*stood*dt-(part if way is axis else -part)
                    if tips>0 and self._tips(gait,load,way)>0: short=[s+tips*w for s,w in zip(short,way)]
        if not any(short): return replace(after,tipping=tipping)
        x,y,vx,vy=after.state; dx,dy=short
        return replace(after,tipping=tipping,state=(x+dx*dt/2,y+dy*dt/2,vx+dx,vy+dy))

    def _turned(self, after, dt):
        """``after`` this tick, turning as a hit has it until its boots stop it."""
        if after.dive is not None and after.dive.fall: return after
        if not self.spin or after.dive is not None: return replace(after,spin=0.) if self.spin else after
        load=self.gait.rise[2]
        slowed=math.copysign(max(0.,abs(self.spin)-TURNING_GRIP*GRAVITY*load/self.turn_inertia*dt),self.spin)
        # Turning to bar the one who shoves it, it goes on turning as it is shoved.
        own=after.facing if self.side_on else self.facing
        return replace(after,facing=math.remainder(own+(self.spin+slowed)/2*dt,math.tau),spin=slowed)

    @property
    def trusts(self):
        """How hard it dares push along the turf, over the load: it knows how
        the pitch grips on the whole, and the better its decisions the more it
        keeps in hand for a bad patch."""
        return self.grip*(1-self.turf[0]*self.judgement)

    @property
    def slipping(self):
        """The sides of the feet whose turf has given way under them."""
        return [side for side in ('left','right') if (foot:=getattr(self.gait,side)).slip and foot.lift is None]

    def holds(self, gait, side):
        """The hardest the turf under that foot can be pushed, over its load."""
        foot=getattr(gait,side)
        return turf_grip(foot.anchor,self.grip,self.turf)*(TORN if foot.slip else 1.)

    def _slipped(self, after, start, dt):
        """This body and ``after`` this tick once its feet have pushed no
        harder than the turf holds them. A foot asked for more slides away
        the way it pushes; the body gets only what is left of the push it was
        leaning on, and topples over the foot that went."""
        gait=self.gait; feet={side:foot for side in ('left','right') if (foot:=getattr(gait,side)).lift is None}
        load=gait.rise[2]
        if after.dive is not None or not feet or load<=0 or dt<1e-12: return self,after
        push=[v-u for u,v in zip(self.state[2:],after.state[2:])]; size=math.hypot(*push); full=GRAVITY*load*dt
        want=size/full; sliding=self.slipping
        # No turf holds less than this, so most steps need no look at it.
        if not sliding and want<self.grip*(1-self.turf[0]/.3035): return self,after
        holds={side:self.holds(gait,side) for side in feet}
        have=sum(holds.values())/len(holds)
        if not sliding and want<=have*(1+1e-9): return self,after
        from physics import SWEPT_MASS
        way=[p/size for p in push] if size else [0.,0.]; moved={}; gone=0.
        for side,foot in feet.items():
            since,vx,vy,far=foot.slip or (start,0.,0.,0.)
            speed=math.hypot(vx,vy); hold=holds[side]
            if not speed and want<=(hold if foot.slip else max(hold,have)): continue
            # The leg drives it one way and the turf drags on it the other.
            drives=want*max(0.,1-max(0.,-(vx*way[0]+vy*way[1]))/SLIP_SPEED)*full/len(feet)/SWEPT_MASS
            drags=hold*full/len(feet)/SWEPT_MASS
            vx-=way[0]*drives; vy-=way[1]*drives; quick=math.hypot(vx,vy)
            left=max(0.,1-drags/quick) if quick else 0.
            vx*=left; vy*=left; step=math.hypot(vx,vy)*dt
            far+=step
            if left: gone+=far/len(feet)
            moved[side]=replace(foot,slip=(since,vx,vy,far),anchor=(foot.anchor[0]+vx*dt,foot.anchor[1]+vy*dt))
        slid=replace(self,gait=replace(gait,**moved))
        short=max(0.,want-have)*full
        if short:
            x,y,vx,vy=after.state; dx,dy=(-short*w for w in way)
            after=replace(after,state=(x+dx*dt/2,y+dy*dt/2,vx+dx,vy+dy))
        tip=short+GRAVITY*gone/self.centre*dt
        if tip and any(way):
            ux,uy,wx,wy,*answer=after.sway or (0.,0.,0.,0.,*self.awaited)
            after=replace(after,sway=(ux+tip*way[0],uy+tip*way[1],wx+tip*way[0],wy+tip*way[1],*answer),
                          upset_at=after.upset_at if after.sway else start)
            # The trunk goes over with the rest of the body.
            slid=replace(slid,gait=replace(slid.gait,lean_rate=tuple(r+tip/self.centre*(way[0]*a[0]+way[1]*a[1])
                                                                     for r,a in zip(slid.gait.lean_rate,body_frame(self.facing)))))
        return slid,after

    def _braced(self, after, time, dt):
        """``after`` this tick's own movement, with no more push against its
        sway than its feet can give."""
        if after.dive is not None or self.airborne(time): return after
        load=self.gait.rise[2]
        along,wanted,most=self._answer(self.gait,load)
        over=max(0.,-sum((v-u)*a for u,v,a in zip(self.state[2:],after.state[2:],along))-most*dt)
        dx,dy=(over*a for a in along)
        ux,uy,wx,wy,*push=after.sway or self.sway
        turning=math.hypot(wx,wy)
        if wanted>most and turning and not self.slipping:
            # Overpowered, it gives ground: what its legs have left drives it
            # the way it topples, back under its trunk, and it topples that
            # much less. (A leg that is all taken up with holding it up has none.)
            left=min(load*min(self.bracing,GRAVITY*self.grip),GRAVITY*math.sqrt(max(0.,LEG_FORCE**2-load**2)))
            goes=min(turning,max(0.,left-most)*dt)/turning
            dx+=wx*goes; dy+=wy*goes
            after=replace(after,sway=(ux,uy,wx*(1-goes),wy*(1-goes),*push))
        if not (dx or dy): return after
        x,y,vx,vy=after.state
        return replace(after,state=(x+dx*dt/2,y+dy*dt/2,vx+dx,vy+dy))

    def pushed(self, pushes, time, dt, caught=()):
        """This body after ``pushes`` ((impulse N s, height m, angular impulse
        about its long axis N m s), ...) over ``dt``.

        They change its velocity by impulse/mass. Its feet answer after a
        delay, as in balance experiments, so a brief knock is carried until
        they get under it, a steady push is leant into, and one harder than
        the player can push back at throws it further and further off, until
        it falls. ``caught`` has (side, direction from the obstacle, how far
        it was taken along) of each leg something stopped in its swing, or
        swept off the turf.
        """
        x=sum(i[0] for i,_,_ in pushes)/self.mass; y=sum(i[1] for i,_,_ in pushes)/self.mass
        centre=self.centre
        ux,uy,wx,wy,ax,ay=self.sway or (0.,0.,0.,0.,*self.awaited)
        # One it was ready for, it answers at once.
        since=self.upset_at if self.sway else time-(self.latency if any(self.awaited) else 0.)
        size=math.hypot(x,y)
        if self.gait is not None and size:
            # As far as it leans into the push, its weight already meets it.
            forward,right,_=body_frame(self.facing)
            along=(x/size,y/size)
            lean=-sum((self.gait.lean[0]*f+self.gait.lean[1]*r)*a for f,r,a in zip(forward,right,along))
            more=GRAVITY*math.tan(max(0.,lean))-(ax*along[0]+ay*along[1])
            if more>0: ax+=more*along[0]; ay+=more*along[1]
        gait=self.gait
        if caught and gait is not None:
            for leg in caught: gait=catch_foot(gait,*leg[:2],self.position,self.state[2:],self.facing,self.height,time,swept=leg[2])
        vx,vy=self.state[2]+x,self.state[3]+y
        down=self.dive is not None and self.dive.launched_at<=time<self.dive.ready_at
        if gait is not None and not down:
            # Its feet are already on their way for a push it feels coming on
            # and for what it does itself: only the rest takes them unawares.
            gait=knocked(gait,self.position,(self.state[2]+ax*dt,self.state[3]+ay*dt),(vx,vy),self.facing,self.height)
        load=gait.rise[2] if gait is not None and gait.rise is not None else 1.
        if self.jump is not None and time<self.jump.landing_at: load=0.
        # About the foot it stands or next lands on, a push above the centre of
        # mass tips the body more, and one below it less.
        # With no foot down, one below it turns the body over its legs instead.
        stands=gait is None or self.jump is not None or any(f.lift is None and f.caught is None for f in (gait.left,gait.right))
        def tips(h): return h/centre if stands or h>=centre else 1+(h-centre)*centre/self.tip_inertia
        tip=[sum(i[k]*tips(h) for i,h,_ in pushes)/self.mass for k in (0,1)]
        turns=sum(t for _,_,t in pushes)/(self.turn_inertia*self.mass)
        if gait is not None and size and not down:
            # The arms stay behind as the body is knocked from under them, or
            # round between them: turned to the left, its left arm goes ahead.
            forward,right,_=body_frame(self.facing); jolt=(x-ax*dt,y-ay*dt)
            gait=replace(gait,thrown_rate=tuple(r+ARMS_LAG*j for r,j in zip(gait.thrown_rate,(*(jolt[0]*a[0]+jolt[1]*a[1] for a in (forward,right)),turns*SHOULDER_JOINT*self.height))))
        # It meets the push it feels, up to what it can give, and what is left over.
        felt=min(1.,self.bracing*dt/max(1e-9,math.hypot(x,y)))/dt
        ax+=(x*felt-ax)*self.balance_rate*dt; ay+=(y*felt-ay)*self.balance_rate*dt
        along,wanted,most=replace(self,sway=(ux,uy,wx,wy,ax,ay))._answer(gait,load)
        rx,ry=(min(wanted,most)*a for a in along)
        ux+=tip[0]; uy+=tip[1]; wx+=tip[0]-x; wy+=tip[1]-y
        before=math.hypot(ux,uy)
        ux-=rx*dt; uy-=ry*dt
        if before:
            left=min(1.,math.hypot(ux,uy)/before); wx*=left; wy*=left
        sway=(ux,uy,wx,wy,ax,ay)
        if not pushes and math.hypot(ux,uy)<1e-3 and math.hypot(ax,ay)<1e-2: sway=None
        if gait is not None and pushes and not down:
            # The ground did not give this push, so the trunk does not line up
            # with it; it is turned by it, about the hips.
            forward,right,_=body_frame(self.facing)
            turn=[sum(i[k]*(h-HIP_HEIGHT*self.height-self.lowered) for i,h,_ in pushes)/(TRUNK_INERTIA*self.mass*self.height**2) for k in (0,1)]
            gait=replace(gait,velocity=(gait.velocity[0]+x,gait.velocity[1]+y),
                         lean_rate=tuple(r+turn[0]*a[0]+turn[1]*a[1] for r,a in zip(gait.lean_rate,(forward,right))))
        after=replace(self,state=(*self.state[:2],vx,vy),gait=gait,sway=None if down else sway,upset_at=since,awaited=(0.,0.),
                      spin=(self.spin if self.dive.fall else 0.) if down else self.spin+turns,
                      dive=replace(self.dive,turning=self.dive.turning+turns) if down and self.dive.fall else self.dive)
        if after.imbalance<=1 or self.jump is not None and time<self.jump.landing_at: return after
        return after._fall((ux,uy),time,math.hypot(ux,uy)*(1-1/after.imbalance)/centre)
