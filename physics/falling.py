"""Body shape while falling, sliding and lying."""
import math
from ball import PHYSICS_DT

def on_bone(zone,s):
    return zone.centre if zone.axis is None else tuple(c+s*a for c,a in zip(zone.centre,zone.axis))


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
# Getting up, it sets its feet down this far ahead of its seat (stature, estimate)
# while it still slides that far, so that the last of its way takes it over them.
SLIDE_SIT=.2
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
NECK_TUCKS=math.radians(40)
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
