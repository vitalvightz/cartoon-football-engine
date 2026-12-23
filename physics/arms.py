"""Barring, holding and leaning in with the arms."""
import math
from ball import nearest_part, room
from body import FOREARM, FORE_TAPER, STYLE, TRUNK_ROTATION, UPPER_ARM, WRIST_OFF, _settle, arm_joints, build, footing, in_front, trunk_turn
from dataclasses import replace
from movement import ARM_EFFORT, ARM_PULL, ARM_PUSH, HAND_GRIP, Hand, READY, Reach, STOPS, body_frame
from utils import GRAVITY, clamp
from .constants import ARM_SPEED, FORCE_RATE, LIMB_STIFFNESS, SLIP, TOUCH, YIELDING
from .falling import _from_frame, _in_frame, limb_sizes

# With a body this near its shoulder (shares of stature) no hand fits between:
# the arm folds, the elbow about square, and the forearm bars it (coaches: "bent
# and firm, never extended"). It opens again once there is room. The elbow is
# this far behind the shoulder and the forearm this much uphill (photos).
BAR_IN,BAR_OUT=.12,.15
BAR_BEHIND=math.cos(math.radians(50))
BAR_LOW=.165
BAR_BACK,BAR_UP=math.radians(20),math.radians(5)
# A shoulder is this far out from the middle; a body within this of its own, or
# that will be in the time a turn takes, it turns side-on to, waist first
# (shares of stature and s, estimates). It does so standing or shoved about,
# not running (m/s).
SHOULDER_OUT,SIDE_ON_NEAR,SIDE_ON_TIME,SIDE_ON_SPEED=.10,.45,.5,3.


def bar_gap(elbow,wrist,trunk,radius):
    """How far a forearm is from touching a body; negative pressed into it."""
    return min(room(z,tuple(e+s*(w-e) for e,w in zip(elbow,wrist)))-radius*(1+FORE_TAPER*(1-2*s)) for z in trunk for s in (.2,.5,.8))


def turns_to_bar(player,players):
    """How far it is to turn (its waist, its hips from its heading; radians,
    + left) for its arm to bar a body behind it: no further than it has to."""
    if player.gait is None or player.dive is not None: return 0.,0.
    heading=player.active.facing if player.active.watch is None else player.facing
    for side,want in zip((1,-1),player.arms):
        other=players.get(want.player) if want and want.push>=0 and not want.grip else None
        if other is None or math.hypot(*player.state[2:])>SIDE_ON_SPEED: continue
        gap=[b-a for a,b in zip(player.position,other.position)]; apart=max(1e-9,math.hypot(*gap))
        coming=max(0.,sum((u-v)*g for u,v,g in zip(player.state[2:],other.state[2:],gap))/apart)
        if apart-coming*SIDE_ON_TIME>SIDE_ON_NEAR*player.height: continue
        wide=side*SHOULDER_OUT*player.height
        for n in range(17):
            f,r,_=body_frame(heading+side*math.radians(5*n)); at=[g+wide*v for g,v in zip(gap,r)]
            if -sum(a*v for a,v in zip(at,f))<=BAR_BEHIND*math.hypot(*at): break
        turn=math.radians(5*n+5) if n else 0.
        return side*min(turn,TRUNK_ROTATION),side*max(0.,turn-TRUNK_ROTATION)
    return 0.,0.


def forearm_bar(player,side,shoulder,spot,trunk):
    """(elbow, wrist) of an arm folded with its forearm on a body whose nearest
    point to the shoulder is ``spot``, and whether that is too far behind it:
    then the arm is as far round as it goes, for the body to turn into it."""
    forward,right,_=body_frame(player.facing+(trunk_turn(player.gait) if player.gait is not None else 0.)); inward=right if side=='left' else tuple(-v for v in right)
    off=[s-c for s,c in zip(shoulder[:2],spot)]; size=math.hypot(*off)
    if not size: return None,True
    off=[v/size for v in off]
    behind=sum(o*f for o,f in zip(off,forward))>BAR_BEHIND
    if behind: off=[BAR_BEHIND*f+math.sqrt(1-BAR_BEHIND**2)*i for f,i in zip(forward,inward)]
    along=[f+i for f,i in zip(forward[:2],inward)]; into=sum(a*o for a,o in zip(along,off))
    along=[a-into*o for a,o in zip(along,off)]; size=math.hypot(*along)
    along=[a/size for a in along]
    h=player.height; upper,fore=UPPER_ARM*h,FOREARM*h
    # Those who hold their arms high in the air hold the bar high too.
    style=player.gait.style if player.gait is not None else STYLE
    back=BAR_BACK+.5*(style.air_lift-STYLE.air_lift)
    depth=0.
    for _ in range(4):      # out, or in, until it touches
        rest=math.sqrt(upper*upper-depth*depth)
        elbow=tuple(s-depth*o-rest*math.sin(back)*a for s,o,a in zip(shoulder,off,along))+(shoulder[2]-rest*math.cos(back),)
        wrist=tuple(e+fore*math.cos(BAR_UP)*a for e,a in zip(elbow,along))+(elbow[2]+fore*math.sin(BAR_UP),)
        depth=max(-.5*upper,min(.7*upper,depth+bar_gap(elbow,wrist,trunk,build(h,player.mass,limb_sizes(player))['fore'][0])))
    return (elbow,wrist),behind


def towards(was,to,most):
    """``to``, or as far on the way there from ``was``, if anywhere, as ``most`` goes."""
    step=math.dist(was,to) if was else 0.
    return tuple(a+(b-a)*most/step for a,b in zip(was,to)) if step>most else to


def holds_off(key,player,players):
    """What its arms are meant to do; in the air one free arm also goes to a
    rival beside it that it sees or feels, as hard as it is brave, but gently
    if it thinks of the referee (estimates)."""
    if player.jump is None or player.gait is None or not (player.gait.hop and len(player.gait.hop)>2): return player.arms
    push=.5*player.bravery*(1-.4*player.judgement)
    if push<.05: return player.arms
    forward,right,_=body_frame(player.facing); arms=list(player.arms)
    known={k for k,*_ in player.aware}
    for other,rival in players.items():
        gap=[b-a for a,b in zip(player.position,rival.position)]; apart=math.hypot(*gap)
        if other==key or not 0<apart<.55*player.height: continue
        ahead,across=(sum(g*v for g,v in zip(gap,way))/apart for way in (forward,right))
        n=int(across>0)
        if arms[n] is None and abs(across)>.3 and (ahead>-.2 or other in known): arms[n]=Reach(other,push)
    return tuple(arms)


# How far a brave, strong one tips into the rival it jumps beside, and how much
# that varies between the jumps of one with no control (estimates).
LEAN_IN,LEAN_MESS=math.radians(16),math.radians(5)


def leans_in(key,player,players):
    """The player tipping, as it springs, into a rival beside it that it sees
    or feels: the braver and stronger the more, the timid a little away.
    Once off the turf it has nothing to change that with."""
    jump,gait=player.jump,player.gait
    if jump is None or gait is None or not gait.hop or len(gait.hop)>2: return player
    known={k for k,*_ in player.aware}; tips=(0.,0.)
    near=min(((math.dist(player.position,rival.position),other) for other,rival in players.items()
              if other!=key and (player.sees(rival) or other in known)),default=(math.inf,None))
    if 0<near[0]<.6*player.height:
        strong=.5 if player.strength is None else clamp(player.strength/99,0.,1.)
        steady=(.7 if player.balance is None else clamp(player.balance/99,0.,1.))*player.freshness
        size=LEAN_IN*(1.25*player.bravery-.25)*(.4+.6*strong)*player.freshness+LEAN_MESS*(1.2-steady)*math.sin(97*jump.launched_at)
        tips=tuple(size*(b-a)/near[0] for a,b in zip(player.position,players[near[1]].position))
    return replace(player,jump=replace(jump,lean=tips))


def use_arms(players,time,dt,zones):
    """(what every reaching hand does this tick, its pushes on both bodies,
    the push each player gets ready for by meaning to push or pull).

    An arm carries its force along its own line, from shoulder to hand, no
    more than its muscles give and none once it is straight. A closed hand
    also holds back what pulls it straight, until its grip gives. Nobody
    means to push or pull harder than their feet and momentum can hold."""
    hands,pushes,ready={},[],{}
    for key,player in players.items():
        arms=holds_off(key,player,players)
        if arms==(None,None)==player.hands: continue
        down=player.dive is not None
        able=player.bracing*player.mass
        using=sum(want is not None for want in arms)
        new=[]
        for side,want,hand in zip(('left','right'),arms,player.hands):
            other=players.get(want.player) if want and not down else None
            if other is None and hand is None: new.append(None); continue
            shoulder,elbow,wrist=arm_joints(zones(key),side)
            full=.999*(UPPER_ARM+FOREARM)*player.height
            palm=WRIST_OFF*player.height
            goal=None
            if other is not None:
                trunk=[z for z in zones(want.player) if z.zone in ('torso','chest')]
                if hand is None or hand.player!=want.player:
                    closest=min(range(len(trunk)),key=lambda n:room(trunk[n],shoulder))
                    hand=Hand(want.player,closest,_in_frame(player.facing,tuple(w-p for w,p in zip(wrist,(*player.position,0.)))))
                zone=trunk[hand.zone]; skin=zone.radius+palm
                # It goes for the part of it nearest the shoulder.
                spot=nearest_part(zone,shoulder).centre
                near=math.dist(shoulder,spot)-zone.radius
                # As a bar it lies lower, on whatever sticks out most there.
                low=(*shoulder[:2],shoulder[2]-BAR_LOW*player.height)
                block=min(trunk,key=lambda z:room(z,low)); at_bar=nearest_part(block,low).centre
                folds=want.push>=0 and not want.grip and near<(BAR_OUT if hand.bar>.5 else BAR_IN)*player.height
                folded,behind=forearm_bar(player,side,shoulder,at_bar,trunk) if folds or hand.bar>.005 else (None,True)
                # Where the forearm no longer gets to it, the hand goes out to it instead.
                fore=build(player.height,player.mass,limb_sizes(player))['fore'][0]
                folds=folds and folded is not None and (behind or bar_gap(*folded,trunk,fore)<TOUCH)
                left,rate=_settle(hand.bar-folds,hand.bar_rate,dt)
                hand=replace(hand,bar=clamp(folds+left,0.,1.),bar_rate=rate,folded=folded and tuple(
                    # It slides along what it bars no faster than an arm moves.
                    towards(was,_in_frame(player.facing,tuple(g-p for g,p in zip(at,(*player.position,0.)))),ARM_SPEED*dt)
                    for at,was in zip(folded,hand.folded or (None,None))))
                if hand.folded is None: hand=replace(hand,bar=0.,bar_rate=0.)
                barred=hand.bar>.5
                rests=barred and bar_gap(elbow,wrist,trunk,fore)<TOUCH
                if barred and not rests: hand=replace(hand,held=None,force=0.)
                # Its feet go where the push it means can come from, already
                # as it reaches: they give no more until they are there. (Set for
                # more than feet keep up, they would be too far out to stand on.)
                gap=[s-c for s,c in zip(player.position,other.position)]; apart=math.hypot(*gap)
                if apart and apart-skin<full+palm:
                    ready[key]=tuple(math.copysign(min(STOPS*GRAVITY,ARM_EFFORT*player.bracing*min(1.,abs(want.push))),want.push)*v/apart for v in gap)
                if hand.held is None:
                    out=tuple(s-c for s,c in zip(shoulder,spot)); size=math.hypot(*out)
                    # The arm goes out for a body about to come within its reach.
                    coming=sum((v-u)*o for u,v,o in zip(player.state[2:],other.state[2:],out))/size
                    if size-skin<full+palm+max(0.,coming)*READY: goal=tuple(c+skin*o/size for c,o in zip(spot,out))
                    # Met by the body on its way, a hand not too far round it is on it too.
                    lands=tuple(w-c for w,c in zip(wrist,nearest_part(zone,wrist).centre)); far=math.hypot(*lands)
                    if goal and (rests if barred else math.dist(wrist,goal)<=TOUCH or far<=skin and sum(l*o for l,o in zip(lands,out))>SLIP*far*size):
                        hand=replace(hand,held=_in_frame(other.facing,tuple(g-c for g,c in zip(goal,zone.centre))),since=time,force=0.,pushed=0.,pulled=0.)
                if hand.held is not None:
                    if barred:
                        # The forearm rolls round what it bars: it presses where that is nearest.
                        spot,skin=at_bar,block.radius+palm; out=tuple(s-c for s,c in zip(low,spot)); size=math.hypot(*out)
                        hand=replace(hand,held=_in_frame(other.facing,tuple(c+skin*o/size-z for c,o,z in zip(spot,out,zone.centre))))
                    goal=tuple(c+n for c,n in zip(zone.centre,_from_frame(other.facing,hand.held)))
                    normal=tuple(g-c for g,c in zip(goal,nearest_part(zone,goal).centre))
                    line=tuple(g-s for g,s in zip(goal,shoulder)); length=math.hypot(*line)
                    line=tuple(v/length for v in line) if not barred else tuple(-n/math.hypot(*normal) for n in normal)
                    parting=sum((v-u)*n for u,v,n in zip(player.state[2:],other.state[2:],line))
                    if want.push>=0:
                        meant=want.push*ARM_PUSH*min(1.,max(0.,(full-length)/(.05*player.height)))
                        meant*=min(YIELDING,max(0.,1-parting/ARM_SPEED))
                    else:
                        meant=want.push*ARM_PULL*min(1.,max(0.,(length-.4*full)/(.05*player.height)))
                        meant*=min(YIELDING,max(0.,1+parting/ARM_SPEED))
                    meant*=able
                    away=tuple(-math.copysign(v,want.push*v) for v in line[:2]); flat=math.hypot(*away)
                    away=tuple(v/flat for v in away) if flat else (0.,0.)
                    if player.gait is not None and (player.gait.left.lift is None or player.gait.right.lift is None):
                        holds=GRAVITY*min(player.grip,footing(player.gait,away,player.position,player.facing,player.height,player.offset))
                        # Moving into the push, its own momentum gives some of it too.
                        if want.push>0: holds+=max(0.,-parting)/READY
                        holds*=player.mass/using
                        meant=max(-holds,min(holds,meant))
                    force=hand.force+(meant-hand.force)*min(1.,FORCE_RATE*dt)
                    taut=LIMB_STIFFNESS*(length-full) if want.grip and length>full else 0.
                    force=min(force,-taut) if taut else force
                    square=-sum(l*n for l,n in zip(line,normal))/skin
                    if force<-want.grip*HAND_GRIP*able or not want.grip and (length>full or square<SLIP):
                        hand=replace(hand,held=None,force=0.)     # torn loose, or slid off
                    else:
                        impulse=tuple(force*dt*n for n in line[:2]); given=math.hypot(*impulse)
                        hand=replace(hand,force=force,pushed=hand.pushed+(given if force>0 else 0.),pulled=hand.pulled+(given if force<0 else 0.))
                        pushes.append((key,want.player,impulse,goal))
            else: hand=replace(hand,held=None,force=0.)
            if goal and not (hand.bar and folds):
                # No arm goes far round behind: there it stops short, and lets go.
                turn=player.facing+(trunk_turn(player.gait) if player.gait is not None else 0.)
                to=_in_frame(turn,tuple(g-s for g,s in zip(goal,shoulder))); least=in_front(to,side)
                if math.dist(to,least)>1e-9:
                    goal=tuple(s+v for s,v in zip(shoulder,_from_frame(turn,least)))
                    hand=replace(hand,held=None,force=0.)
            aim=1. if goal else 0.
            left,rate=_settle(hand.share-aim,hand.rate,dt)
            hand=replace(hand,share=aim+left,rate=rate)
            if goal:
                # Folding, the hand goes to where the bar has it, not into the gap that closes.
                goal=hand.folded[1] if hand.bar and folds else _in_frame(player.facing,tuple(g-p for g,p in zip(goal,(*player.position,0.))))
                if (hand.held is None or .005<hand.bar<.995) and hand.share>.1:
                    # A hand moves no faster than its arm to a new place.
                    goal=towards(hand.goal,goal,ARM_SPEED*dt)
                hand=replace(hand,goal=goal)
            new.append(None if not goal and hand.share<.005 else hand)
        hands[key]=tuple(new)
    return hands,pushes,ready


def arm_contacts(players,time,ball_position):
    """What each player's hands have done to another since they touched, as
    evidence for the referee (discipline.arm_challenge): the speed (m/s) they
    gave and took. Nothing here says whether it is a foul."""
    found=[]
    for key,player in players.items():
        for victim in {hand.player for hand in player.hands if hand and hand.held}:
            hands=[hand for hand in player.hands if hand and hand.held and hand.player==victim]
            body=players[victim]
            found.append(dict(kind='arm_contact',time=time,player=key,victim=victim,since=min(h.since for h in hands),
                              pushed_off=sum(h.pushed for h in hands)/body.mass,held_back=sum(h.pulled for h in hands)/body.mass,
                              position=(*body.position,0.),ball_position=ball_position))
    return tuple(found)
