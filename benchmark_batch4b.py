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


def sequence_trial(scenario, seed, turn):
    """Submit ground then pass intentions. Every touch and owner remains physical."""
    from unittest.mock import patch
    import duels
    from utils import clamp

    choose = duels.ground_intention
    requests = []
    def intentions(frame, carrier, team, defenders, marker, space, pass_target, dribbling, directness, running, touch_xy):
        if not requests:
            intent = choose(frame, carrier, team, defenders, marker, space, None, dribbling, directness, running, touch_xy)
        elif turn and len(requests)==1:
            x,y = frame.players[carrier].position
            intent = ("dribble" if space<2+dribbling/25 else "carry",
                      (x,clamp(y+(5 if y<34 else -5),.2,67.8)),marker)
        else:
            intent = None
        requests.append(intent[0] if intent else "pass")
        return intent
    with patch.object(duels,"ground_intention",intentions):
        row = run(scenario,seed,True,4)
    row["requested_open_play_actions"] = requests
    return row


def speed_trials():
    """Matched-speed stationary and running starts, one active tackler plus cover."""
    import math
    from dataclasses import replace
    import ball
    from movement import PhysicalPlayer
    from physics_clock import trace_ground_duel

    limits = dict(top=8., accel=4., brake=6., turn_rate=None, side_speed=4., back_speed=3.)
    for speed in (0., 3., 6.):
        for gap in (1., 8.):
            players = {k: PhysicalPlayer.stationary(t, 0., depth, 0.) for k,t,depth in
                       (("carrier",0,50/105), ("marker",1,1-(50+gap)/105), ("cover",1,1-55/105))}
            players["carrier"] = replace(players["carrier"], state=(50.,34.,speed,0.))
            start = ball.BallState((50.28,34.171,ball.BALL_RADIUS),(speed,0.,0.))
            end, after, trace = trace_ground_duel(start,players,"carrier","marker",target=(56.,36.),
                technique="standing", quality={"carrier":.8,"marker":.8},
                delays={"carrier":.15,"marker":.2}, limits=limits, controlled_start=True,
                max_ticks=480, mass_bound="mid_mass", surface=replace(ball.DEFAULT_SURFACE,sliding=True))
            controlled = [s for s in trace["samples"] if s[3]=="carrier"]
            # Each physical segment has one integrated displacement and endpoint speed.
            yield dict(start_speed_ms=speed,marker_gap_m=gap,elapsed=end.elapsed,
                terminal=trace["terminal"],owner=trace["controlled_by"],
                changes=trace["possession"],touches=[(e["time"],e["player"],e.get("action"))
                                                     for e in trace["contacts"]],
                controlled_seconds=sum(s[0] for s in controlled),controlled_path_m=sum(s[1] for s in controlled),
                controlled_speed_distance_bins_m=[sum(s[1] for s in controlled if lo<=3.6*s[2]<hi)
                    for lo,hi in ((0,11),(11,14),(14,19),(19,math.inf))],
                max_segment_displacement_excess_m=max((s[1]-limits["top"]*s[0] for s in trace["samples"]),default=0.),
                final_player=after["carrier"].state,final_ball=end.position)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", action="append")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--limit", type=int, default=4)
    parser.add_argument("--dribbling", type=int)
    parser.add_argument("--mixed-only", action="store_true")
    parser.add_argument("--speed-trials", action="store_true")
    parser.add_argument("--sequence-trials", action="store_true")
    args = parser.parse_args()
    if args.sequence_trials:
        for scenario, seed, turn in (("kickoff",0,False),("kickoff",1,False),("deep_build_up",0,True)):
            print(json.dumps(sequence_trial(scenario,seed,turn)),flush=True)
        parser.exit()
    if args.speed_trials:
        for row in speed_trials():
            print(json.dumps(row), flush=True)
        parser.exit()
    for scenario in args.scenario or ("deep_build_up", "midfield_possession", "high_press", "attacking_third"):
        for mixed in ((True,) if args.mixed_only else (False, True)):
            row = run(scenario, args.seed, mixed, args.limit, args.dribbling)
            if args.dribbling is not None:
                row["dribbling_rating"] = args.dribbling
            print(json.dumps(row), flush=True)
