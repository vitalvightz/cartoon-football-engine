"""Batch 4B validation of deliberate sole-of-foot control.

A standing or walking player is given an intention (the ball's wanted
horizontal velocity) and a ball. The planner schedules a sole contact; the
shared tick loop (sweep, joint contact solve, possession from a deliberate
contact that persists) decides what happens. Nothing here attaches the ball.
Run: python -m benchmarks.benchmark_batch4b_sole [--json out.json]
"""
import json, math, sys
from dataclasses import replace
import ball as b
from ball import BallState, BALL_RADIUS, PHYSICS_DT, DEFAULT_SURFACE
import physics_clock as pc
from movement import PhysicalPlayer

SURFACE = replace(DEFAULT_SURFACE, sliding=True)
LIMITS = dict(top=8., accel=4., brake=6., turn_rate=None, side_speed=4., back_speed=3.)


def run(ball_xy, ball_velocity, wanted, *, player_xy=(50., 34.), body_velocity=(0., 0.), facing=0.,
        quality=.8, delay=.15, horizon=2.0, spin=None, duration=.5):
    """Plan one sole touch for the intention ``wanted``; return measured outcome."""
    vx, vy = ball_velocity
    rolling = (-vy / BALL_RADIUS, vx / BALL_RADIUS, 0.) if spin is None else spin
    ball = BallState((*ball_xy, BALL_RADIUS), (vx, vy, 0.), rolling)
    from movement import PlayerIntent
    player = PhysicalPlayer((*player_xy, *body_velocity), facing, PlayerIntent(tuple(player_xy), facing, 0., 0.))
    planned, placement = pc.plan_sole_touch(ball, player, 'p', wanted, quality=quality, delay=delay, limits=LIMITS,
                                            time_origin=0., surface=SURFACE, duration=duration, swing_limit=LIMITS['top'] * (.4 + .6 * quality))
    row = dict(planned=planned.control is not None, placement=placement)
    if planned.control is None:
        return row
    state, players, event = pc.trace_live_pass(ball, {'p': planned}, limits=LIMITS, time_origin=0., surface=SURFACE, stop_at_rest=False)
    row['contact'] = None if event is None else dict(kind=event['kind'], action=event.get('action'), zone=event.get('zone'),
                                                    time=event['time'], normal=tuple(round(x, 3) for x in event['normal']) if 'normal' in event else None)
    if event is None or event['kind'] != 'player_contact':
        return row
    row['incoming'] = tuple(round(x, 3) for x in state.velocity)
    end, players, terminal, impacts = pc.trace_contact_response(
        state, players, event, mass_bound='mid_mass', limits=LIMITS, time_origin=0., surface=SURFACE)
    row['outgoing_ball_velocity'] = tuple(round(x, 3) for x in end.velocity)
    row['terminal'] = None if terminal is None else dict(kind=terminal['kind'], mode=terminal.get('mode'), player=terminal.get('player'))
    row['controlled'] = bool(terminal and terminal['kind'] == 'controlled' and terminal.get('player') == 'p')
    row['wanted'] = wanted
    row['error'] = math.hypot(end.velocity[0] - wanted[0], end.velocity[1] - wanted[1])
    row['vertical_speed'] = end.velocity[2]
    return row


def scenarios():
    out = {}
    for speed in (1., 2., 3., 4.):
        out[f'brake_roll_{speed:g}'] = run((50.45 + speed * .45, 34.1), (-speed, 0.), (0., 0.))
    for speed in (.0, .5):
        out[f'settle_slow_{speed:g}'] = run((50.45, 34.1), (-speed, 0.), (0., 0.))
    for drag in (1., 2.):
        out[f'drag_back_{drag:g}'] = run((50.45, 34.1), (0., 0.), (-drag, 0.))
    out['redirect_90'] = run((51.35, 34.1), (-2., 0.), (0., 2.))
    out['moving_body_brake'] = run((51.2, 34.1), (-1.5, 0.), (0., 0.), body_velocity=(1.5, 0.))
    return out


if __name__ == '__main__':
    result = scenarios()
    for name, row in result.items():
        print(name, {k: v for k, v in row.items() if k in ('planned', 'placement', 'contact', 'outgoing_ball_velocity', 'controlled', 'error', 'vertical_speed')})
    if '--json' in sys.argv:
        json.dump(result, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1, default=str)
