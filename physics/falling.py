"""Body shape while falling, sliding and lying."""
import math
from ball import PHYSICS_DT
from body import SHIN, SHOULDER, STYLE, THIGH, WRIST_OFF, _unit, bones, rests_at, trunk_axis
from dataclasses import replace
from movement import ARM_SAVE, FALL_DROP, TOPPLED, body_frame, ease
from utils import clamp

def on_bone(zone,s):
    return zone.centre if zone.axis is None else tuple(c+s*a for c,a in zip(zone.centre,zone.axis))


def _in_frame(facing,v):
    c,s=math.cos(facing),math.sin(facing)
    return (c*v[0]+s*v[1],c*v[1]-s*v[0],v[2])


def _from_frame(facing,v):
    c,s=math.cos(facing),math.sin(facing)
    return (c*v[0]-s*v[1],s*v[0]+c*v[1],v[2])



HIP_CENTRE=.55      # of stature: the point a dive turns about


# Sliding, the trunk lies back 30 degrees when the ball is close and 75 at full
# stretch (read off photos of slide tackles). The other leg is folded under with
# its knee bent about 100 degrees: its ankle is this far below, inside and
# behind the hip (stature). The wait is a stride, for the other leg to lead.
SLIDE_TRUNK,SLIDE_TUCK,SLIDE_WAIT=(30/90,75/90),(.30,.10,.03),.4
# A leg still pushing off behind stays further out and straighter, as far
# towards a hurdler's (photos) as the hip goes without its rotation.
SLIDE_HURDLE=(.36,-.02,.0)
# At full stretch it rolls this far onto the folded leg's side, that hand or
# forearm on the turf (photos); its hips lie this high (stature).
SLIDE_ROLL,SLIDE_HIP,SLIDE_HAND=math.radians(30),.085,.22
# The other arm is thrown out: this far to the side, ahead and up (photos).
SLIDE_ARM=(.24,.08,.06)
# Legs that go in apart start this wide (the hip's own limit) and close in
# this long; a lunge gets one ground contact's push out of the standing leg.
# A trailing foot this far behind the hips (stature) folds like a hurdler's.
HURDLE_FROM=(.1,.45)
# A hook goes there in two of these steps (s), this wide of the ball (m), foot
# turned by hip, shin and the roll of the body together; then draws in this
# far. The ball needs this much room ahead of the hips (stature), and the
# foot's middle stays this far to its player's side of the ball (m).
HOOK_PART,HOOK_WIDE,HOOK_TURN,HOOK_DRAW,HOOK_ROOM,HOOK_SIDE=20*PHYSICS_DT,.34,math.radians(85),.08,.15,.08
LEGS_APART,LEGS_CLOSE,LUNGE_PUSH=math.radians(40),.35,.15


# How a fallen body lies: (thigh, knee) bend of each leg, degrees, on its front,
# on its back and on its side, the leg it bends more first (on its side, the upper one).
LIES=dict(front=((4,12),(0,5)),back=((48,96),(20,45)),side=((55,85),(20,40)))
# Landing on its front the knees are still bent this much more; the shins, or
# on its back the legs, swing on as the body stops turning and drop at about
# the rate of a rod hinged there: 1.5g over its length (rad/s^2).
FALLEN_SHINS=(45,25)
SHIN_DROP,LEG_DROP=1.5*9.81/.5,1.5*9.81/.9
# The neck bends this far to keep the head off the turf, less at rest.
NECK=math.radians(40)
# Where a hand goes to break a fall, from its shoulder (stature): on along the
# fall, out to its own side, and out in front of the chest; no nearer to the
# shoulder than a well bent elbow has it.
SAVES,SAVES_CLEAR=(.07,.05,.10),.17
# Rolling too fast to put a hand down, from the first of these to the second
# (rad/s), it folds its arms to its chest: ahead of the shoulder and in.
TUCKS,TUCKED=(3.,9.),(.14,.05)
# (thigh, knee) bend of the leg it bends more, and the other, curled up.
CURLED=((115,130),(95,115))


# A hurt leg is drawn up this far (thigh, knee) for the hands to hold it (photos).
NURSED=(105,115)


def nursing(player,time):
    """How far (0-1) a fallen player's hands have gone to what hurts."""
    dive=player.dive
    return player.aches and ease(clamp((time-max(dive.settled_at,player.hurt[2]))/(ARM_SAVE*dive.slow),0.,1.))*(1-dive.up(time,0.,.3))


def lying_leg(player,side,time,both=False):
    """Where a fallen body's ankle lies from its hip joint, and ``both`` it
    and its knee: (ahead, up), m."""
    dive=player.dive; dx,dy=dive.direction
    forward,right,_=body_frame(player.facing)
    prone=(forward[0]*dx+forward[1]*dy)*math.cos(dive.tipped)
    sign=1. if side=='left' else -1.
    upper=(1+sign*(right[0]*dx+right[1]*dy)*math.cos(dive.tipped))/2      # 1: this leg's side is up
    more=(1+sign*dive.bent)/2
    def bends(kind,share): return [share*a+(1-share)*b for a,b in zip(*LIES[kind])]
    shares=max(0.,prone)**2,max(0.,-prone)**2,1-prone*prone
    thigh,knee=(math.radians(sum(w*b[i] for w,b in zip(shares,(bends('front',more),bends('back',more),bends('side',upper))))) for i in (0,1))
    t=max(0.,time-dive.landing_at); rate=2*TOPPLED/(dive.landing_at-dive.launched_at)
    bent=math.radians(more*FALLEN_SHINS[0]+(1-more)*FALLEN_SHINS[1])
    knee+=shares[0]*max(0.,bent+rate*t-SHIN_DROP/2*t*t)
    thigh+=shares[1]*max(0.,rate*t-LEG_DROP/2*t*t)
    if player.aches and player.hurt[0].startswith(side) and not player.hurt[0].endswith(('_arm','_hand')):
        # It draws the leg that hurts up to its hands.
        held=nursing(player,time)*(1-.5*shares[0])
        thigh,knee=(a+held*(math.radians(b)-a) for a,b in zip((thigh,knee),NURSED))
    curl=dive.curl*dive.loose(time)*(1-.5*shares[0])     # no further than the turf under it lets the knees
    thigh,knee=(a+curl*(math.radians(more*b+(1-more)*c)-a) for a,b,c in zip((thigh,knee),*CURLED))
    joint=player.height*THIGH*math.sin(thigh),-player.height*THIGH*math.cos(thigh)
    ankle=joint[0]+player.height*SHIN*math.sin(thigh-knee),joint[1]-player.height*SHIN*math.cos(thigh-knee)
    return (joint,ankle) if both else ankle


def fall_shift(player,time,zones):
    """How far a falling body's hips are above (below: negative) standing: its
    legs give way at a steady rate until trunk or hips meet the turf."""
    dive=player.dive; t=time-dive.launched_at; takes=dive.landing_at-dive.launched_at
    rests=max(radius-z for (_,_,z),radius in dive_points([z for z in (zones if any(z.zone=='neck' for z in zones) else bones(zones,player.height,player.mass,limb_sizes(player))) if z.zone in ('head','neck','torso','chest')],player,time))
    if dive.curl:
        # Curled up, it goes over on its knees and feet as well.
        hip=HIP_CENTRE*player.height
        legs=[dive.rotate((*(a*d for d in body_frame(player.facing)[0][:2]),b),time)[2] for side in ('left','right') for a,b in lying_leg(player,side,time,True)]
        rests+=dive.curl*dive.loose(time)*max(0.,.02*player.height-hip-min(legs)-rests)
    rise=player.gait.rise[1] if player.gait is not None and player.gait.rise is not None else 0.
    return max(rests,min(0.,rise*t-FALL_DROP*player.height*(t/takes)**2))*dive.hips(time)+dive.over


def fall_frame(player,time,shift):
    """A world point as it stands to the upright body before it is turned."""
    hip=(*player.position,HIP_CENTRE*player.height)
    def frame(point):
        return tuple(h+v for h,v in zip(hip,player.dive.rotate(tuple(p-h for p,h in zip(point,(*hip[:2],hip[2]+shift))),time,True)))
    return frame


def round_front(shoulder,one,other,share,forward):
    """The point ``share`` of the way from ``one`` to ``other`` for a hand that
    goes round in front of its shoulder: straight through it the elbow would flip over."""
    a,b=(tuple(p-s for p,s in zip(point,shoulder)) for point in (one,other))
    (near,far)=(max(1e-6,math.hypot(*v)) for v in (a,b))
    way=[(1-share)**2*u/near+2*share*(1-share)*f+share**2*v/far for u,f,v in zip(a,forward,b)]
    size=max(1e-6,math.hypot(*way))
    return tuple(s+(near+share*(far-near))*w/size for s,w in zip(shoulder,way))


def fall_arms(zones,player,time,frame,shift,wanted=False):
    """Each hand on its way to the turf, where its shoulder comes down, or
    with ``wanted`` (its shoulder, where it should be by now)."""
    dive=player.dive; h=player.height; hip=(*player.position,HIP_CENTRE*h)
    low=(*hip[:2],hip[2]+shift)
    tucks=max(dive.curl*dive.loose(time),ease(clamp((abs(player.spin)-TUCKS[0])/(TUCKS[1]-TUCKS[0]),0.,1.)))
    forward,right,_=body_frame(player.facing)
    out={}
    for side in ('left','right'):
        sign=-1. if side=='left' else 1.
        local=next(z.centre for z in zones if z.zone==side+'_arm')
        turned=lambda v: dive.rotate(v,time)
        shoulder=tuple(a+b for a,b in zip(low,turned(tuple(a-b for a,b in zip(local,hip)))))
        aside,front=turned(tuple(sign*r for r in right)),turned(forward)
        ahead,wide,chest=SAVES
        off=[h*(ahead*dive.direction[k]*math.cos(dive.tipped)*max(.3,.3-front[2])+wide*aside[k]+chest*front[k]) for k in (0,1)]
        far=math.hypot(*off)
        clear=math.sqrt(far*far+max(0.,(SAVES_CLEAR*h)**2-(shoulder[2]-WRIST_OFF*h)**2))/far
        point=[shoulder[k]+clear*off[k] for k in (0,1)]
        # The side that comes down first reaches first.
        late=.06*(1+aside[2])
        fold=[a+h*(TUCKED[0]*f-TUCKED[1]*sign*r) for a,f,r in zip(local,forward,right)]
        turf=frame((*point,WRIST_OFF*h))
        # The turf behind its back is out of reach of an arm it lies on: that one tucks in.
        behind=-sum((p-s)*(sign*r+.5*f) for p,s,r,f in zip(turf,local,right,forward))/max(1e-6,1.12*math.dist(turf,local))
        goal=round_front(local,turf,fold,max(tucks,ease(clamp((behind-.2)/.5,0.,1.))),forward)
        held=nursing(player,time)
        if held and not player.hurt[0].startswith((side+'_arm',side+'_hand')):
            # Both hands go to it, one above the other or one either side (a hurt arm holds nothing).
            sore=[z for z in zones if z.zone==player.hurt[0].replace('neck','head')]; z=sore[0 if side=='left' else -1]
            aim=[a-c+(len(sore)<2)*sign*.1*h*r for a,c,r in zip(local,z.centre,right)]; size=math.hypot(*aim)
            goal=round_front(local,goal,tuple(c+(z.radius+.03*h)*v/size for c,v in zip(z.centre,aim)),held,forward)
        if wanted: out[side]=local,goal; continue
        if dive.hands: goal=tuple(a+b for a,b in zip(local,_from_frame(player.facing,dive.hands[side=='right'])))
        out[side]=(goal,dive.saves(time,late))
    return out


def tucked_head(zones,player,time):
    """The head held off the turf by the neck as the body goes over."""
    dive=player.dive; h=player.height
    angle=NECK*math.sin(dive.angle(time)+dive.tipped)*dive.saves(time)*(1-.6*ease(clamp((time-dive.settled_at)/.4,0.,1.)))
    if not angle: return zones
    chest=[z.centre for z in zones if z.zone=='chest']; up=trunk_axis(zones)
    neck=tuple((a+b)/2+(SHOULDER+.01-.76)*h*u for a,b,u in zip(*chest,up))
    away=[-d-u*sum(-e*v for e,v in zip((*dive.direction,0.),up)) for d,u in zip((*dive.direction,0.),up)]
    size=math.hypot(*away); c,s=math.cos(angle),math.sin(angle)
    def bent(z):
        long=math.dist(z.centre,neck)
        return replace(z,centre=tuple(n+long*d for n,d in zip(neck,_unit(tuple(c*(p-n)/long+s*a/size for p,n,a in zip(z.centre,neck,away))))))
    return tuple(bent(z) if z.zone=='head' else z for z in zones)


def slide_turn(dive,vector,time,inverse=False):
    """Turn a trunk ``vector`` from the hip as a slide lays and rolls it."""
    low,high=SLIDE_TRUNK
    stretch=clamp((dive.recline-low)/(high-low),0.,1.) if dive.trail=='fold' else 0.
    roll=SLIDE_ROLL*stretch*dive.laid_out(time)*(-1 if inverse else 1)
    # Onto the side of the folded leg: its front turns that way.
    side=1 if dive.lead=='left' else -1
    dx,dy=dive.direction; across=(-side*dy,side*dx)
    c,s=math.cos(roll),math.sin(roll)
    def rolled(v):
        out=v[0]*across[0]+v[1]*across[1]
        change=out*(c-1)+v[2]*s
        return v[0]+change*across[0],v[1]+change*across[1],v[2]*c-out*s
    if inverse: return dive.rotate(rolled(vector),time,True,dive.recline)
    return rolled(dive.rotate(vector,time,share=dive.recline))


def dive_points(zones,player,time):
    hip=(*player.position,HIP_CENTRE*player.height)
    # A slide goes on seat and thigh: the trunk bends at the waist.
    def turned(zone,end):
        vector=tuple(a-b for a,b in zip(end,hip))
        if player.dive.lead and not zone.zone.endswith(('_foot','_shin','_thigh')): return slide_turn(player.dive,vector,time)
        return player.dive.rotate(vector,time)
    # A bone turns with its two ends, and lies on whichever is lower.
    return [(tuple(a+v for a,v in zip(hip,turned(zone,on_bone(zone,s)))),rests_at(zone,s)) for zone in zones for s in ((0.,) if zone.axis is None else (1.,-1.))]


def limb_sizes(player):
    return (STYLE if player.gait is None else player.gait.style).limbs
