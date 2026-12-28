"""How stiff, grippy and yielding bodies are in contact, and how arms, hands and heads are used there."""
import math
from body import NECK_EASY, SPINE_TWIST, STYLE

# Two bodies pressing together: a spring and damper, the damper coming in over
# the first SETTLED_DEPTH so that contact starts from nothing. Fitted to
# instrumented shoulder tackles (Seminati et al. 2016: 50 kg at 3.7 m/s gives
# 2.8 kN and 170 N s over about .1 s); bodies part at a third of the speed
# they meet at.
CONTACT_STIFFNESS, CONTACT_DAMPING, SETTLED_DEPTH = 15e3, 700., .03     # N/m, N s/m, m
# Heads, arms, lower legs and lifted thighs give way at their joints far sooner than trunks do
# (estimate: about 200 N, a fending push, at 10 cm). Arms swing instead.
LIMB_STIFFNESS = 2e3
# Bodies hold each other sideways by this much of what presses them together,
# dry and soaked. Skin on cloth: .42 dry (Gerhardt et al. 2008); they measured
# .91 soaked at light pressure, but wet skin grips less the harder it is
# pressed (Derler & Gerhardt 2012), so .7 in a duel is an estimate. Cloth on
# cloth grips a little more damp, to a limit (Oglakcioglu & Marmarali 2008);
# both its values, used for skin on skin too, are estimates.
SKIN_GRIP, CLOTH_GRIP = (.42,.7), (.45,.55)
# A swinging foot or shin this deep in a planted leg, or any this deep in a
# body on the ground, is stopped, or swept off the turf, by it; a lighter
# brush slides past (estimate).
CAUGHT = .03
SWEPT_MASS = .06        # of the body's: a leg as felt at its foot (Winter)
# A limb another body is in the way of goes round it: its end is pushed no
# faster nor further than this, and swings back in about this long. What it
# cannot give its body has to.
GIVE_SPEED, GIVE_MOST, GIVE_BACK = 6., .2, .15      # m/s, of stature, s
# How far each part gives under a hard press, m: two bodies' flesh is squashed
# .07 between them (a thigh sat on flattens by 36 +- 8 mm, Mischo et al. 2026;
# hips bottom out at 15 +- 6, S0021929021000348); limbs and heads have less
# over the bone (estimates). Past that bone meets bone, and no body goes on.
FLESH = dict(neck=.02,head=.01,torso=.035,chest=.035,foot=.01,shin=.012,thigh=.035,arm=.02,hand=.008,post=0.)
# Past the flesh each trunk bends away from the other, at most this far at the
# chest (men's chests alone give 67 +- 20 mm in hits of 200-500 J, 87 +- 13 in
# harder ones: IRCOBI 2003), the rest in line about the hips, with this share of the body's mass (estimate).
BENDS = .1,.3
# What a leg weighs as felt at the foot, of the body's (Winter).
LEG_MASS = .06
# How hard a loose and a braced arm hold their pose, N m/rad. Shoulder: 45, and 140 to
# 210 at 16 N m of contraction (15 adults, doi 10.1109/TBME.2021.3138398). Elbow: 7.7 to
# 13.4 at rest (Gomi & Osu 1998), 40 the most over postures (Mussa-Ivaldi 1985), which
# stands in for a braced one (assumed). A braced arm's is its player's strength's share
# of the norm's (estimate). Damped by that share of critical (estimate).
ARM_HOLDS = dict(shoulder=(45.,175.),elbow=(10.,40.))
ARM_DAMPED = .3
# The most its muscles give to hold one up or pull it back, N m: the shoulder's
# strongest group 68 (SD 28) over young women and men (Holzbaur 2007, doi
# 10.1016/j.jbiomech.2006.11.013), a footballer's about one SD up; the elbow's an
# estimate.
ARM_STRENGTH = 100.,70.
# No limb goes faster beside its body, m/s (estimate: just past a hard kick's foot).
LIMB_FASTEST = 30.
# Past the end of its range a joint holds as the hip does, N m/rad (Silder 2007, the
# shoulder and elbow assumed alike). Flesh over an arm's bones, N/m: 20.9 and 23.7
# N/mm once pressed in (Fraunhofer IFF: volunteers, a 14 mm square).
JOINT_STOPS,ARM_FLESH = 250.,2e4
# What the hip's muscles hold, N m a kg: 3.0 +- .6 inwards, 2.6 +- .4 outwards in
# 394 professional footballers (Mosler et al. 2017); taken as the same forwards and back (estimate).
HIP_HOLDS=3.


# A hand presses once within 2 cm of where it goes, and slides off a push
# more than about 40 degrees from square (friction of about .8, estimate).
# Muscle takes about .1 s to give its force, less the faster it shortens
# (none at about 4 m/s) and up to 1.3 times as much giving way (Hill).
TOUCH,SLIP=.02,math.cos(math.radians(40))
FORCE_RATE,ARM_SPEED,YIELDING=10.,4.,1.3


# With a body this near its shoulder (shares of stature) no hand fits between:
# the arm folds, the elbow about square, and the forearm bars it (coaches: "bent
# and firm, never extended"). It opens again once there is room. The elbow is
# this far behind the shoulder and the forearm this much uphill (photos).
BAR_IN,BAR_OUT=.12,.15
BAR_BEHIND=math.cos(math.radians(50))
BAR_LOW=.165
BAR_BACK,BAR_UP=math.radians(20),math.radians(5)
LIFTS=STYLE.air_lift     # how high the norm holds its arms in the air
# A shoulder is this far out from the middle; a body within this of its own, or
# that will be in the time a turn takes, it turns side-on to, waist first
# (shares of stature and s, estimates). It does so standing or shoved about,
# not running (m/s).
SHOULDER_OUT,SIDE_ON_NEAR,SIDE_ON_TIME,SIDE_ON_SPEED=.10,.45,.5,3.
# How far a brave, strong one tips into the rival it jumps beside, and how much
# that varies between the jumps of one with no control (estimates).
LEAN_IN,LEAN_MESS=math.radians(16),math.radians(5)


# The wrist and fingers (body.Wrist), beside how its style holds them:
# gripping a shirt (as hands grip hardest; O'Driscoll 1992) and behind a ball
# it stops, (back, to the thumb) degrees; how curled the fingers are pressing
# or landing; how low a stance is a braced one, of stature; and,
# within how many metres of the ball, how much more its habit shows: the loose
# go looser, the tight tighter (estimates).
GRIPS,PARRIES=((math.radians(b),math.radians(t)) for b,t in ((35,-7),(30,0)))
TONE=STYLE.hand_tone     # the norm's
CURL_FLAT,CURL_GRIP=.1,.95      # a fist round a handful of shirt
BRACED_LOW,ON_BALL,SHOWS=.05,1.5,.6
# A head turns critically damped (rad/s), but no faster than LOOK_FASTEST, 300 degrees
# a second, as in a hurried full turn (Khobkhun et al. 2023). Nobody looks at what is further
# round than eyes, neck and ribs go together (estimate).
LOOK_RATE,LOOK_FASTEST,LOOK_ROUND,LOOK_MOST=12.,math.radians(300),math.radians(130),NECK_EASY+SPINE_TWIST


HOP_SIGHT=9.   # m; no hop starts further off than this
UNDERFOOT=.25  # m; a foot coming down meets what is lower than this (estimate)
# A push on a twisted trunk meets one shoulder first, some .15 m from the spine.
# Where that turns it back by as much as the waist can hold (N m, estimate) ribs,
# head and arms (.3 kg m^2) go all the way square, by less one part of it, no
# faster than this (s): 3 kN there does 20 degrees in .02.
TWIST_HOLDS,TWIST_GIVES=150.,.02
