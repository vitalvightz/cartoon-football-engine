"""Measurements: bone lengths, joint limits, thickness, foot and boot sizes."""
import math

# Joint landmark heights above the floor as fractions of stature: Drillis and
# Contini (1966), as tabulated in Winter (2009), Fig. 4.1. Segment lengths are
# their differences, so the limb chain is consistent by construction.
ANKLE, KNEE, HIP, WRIST, ELBOW, SHOULDER = .039, .285, .530, .485, .630, .818
THIGH, SHIN = HIP-KNEE, KNEE-ANKLE
# Hip joint centres sit about 86 mm either side of the midline in adult men
# (81-96 mm, dual fluoroscopy of men about 1.78 m tall, Fiorentino et al.
# 2016). Half of Winter's hip width (.095) is the outside of the pelvis.
HIP_JOINT = .0485
UPPER_ARM, FOREARM, TRUNK = SHOULDER-ELBOW, ELBOW-WRIST, SHOULDER-HIP
# Upper thigh sphere height in ball.standing_contact_zones' layout (stature units).
THIGH_SPHERE = .45
LAYOUT_HIP = .095                # and how far that sphere is from the midline

# Adult reference ranges of motion, AAOS (Norkin and White, Measurement of
# Joint Motion, 5th ed., 2016), measured from anatomical neutral.
HIP_FLEXION = tuple(map(math.radians, (-30, 120)))
HIP_ABDUCTION = tuple(map(math.radians, (-30, 45)))
KNEE_FLEXION = math.radians(135)
SHOULDER_FLEXION = tuple(map(math.radians, (-60, 180)))
SHOULDER_ABDUCTION = math.radians(-40)
ELBOW_FLEXION = math.radians(150)


# AAOS adult ankle range: 20° dorsiflexion, 50° plantarflexion.
ANKLE_DORSIFLEXION, ANKLE_PLANTARFLEXION = math.radians(20), math.radians(50)


# The ankle stays within about the AAOS hip range from the hip: up to 1.4
# times its depth ahead (flexion) and, behind, as far as the thigh at the
# hip's 30° of extension carries it with the knee bent to reach that depth.
REACH_AHEAD = 1.4


# Upper arm sphere height in ball.standing_contact_zones' layout (stature units).
ARM_SPHERE = .77


# How thick each part is, as a share of stature, on an average footballer's
# 23.4 kg/m^2, and the power of weight for height it grows with: girths of
# 1,807 men under 36 of 18.5-28 kg/m^2 (ANSUR II, 2012), which 179
# professional players' own agree with (chest 96.7, mid-thigh 54.0, calf 36.7
# cm, PMC6332936). Of two men as heavy for their height the taller is slimmer,
# by this power of stature (-.3 to -.5 for all but the head) round the mean.
# A limb is as thick all along as fills about the volume it has: between the
# mean girth of its ends and its middle's. The trunk's depth is twice its
# radius; what is left of its girth is its half breadth beyond that.
AVERAGE_BUILD, AVERAGE_STATURE, SLIMMER = 23.4, 1.76, -.4
THICK = dict(head=(.0515, .09), neck=(.0341, .32), shoulders=(.0265, .64), chest=(.0650, .63), ribs=(.0616, .67), waist=(.0582, .72), pelvis=(.0628, .66),
             upper=(.0265, .64), fore=(.0205, .30), thigh=(.0445, .58), shin=(.0255, .37), hand=(.0175, .13))
# The ribs' girth and the arms' taper are of 1,774 men (ANSUR 1988): below the chest
# 92.6 cm round to its 99.1.
GIRTH = dict(chest=(.5534, .50), ribs=(.5171, .56), waist=(.4713, .67), pelvis=(.5400, .46))
# Shoulder joints sit this far from the midline: half the shoulders' breadth
# over the arms (.2745 of stature, ANSUR II) less an arm's own thickness.
LAYOUT_SHOULDER, SHOULDER_JOINT = .135, .1108
# A shin is this much thicker than that at the knee and thinner at the ankle, and
# comes down this far (stature) to the inside of the ankle's joint: 91 scanned
# feet reach 43 mm to its inside and 30 to its outside, 70-110 mm over the sole
# (Schuster et al., doi 10.48610/a559c92).
SHIN_TAPER, SHIN_INSIDE = .22, .0036
# A thigh is this much thicker than that at the hip and thinner at the knee: 57.9
# cm round under the crotch and 38.7 above the knee at 1.80 m and 76 kg (ANSUR II).
THIGH_TAPER = .27
# A forearm likewise from elbow to wrist: professionals' are 27.2 cm round at
# their thickest and 16.8 at the wrist (JSMT 2019, aid1047).
FORE_TAPER = .30
# An upper arm from the armpit, 33.5 cm round, to the elbow, 27.7 (ANSUR 1988).
UPPER_TAPER = .12
# Heights the trunk's parts lie across at (stature), and how far the skull
# goes on either side of its middle beyond its radius, from chin to crown (.128).
TRUNK_LEVELS = dict(pelvis=.55, waist=.62, ribs=.70, chest=.78)
SKULL = .0125


# How much a limb's thickness still varies between men of one height and weight
# (standard deviation, of the thickness), and how a big upper arm goes with a big
# forearm: 1,464 men under 36 of 20-27 kg/m^2 (ANSUR II).
LIMB_SPREAD = dict(thigh=.031, shin=.039, upper=.051, fore=.040)
FOREARM_WITH_ARM = .66
# AAOS hip internal and external rotation, 45° each.
HIP_ROTATION = math.radians(45)
# Bearing weight, the ankle bends further than the AAOS 20°: 22.5-26° running
# (Fukuchi et al. 2017), about 47° at most in a lunge. The heel leaves the
# turf in between (estimate).
HEEL_LIFTS = math.radians(30)


# --- Feet and boots (experimental). Proportions of the foot, as fractions of
# foot length FL from the back of the heel unless stated:
# foot length .152 of stature (Drillis & Contini; 15.1% in adult men, Robbins
# 1986); breadth at the ball .38 FL and heel breadth .26 FL (ANSUR II men's
# medians 10.2 and 7.2 cm on a 27.1 cm foot); ankle joint .23 FL, first and
# fifth metatarsal heads .72 and .63 FL (3D foot scans, Bioengineering 2023;
# ANSUR II heel-to-ball 20.1 cm); joint heights from the ankle landmark above.
FOOT, BALL_BREADTH, HEEL_BREADTH = .152, .38, .26
ANKLE_FROM_HEEL, FIRST_MTP, FIFTH_MTP = .23, .72, .63
# AAOS: the big toe extends up to 70° at the ball of the foot.
TOE_EXTENSION = math.radians(70)
# A boot is two sizes (2 x 8.47 mm) longer than the foot (ISO/TS 19407). Its
# upper is 1.75-2.6 mm of leather (doi 10.1088/1757-899X/50/1/012028) over a
# sock; its sole's 12 mm of plate and insole are an estimate. The studs of a
# firm-ground boot, 10-12 mm (PMC5480019), sink into the turf, so
# the outsole meets the surface; off it they stand out from the sole.
TOE_ROOM, BOOT_SOLE, BOOT_UPPER = 2*8.47e-3, .012, .003
STUDS, STUD_TIP = .012, .005
