"""Isolated pass-speed and turf checks using production ball.ground_motion.

Run: python -m benchmarks.benchmark_ground_kinematics
Ground-only, with no players, pass error, bouncing or tactical selection.
"""
import json
from dataclasses import replace

import ball

SURFACE = replace(ball.DEFAULT_SURFACE, sliding=True)
DT = ball.PHYSICS_DT


def trace(speed, target=None, initially_rolling=False):
    x, v = 0., speed
    spin = (0., speed / ball.BALL_RADIUS if initially_rolling else 0., 0.)
    for tick in range(1, 240 * 120 + 1):
        end, velocity, spin = ball.ground_motion((x, 0., ball.BALL_RADIUS), (v, 0., 0.), spin, DT, SURFACE)
        next_x, next_v = end[0], velocity[0]
        assert x <= next_x and -1e-9 <= next_v <= v + 1e-9, 'Ground ball gained speed or moved backward'
        if target is not None and next_x >= target:
            fraction = (target - x) / (next_x - x)
            return (tick - 1 + fraction) * DT, v + fraction * (next_v - v), spin
        x, v = next_x, next_v
        if v == 0.:
            return tick * DT, x, spin
    raise AssertionError('Ground ball did not stop within 120 seconds')


def benchmark():
    for d in (5, 10, 15, 20, 30, 40):
        launch = ball.routine_ground_pass_speed(d, SURFACE)
        duration, arrival, _ = trace(launch, d)
        average = d / duration
        assert launch >= average >= arrival >= 0.
        assert abs(arrival - (5 + .06 * d)) < .02, 'Distance/arrival inverse does not match ground motion'
        yield dict(type='pass', distance_m=d, launch_ms=round(launch, 5),
                   average_ms=round(average, 5), arrival_ms=round(arrival, 5),
                   travel_s=round(duration, 5))
    for speed in (5., 11.):
        duration, stop, spin = trace(speed, initially_rolling=True)
        decel = speed * speed / (2 * stop)
        # The turf's resistance and the air's: more than the turf alone, less than at launch.
        assert SURFACE.rolling_decel < decel < SURFACE.rolling_decel + ball.air_drag(speed) * speed ** 2
        yield dict(type='rolling', launch_ms=speed, decel_mss=round(decel, 5),
                   stop_m=round(stop, 5), stop_s=round(duration, 5))
        duration, stop, spin = trace(speed)
        assert 0 < stop < speed * speed / (2 * SURFACE.rolling_decel)
        yield dict(type='slide_to_roll', launch_ms=speed,
                   stop_m=round(stop, 5), stop_s=round(duration, 5))


if __name__ == '__main__':
    for row in benchmark():
        print(json.dumps(row, sort_keys=True))
