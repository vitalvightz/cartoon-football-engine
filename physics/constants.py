"""How stiff, grippy and yielding bodies are in contact."""
import math

# Two bodies pressing together: a spring and damper, the damper coming in over
# the first SETTLED_DEPTH so that contact starts from nothing. Fitted to
# instrumented shoulder tackles (Seminati et al. 2016: 50 kg at 3.7 m/s gives
# 2.8 kN and 170 N s over about .1 s); bodies part at a third of the speed
# they meet at.
CONTACT_STIFFNESS, CONTACT_DAMPING, SETTLED_DEPTH = 15e3, 700., .03     # N/m, N s/m, m
# Heads, arms, lower legs and lifted thighs give way at their joints far sooner than trunks do
# (estimate: about 200 N, a fending push, at 10 cm).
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
FLESH = dict(torso=.035,chest=.035,thigh=.035,arm=.02,shin=.012,foot=.01,hand=.008,neck=.02,head=.01,post=0.)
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
