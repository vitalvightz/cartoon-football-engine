"""Batch 4B touch-mechanics validation: receptions, passive deflections, carrying.

Runs against any commit that has the shared physics API, so the same script
gives paired before/after results. Every scenario is a deterministic,
constructed diagnostic. Research values are validation anchors only; nothing
here is tuned to them.

Anchors (attachment to Batch 4B research package):
  * Ground trap, 3.5-5.0 m/s incoming: ~1.4-1.5 m/s left after the touch.
  * Ground trap, 10-12 m/s incoming: skilled 1.63 +/- 0.33 m/s,
    less-skilled 3.39 +/- 0.29 m/s left after the touch.
  * 1v1 attacker-ball distance SD: 0.52 m (successful) vs 0.69 m.
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import time
from dataclasses import replace
from pathlib import Path

import contextlib

import ball
import physics_clock
from movement import PhysicalPlayer
from physics_clock import body_zones, plan_receiving_control, trace_live_pass, trace_contact_response

LIMITS = dict(top=8., accel=4., brake=6., turn_rate=None, side_speed=4., back_speed=3.)
SURFACE = replace(ball.DEFAULT_SURFACE, sliding=True)


class PenetrationProbe:
    """Deepest overlap between the ball and any body zone after each shared tick.

    The solver must never leave the ball centre inside a body sphere. The probe
    does not influence the simulation; it wraps advance_tick and measures.
    """
    def __init__(self):
        self.max_depth = 0.         # deepest overlap with a single player's limb
        self.ticks_over_1cm = 0
        self.where = None
        self.max_pinched_depth = 0. # ball overlapped by two players at once
        self.pinched_ticks = 0
        self.contacts = []          # (ball time, player, zone) of every player contact

    def episodes(self, player, gap=.02):
        """Contacts of one player grouped into episodes separated by more than ``gap`` s."""
        out = []
        for time, key, _ in self.contacts:
            if key != player: continue
            if out and time - out[-1][-1] <= gap: out[-1].append(time)
            else: out.append([time])
        return out


@contextlib.contextmanager
def penetration_probe():
    probe = PenetrationProbe()
    original = physics_clock.advance_tick
    def measured(state, players, **kwargs):
        end, updated, events = original(state, players, **kwargs)
        at = kwargs.get('time_origin', 0.) + end.elapsed
        probe.contacts.extend((end.elapsed, event['player'], event['zone'])
                              for event in events if event['kind'] == 'player_contact')
        deepest = {}
        for key, player in updated.items():
            for zone in body_zones(key, player, at):
                depth = zone.radius + ball.BALL_RADIUS - math.dist(end.position, zone.centre)
                if depth > deepest.get(key, (0., None))[0]:
                    deepest[key] = (depth, zone.zone)
        touching = {key: found for key, found in deepest.items() if found[0] > 0.}
        if len(touching) > 1:
            # A ball squeezed between two players' prescribed limb motions
            # cannot satisfy both; reported separately from a lone-limb overlap.
            probe.pinched_ticks += 1
            probe.max_pinched_depth = max(probe.max_pinched_depth, max(d for d, _ in touching.values()))
        else:
            for key, (depth, part) in touching.items():
                if depth > probe.max_depth:
                    probe.max_depth, probe.where = depth, (round(end.elapsed, 4), key, part)
                probe.ticks_over_1cm += depth > .01
        return end, updated, events
    physics_clock.advance_tick = measured
    try:
        yield probe
    finally:
        physics_clock.advance_tick = original


def reception(incoming_speed, quality, receiver_speed=0.):
    """Receiver at x=60 faces the ball coming from +x; optionally runs at it."""
    player = PhysicalPlayer.stationary(0, 0, 60 / 105, 0)
    player = replace(player, state=(60., 34., receiver_speed, 0.), facing=0.)
    if receiver_speed:
        player = player.target((70., 34.), 0., 0.)
    # Start 6 m ahead of the receiver's predicted left foot, on its line.
    y = 34. + .095 * 1.8
    initial = ball.BallState((66., y, ball.BALL_RADIUS), (-incoming_speed, 0., 0.))
    planned = plan_receiving_control(initial, player, 'r', limits=LIMITS, time_origin=0.,
                                     reaction_delay=.15, miss=ball.touch_spread(100*quality, 70), surface=SURFACE)
    state, players, contact = trace_live_pass(initial, {'r': planned}, limits=LIMITS,
                                              time_origin=0., surface=SURFACE)
    row = dict(incoming_ms=incoming_speed, quality=quality, receiver_ms=receiver_speed,
               contact=None if contact is None else contact.get('action') or 'passive')
    if contact is None or contact['kind'] != 'player_contact':
        return row
    end, after, terminal, impacts = trace_contact_response(
        state, players, contact, mass_bound='mid_mass', limits=LIMITS, time_origin=0.,
        surface=SURFACE, max_ticks=240)
    first = ball.player_contact_response(state, contact, sum(contact['body_mass_range']) / 2)[0]
    later = [e for e in impacts if e['kind'] == 'player_contact']
    receiver_x = after['r'].position[0]
    row.update(
        residual_after_touch_ms=round(math.hypot(*first[:2]), 4),
        residual_vertical_ms=round(first[2], 4),
        further_contacts=len(later),
        outcome=terminal['kind'] if terminal else 'loose',
        mode=terminal.get('mode') if terminal else None,
        ball_end_speed_ms=round(math.hypot(*end.velocity[:2]), 4),
        # Incoming from +x: a ball centre behind the receiver's hip passed through.
        passed_through_receiver=end.position[0] < receiver_x - .3,
        ball_receiver_distance_m=round(math.dist(end.position[:2], after['r'].position), 4))
    return row


def passive_deflection(incoming_speed, lateral_offset):
    """No planned action: the ball meets a stationary body (legs, torso)."""
    player = PhysicalPlayer.stationary(0, 0, 60 / 105, 0)
    initial = ball.BallState((66., 34. + lateral_offset, ball.BALL_RADIUS), (-incoming_speed, 0., 0.))
    state, players, contact = trace_live_pass(initial, {'r': player}, limits=LIMITS,
                                              time_origin=0., surface=SURFACE)
    row = dict(incoming_ms=incoming_speed, lateral_offset_m=lateral_offset,
               contact_zone=None if contact is None else contact.get('zone'))
    if contact is None or contact['kind'] != 'player_contact':
        return row
    end, after, terminal, impacts = trace_contact_response(
        state, players, contact, mass_bound='mid_mass', limits=LIMITS, time_origin=0.,
        surface=SURFACE, max_ticks=240)
    first = ball.player_contact_response(state, contact, sum(contact['body_mass_range']) / 2)[0]
    row.update(
        action=contact.get('action'),
        outgoing_after_first_ms=round(math.hypot(*first[:2]), 4),
        outgoing_x_ms=round(first[0], 4),
        further_contacts=len([e for e in impacts if e['kind'] == 'player_contact']),
        controlled=bool(terminal and terminal['kind'] == 'controlled'),
        passed_through_body=end.position[0] < player.position[0] - .3)
    return row


def carry_matrix():
    import benchmarks.benchmark_batch4b_validation as v
    rows = []
    for name, skill in (('lower', 55), ('higher', 90)):
        for speed in (0., 3., 6.):
            for angle in (0., 90., 180.):
                for action in ('carry', 'dribble'):
                    for mode in ('uncontested', 'contested'):
                        with penetration_probe() as probe:
                            row = v.run_case(mode, action, speed, angle, (skill,) * 5, max_ticks=480)
                        row['max_penetration_mm'] = round(1000 * probe.max_depth, 3)
                        row['max_pinched_mm'] = round(1000 * probe.max_pinched_depth, 3)
                        row['skill_profile'] = name
                        row['route_m'] = 4. if action == 'carry' else 8.
                        row['controlled_fraction'] = round(row['controlled_seconds'] / row['stop_time_s'], 4) if row['stop_time_s'] else 0.
                        rows.append(row)
    return rows


def continuity_suite():
    """Constructed single-action scenarios a physically capable carrier should manage.

    Unlike the stress matrix these start at speeds and turns a player could
    realistically handle (ball 0.28 m ahead, moving with the body).

    gate:  carry/turn through a target 1 m radius gate with the ball, then
           keep control for another second of carrying on.
    stop:  run the whole horizon with no early stop; success is the carrier
           ending within 1 m of the target while still controlling the ball
           (the carrier brakes to a stop there, so the ball has to stop too).
    """
    import benchmarks.benchmark_batch4b_validation as v
    rows = []
    for skill in (55, 90):
        for kind, name, speed, angle, route in (
                ('gate', 'carry_4m', 0., 0., 4.), ('gate', 'carry_4m', 2., 0., 4.), ('gate', 'carry_4m', 3., 0., 4.),
                ('gate', 'carry_8m', 0., 0., 8.), ('gate', 'carry_8m', 3., 0., 8.),
                ('gate', 'turn_90', 0., 90., 4.), ('gate', 'turn_90', 1., 90., 4.), ('gate', 'turn_90', 2., 90., 4.),
                ('gate', 'turn_180', 0., 180., 4.), ('gate', 'turn_180', 1., 180., 4.),
                ('stop', 'stop_2.5m', 2., 0., 2.5), ('stop', 'stop_3m', 3., 0., 3.), ('stop', 'stop_4m', 4., 0., 4.)):
            with penetration_probe() as probe:
                row = v.run_case('uncontested', 'carry', speed, angle, (skill,) * 5,
                                 max_ticks=480 if kind == 'gate' else 720, route_m=route,
                                 arrive=1. if kind == 'gate' else None)
            if kind == 'gate':
                success = bool(row['reached_target'] and row['kept_control_after_target'])
            else:
                success = row['final_control'] == 'carrier' and row['carrier_target_distance_m'] < 1.
            rows.append(dict(kind=kind, scenario=name, skill=skill, speed=speed, angle=angle, route_m=route,
                             final=row['final_control'], success=success,
                             touches=row['deliberate_dribble_touches'],
                             ball_progress_m=round(row['ball_progress_m'], 2),
                             target_distance_m=round(row['carrier_target_distance_m'], 2),
                             ball_carrier_distance_m=round(row['ball_carrier_distance_m'], 2),
                             penetration_mm=round(1000 * probe.max_depth, 3),
                             pinched_mm=round(1000 * probe.max_pinched_depth, 3)))
    return rows


def summarise(rows):
    out = {}
    for mode in ('uncontested', 'contested'):
        for label, keep in (('all', lambda r: True),
                            ('straight_0deg', lambda r: r['route_angle_deg'] == 0.),
                            ('turn_90_180deg', lambda r: r['route_angle_deg'] != 0.),
                            ('route_4m', lambda r: r['route_m'] == 4.),
                            ('route_8m', lambda r: r['route_m'] == 8.)):
            group = [r for r in rows if r['mode'] == mode and keep(r)]
            if not group:
                continue
            seps = [r['max_carrier_ball_separation_m'] for r in group]
            out[f'{mode}/{label}'] = dict(
                trials=len(group),
                endpoint={k: sum(r['final_control'] == k for r in group) for k in ('carrier', 'defender', 'loose')},
                reached_target_with_ball=sum(r['reached_target'] for r in group),
                reached_and_kept_control=sum(bool(r['kept_control_after_target']) for r in group),
                median_ball_progress_m=round(statistics.median(r['ball_progress_m'] for r in group), 3),
                mean_controlled_fraction=round(statistics.mean(r['controlled_fraction'] for r in group), 4),
                mean_deliberate_touches=round(statistics.mean(r['deliberate_dribble_touches'] for r in group), 3),
                trials_with_tackle_contact=sum(r['defender_tackle_contacts'] > 0 for r in group),
                median_max_separation_m=round(statistics.median(seps), 3),
                worst_penetration_mm=max(r.get('max_penetration_mm', 0.) for r in group))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', default='benchmarks/results/benchmark_batch4b_touch.json')
    args = parser.parse_args()
    started = time.perf_counter()
    receptions = [reception(speed, quality, receiver)
                  for speed in (1.5, 4.25, 11.)
                  for quality in (.5, .8, .95)
                  for receiver in (0., 2., 4.)]
    deflections = [passive_deflection(speed, offset)
                   for speed in (4., 8., 15.)
                   for offset in (0., .171, -.171)]
    matrix = carry_matrix()
    continuity = continuity_suite()
    data = dict(
        description=__doc__,
        definitions=dict(
            trace='trace_ground_duel bounded to 480 ticks = 2.0 s at 240 Hz; it stops early '
                  'once a controlling carrier is within 1 m of the route target',
            final_control="controller at the trace endpoint; 'loose' means no current controller, "
                          'not a turnover and not necessarily a stopped ball',
            controlled_fraction='carrier-controlled seconds / trace seconds',
            uncontested='defender starts 30 m away with contain intent and cannot reach the ball within 2 s',
            contested='defender starts 2 m away with standing-tackle intent',
            route='carry = 4 m route target, dribble = 8 m route target. Identical touch '
                  'mechanics; they differ only in target distance and therefore in the early '
                  'stop rule. They are not independent scenarios.',
            residual_after_touch='ball ground speed immediately after the first deliberate contact '
                                 '(mid effective foot mass)'),
        research_anchors=dict(
            note='Validation references from the Batch 4B cushioning research. They are not targets, '
                 'probabilities or thresholds, and nothing here is fitted to them.',
            stationary_receiver_residual_ms={'incoming 3.5-5.0': 'about 1.4-1.5 (both groups)',
                                             'incoming 10-12': 'skilled 1.63 +/- 0.33, less skilled 3.39 +/- 0.29'},
            ball_foot_contact_duration_ms=10),
        receptions=receptions, passive_deflections=deflections,
        carry_summary=summarise(matrix), carry_runs=matrix,
        continuity_suite=continuity,
        continuity_summary=dict(
            scenarios=len(continuity),
            gate_successes=sum(r['success'] for r in continuity if r['kind'] == 'gate'),
            gate_scenarios=sum(r['kind'] == 'gate' for r in continuity),
            stop_successes=sum(r['success'] for r in continuity if r['kind'] == 'stop'),
            stop_scenarios=sum(r['kind'] == 'stop' for r in continuity),
            worst_lone_limb_penetration_mm=max(r['penetration_mm'] for r in continuity),
            worst_pinched_penetration_mm=max(r['pinched_mm'] for r in continuity)),
        runtime_seconds=round(time.perf_counter() - started, 2))
    Path(args.out).write_text(json.dumps(data, indent=2, default=str) + '\n', encoding='utf-8')
    print(json.dumps(dict(carry_summary=data['carry_summary']), indent=2))


if __name__ == '__main__':
    main()
