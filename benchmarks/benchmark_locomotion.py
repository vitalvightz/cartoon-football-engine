"""One-factor locomotion diagnostics through PhysicalPlayer.advance.

Run from the root with python -m benchmarks.benchmark_locomotion OUTPUT_DIR.
Metrics and 240 Hz sprint traces are CSV. Speed is reported in km/h.
"""
import argparse
import csv
from dataclasses import replace
from math import atan2, degrees, hypot, inf, pi
from pathlib import Path
from statistics import mean
from time import perf_counter

from body import GAIT_STYLES
from movement import PhysicalPlayer, PlayerIntent
from physics import with_gait
from tests.body_helpers import footballer

HZ = 240
BASE = dict(height=1.8, mass=75., strength=65, balance=65)

def run(connected, style='textbook', body=None, ratings=None, action='sprint', origin=0., key='k'):
    speed = 0. if action == 'sprint' else 7.05
    p = PhysicalPlayer((10., 34., speed, 0.), 0., PlayerIntent((100., 34.), 0., origin, 0.), **(BASE | (body or {})))
    if connected:
        p = with_gait(key, replace(p, gait_style=style), origin)
    limits = footballer(65, **(ratings or {}))
    if action != 'sprint':
        if action == 'brake':
            p = p.target((10.01, 34.), 0., origin)
        else:
            p = p.target((10., 65.), pi/2, origin)
    rows = [p]
    for i in range((8 if action == 'sprint' else 4)*HZ):
        p = p.advance(origin+i/HZ, origin+(i+1)/HZ, **limits)
        rows.append(p)
    return rows

def split(rows, mark):
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        if b.position[0] >= mark > a.position[0]:
            return (i+(mark-a.position[0])/(b.position[0]-a.position[0]))/HZ
    return inf

def pattern(rows):
    if rows[-1].gait is None:
        return (None,)*3
    strides, contacts, landings = [], [], []
    for side in ('left', 'right'):
        landed = None
        for i in range(5*HZ+1, len(rows)):
            a, b = rows[i-1:i+1]
            was, now = getattr(a.gait, side), getattr(b.gait, side)
            if was.lift is not None and now.lift is None:
                if landed:
                    strides.append(now.anchor[0]-landed[1])
                landed = (i, now.anchor[0])
                landings.append(i)
            elif was.lift is None and now.lift is not None and landed:
                contacts.append((i-landed[0])*1000/HZ)
    landings.sort()
    step_rate = (len(landings)-1)*HZ/(landings[-1]-landings[0]) if len(landings) > 1 else None
    return mean(strides) if strides else None, step_rate, mean(contacts) if contacts else None

def cases():
    for style in GAIT_STYLES:
        yield style, dict(style=style)
    for name, low, high in [('height', 1.65, 1.95), ('mass', 60., 90.), ('strength', 40, 90), ('pace', 40, 90), ('acceleration', 40, 90)]:
        for value in (low, high):
            yield f'{name}_{value}', {('ratings' if name in ('pace', 'acceleration') else 'body'): {name: value}}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    parser.add_argument('--key', default='k', help='Fixed style draw and initial gait phase for all cases')
    parser.add_argument('--connected-only', action='store_true')
    parser.add_argument('--textbook-only', action='store_true')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    metrics, curves = [], []
    run(True, action='brake', key=args.key)
    modes = (True,) if args.connected_only else (False, True)
    scenarios = [('textbook', {})] if args.textbook_only else list(cases())
    for connected in modes:
        for name, inputs in scenarios:
            before = perf_counter()
            sprint, brake, turn = (run(connected, **inputs, action=action, key=args.key) for action in ('sprint', 'brake', 'turn'))
            elapsed = perf_counter()-before
            stride, frequency, contact = pattern(sprint)
            brake_end = next((p for p in brake if hypot(*p.state[2:]) < .7), None)
            turn_end = next((i for i, p in enumerate(turn) if degrees(atan2(p.state[3], p.state[2])) >= 60), None)
            metrics.append(dict(connected=connected, case=name, s5=split(sprint,15.), s10=split(sprint,20.), s20=split(sprint,30.), s40=split(sprint,50.),
                peak_kmh=max(hypot(*p.state[2:]) for p in sprint)*3.6, stride_m=stride, steps_hz=frequency, contact_ms=contact,
                brake_m=brake_end.position[0]-10 if brake_end else None, turn_s=turn_end/HZ if turn_end is not None else None,
                turn_overshoot_m=max(p.position[0] for p in turn)-10, wall_ms=1000*elapsed))
            for i, p in enumerate(sprint):
                curves.append(dict(connected=connected, case=name, t=i/HZ, speed_kmh=hypot(*p.state[2:])*3.6,
                    accel=(p.state[2]-sprint[i-1].state[2])*HZ if i else 0.))
    for name, rows in [('metrics',metrics), ('curves',curves)]:
        with (args.out/(name+'.csv')).open('w', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

if __name__ == '__main__':
    main()
