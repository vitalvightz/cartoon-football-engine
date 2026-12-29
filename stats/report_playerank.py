"""Opt-in, partial V7c contributions from observed match events."""
import json
from collections import Counter
from pathlib import Path

from stats.playerank import MODELS
from stats.playerank_xg import shot_xg
from stats.xt import _value

_GRID = json.loads(Path(__file__).with_name("playerank_xt_grid.json").read_text())
_ROLES = {p: r for r, positions in (
    ("Goalkeeper", ("GK",)), ("Defender", ("CB", "LB", "RB", "LWB", "RWB")),
    ("Midfielder", ("CM", "DM", "AM", "LM", "RM")),
    ("Forward", ("ST", "CF", "LW", "RW"))) for p in positions}


def playerank_report(report, model="V7c"):
    """Partial contributions, not full model scores or calibrated ratings."""
    if model not in MODELS:
        raise ValueError("Unknown rating model")
    weights = MODELS[model]
    features = {k: Counter() for k in report["stats"]}
    audit = Counter()

    def actor(event):
        team = event.get("team")
        if team not in (report["home"], report["away"]):
            return None
        p = event.get("player_id") or event.get("player")
        key = p if p in features else f"{team}/{p}"
        return key if key in features and key.startswith(team + "/") else None

    shots = report.get("shot_events", ())
    shot_values = {}
    for i, e in enumerate(shots):
        k = actor(e)
        if k is None:
            audit["shot_unknown_player"] += 1
            continue
        features[k]["Shot attempt"] += 1
        role = _ROLES.get(e.get("position") or report.get("player_positions", {}).get(k))
        if role:
            features[k][role + "|Shot attempt"] += 1
        else:
            audit["shot_unknown_role"] += 1
        kind = {"open_play": "Shot", "penalty": "Penalty",
                "direct_free_kick": "Free kick shot", "corner": "Shot", "indirect_free_kick": "Shot"}.get(e.get("type"))
        try:
            if kind is None or e.get("body_part") not in ("head", "foot"):
                raise ValueError("Unknown shot classification")
            x, y = e["shot_xy"]
            if e["team"] == report["away"]:
                x, y = 105-x, 68-y
            shot_values[i] = float(e["xg"]) if model != "V7c" else shot_xg(x, y, e["body_part"] == "head", kind)
            features[k]["xG"] += shot_values[i]
            audit["shot_xg_scored"] += 1
        except (KeyError, TypeError, ValueError):
            audit["shot_xg_missing"] += 1

    def add(k, action, position=None):
        if k not in features:
            audit["unknown_player"] += 1
            return
        features[k][action] += 1
        role = _ROLES.get(position or report.get("player_positions", {}).get(k))
        if role:
            features[k][role + "|" + action] += 1

    # Conservative Wyscout equivalents; direction alone does not identify height.
    subtypes = {"short": "Simple pass", "backheel": "Simple pass",
                "forward": "Simple pass", "backward": "Simple pass",
                "layoff": "Simple pass", "chipped": "High pass",
                "lofted_cross": "Cross", "whipped_cross": "Cross",
                "driven_cross": "Cross", "cutback_cross": "Cross",
                "ground_cross": "Cross", "early_cross": "Cross",
                "through_ball": "Smart pass", "head_pass": "Head pass",
                "hand_pass": "Hand pass", "launch": "Launch"}
    # Leave-one-competition-out Wyscout calibration; rare/unmapped types use .04.
    key_thresholds = {"Simple pass": .07, "Smart pass": .02, "Cross": .03,
                      "High pass": .03, "Head pass": .04, "Launch": .03}
    key_shots = set()
    for e in report.get("pass_events", ()):
        k = actor(e)
        technique = e.get("technique")
        stage = e.get("stage")
        explicit = e.get("wyscout_event_name")
        open_pass = not e.get("restart_type") and technique != "throw_in" and (explicit == "Pass" or (explicit is None and
                    stage in ("build_up", "cross", "progression", "chance_creation") and technique != "throw_in"))
        pass_delivery = open_pass or e.get("restart_type") == "kick_off"
        subtype = (e.get("wyscout_pass_subtype") or subtypes.get(technique)) if pass_delivery else None
        if pass_delivery and technique == "switch":
            height = e.get("delivery_height")
            subtype = "High pass" if height == "high" else "Simple pass" if height == "ground" else None
            if height is None:
                audit["switch_height_unknown"] += 1
        restart = {"goal_kick": "Goal kick", "corner": "Corner",
                   "free_kick": "Free Kick", "indirect_free_kick": "Free Kick", "throw_in": "Throw in"}.get(e.get("restart_type"))
        if restart == "Free Kick" and subtype is None and subtypes.get(technique) == "Cross":
            restart = "Free kick cross"
        if (restart or technique == "throw_in") and k:
            add(k, restart or "Throw in", e.get("position"))
            audit["restart_delivery_mapped_" + (restart or "Throw in")] += 1
            audit["pass_subtype_mapped"] += 1
        elif subtype and k and isinstance(e.get("completed"), bool):
            add(k, subtype + (" accurate" if e["completed"] else " inaccurate"), e.get("position"))
            audit["pass_subtype_mapped"] += 1
        else:
            audit["pass_subtype_unmapped"] += 1
        if not e.get("completed"):
            continue
        i = e.get("shot_index")
        if open_pass and k and type(i) is int and 0 <= i < len(shots) and i not in key_shots:
            shot = shots[i]
            recipient_matches = (e["recipient_id"] == shot["player_id"]
                                 if e.get("recipient_id") and shot.get("player_id")
                                 else shot.get("player") == e.get("recipient"))
            if (shot.get("team") == e.get("team") and recipient_matches
                    and actor(shot) not in (None, k) and shot.get("origin") == "delivery"
                    and shot.get("outcome") in ("saved", "blocked", "wide", "over", "woodwork", "mishit", "goal_line_block")
                    and not e.get("goal_assist") and shot_values.get(i, 0) >= key_thresholds.get(subtype, .04)):
                add(k, "Key pass", e.get("position"))
                key_shots.add(i)
                audit["key_pass_mapped"] += 1
        if not open_pass:
            audit["pass_xt_unverified_class"] += 1
            continue
        try:
            if k is None:
                raise ValueError("Unknown player")
            away = e["team"] == report["away"]
            features[k]["xT"] += _value(_GRID, e["end_xy"], away) - _value(_GRID, e["start_xy"], away)
            audit["pass_xt_scored"] += 1
        except (KeyError, TypeError, ValueError):
            audit["pass_xt_missing"] += 1

    for e in report.get("aerial_events", ()):
        if e.get("winner") in features and e.get("loser") in features:
            add(e["winner"], "Air duel won", e.get("positions", {}).get(e["winner"]))
            add(e["loser"], "Air duel lost", e.get("positions", {}).get(e["loser"]))
            audit["aerial_mapped"] += 1
        else:
            audit["aerial_unmapped"] += 1
    # Future mechanics may emit explicit, paired loose-ball duel outcomes.
    for e in report.get("loose_ball_duel_events", ()):
        a, b = e.get("player"), e.get("opponent")
        outcome = e.get("outcome")
        if a in features and b in features and a != b and a.split("/")[0] != b.split("/")[0] and outcome in ("won", "lost", "neutral"):
            add(a, "Ground loose ball duel " + outcome, e.get("positions", {}).get(a))
            add(b, "Ground loose ball duel " + {"won": "lost", "lost": "won", "neutral": "neutral"}[outcome], e.get("positions", {}).get(b))
            audit["loose_ball_duel_mapped"] += 1
        else:
            audit["loose_ball_duel_unmapped"] += 1
    for e in report.get("defensive_events", ()):
        if e.get("technique") == "interceptions" and e.get("player") in features:
            add(e["player"], "Interception", e.get("position"))
            audit["defensive_mapped"] += 1
        else:
            audit["defensive_unmapped"] += 1

    # The tackle feed already includes dribble contests; count each duel once.
    for e in report.get("tackle_events", ()):
        k, d = e.get("attacker"), e.get("defender")
        recovery = e.get("recovery_player")
        outcome = ("won" if recovery == k else "lost" if recovery == d else "neutral") if recovery in features else None
        if e.get("outcome") == "missed":
            outcome = "won"
        if outcome and k in features and d in features:
            add(k, "Ground attacking duel " + outcome, e.get("positions", {}).get(k))
            add(d, "Ground defending duel " + ({"won": "lost", "lost": "won", "neutral": "neutral"}[outcome]), e.get("positions", {}).get(d))
            audit["tackle_mapped"] += 1
            audit["tackle_attacker_" + outcome] += 1
        else:
            audit["tackle_unmapped"] += 1
            audit["tackle_unmapped_" + str(e.get("outcome", "unknown"))] += 1
    audit["dribble_events_not_counted_twice"] = len(report.get("dribble_events", ()))

    for e in shots:
        if e.get("outcome") == "saved":
            k = e.get("save_player_id")
            if k in features and not k.startswith(e["team"] + "/"):
                add(k, "Successful save attempt", "GK")
                audit["save_mapped"] += 1
            else:
                audit["save_unmapped"] += 1

    events = report.get("events", ())
    for i, e in enumerate(events):
        if len(e) < 4:
            continue
        action = {"foul": "Foul", "yellow": "Yellow card"}.get(e[1])
        if e[1] == "red":
            action = "Second yellow" if len(e) > 4 and e[4].startswith("second yellow:") else "Red card"
        if e[1] == "yellow" and len(e) > 4 and i + 1 < len(events):
            # Discipline emits the associated dismissal immediately after the second caution.
            dismissal = events[i + 1]
            if (len(dismissal) > 4 and dismissal[0] == e[0] and dismissal[1] == "red"
                    and dismissal[2:4] == e[2:4] and dismissal[4] == "second yellow: " + e[4]):
                continue
        if action:
            add(actor(dict(team=e[2], player=e[3])), action)
            audit["discipline_mapped"] += 1

    for e in report.get("restart_events", ()):
        audit["restart_record_" + str(e.get("type", "unknown"))] += 1
    if model != "V7c":
        for k, stats in report["stats"].items():
            features[k]["Goal"] = stats.get("goals", 0)
            features[k]["Assist"] = stats.get("assists", 0)
        for i, value in shot_values.items():
            if shots[i].get("outcome") in ("goal", "saved", "blocked", "wide", "over", "woodwork", "mishit", "goal_line_block"):
                features[actor(shots[i])]["Finishing xG"] += value
    if model == "V8.1":
        scored = Counter(e.get("team") for e in shots if e.get("outcome") == "goal")
        for k, stats in report["stats"].items():
            features[k]["xG faced"] = stats.get("xg_faced", 0)
            # Own goals aren't the keeper's: no more than the other side scored from shots.
            other = report["away" if k.startswith(report["home"] + "/") else "home"]
            features[k]["Goal conceded"] = min(stats.get("goals_conceded", 0), scored[other])
    return dict(model=model, partial=True, audit=dict(audit),
                players={k: dict(features={f: v for f, v in row.items() if f in weights},
                                 contribution=sum(weights[f] * v for f, v in row.items() if f in weights) if any(row.values()) else None,
                                 existing_rating=report.get("ratings", {}).get(k))
                         for k, row in features.items()})
