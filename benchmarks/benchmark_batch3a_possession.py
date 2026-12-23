"""Paired diagnostic for the pre-pass physical possession phase."""

import argparse
import json
import math
import random
import time
from collections import Counter
from pathlib import Path

import engine
import passing


def direction(origin, target, team, home):
    dx = (1 if team == home else -1) * (target[0] - origin[0])
    return "forward" if dx > 2 else "backward" if dx < -2 else "sideways"


def run(scenario, seed, phase):
    fixture = 0 if scenario == "high_press" else 1
    home, away = engine.fixtures()[0][fixture]
    telemetry = []
    original = passing.physical_pass_options

    def traced(origin, players, carrier, options, defenders, kicker_target,
               clock, limits, cue, surface):
        targets, clear, margins = original(
            origin, players, carrier, options, defenders, kicker_target,
            clock, limits, cue, surface)
        viable = clear or options
        safe = [key for key in viable if margins.get(key, -math.inf) > 0]
        fallback = not safe
        if fallback:
            best = max((margins.get(key, -math.inf) for key in viable),
                       default=-math.inf)
            safe = [key for key in viable
                    if margins.get(key, -math.inf) >= best - 1.]
        team = home if carrier.startswith(home + "/") else away
        telemetry.append(dict(
            carrier=carrier,
            team=team,
            options=list(options),
            clear=list(clear),
            viable=list(viable),
            safe=list(safe),
            fallback=fallback,
            targets={key: list(value) for key, value in targets.items()},
            margins={key: round(value, 3) for key, value in margins.items()},
            pre_direction=dict(Counter(
                direction(origin, target, team, home)
                for target in targets.values())),
            post_clear_direction=dict(Counter(
                direction(origin, targets[key], team, home) for key in clear)),
            post_lane_direction=dict(Counter(
                direction(origin, targets[key], team, home) for key in safe)),
            positions={key: list(player.position)
                       for key, player in players.items()},
            states={key: list(player.state) for key, player in players.items()},
            active_targets={key: list(player.active.target) if player.active else None
                            for key, player in players.items()},
            pending_targets={key: list(player.pending.target) if player.pending else None
                             for key, player in players.items()},
            defenders=list(defenders),
            carrier_position=list(players[carrier].position),
            clock=clock))
        return targets, clear, margins

    passing.physical_pass_options = traced
    start = time.perf_counter()
    try:
        result = engine.match(
            engine.new(), home, away, random.Random(seed),
            physical_pass_limit=4,
            physical_possession_phase=phase,
            physical_scenario=scenario)
    finally:
        passing.physical_pass_options = original

    actions = []
    previous_end = None
    for event in result["actions"]:
        actions.append(dict(
            completed=event["completed"],
            direction=event["direction"],
            intended_distance=event["intended_distance"],
            nearest_defender_m=event["passer_nearest_defender"],
            start_clock=event["start_clock"],
            physical_clock=event["physical_clock"],
            prior_end=previous_end,
            intended_receiver=event["intended_receiver"],
            actual_holder=event["actual_holder"]))
        previous_end = event["physical_clock"]
    for event, action in zip(telemetry, actions):
        event["selected_receiver"] = action["intended_receiver"]
        event["selected_direction"] = action["direction"]
    return dict(
        scenario=scenario, fixture=fixture, seed=seed, phase=phase,
        runtime_seconds=round(time.perf_counter() - start, 4),
        stop=result["stop_reason"], restart_setups=result.get("restart_setups",[]),
        actions=actions, telemetry=telemetry)


def summarize(runs):
    scenarios = sorted({run["scenario"] for run in runs})
    summary = {}
    band_names = ("0-2m", "2-4m", "4-6m", "6m+")
    for scenario in scenarios:
        summary[scenario] = {}
        baseline_by_seed = {
            run["seed"]: run for run in runs
            if run["scenario"] == scenario and not run["phase"]}
        for phase in (False, True):
            group = [run for run in runs
                     if run["scenario"] == scenario and run["phase"] == phase]
            actions = [action for run in group for action in run["actions"]]
            telemetry = [sample for run in group for sample in run["telemetry"]]
            pressure = [action["nearest_defender_m"] for action in actions]
            bands = Counter(
                "0-2m" if distance < 2 else
                "2-4m" if distance < 4 else
                "4-6m" if distance < 6 else "6m+"
                for distance in pressure)
            candidate_direction = {
                stage: Counter()
                for stage in ("pre", "release_clear", "lane_shortlist")}
            selected_directions = Counter()
            spacing = []
            radial_closing = []
            defender_gaps = []
            for sample in telemetry:
                for stage, field in (
                    ("pre", "pre_direction"),
                    ("release_clear", "post_clear_direction"),
                    ("lane_shortlist", "post_lane_direction")):
                    candidate_direction[stage].update(sample.get(field, {}))
                selected_directions[sample.get("selected_direction", "unknown")] += 1
                own = [sample["positions"][key]
                       for key in sample["positions"]
                       if key.startswith(sample["team"] + "/")]
                for index, position in enumerate(own):
                    other = [point for other_index, point in enumerate(own)
                             if other_index != index]
                    if other:
                        spacing.append(min(math.dist(position, point)
                                           for point in other))
                carrier = sample["carrier"]
                carrier_x, carrier_y = sample["carrier_position"]
                carrier_vx, carrier_vy = sample["states"][carrier][2:4]
                for key in sample["defenders"]:
                    x, y = sample["positions"][key]
                    dx, dy = carrier_x - x, carrier_y - y
                    distance = math.hypot(dx, dy)
                    defender_gaps.append(distance)
                    if distance:
                        vx = sample["states"][key][2] - carrier_vx
                        vy = sample["states"][key][3] - carrier_vy
                        # Positive means defender and carrier are converging.
                        radial_closing.append((vx * dx + vy * dy) / distance)

            if phase:
                durations = []
                added_holds = 0.
                for run in group:
                    actions_for_run = run["actions"]
                    baseline = baseline_by_seed[run["seed"]]
                    if actions_for_run and baseline["actions"]:
                        common_start = baseline["actions"][0]["start_clock"]
                        durations.append(
                            actions_for_run[-1]["physical_clock"] - common_start)
                        added_holds += actions_for_run[0]["start_clock"] - common_start
                        for prior, current in zip(actions_for_run,
                                                  actions_for_run[1:]):
                            added_holds += current["start_clock"] - prior["physical_clock"]
            else:
                durations = [run["actions"][-1]["physical_clock"] -
                             run["actions"][0]["start_clock"]
                             for run in group if run["actions"]]
                added_holds = 0.

            completions = sum(action["completed"] for action in actions)
            denominator = max(1, len(actions))
            summary[scenario]["phase" if phase else "baseline"] = dict(
                matches=len(group),
                attempts=len(actions),
                completed=completions,
                completion_pct=round(100 * completions / denominator, 2),
                pressure_bands={name: dict(
                    attempts=bands[name],
                    share_pct=round(100 * bands[name] / denominator, 2),
                    completed=sum(
                        action["completed"] for action in actions
                        if ("0-2m" if action["nearest_defender_m"] < 2 else
                            "2-4m" if action["nearest_defender_m"] < 4 else
                            "4-6m" if action["nearest_defender_m"] < 6 else
                            "6m+") == name),
                    completion_pct=round(
                        100 * sum(action["completed"] for action in actions
                                  if ("0-2m" if action["nearest_defender_m"] < 2 else
                                      "2-4m" if action["nearest_defender_m"] < 4 else
                                      "4-6m" if action["nearest_defender_m"] < 6 else
                                      "6m+") == name) /
                        max(1, bands[name]), 2))
                    for name in band_names},
                mean_nearest_defender_m=round(
                    sum(pressure) / denominator, 2),
                directions=dict(selected_directions),
                mean_pass_distance_m=round(sum(
                    action["intended_distance"] for action in actions) / denominator, 2),
                mean_teammate_nearest_spacing_m=round(
                    sum(spacing) / max(1, len(spacing)), 2),
                decision_snapshots=len(telemetry),
                defender_snapshots=len(defender_gaps),
                mean_defender_distance_at_decision_m=round(
                    sum(defender_gaps) / max(1, len(defender_gaps)), 2),
                defender_snapshots_under4=sum(gap < 4 for gap in defender_gaps),
                mean_radial_closing_speed_m_s=round(
                    sum(radial_closing) / max(1, len(radial_closing)), 2),
                defender_snapshots_closing=sum(speed > .05 for speed in radial_closing),
                candidate_options_by_direction={
                    stage: dict(counts) for stage, counts in candidate_direction.items()},
                runtime_seconds=round(sum(run["runtime_seconds"] for run in group), 3),
                mean_possession_duration_seconds=round(
                    sum(durations) / max(1, len(durations)), 3),
                added_hold_seconds=round(added_holds, 3),
                stops=dict(Counter(run["stop"] for run in group)))
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="benchmarks/results/benchmark_batch3a_possession.json")
    args = parser.parse_args()
    scenarios = ("deep_build_up", "midfield_possession", "high_press",
                 "attacking_third")
    runs = [run(scenario, seed, phase)
            for scenario in scenarios for seed in (0, 1, 2)
            for phase in (False, True)]
    data = dict(
        scenarios=scenarios,
        seeds=[0, 1, 2],
        source_references=[
            "BATCH_2B_SAMPLING_AUDIT.md",
            "BATCH_2B_CONTROLLED_RESULTS.md",
            "PHYSICS_AUTHORITY_AUDIT.md",
            "BENCHMARK_COMPARE_360_RESULTS.md",
            "STATS_BOMB_360_PASS_BASELINE.csv",
            "STATS_BOMB_360_PASS_SOURCE.json"],
        scenario_definitions={
            "deep_build_up": "controlled open-play start at x=15m",
            "midfield_possession": "controlled open-play start at x=52.5m; fixture 1 has Peppa Pig defending with committed press tactic 0.30",
            "attacking_third": "controlled open-play start at x=82m",
            "high_press": "midfield controlled open-play start; fixture 0 has Titans defending with committed press tactic 0.70; no defender positions are force-set"},
        assumptions={
            "hold_window_seconds": 1.0,
            "carrier_control_radius_m": 1.2,
            "reach_radius_m": 1.25,
            "pressing_slots": "ceil(team tactical press intensity * 3), clipped 1-3; only defenders predicted reachable within the one-second window; active tactical instruction player is prioritised if reachable",
            "support_slots": "three assigned teammate targets: 6m behind, 6m ahead-left, 6m ahead-right; remaining attackers/cover defenders move to physical shape targets",
            "limits": "per-player step_player formulas; inherited speed retained as a temporary top-speed floor to avoid deleting momentum"},
        measurement_definitions={
            "pressure": "minimum defender-to-carrier distance recorded by the physical pass event, grouped into half-open [0,2), [2,4), [4,6), [6,infinity) metre bands",
            "defender_closing_speed": "at each pass decision, relative defender velocity projected toward the carrier; positive is closing; one snapshot per outfield defender",
            "team_spacing": "mean over players and pass-decision snapshots of each player's distance to the nearest teammate",
            "candidate_options": "candidate counts summed over decisions; before clearance, after release clearance, and after the lane shortlist",
            "possession_duration": "elapsed physical time from the paired baseline's first pass start to each run's final pass end; this includes the initial one-second candidate hold"},
        summary=summarize(runs),
        runs=runs)
    Path(args.out).write_text(json.dumps(data, indent=2) + "\n",
                              encoding="utf-8")
    print(json.dumps(data["summary"], indent=2))


if __name__ == "__main__":
    main()
