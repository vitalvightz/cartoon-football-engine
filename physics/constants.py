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
# (estimate: about 200 N, a fending push, at 10 cm).
LIMB_STIFFNESS = 2e3
# N/m, of an arm of a player on its feet, which decide how far in it is let (docs/TESTING_STANDARD.md, Arms sinking into bodies). Flesh of chest and upper
# arm together: 120 N over 25 mm (Fraunhofer IFF for the DGUV, table 2; adding the two is an estimate). Its shoulder, as felt at the hand .5 m from it:
# 175 N m/rad tensed (doi 10.1109/TBME.2021.3138398; that it is tensed is an estimate, at rest it has 45), more nearer the shoulder.
ARM_FLESH,ARM_JOINT = 5e3,700.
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
# What an arm and a leg weigh as felt at the hand and foot, of the body's (the leg: Winter; the arm: estimate).
LIMB_MASS = dict(arm=.03,leg=.06)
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
# A ball at its head makes a player flinch .2 s after it could be seen coming, as pitchers do in play (.202 s, Lyu et al. 2025).
# How near the middle of its head it must pass (m; 20 cm from the face, Sambo & Iannetti 2013), how soon (s) and how far round
# the face turns from it are provisional.
FLINCH_LATENCY,FLINCH_NEAR,FLINCH_SOON,FLINCH_AWAY=.2,.4,.6,math.radians(45)
# A rival's arm, head or boot closing slower than 1.5 m/s (5.4 km/h) is no blow: the slowest of 62 head impacts rebuilt from match
# video (Withnall et al. 2005: elbows 1.7-4.6 m/s, hands 5.2-9.3, heads 1.5-3.0).
SWUNG_SLOWEST=1.5
# Its hands go up as far as the danger asks, all the way for a ball closing at 14 m/s (50 km/h), the slowest that is likely to concuss
# whichever part of the head it meets (Cao et al. 2024, a model); below that, a straight line (provisional). Calling hands off takes .224 s (elite athletes, Fleddermann et al. 2023):
# with that long on top of its reaction and FLINCH_SOON it keeps them out of a ball's way (provisional).
GUARD_FULL,GUARD_THINKS=14.,.224


HOP_SIGHT=9.   # m; no hop starts further off than this
UNDERFOOT=.25  # m; a foot coming down meets what is lower than this (estimate)
# A push on a twisted trunk meets one shoulder first, some .15 m from the spine.
# Where that turns it back by as much as the waist can hold (N m, estimate) ribs,
# head and arms (.3 kg m^2) go all the way square, by less one part of it, no
# faster than this (s): 3 kN there does 20 degrees in .02.
TWIST_HOLDS,TWIST_GIVES=150.,.02
