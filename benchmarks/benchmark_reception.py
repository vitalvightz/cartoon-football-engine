"""Deterministic A1 reception drill; run with python -m benchmarks.benchmark_reception."""
import json
import math
from dataclasses import replace

import ball
import movement
import physics_clock as pc

SURFACE = replace(ball.DEFAULT_SURFACE, sliding=True)
LIMITS = dict(top=8., accel=4., brake=6., turn_rate=None, side_speed=4., back_speed=3.)


def player(x, y, speed=0., heading=0.):
    return replace(movement.PhysicalPlayer.stationary(0, 0, x/105, 0),
                   state=(x, y, speed*math.cos(heading), speed*math.sin(heading)),
                   facing=heading)


def delivery(p, speed):
    future = p.advance(0, 1., **LIMITS)
    foot = min((z for z in pc.body_zones('r', future, 1.) if z.zone.endswith('_foot')),
               key=lambda z: z.centre[0])
    distance = ball.ground_motion((0., 0., ball.BALL_RADIUS), (speed, 0., 0.),
                                  (0., 0., 0.), 1., SURFACE)[0][0]
    return ball.BallState((foot.centre[0]-distance, foot.centre[1], ball.BALL_RADIUS),
                          (speed, 0., 0.))


def measure(initial, players, quality, pursuit=False):
    clearance = min(math.dist(z.centre, initial.position)-ball.BALL_RADIUS-z.radius
                    for k, p in players.items() for z in pc.body_zones(k, p, 0))
    assert clearance > 0, ('initial overlap', clearance)
    if pursuit:
        players = pc.plan_pursuit(initial, players,
                                  {k: (.15, ball.touch_spread(100*(quality if k == 'r' else .8), 70)) for k in players},
                                  limits=LIMITS, time_origin=0., surface=SURFACE,
                                  teams={k: int(k != 'r') for k in players}, receiver='r')
    else:
        players['r'] = pc.plan_receiving_control(initial, players['r'], 'r', limits=LIMITS,
                                                time_origin=0., reaction_delay=.15,
                                                miss=ball.touch_spread(100*quality, 70), surface=SURFACE)
    first, at_contact, touch = pc.trace_live_pass(initial, players, limits=LIMITS,
                                                  time_origin=0., surface=SURFACE)
    first_player = touch['player'] if touch and touch['kind'] == 'player_contact' else None
    terminal, events = None, ()
    end, final = first, at_contact
    if first_player:
        end, final, terminal, events = pc.trace_contact_response(
            first, at_contact, touch, mass_bound='mid_mass', limits=LIMITS,
            time_origin=0., max_ticks=480, surface=SURFACE)
    holder = terminal['player'] if terminal and terminal['kind'] == 'controlled' else None
    assert end.elapsed >= first.elapsed >= initial.elapsed
    assert holder is None or holder in players
    for k, p in final.items():
        assert math.dist(players[k].position, p.position) <= LIMITS['top']*end.elapsed+1e-6
        assert all(math.isfinite(v) for v in p.state)
    assert all(math.isfinite(v) for v in end.position+end.velocity)
    v = at_contact['r'].state[2:]
    return dict(clearance=round(clearance, 4), delivery_distance=round(math.dist(initial.position[:2], players['r'].position), 4),
                first_player=first_player, action=touch.get('action') if first_player else None,
                contact_time=round(first.elapsed, 4), receiver_speed=round(math.hypot(*v), 4),
                receiver_heading=round(math.degrees(math.atan2(v[1], v[0])), 4),
                ball_speed=round(math.hypot(*first.velocity), 4),
                defender_distance=round(math.dist(at_contact['r'].position, at_contact['d'].position), 4) if 'd' in players else None,
                holder=holder, terminal=terminal['kind'] if terminal else None,
                contact_events=int(first_player is not None)+sum(e['kind']=='player_contact' for e in events),
                end_time=round(end.elapsed, 4))


def scenarios():
    # Matched moving lab; fix only the three invalid overlapping starts.
    for speed in (1, 3, 5, 7):
        for angle in (0, 90, 180):
            for q in (.5, .8, .95):
                h = math.radians(angle)
                p = player(60., 34., speed, h).target((60+3*speed*math.cos(h), 34+3*speed*math.sin(h)), h, 0)
                launch = 12. if (speed, angle) == (7, 0) else 9.
                yield dict(group='moving', speed=speed, angle=angle, quality=q, launch=launch,
                           **measure(delivery(p, launch), {'r': p}, q))
    # Change of movement direction at launch, with a 150 ms reaction period.
    for speed in (2.5, 5., 7.5):
        for turn in (0, 45, 90, 135, 180):
            for q in (.5, .95):
                h = math.radians(90-turn)
                p = player(60., 34., speed, math.pi/2).target(
                    (60+15*math.cos(h), 34+15*math.sin(h)), h, 0, .15)
                yield dict(group='turn', speed=speed, turn=turn, quality=q, launch=12.,
                           **measure(delivery(p, 12.), {'r': p}, q))
    yield from pressure_scenarios()


def pressure_scenarios():
    # Matched no-opponent control for the same delivery and pursuit planner.
    for q in (.5, .95):
        p = player(60., 34., heading=math.pi)
        yield dict(group='pressure_control', quality=q, launch=12.,
                   **measure(delivery(p, 12.), {'r': p}, q, pursuit=True))
    # Opponent is in lane, alongside or beyond the receiver, and can pursue.
    for distance in (1., 2., 4., 6.):
        for placement, (dx, dy) in (('lane', (-1, 0)), ('side', (0, 1)), ('beyond', (1, 0))):
            for q in (.5, .95):
                p = player(60., 34., heading=math.pi)
                d = player(60+dx*distance, 34+dy*distance, heading=math.pi)
                initial = delivery(p, 12.)
                yield dict(group='pressure', distance=distance, placement=placement, quality=q, launch=12.,
                           **measure(initial, {'r': p, 'd': d}, q, pursuit=True))


if __name__ == '__main__':
    for result in scenarios():
        print(json.dumps(result, sort_keys=True), flush=True)
