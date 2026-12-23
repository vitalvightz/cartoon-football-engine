"""Starting jumps and dives."""
import math
from ball import PHYSICS_DT, standing_contact_zones
from body import rests_at
from dataclasses import replace
from movement import Dive, Jump, TAKEOFF, plan_takeoff
from utils import GRAVITY
from . import settings
from .falling import HIP_CENTRE, on_bone
from .zones import body_zones

def takeoff_jump(ground,now,at,rise,capacity,foot,limits,runup=True):
    """Take-off for an apex near ``at``, keeping to the ground plan's path.

    The air velocity aims at where the planned ground movement would be at
    ``at``; plan_takeoff decides how much of it the push can give.
    """
    if rise<=0: return None
    base,gain,_=TAKEOFF[foot]
    vertical=min(capacity*(base+(gain if runup else 0.)),math.sqrt(2*GRAVITY*rise))
    if ground.gait is not None:
        # The faster it runs, the less of a contact its leg has to throw it up in.
        from body import running_spring
        vertical=min(vertical,running_spring(math.hypot(*ground.advance(now,at,**limits).state[2:]),ground.height,ground.gait.style))
    start=at-vertical/GRAVITY
    if start<=now: return None
    launch,end=ground.advance(now,start,**limits),ground.advance(now,at,**limits)
    wanted=tuple((b-a)/(at-start) for a,b in zip(launch.position,end.position))
    if ground.gait is not None:
        # Its legs already carry it along as they push off.
        from body import spring_carry
        speed=math.hypot(*launch.state[2:]); rises=at-start
        wanted=tuple(v+(w-v)*rises/(rises+spring_carry(vertical,ground.height,speed,ground.gait.style)) for v,w in zip(launch.state[2:],wanted))
    planned=plan_takeoff(capacity,launch.state[2:],launch.facing,vertical,wanted,limits['top'],foot,runup)
    if planned is None: return None
    vertical,push=planned
    return Jump(start,vertical,.25,push)


def build_dive(key,player,launch,speed,direction,rotation_rate,recovery=.45):
    """Find first landing of the existing rotated body spheres, not a reach radius."""
    neutral=(body_zones(key,replace(player,dive=None),launch,include_control=False)
             if settings.CONNECTED_LEG_GEOMETRY else
             standing_contact_zones(key,(*player.position,0.),(0.,0.,0.),
                                    replace(player.pose,facing=player.facing) if player.pose else player.facing,player.height))
    hip=(*player.position,HIP_CENTRE*player.height)
    relative=[(tuple(a-b for a,b in zip(on_bone(z,s),hip)),rests_at(z,s)) for z in neutral for s in ((0.,) if z.axis is None else (-1.,1.))]
    trial=Dive(launch,speed,direction,rotation_rate,launch+2*speed/GRAVITY+1.,recovery)
    def clearance(dt):
        displacement,_=trial.sample(launch+dt)
        return min(hip[2]+trial.rotate(p,launch+dt)[2]+displacement-radius for p,radius in relative)
    before=0.
    for tick in range(1,math.ceil((trial.landing_at-launch)/PHYSICS_DT)):
        at=tick*PHYSICS_DT
        if clearance(at)<=0:
            lo,hi=before,at
            for _ in range(24):
                mid=(lo+hi)/2
                if clearance(mid)>0: lo=mid
                else: hi=mid
            if hi<=1e-7: return None
            return replace(trial,landing_at=launch+hi)
        before=at
    return None
