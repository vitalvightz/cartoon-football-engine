"""Getting ready for a jump and leaving the ground."""
import math
from body import SIDES, STEP_PACE, WALKS_IN, gait_timing, running_spring, spring_time, springs_from, stance_left, step_pace
from dataclasses import replace
from utils import GRAVITY
from .support import GATHERS
from .pose import TICK
from .jump import SPRUNG, TAKEOFF, jump_contact, jump_height
from .traits import AGILITY, BALANCE, HOP_HEIGHT


class Springing:
    """Part of PhysicalPlayer: getting ready for a jump and leaving the ground."""

    def airborne(self, time):
        """Whether it is in the air of a jump at ``time``."""
        return self.jump is not None and self.jump.launched_at<=time<self.jump.landing_at

    def _driven(self, start, end, grips, metrics, limits):
        """Moved a tick as it springs: its legs, driving it up, also give its
        jump's push along the turf, spread over what is left of the drive."""
        jump,load,dt=self.jump,self.gait.rise[2],end-start
        gave=jump.given; left=[p-g for p,g in zip(jump.push,gave[2:])]; size=math.hypot(*left)
        adds=(0.,0.)
        if size and load>1:
            # (It may leave a little sooner than it means to.)
            most=(SPRUNG*self.gait.hop[0]-self.gait.rise[1])/((load-1)*GRAVITY)
            adds=tuple(v*min(1.,dt/max(dt,most),grips*load*GRAVITY*dt/size) for v in left)
        # What it does on the turf goes on as if it had not been pushed.
        after=replace(self,jump=replace(jump,push=(0.,0.),given=(0.,)*4),state=tuple(s-g for s,g in zip(self.state,gave)))._move(start,end,metrics=metrics,**limits)
        gave=(*(g+(v+a/2)*dt for g,v,a in zip(gave[:2],gave[2:],adds)),*(g+a for g,a in zip(gave[2:],adds)))
        return replace(after,state=tuple(s+g for s,g in zip(after.state,gave)),jump=replace(jump,given=gave))

    def _springing(self, start, end):
        """This player as its legs get ready for the jump it means to make,
        which waits until they have pushed it off."""
        gait,jump=self.gait,self.jump
        down=sum(f.lift is None for f in (gait.left,gait.right)); velocity=self.state[2:]
        if gait.hop is None and down:
            speed=math.hypot(*velocity); step=gait_timing(speed,self.height,gait.style)[1]/2
            left,ready,landed=stance_left(gait,velocity,self.position,self.facing,self.height),True,None
            if left is not None:
                # A leg driving the body up is straight before its stride would have it leave.
                landed=max(f.landed or -math.inf for f in (gait.left,gait.right) if f.lift is None)
                # Only from the start of a contact can it.
                left,ready=jump_contact(left+start-landed)-(start-landed),start-landed<.05
            else:
                # Standing or walking, it dips and springs, as long as that takes.
                left,ready=spring_time(jump.speed,down,self.height,speed),springs_from(gait,self.position,velocity,self.facing,self.height,jump.speed)
                if speed<=WALKS_IN: step=0.
            # It leaves off the step that can have it nearest to as high as it
            # means to be when it means to; standing, just when it means to.
            rises=jump.speed/GRAVITY; most=max(1.,min(self.spring_speed(down),running_spring(speed,self.height,gait.style)))
            def best(flies):
                fast=min(most,jump.speed*rises/2/flies+GRAVITY*flies/2) if flies>0 else 0.
                return fast*flies-GRAVITY*flies**2/2,fast
            flies=jump.launched_at+rises-start-left; up=None
            # A walker can have its next step come sooner or later, or stop.
            then=flies-step if landed is not None else min(flies-min(step/STEP_PACE[1],(speed-WALKS_IN)/GATHERS),rises)
            # It waits on this one for as long as that stays under it.
            holds=landed is None and step and flies>rises and springs_from(gait,tuple(p+v*TICK for p,v in zip(self.position,velocity)),velocity,self.facing,self.height,jump.speed)
            # (Not while the last step still pushes it up: it would never dip.)
            if step and landed is None: ready=ready and not (gait.rise[2]>1.5 and gait.rise[1]>0)
            if ready and not holds and (flies<=rises if not step else best(flies)[0]>=best(then)[0]-1e-6):
                up=jump.speed if not step or flies<rises/2 else min(self.spring_speed(down),jump.speed*rises/2/flies+GRAVITY*flies/2)
            if up: gait=replace(gait,hop=(up,0.))
        if end>jump.launched_at: jump=replace(jump,launched_at=end+TICK)
        return replace(self,gait=gait,jump=jump)

    def _floats(self, start):
        """How much longer than usual a runner's next flight has to be, s, for
        a later contact to end as it means to jump."""
        if self.jump is None or self.gait.hop or start>=self.jump.launched_at: return 0.
        left=stance_left(self.gait,self.state[2:],self.position,self.facing,self.height)
        if left is None: return 0.
        _,period,duty=gait_timing(math.hypot(*self.state[2:]),self.height,self.gait.style); step=period/2
        wait=self.jump.launched_at-start-left-(step-duty*period)-jump_contact(duty*period)
        steps=max(0,round(wait/step))
        return (wait-steps*step)/(steps+1)

    def _gathers(self, start):
        """(how much quicker than usual a walker steps, whether it slows down)
        for a foot to land under it when it means to start its spring."""
        gait,velocity,jump=self.gait,self.state[2:],self.jump; speed=math.hypot(*velocity)
        if gait is None or jump is None or gait.hop or speed<=WALKS_IN or None not in (gait.left.lift,gait.right.lift) or stance_left(gait,velocity,self.position,self.facing,self.height) is not None: return 1.,False
        wait=max(1e-6,jump.launched_at-spring_time(jump.speed,1,self.height,speed)-start); step=gait_timing(speed,self.height,gait.style)[1]/2
        # On a foot it can spring off, it holds itself there.
        if springs_from(gait,self.position,velocity,self.facing,self.height,jump.speed): return 1.,True
        # Its next foot down too late, it stops sooner than that to spring off both.
        due=min((at-gait.phase)%1 for _,at in SIDES)*2*step/STEP_PACE[1]
        if due>wait: return STEP_PACE[1],(speed-WALKS_IN)/GATHERS<due
        pace=step_pace(gait,wait,speed,self.height)
        return max(1.,pace),pace<1.

    def jump_lead(self, up):
        """How long (s) before it leaves the turf at ``up`` m/s its legs have
        to start: a dip and a drive, or running a step to come to it."""
        if self.gait is None: return 0.
        speed=math.hypot(*self.state[2:])
        if math.isfinite(running_spring(speed,self.height,self.gait.style)): return gait_timing(speed,self.height,self.gait.style)[1]/2
        return spring_time(up,2,self.height,speed)

    def spring_speed(self, feet):
        """The hardest it can leave the turf, m/s, off one or two feet."""
        leap=self.leap or dict(height=HOP_HEIGHT,agility=AGILITY,balance=BALANCE)
        base,gain,_=TAKEOFF['two' if feet==2 else 'one']; top=self.capacity['top'] if self.capacity else 9.
        return (base+(0. if self.leap else gain))*math.sqrt(2*GRAVITY*jump_height(leap,math.hypot(*self.state[2:]),top))
