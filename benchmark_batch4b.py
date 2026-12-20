"""Record paired, bounded action chains. Times include policy and physics."""
import argparse
import json
import random
import time

import engine


def run(scenario, seed, mixed, limit=4, dribbling=None):
    teams = engine.fixtures()[0][int(scenario != "high_press")]
    start = time.perf_counter()
    state = engine.new()
    if dribbling is not None:
        for player in state["players"].values():
            player["dribbling"] = dribbling
    result = engine.match(state, *teams, random.Random(seed),
                          physical_mixed_actions=mixed, physical_pass_limit=limit,
                          physical_scenario=None if scenario == "kickoff" else scenario)
    rows = []
    for event in result["actions"]:
        fields = ("action", "carrier", "role", "actual_holder", "start_clock", "physical_clock",
                  "physical_start", "physical_end", "attacker_start", "attacker_end",
                  "nearest_defender", "directness", "opponent_press", "defender_start", "defender_end", "passer_nearest_defender", "defender")
        row = {k: event[k] for k in fields if k in event}
        row.setdefault("action", "pass")
        row["contacts"] = [(t["player"], t.get("action"), t["time"]) for t in event["touches"]]
        if "segments" in event:
            samples = event["segments"]
            row["duel_path_m"] = sum(segment[1] for segment in samples)
            row["controlled_seconds"] = sum(dt for dt, _, _, owner, _, _ in samples if owner == row["carrier"])
            row["speed_distance_bins_m"] = [
                sum(ds for _, ds, speed, *_ in samples if lo <= speed*3.6 < hi)
                for lo, hi in ((0,11), (11,14), (14,19), (19,float("inf")))]
            for index, name in ((2, "speed_ms"), (4, "attacker_ball_m"), (5, "defender_ball_m")):
                values = sorted(s[index] for s in samples)
                row[name] = [values[int(q*(len(values)-1))] for q in (0,.25,.5,.75,1)] if values else []
            row["control_changes"] = event["possession"]
        rows.append(row)
    return dict(scenario=scenario, seed=seed, mixed=mixed, stop=result["stop_reason"],
                seconds=time.perf_counter()-start, actions=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", action="append")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--limit", type=int, default=4)
    parser.add_argument("--dribbling", type=int)
    parser.add_argument("--mixed-only", action="store_true")
    args = parser.parse_args()
    for scenario in args.scenario or ("deep_build_up", "midfield_possession", "high_press", "attacking_third"):
        for mixed in ((True,) if args.mixed_only else (False, True)):
            row = run(scenario, args.seed, mixed, args.limit, args.dribbling)
            if args.dribbling is not None:
                row["dribbling_rating"] = args.dribbling
            print(json.dumps(row), flush=True)
