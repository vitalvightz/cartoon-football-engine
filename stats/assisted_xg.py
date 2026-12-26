"""Post-match xG assisted, using explicit pass-to-shot links only."""
from collections import defaultdict
from math import isfinite


def assisted_xg(report, predictions):
    shots = report["shot_events"]
    values = {}
    for p in predictions:
        order, value = p["action_order"], p["xg"]
        if order in values or not isfinite(value) or not 0 <= value <= 1:
            raise ValueError("Invalid or duplicate shot prediction")
        values[order] = value
    players = defaultdict(float)
    teams = {report["home"]: 0.0, report["away"]: 0.0}
    credited, skipped, seen = [], [], set()
    for p in report["pass_events"]:
        if "shot_index" not in p:
            continue
        i = p["shot_index"]
        if (not isinstance(i, int) or not 0 <= i < len(shots)
                or i in seen):
            raise ValueError("Invalid or duplicate pass-to-shot link")
        seen.add(i)
        s = shots[i]
        if (not p.get("completed") or p.get("team") != s.get("team")
                or p.get("recipient") != s.get("player")
                or not p.get("player_id") or p.get("player") == s.get("player")
                or p.get("action_order", float("inf")) >= s.get("action_order", -1)
                or s.get("type") in ("penalty", "direct_free_kick")):
            skipped.append(i)
            continue
        order = s["action_order"]
        if order not in values:
            skipped.append(i)
            continue
        value = values[order]
        players[p["player_id"]] += value
        teams[p["team"]] += value
        credited.append(dict(pass_order=p["action_order"], shot_order=order,
                             player_id=p["player_id"], xg_assisted=value))
    return dict(players=dict(players), teams=teams, credited=credited, skipped=skipped)
