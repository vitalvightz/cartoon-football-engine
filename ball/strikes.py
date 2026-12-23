"""Kicks: launch speed, spin and error."""
import math
from utils import clamp
from .ground import striking_speed

# Relative speed, elevation (degrees), sidespin and topspin (rev/s).
STRIKES={
    'knuckleball':(.95,12,0,0), 'finesse':(.72,12,7,2),
    'power':(1,10,0,2), 'topspin':(.85,18,0,8),
    'chip':(.48,45,0,-5), 'trivela':(.78,15,-7,1),
    'driven':(.95,5,0,1), 'dipping':(.85,20,2,8),
    'backspin':(.65,30,0,-7), 'volley':(.95,12,1,3),
    'half_volley':(.9,10,1,3),
    'placed':(.74,8,2,1), 'curl':(.75,14,7,2),
    'tap_in':(.40,3,0,0), 'backheel':(.44,5,0,1),
    'header':(.60,5,0,1), 'diving_header':(.65,3,0,1),
    'overhead_kick':(.82,10,0,3), 'panenka':(.42,40,0,-6)
}

def strike_error(technique,placement,balance,composure,pressure):
    """Strike execution spread: direction (rad) and elevation (deg) standard deviations."""
    error=1-clamp(technique,1,99)/100
    stability=1-clamp(balance,1,99)/100
    stress=clamp(pressure,0,1)*(1-clamp(composure,1,99)/100)
    return (.01+.08*(1-clamp(placement,1,99)/100)+.04*error+.04*stability+.08*stress,
            1+5*error+3*stability+4*stress)


def touch_spread(first_touch,composure,pressure=0.):
    """How far off its plan a receiving foot usually is: late (s), aside and high (m), too firm (share).

    A skilled hand meets a moving ball within about 20 ms and 5 mm, at best 6-12 ms
    (Brenner & Smeets 2009). How it widens with the rating is estimated, so that
    traps leave the ball as fast as measured (Tahara 2013).
    """
    lapse=1-clamp(first_touch,1,99)/100
    stress=1+clamp(pressure,0,1)*(1-clamp(composure,1,99)/100)
    return tuple(stress*(best+more*lapse) for best,more in ((.007,.045),(.005,.045),(.005,.045),(.05,.5)))


def strike_velocity(kind,direction,shot_power,technique,rng,foot=1,placement=70,composure=70,balance=70,pressure=0,incoming=(0,0,0),aim_elevation=None):
    speed,elevation,side,top=STRIKES[kind]
    error=1-clamp(technique,1,99)/100
    direction_sd,elevation_sd=strike_error(technique,placement,balance,composure,pressure)
    direction+=rng.gauss(0,direction_sd)
    elevation=math.radians((elevation if aim_elevation is None else aim_elevation)+rng.gauss(0,elevation_sd))
    speed*=striking_speed(shot_power)*max(.5,1+rng.gauss(0,.03+.12*error))
    side=2*math.pi*(foot*side+rng.gauss(0,.15+2*error))
    top=2*math.pi*(top+rng.gauss(0,.15+2*error))
    c,s=math.cos(direction),math.sin(direction)
    horizontal=speed*math.cos(elevation)
    velocity=(horizontal*c,horizontal*s,speed*math.sin(elevation))
    if kind in ('volley','half_volley','header','diving_header','overhead_kick'):
        transfer=.30 if kind in ('header','diving_header') else .15
        velocity=tuple(v+transfer*u for v,u in zip(velocity,incoming))
    return velocity,(-top*s,top*c,side)
