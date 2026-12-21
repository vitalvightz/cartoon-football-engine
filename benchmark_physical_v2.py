"""V2 physical attribute contract: reference values and validation sweeps.

Run: python benchmark_physical_v2.py
Uses the live movement integrator (step_reacting_player via PhysicalPlayer),
so the numbers are what prediction and execution actually produce.
"""
import math
from dataclasses import replace
import movement
from movement import Capability, PhysicalPlayer

RATINGS = (0, 40, 50, 65, 75, 90, 99)
KEYS = ('pace','acceleration','agility','balance','strength','jumping_reach','conditioning','stamina','anticipation','decision')
DT = 1/240


def uniform(r):
    return {k: r for k in KEYS}


def runner(cap, speed=0.):
    p = PhysicalPlayer.stationary(0, 0, .2, 0.)
    return replace(p, state=(10., 34., speed, 0.), capability=cap)


def sprint_splits(cap, gamma, marks=(5, 10, 20, 30, 40)):
    movement.ACCEL_FALLOFF, old = gamma, movement.ACCEL_FALLOFF
    try:
        p = runner(cap).target((104., 34.), 0., 0.)
        t, out, x0 = 0., {}, 10.
        while len(out) < len(marks) and t < 12:
            p = p.advance(t, t+DT); t += DT
            for m in marks:
                if m not in out and p.position[0]-x0 >= m: out[m] = t
        return [out.get(m, math.nan) for m in marks], math.hypot(*p.state[2:])
    finally:
        movement.ACCEL_FALLOFF = old


def stop(cap, speed):
    """Distance and time to rest from ``speed`` when the run is reversed (planted stop)."""
    p = runner(cap, speed)
    p = replace(p, active=movement.PlayerIntent((0., 34.), 0., 0., 0.))
    t = 0.
    while p.state[2] > 1e-9 and t < 5:
        p = p.advance(t, t+DT); t += DT
    return p.position[0]-10., t


def reference():
    print('rating  v_fwd  v_lat  v_back  a0     brake  a_lat  turn0  jump   rec   react  stab')
    for r in RATINGS:
        c = Capability.from_ratings(uniform(r))
        print(f'{r:>6} {c.top:6.2f} {c.side_speed:6.2f} {c.back_speed:6.2f} {c.accel:6.2f} {c.brake:6.2f} {c.lat_accel:6.2f} '
              f'{math.degrees(c.turn_rate):6.0f} {c.jump_max:6.3f} {c.jump_recovery:5.2f} {c.reaction_delay:6.3f} {c.stability:5.2f}')


def mixed():
    print('\nindependent influence (base 65, one attribute at 90):')
    base = Capability.from_ratings(uniform(65))
    for k in KEYS:
        c = Capability.from_ratings({**uniform(65), k: 90})
        changed = [f'{f}:{getattr(base,f):.3f}->{getattr(c,f):.3f}' for f in base.__dataclass_fields__ if abs(getattr(c,f)-getattr(base,f)) > 1e-12]
        print(f'  {k:>14}: {", ".join(changed) or "(fatigue resistance only)"}')


def gamma_sweep():
    # Elite benchmarks (standing start, approx.): 10 m 1.75-1.85 s, 20 m 2.95-3.10 s,
    # 30 m 4.05-4.25 s, 40 m 5.1-5.4 s; peak 9.5-10.2 m/s.
    print('\nacceleration falloff sweep, times to 5/10/20/30/40 m (s), speed at end (m/s):')
    for r in (50, 75, 90, 99):
        c = Capability.from_ratings(uniform(r))
        for g in (2.0, 2.5, 3.0, 4.0):
            splits, v = sprint_splits(c, g)
            print(f'  rating {r:>2} gamma {g}: ' + ' '.join(f'{s:5.2f}' for s in splits) + f'  v_end {v:5.2f}')


def braking():
    print('\nsustained braking: stop distance m / time s')
    for r in (40, 65, 90, 99):
        c = Capability.from_ratings(uniform(r))
        row = []
        for frac in (.5, .75, 1.):
            d, t = stop(c, frac*c.top)
            row.append(f'{frac*c.top:4.1f}m/s {d:5.2f}m {t:4.2f}s')
        print(f'  rating {r:>2}: ' + ' | '.join(row))


def jumps():
    print('\njump COM rise (m): stationary / 40% (optimal) / full sprint')
    for r in (40, 65, 90, 99):
        c = Capability.from_ratings(uniform(r))
        print(f'  rating {r:>2}: {c.jump_height(0):.3f} / {c.jump_height(.4*c.top):.3f} / {c.jump_height(c.top):.3f}  recovery {c.jump_recovery:.2f}s')


def fatigue_once():
    print('\nfatigue applied once (rating 75, depletion 0 -> 1):')
    fresh, tired = Capability.from_ratings(uniform(75)), Capability.from_ratings(uniform(75), depletion=1.)
    for f, exp in (('top', 1.4), ('side_speed', 1.4), ('accel', 1.6), ('lat_accel', 1.6), ('jump_max', 1.7), ('brake', 1.9)):
        print(f'  {f:>10}: x{getattr(tired,f)/getattr(fresh,f):.4f} (exp {exp})')
    max_loss = .42-.32*75/99
    for exp in (1.4, 1.6, 1.7, 1.9):
        assert abs((1-max_loss*(1-(0.2)**exp)) - Capability.from_ratings(uniform(75), depletion=1.).__getattribute__(
            {1.4: 'top', 1.6: 'accel', 1.7: 'jump_max', 1.9: 'brake'}[exp])/getattr(fresh, {1.4: 'top', 1.6: 'accel', 1.7: 'jump_max', 1.9: 'brake'}[exp])) < 1e-12
    assert tired.side_speed/tired.top == fresh.side_speed/fresh.top  # derived, not re-fatigued


if __name__ == '__main__':
    reference(); mixed(); gamma_sweep(); braking(); jumps(); fatigue_once()
