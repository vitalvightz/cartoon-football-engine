"""Swinging a limb at the ball."""
import math
from ball import LimbSweep, PHYSICS_DT, standing_contact_zones
from body import BOOT_SOLE
from dataclasses import replace
from movement import BodyPose, body_frame
from . import settings
from .falling import HIP_CENTRE
from .zones import body_zones, grounded_shift
from .touch import consume_deliberate, still_struck
from .contacts import meeting
from .tick import advance_tick
from .possession import resolve_contact

def limb_sweep_towards(key,player,point,zone,at,duration,speed,*,lean=(0.,0.),crouch=0.):
    """Bound a triangular limb movement using existing anatomical reach."""
    if player.dive and player.dive.launched_at<=at<(player.dive.ready_at if player.dive.ground_decel else player.dive.landing_at):
        hip=(*player.position,HIP_CENTRE*player.height)
        shift=grounded_shift(key,player,at)
        local=(point[0]-hip[0],point[1]-hip[1],point[2]-hip[2]-shift)
        point=tuple(a+b for a,b in zip(hip,player.dive.rotate(local,at,True)))
        # A sideways hand offset may have a downward component in upright
        # coordinates; original anatomical reach still limits the swing.
    z,vz=player.jump.sample(at) if player.jump else (0.,0.)
    lowered=settings.CONNECTED_LEG_GEOMETRY and player.gait is not None and player.dive is None and zone.endswith('_foot')
    # A leg reaches further from lower hips.
    if lowered: z,crouch=BOOT_SOLE+player.lowered,0.
    origin=(*player.position,z)
    velocity=(*player.state[2:],vz)
    pose=replace(player.pose,facing=player.facing) if player.pose else BodyPose(player.facing,(0.,0.),(.2,.25))
    posed=replace(pose,lean=tuple(a+b for a,b in zip(pose.lean,lean)))
    zones=standing_contact_zones(key,origin,velocity,posed,player.height,crouch=crouch)
    selected=min((x for x in zones if x.zone==zone),key=lambda x:math.dist(point,x.centre))
    forward,right,_=body_frame(player.facing)
    delta=tuple(b-a for a,b in zip(selected.centre,point))
    offset=(sum(a*b for a,b in zip(delta,forward)),sum(a*b for a,b in zip(delta,right)),delta[2])
    length=math.hypot(*offset)
    if not length: return None
    fraction=min(1.,speed*duration/(2*length))
    # Both ends of the timed triangular sweep and intermediate poses must fit
    # the original limb geometry, never expand a collider.
    fine=lowered or player.dive is not None and player.dive.lead
    for _ in range(64 if fine else 16):
        sweep=LimbSweep(zone,(0.,0.,0.),(0.,0.,0.),duration,speed,(tuple(x*fraction for x in offset),))
        try:
            for f in (0.,.5,1.):
                shape=replace(pose,lean=tuple(a+f*b for a,b in zip(pose.lean,lean)))
                standing_contact_zones(key,origin,(*velocity[:2],0.),shape,player.height,limb=sweep,crouch=f*crouch)
            return sweep
        except ValueError:
            fraction*=.95 if fine else .5
    return None


def round_legs(key,player,others,command,at):
    """The foot action ``command``, routed beside the legs of ``others`` that
    are in the straight way to its point at ``at``, if that leg can go there
    in the time; as it was if nothing is in the way or no way round is."""
    sweep=command.sweep
    legs=[z for name,other in others.items() for z in body_zones(name,other,at) if z.zone.endswith(('_foot','_shin','_thigh'))]
    side=sweep.zone.split('_')[0]
    def clear(path):
        for i in range(1,5):
            t=command.ready_at+i/8*sweep.duration
            own=[z for z in body_zones(key,replace(player,control=replace(command,sweep=path)),t) if z.zone in (side+'_foot',side+'_shin')]
            if any(meeting(a,b) for a in own for b in legs): return False
        return True
    if not legs or clear(sweep): return command
    goal,=sweep.waypoints
    flat=math.hypot(*goal[:2])
    if not flat: return command
    for out in (.1,.2,.3,.4):
        for sign in (1,-1):
            via=(goal[0]/2-sign*out*goal[1]/flat,goal[1]/2+sign*out*goal[0]/flat,goal[2]/2)
            try: path=replace(sweep,waypoints=(via,goal,via))
            except ValueError: continue     # faster than the leg swings
            if clear(path): return replace(command,sweep=path)
    return command


def left_with(ball,key,player,time_origin,limits,surface):
    """How far from a slider the ball is as they start to get up, if nobody
    else comes to it."""
    players,struck,used={key:player},{},{}
    while time_origin+ball.elapsed<player.dive.ready_at-player.dive.rising:
        struck=still_struck(ball,players,struck,time_origin+ball.elapsed,limits)
        ball,players,events=advance_tick(ball,players,limits=limits,body_contacts=True,exclude_zones=struck,time_origin=time_origin,surface=surface)
        for event in events:
            if event['kind']!='player_contact': continue
            ball=resolve_contact(ball,consume_deliberate(event,players,used),'mid_mass',surface,players,time_origin+ball.elapsed)
            struck[key,event['zone']]=ball.elapsed
    return math.dist(ball.position[:2],players[key].position)


def ticks_on(player,start,end,limits):
    """``player`` moved on tick by tick, as the clock would."""
    count=max(1,round((end-start)/PHYSICS_DT))
    for i in range(count): player=player.advance(start+(end-start)*i/count,start+(end-start)*(i+1)/count,**limits)
    return player
