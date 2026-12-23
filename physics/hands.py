"""Necks, eyes and wrists."""
import math
from ball import BALL_RADIUS, FootControl
from body import EYES, NECK_EASY, NECK_LOOKS, SPINE_TWIST, STYLE, _settle, arm_joints, lay_hand, move_wrist
from dataclasses import replace
from movement import body_frame
from utils import clamp

# The wrist and fingers (body.Wrist), beside how its style holds them:
# gripping a shirt (as hands grip hardest; O'Driscoll 1992) and behind a ball
# it stops, (back, to the thumb) degrees; how curled the fingers are pressing
# or landing; how low a stance is a braced one, of stature; and,
# within how many metres of the ball, how much more its habit shows: the loose
# go looser, the tight tighter (estimates).
GRIPS,STOPS=((math.radians(b),math.radians(t)) for b,t in ((35,-7),(30,0)))
CURL_FLAT,CURL_GRIP=.1,.95      # a fist round a handful of shirt
BRACED_LOW,ON_BALL,SHOWS=.05,1.5,.6


# A head turns critically damped (rad/s), but no faster than LOOK_FASTEST, 300 degrees
# a second, as in a hurried full turn (Khobkhun et al. 2023). Nobody looks at what is further
# round than eyes, neck and ribs go together (estimate).
LOOK_RATE,LOOK_FASTEST,LOOK_ROUND,LOOK_MOST=12.,math.radians(300),math.radians(130),NECK_EASY+SPINE_TWIST


def use_neck(player,time,dt,ball=None):
    """The player with its head turned further to what it looks at: the ball,
    or, with that behind it or itself going down, the way it is turning."""
    h=player.height; turn=math.remainder(player.gait.aim-player.facing,math.tau) if player.gait is not None and player.gait.aim is not None else 0.; down=0.
    _,pitch,*rates=player.gaze or (player.facing,0.,0.,0.)
    if ball is not None and player.dive is None:
        x,y=(b-p for b,p in zip(ball,player.position)); far=math.hypot(x,y)
        round_=math.remainder(math.atan2(y,x)-player.facing,math.tau)
        if far>.1 and abs(round_)<LOOK_ROUND: turn=math.copysign(max(0.,abs(round_)-EYES),round_)
        drop=math.atan2(.94*h-(*ball,BALL_RADIUS)[2],max(far,.1))
        down=clamp(math.copysign(max(0.,abs(drop)-EYES),drop),*NECK_LOOKS)*(abs(round_)<LOOK_ROUND)
    # From side to side it goes round by the front, and it stays where it looks as the body turns under it.
    turn=clamp(turn,-LOOK_MOST,LOOK_MOST)
    # Far off, it heads for a point as far ahead as gives it its top speed.
    far=2*LOOK_FASTEST/LOOK_RATE; now=look_round(player); turn=clamp(turn,now-far,now+far)
    (off,rates[0]),(over,rates[1])=(_settle(a,r,dt,LOOK_RATE) for a,r in ((now-turn,rates[0]),(pitch-down,rates[1])))
    return replace(player,gaze=(player.facing+turn+off,down+over,*rates))


def look_round(player):
    """How far to the left of its heading its head is turned, as far as its
    neck and ribs let it."""
    return 0. if player.gaze is None else clamp(math.remainder(player.gaze[0]-player.facing,math.tau),-LOOK_MOST,LOOK_MOST)


def fronts(player):
    """Which way its body and its face are to the front."""
    return body_frame(player.facing)[0],body_frame(player.facing+look_round(player))[0]


def use_wrists(player,zones,time,dt,on_ball=False):
    """The player with both its wrists a tick later: loose when its hands do
    nothing, locked as they press, grip, land or stop a ball, and as it braces
    for a hit, shields or fights for its balance."""
    forward,_,_=body_frame(player.facing); up=(0.,0.,1.); down=(0.,0.,-1.)
    dive,command,gait=player.dive,player.control,player.gait
    style=gait.style if gait is not None else STYLE; moves=min(1.,math.hypot(*player.state[2:])/3.)
    tone=clamp(style.hand_tone+on_ball*SHOWS*(style.hand_tone-STYLE.hand_tone),0.,1.)
    # Nobody holds a hand still: each drifts over seconds, in its own time.
    def drifts(n): return sum(math.sin(w*time+1e3*style.hand_brace*(n+1)) for w in (1.1,2.3))/2*style.hand_wander
    braced=max(min(1.,getattr(player.pose,'low',0.)/(BRACED_LOW*player.height)),
               min(1.,2*math.hypot(*player.awaited)/player.bracing),
               min(1.,player.imbalance),min(1.,math.hypot(*gait.thrown)) if gait is not None else 0.)
    # Those who make fists as they brace open their hands less for all else.
    opens=clamp(1.4-.9*style.hand_brace,.5,1.)
    wrists=[]
    for n,(side,wrist,hand,want) in enumerate(zip(('left','right'),player.wrists,player.hands,player.arms)):
        rests=(style.hand_back+2*drifts(n+2),drifts(n+4))
        joints=arm_joints(zones,side); along=tuple(b-a for a,b in zip(*joints[1:]))
        does,twist,bend,curl,spread=0.,0.,rests,CURL_FLAT,.8
        if dive is not None and (dive.fall or dive.lead and dive.trail=='fold' and side!=dive.lead):
            does=dive.saves(time) if dive.fall else dive.laid_out(time)
            twist,bend=lay_hand(joints,side,forward,down,(*dive.direction,0.) if dive.fall else forward)
        elif isinstance(command,FootControl) and command.sweep.zone.endswith('_hand') and command.ready_at<=time<command.end_at:
            does=1.; twist,bend=lay_hand(joints,side,forward,along,up)[0],STOPS
        elif hand is not None:
            does=clamp(hand.share,0.,1.)
            twist,bend=lay_hand(joints,side,forward,(*along[:2],0.),up)
            if want is not None and hand.held is not None:
                # It shuts on what it grabs, as hard as it means to hold it; a
                # flat hand spreads the wider the less it pushes.
                grip=max(want.grip,float(hand.force<0))
                if grip: bend,curl,spread=GRIPS,CURL_FLAT+(CURL_GRIP-CURL_FLAT)*min(1.,.5+grip/2),0.
                else: spread=1-.7*clamp(want.push,0.,1.)
            else: spread=1.     # open wide, to take hold or to keep another off
            if hand.bar:        # Barring with the forearm, the hand is as it braces.
                twist,curl,spread=twist*(1-hand.bar),curl+hand.bar*(style.hand_brace-curl),spread*(1-hand.bar)
                bend=tuple(b+hand.bar*(r-b) for b,r in zip(bend,rests))
        rest=clamp(style.hand_curl+braced*(style.hand_brace-style.hand_curl)+(.5-n)*style.hand_uneven+drifts(n),0.,1.); turn=moves*style.hand_turn
        wrists.append(move_wrist(wrist,joints,side,player.height,forward,
                                 (turn+does*(twist-turn),tuple(r+does*(b-r) for r,b in zip(rests,bend)),rest+does*(curl-rest),max(does,braced,tone*moves),
                                  opens*(does*spread+(1-does)*braced*(1-style.hand_brace))),dt))
    return replace(player,wrists=tuple(wrists))
