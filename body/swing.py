"""The path of a foot through the air and how far a leg reaches."""
import math

# A step opens the hip out as far as it turns, but toes a foot in less: past
# about this the knee swings across the other leg (estimate).
TOE_IN = math.radians(30)
# A swinging foot rises about a tenth of the stride (an estimate) and meets
# the turf coming down at a quarter of the running speed: sprinters' feet
# land at 2.0-2.5 m/s vertically at 9-10 m/s (Nemtsev; PMC8580521).
SWING_HEIGHT, LANDING_SPEED = .1, .25


# Fastest a leg swings a crossed foot back over to its own side (m/s; an estimate).
CROSS_SPEED = 8.
