"""Matched pace and pressure drills, using the real physical pass solver."""
import json
import math
from benchmarks.benchmark_reception import player, measure, SURFACE
import ball
import physics_clock as pc


def scenarios():
    for distance in (5, 10, 20, 30):
        for quality in (.5, .8, .95):
            for placement in ('open', 'side', 'lane', 'passer_side'):
                p = player(60., 34., heading=math.pi)
                foot = min((z for z in pc.body_zones('r', p, 0) if z.zone.endswith('_foot')),
                           key=lambda z: z.centre[0])
                origin = (foot.centre[0]-distance, foot.centre[1], ball.BALL_RADIUS)
                players = {'r': p}
                if placement == 'side':
                    players['d'] = player(60., 36., heading=math.pi)
                elif placement == 'lane':
                    players['d'] = player(60-distance/2, 34.7, heading=math.pi)
                elif placement == 'passer_side':
                    players['d'] = player(origin[0], origin[1]+1.5, heading=-math.pi/2)
                for model in ('previous', 'routine'):
                    launch = (ball.ground_launch_speed(distance, 4+.08*distance, SURFACE)
                              if model == 'previous' else ball.routine_ground_pass_speed(distance, SURFACE))
                    initial = ball.BallState(origin, (launch, 0., 0.))
                    yield dict(distance=distance, quality=quality, placement=placement, model=model,
                               launch=round(launch, 4), **measure(initial, dict(players), quality, pursuit=True))


if __name__ == '__main__':
    for x in scenarios():
        print(json.dumps(x, sort_keys=True), flush=True)
