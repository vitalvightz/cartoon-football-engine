"""What ratings, sweat and size do to balance, strength and reactions."""
import math

# The hardest horizontal push against a fixed body, m/s^2 at no strength and
# what full strength adds: footballers reach 10.1+-1.6 N/kg, recreational
# players, put at 40, 6.2 (isometric horizontal push test, PMC9331346).
BRACE=(1.8,11.)
# How strong its legs are, over the norm's, at no strength and what full strength
# adds: leg force is 28.3 N/kg in students, 35.5 in professionals and 40.9 in
# sprinters (docs/TESTING_STANDARD.md, Strength).
LEGS=(.4,.8)
# A push need not go through the centre of mass: landing ahead of it, a braking
# foot tips the body back, and forwards again as the hips come over it. How fast
# its trunk may turn so, rad/s (estimate).
TIPS=3.
# The share of it a player means to give for longer than a moment; feet set
# for more would be further back than the legs reach (estimate).
EFFORT=.3
# And with its arms, feet apart: young men push 233 N so (Halim et al. 2022).
ARM_EFFORT=.5
# Set for all it can give, a player bends its knees this far: 57 +- 12 degrees at
# the lowest of defenders' cuts (PMC4519200), 62 as goalkeepers wait (Ibrahim et al.
# 2019); and its hips go no lower than knees at 80 carry them, as tacklers' are as
# they hit (75-80, PMC9390229). How the rest follows is estimated: the
# trunk leans as far as the shins do, which keeps the weight over the feet; one
# foot is set back from the push and one left towards it by this share of how
# far they go back between them; and each goes out sideways by so much (stature).
SET_KNEES,SET_LOWEST,STAGGER,SET_WIDE=math.radians(57),math.radians(80),.6,.03
# Backing off, players stay upright or a little over their knees instead of
# going over backwards with their push: trunk about 10 degrees forward and
# knees at 45, read off a photographed backward run and pictures of jockeying
# defenders, who go lower still at a standstill (docs/PHASE_1A_LOCOMOTION.md).
# They do so from where their push is taking them BACKS_IN s on, and altogether
# at a walk's speed (estimates).
BACKING_LEAN,BACKING_KNEES,BACKS_IN,BACKS_OFF=math.radians(10),math.radians(45),.2,1.4
# It stays set this long once the push lets up, s (estimate).
EASES=1.
STRENGTH=BALANCE=.75    # the norm's share of the strength and balance scales
# The furthest lean young adults recover from in one step; more steps add
# about a degree (Cyr & Smeesters 2009). Balance scales what a player manages.
RECOVERY_LEAN=dict(front=math.radians(30.9),side=math.radians(22.),back=math.radians(16.4))
# At a rating of 1, UNTRAINED and 99, of that lean. The weakest recover older
# men's share of it (.73, Wojcik et al. 1999). The best are an estimate, nearly
# four of the 9% by which untrained young men differ. (Reactions and agility
# account for the rest of the spread: native/movement/player.hpp: latency, slowness.)
BALANCE_RANGE=(.73,1.,1.35)
UNTRAINED=30/99        # untrained young adults, on the 0-1 scale
# Holding a body on the leg it lands on takes strength as well as balance
# (weaker legs limit the lean older adults recover from; the split is an
# estimate).
BALANCE_SHARE=.7
CENTRE_OF_MASS=.55      # of stature, standing (Winter)
HIP_HEIGHT=.53
# A standing body topples as a pendulum 1.24 leg lengths long, not as a point at
# its centre of mass (Massen & Kodde 1979, in Hof 2005): the difference is its
# own inertia, stature^2.
OWN_INERTIA=(1.24*HIP_HEIGHT-CENTRE_OF_MASS)*CENTRE_OF_MASS
TRUNK_INERTIA=.037      # trunk, head and arms about the hips, of mass*stature^2 (Winter)
# Balance answers a push with a delay of 200 ms (Hof et al. 2010). Of that,
# 130+-20 ms go by before the feet do anything (young adults' lateral steps,
# PMC7815571): that much of it is its player's own reactions, for those of
# average ones (PhysicalPlayer.reaction).
BALANCE_DELAY,LATENCY,REACTION=.2,.13,.28
# An agile player's rescue steps swing faster: a tenth for 25 points either
# side of the norm (estimate: explosive strength and swing time, r=-.58).
AGILITY,STEP_AGILITY=.75,.4
# A step to save it takes at least 300 ms (Hof et al. 2010).
STEP_TIME=.3
# How hard a player plans on its strides slowing it, over g: team sport players
# stopping from a sprint average .43-.5 at their utmost (Harper et al. 2020;
# Lin et al. 2025); a player that means to stop on a mark leaves some of that.
STOPS=.4
# Hips dropping this fast as the saving step lands, a slipping body falls even
# if balanced: speed over sqrt(g stature) by hip height over stature (69 young
# adults, Yang et al. 2011: all falls and 98% of recoveries told apart).
LIMB_SUPPORT=.25
# Boots on turf hold .97+-.19 of the load on them, and turn against about
# 30 N m at 580 N (27-59 measured, players use 23-36). A standing body's
# inertia about its long axis is about 1.2 kg m^2 (75 kg, 1.8 m).
TRACTION,TURNING_GRIP,TURN_INERTIA=.97,.05,.0049
# No pitch grips the same all over: worn, wet or diseased patches hold less
# (Straw et al. 2020, Veith 2026). How uneven it is (sd over mean), and how far
# across a patch and a boot-sized tuft are, m (estimates; grids of 3-10 m show
# them). Studs let go at their hardest hold (Koerber et al. 2026), and leave
# the friction and shear under the sole (Forrester et al. 2019): .6 of it, and
# a leg pushes its foot along no faster than about 5 m/s (estimates: slipping
# feet reach 1-3 m/s).
UNEVEN,PATCHES,TORN,SLIP_SPEED=.1,(3.,.3),.6,5.
# How far a knock of 1 m/s throws the arms, as a rate (1/s) (estimate).
ARMS_LAG=20.
# A collision seen coming is got ready for from about .3 s before it (Santos
# et al. 2010), by a player of average reactions; the eyes take in about 100
# degrees to each side. Trunks meet about BODY_WIDTH apart.
READY,FIELD_OF_VIEW,BODY_WIDTH=.3,math.radians(100),.5
# Someone last seen or felt there is kept in mind, less and less surely, for as
# long as footballers go between looks round (.44 a second, Jordet et al. 2020).
MEMORY=1/.44
# A touch that has moved it no faster than this, m/s, has not taken its balance
# but tells it who is there (estimate: a light hand for .2 s).
LIGHT_TOUCH=.25


# Going over someone on the ground: how far from its middle it keeps them, how
# far it readily draws its feet up (stature), how high it jumps when that is
# not known (m), and how upset it can be and still try (estimates).
HOP_BERTH,HOP_TUCK,HOP_HEIGHT,HOP_BALANCE=.12,.22,.45,.5
# Going round it instead: how far off it means to pass (stature, estimate)
# and the changes of velocity it weighs up, m/s, the least that does first.
SWERVE_BERTH,SWERVES=.16,(1.,2.,3.,4.5)
# Past people on their feet: how far from the middle of one it keeps its own
# (statures: walkers leave some .7 m, estimate), how far ahead it looks (s), how
# often it looks again (s, about a step), and the headings (degrees off where it
# wants to go) and shares of its speed it weighs up (after Moussaid et al. 2011).
ROUND_BERTH,ROUND_AHEAD,ROUND_AGAIN=.4,1.8,.3
ROUND_WAYS,ROUND_SPEEDS=(0,10,20,30,45,60,90),(1.,.7,.4)
# A foot that would come down on somebody goes to the nearest free spot instead,
# m (that least change comes first, then on or short of it in the line of
# travel, then to the side: Patla et al. 1999, Moraes et al. 2004; how far, an estimate).
STEPS_ASIDE=(.08,.16,.24,.32,.4)
# The most a player changes its velocity by to be spared a hit, as a share of
# the speed that comes at: the most timid and the bravest (estimates). A
# bigger change than that costs it more than the hit it expects.
DREAD=1.1,.3
MIND=.75        # anticipation, decisions and bravery of an average player (0-1)


def body_mass(height, strength=None):
    """Footballers average 23.4 kg/m^2 (75.8 kg at 1.80 m, Serie A) with a
    spread of about 5%, which stronger players sit at the top of (estimate)."""
    if strength is None: return 75.
    return 23.4*height**2*(1+.2*(min(1.,max(0.,strength/99))-STRENGTH))


# One hand pushes about 250 N and pulls 400 N at most, standing (average men,
# Das & Wang 2004), and grips about 490 N: over their mass times their 6.2
# N/kg of bracing, so that strength, size and tiredness count once.
ARM_PUSH,ARM_PULL,HAND_GRIP=.53,.85,1.05


# Water, litres and hours. A match in the cool sweats 1.0 +- .3 l/h (BJSM 2011;45:A13), and
# one at 43 C 1.6 times one at 21 C, 3% a degree (Mohr et al. 2012). Trained
# players sweat sooner and more (Baker 2017), here by up to a tenth. What kit
# and skin hold, how fast they dry (still air, and per m/s of it) and the area
# rain falls on, m^2, are estimates.
SWEAT,SWEAT_HEAT,KIT_HOLDS,DRIES,DRIES_WIND,RAIN_AREA=1.,.03,.5,.5,.3,.4
PLAYING_SPEED=3.    # m/s: the air a player meets by moving about at match pace


def wetness(wet, hours, work, air, stamina=.75):
    """How wet (0 dry, 1 soaked) a player's kit and skin are after ``hours`` at
    ``work`` (1: match pace, 0: rest) in ``air`` (ball.Atmosphere)."""
    gains=SWEAT*work*max(0.,1+SWEAT_HEAT*(air.temperature_c-15))*(.85+.2*stamina)+air.rain*RAIN_AREA
    loses=DRIES+DRIES_WIND*(math.hypot(*air.wind[:2])+PLAYING_SPEED*work)
    settles=gains/loses
    return min(1.,settles+(wet-settles)*math.exp(-loses/KIT_HOLDS*hours))
