"""Paired physical carry/dribble diagnostics for Batch 4B."""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import replace
from pathlib import Path

import ball
import physics_clock
from movement import PhysicalPlayer, PlayerIntent
from physics_clock import trace_ground_duel


def run_case(mode, action, speed, angle_deg, attributes, seed=0, response="current",
             max_ticks=480, route_m=None, arrive=1.0):
    """Run one fixed physical start; only defender distance/action vary by mode."""
    del seed  # The physical integrator is deterministic; retained for paired records.
    pace, acceleration, agility, dribbling, defending = attributes
    angle = math.radians(angle_deg)
    direction = (math.cos(angle), math.sin(angle))
    origin = (50.0, 34.0)
    carrier = PhysicalPlayer.stationary(0, 0., origin[0] / 105, 0.)
    carrier = replace(carrier, state=(*origin, speed, 0.),
                      active=PlayerIntent((origin[0] + 12., origin[1]), 0., 0., 0.))
    target_distance = route_m if route_m is not None else 4.0 if action == "carry" else 8.0
    target = (origin[0] + target_distance * direction[0],
              origin[1] + target_distance * direction[1])
    gap = {"uncontested": 30.0, "contested": 2.0}[mode]
    defender_xy = (origin[0] + gap, origin[1])
    defender = PhysicalPlayer.stationary(1, 0., 1 - defender_xy[0] / 105, 0.)
    initial = ball.BallState((origin[0] + .28, origin[1] + .171,
                              ball.BALL_RADIUS), (speed, 0., 0.))
    top = 3 + 7 * pace / 99
    accel = 1 + 5 * acceleration / 99
    limits = dict(top=top, accel=accel, brake=accel * (1 + agility / 99),
                  turn_rate=None, side_speed=.5 * top, back_speed=.375 * top)
    surface = replace(ball.DEFAULT_SURFACE, sliding=True)
    contact_responses = []
    def run_trace():
        original = physics_clock.resolve_contact
        original_advance = physics_clock.advance_tick
        carrier_delay = 0. if response in ("immediate_carrier_touch",
                                             "immediate_active_touch") else (
            .15 + .25 * (1 - dribbling / 100))
        def resolved(state, event, mass_bound, *extra):
            original_event = event
            if response in ("active_dribble_touch", "immediate_active_touch") and event.get("action") == "dribble_touch":
                event = dict(event, action="ground_receive")
            if response == "initial_holder_control" and event.get("player") == "carrier" and event.get("action") is None:
                event = dict(event, action="ground_receive",
                             control_quality=dribbling / 100)
            outgoing = original(state, event, mass_bound, *extra)
            if len(contact_responses) < 12:
                contact_responses.append(dict(
                    action=original_event.get("action"), player=original_event.get("player"),
                    time_s=original_event.get("time"), zone=original_event.get("zone"),
                    normal=original_event.get("normal"),
                    incoming_velocity=state.velocity,
                    outgoing_velocity=outgoing.velocity))
            return outgoing
        def advanced(*args, **kwargs):
            state, players, events = original_advance(*args, **kwargs)
            if response == "legacy_passive_holder":
                events = [dict(event, action="passive_control")
                          if event.get("kind") == "player_contact"
                          and event.get("player") == "carrier"
                          and event.get("action") is None
                          and event.get("zone", "").endswith("_foot")
                          else event for event in events]
            if response == "preserve_holder_touch":
                events = [dict(event, action="ground_receive",
                               control_quality=dribbling / 100)
                          if event.get("kind") == "player_contact"
                          and event.get("player") == "carrier"
                          and event.get("action") is None
                          and event.get("zone", "").endswith("_foot")
                          else event for event in events]
            return state, players, events
        physics_clock.resolve_contact = resolved
        physics_clock.advance_tick = advanced
        try:
            return trace_ground_duel(
                initial, {"carrier": carrier, "defender": defender}, "carrier", "defender",
                target=target, technique="contain" if mode == "uncontested" else "standing",
                quality={"carrier": dribbling / 100, "defender": defending / 100},
                delays={"carrier": carrier_delay,
                        "defender": .15 + .25 * (1 - defending / 100)},
                limits=limits, max_ticks=max_ticks, mass_bound="mid_mass", surface=surface,
                stability={"carrier": (pace + agility) / 200,
                           "defender": (pace + defending) / 200}, controlled_start=True,
                arrive=arrive)
        finally:
            physics_clock.resolve_contact = original
            physics_clock.advance_tick = original_advance
    end, players, trace = run_trace()
    # A carry that reaches its target only counts if control then continues:
    # carry on for another second along the same route, still without any
    # help. Without this, "within 1 m of the target" is a knife-edge snapshot.
    kept_after = None
    if trace["controlled_by"] == "carrier" and math.dist(players["carrier"].position, target) < 1.0:
        onward = (target[0] + 4.0 * direction[0], target[1] + 4.0 * direction[1])
        _, _, follow = trace_ground_duel(
            end, players, "carrier", "defender", target=onward,
            technique="contain" if mode == "uncontested" else "standing",
            quality={"carrier": dribbling / 100, "defender": defending / 100},
            delays={"carrier": .15 + .25 * (1 - dribbling / 100),
                    "defender": .15 + .25 * (1 - defending / 100)},
            limits=limits, max_ticks=240, mass_bound="mid_mass", surface=surface,
            stability={"carrier": (pace + agility) / 200,
                       "defender": (pace + defending) / 200}, controlled_start=True)
        kept_after = follow["controlled_by"] == "carrier"
    touches = [event for event in trace["contacts"] if event.get("action") == "dribble_touch"]
    defences = [event for event in trace["contacts"]
                if event["player"] == "defender" and event.get("action") == "tackle_contact"]
    changes = list(trace["possession"])
    first_lost = next((event["time"] for event in changes
                       if event["player"] is None), None)
    final = trace["controlled_by"]
    return dict(mode=mode, action=action, response=response, start_speed_ms=speed,
                route_angle_deg=angle_deg, attributes=dict(pace=pace,
                acceleration=acceleration, agility=agility,
                dribbling=dribbling, defending=defending),
                defender_start_distance_m=gap, stop_time_s=end.elapsed,
                final_control=("carrier" if final == "carrier" else
                               "defender" if final == "defender" else "loose"),
                first_control_loss_s=first_lost,
                possession_changes=changes,
                deliberate_dribble_touches=len(touches),
                defender_tackle_contacts=len(defences),
                first_contacts=[dict(player=e["player"], action=e.get("action"),
                                     time_s=e["time"], position=e["position"])
                                for e in trace["contacts"][:12]],
                contact_responses=contact_responses,
                # Control without route progress is not carrying: success also
                # needs the carrier at the route target, with the ball.
                reached_target=(final == "carrier" and
                                math.dist(players["carrier"].position, target) < 1.0),
                kept_control_after_target=kept_after,
                carrier_target_distance_m=math.dist(players["carrier"].position, target),
                ball_carrier_distance_m=math.dist(end.position[:2], players["carrier"].position),
                ball_speed_relative_to_carrier_ms=math.dist(end.velocity[:2], players["carrier"].state[2:]),
                ball_progress_m=sum((b - o) * d for b, o, d in
                                    zip(end.position, origin, direction)),
                carrier_progress_m=sum((b - o) * d for b, o, d in
                                       zip(players["carrier"].position, origin, direction)),
                carrier_path_m=math.dist(origin, players["carrier"].position),
                carrier_end_state=players["carrier"].state,
                ball_end_position=end.position,
                ball_end_velocity=end.velocity,
                max_carrier_ball_separation_m=max(
                    (row[4] for row in trace["samples"]), default=0.),
                controlled_seconds=sum(row[0] for row in trace["samples"]
                                       if row[3] == "carrier"),
                physical_segment_count=len(trace["samples"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="benchmarks/results/benchmark_batch4b_validation.json")
    parser.add_argument("--quick", action="store_true",
                        help="focus the paired immediate-touch test on carry routes")
    args = parser.parse_args()
    attributes = {
        "lower": (55, 55, 55, 55, 55),
        "higher": (90, 90, 90, 90, 90),
    }
    profiles = {"higher": attributes["higher"]} if args.quick else attributes
    actions = ("carry",) if args.quick else ("carry", "dribble")
    responses = ("current", "legacy_passive_holder")
    runs = []
    for skill_name, player in profiles.items():
        for speed in (0., 3., 6.):
            for angle in (0., 90., 180.):
                for action in actions:
                    for mode in ("uncontested", "contested"):
                        for response in responses:
                            row = run_case(mode, action, speed, angle, player,
                                           response=response,
                                           max_ticks=240 if args.quick else 480)
                            row["skill_profile"] = skill_name
                            runs.append(row)
    summary = {}
    for mode in ("uncontested", "contested"):
        group = [r for r in runs if r["mode"] == mode]
        for response in responses:
            sample = [r for r in group if r["response"] == response]
            summary[f"{mode}_{response}"] = dict(
                trials=len(sample),
                outcomes={key: sum(r["final_control"] == key for r in sample)
                          for key in ("carrier", "defender", "loose")},
                mean_controlled_seconds=round(
                    sum(r["controlled_seconds"] for r in sample) / len(sample), 6),
                mean_carrier_path_m=round(
                    sum(r["carrier_path_m"] for r in sample) / len(sample), 6),
                mean_dribble_touches=round(
                    sum(r["deliberate_dribble_touches"] for r in sample) / len(sample), 6),
                trials_with_tackle_contact=sum(r["defender_tackle_contacts"] > 0 for r in sample))
        summary[mode] = dict(
            trials=len(group),
            outcomes={key: sum(r["final_control"] == key for r in group)
                      for key in ("carrier", "defender", "loose")},
            mean_controlled_seconds=round(
                sum(r["controlled_seconds"] for r in group) / len(group), 6),
            mean_carrier_path_m=round(
                sum(r["carrier_path_m"] for r in group) / len(group), 6),
            mean_dribble_touches=round(
                sum(r["deliberate_dribble_touches"] for r in group) / len(group), 6),
            trials_with_tackle_contact=sum(r["defender_tackle_contacts"] > 0 for r in group))
    data = dict(
        description="Paired deterministic trace_ground_duel scenarios bounded to 480 ticks (2s at 240Hz; 240 ticks with --quick); aligned active movement intent is preserved during the new target's reaction delay.",
        definitions={
            "uncontested": "defender starts 30m away, receives contain intent, and cannot reach the ball within the 2s (480-tick) trace horizon",
            "contested": "defender starts 2m away and receives standing-tackle intent",
            "carry": "4m route target; identical touch mechanics to dribble. The two differ only in target distance, i.e. in when the trace's early stop (controlling carrier within 1m of target) can fire; they are not independent scenarios",
            "dribble": "8m route target; identical touch mechanics to carry (see carry)",
            "final_control": "controller at the trace endpoint: 480 ticks (2s at 240Hz) unless a controlling carrier reaches within 1m of the target earlier; loose means no current controller, not necessarily a stopped ball or a turnover",
            "attributes": "lower and higher synthetic profiles set movement limits, reach quality, stability, and reaction delay; they are controlled scenarios, not population estimates"},
        summary=summary, runs=runs)
    Path(args.out).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
