"""Record paired, bounded action chains. Times include policy and physics."""
import json
import random
import time

import engine


def run(scenario, seed, mixed):
    teams = engine.fixtures()[0][int(scenario != "high_press")]
    start = time.perf_counter()
    result = engine.match(engine.new(), *teams, random.Random(seed),
                          physical_mixed_actions=mixed, physical_pass_limit=4,
                          physical_scenario=scenario)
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
    for scenario in ("deep_build_up", "midfield_possession", "high_press", "attacking_third"):
        for mixed in (False, True):
            print(json.dumps(run(scenario, 0, mixed)), flush=True)
