"""Frozen V7c scoring for already encoded training-compatible features."""
import json
from pathlib import Path
from math import isfinite

_MODEL = json.loads(Path(__file__).with_name("playerank_v7c.json").read_text())
WEIGHTS = _MODEL["weights"]

_V8 = json.loads(Path(__file__).with_name("playerank_v8.json").read_text())["weights"]
_ROLES = ("Goalkeeper", "Defender", "Midfielder", "Forward")
# V8.1 is V8 with three changes (docs/PLAYER_RATING_VALIDATION.md). Any further change needs a new
# name and real matches nobody has tuned on.
#  - a chance is worth something even when missed: V8 takes back .25 of the .15 it gives for it
#  - an interception counts a quarter as much: it mostly shows how a team plays
#  - a keeper is judged on goals prevented, not on how many shots his team lets him face
MODELS = {"V7c": WEIGHTS, "V8": _V8,
          "V8.1": {**_V8, **{f"{role}|Interception": 0. for role in _ROLES}, "Interception": .005,
                   "Finishing xG": -.05, "Successful save attempt": 0., "Goalkeeper|Successful save attempt": 0.,
                   "xG faced": .15, "Goal conceded": -.15}}


def contribution(features):
    """Raw additive contribution, not a calibrated individual match rating."""
    if set(features) - WEIGHTS.keys():
        raise ValueError("Unknown V7c feature")
    if not all(isfinite(v) for v in features.values()):
        raise ValueError("Non-finite V7c feature")
    return sum(WEIGHTS[k] * v for k, v in features.items())


def event_features(event, role, xg, grid):
    """Encode an original Wyscout event using the frozen training definitions.

    xg is the original shot-ID prediction mapping; grid uses attacking-relative
    percentage coordinates. Unsupported features are dropped as in DictVectorizer.
    """
    tags = {t["id"] for t in event["tags"]}
    kind, sub = event["eventName"], event["subEventName"]
    actions = []
    if kind == "Pass":
        if 1801 in tags or 1802 in tags:
            actions.append(sub + (" accurate" if 1801 in tags else " inaccurate"))
        if 302 in tags:
            actions.append("Key pass")
    elif kind == "Duel":
        actions.append(sub + (" won" if 703 in tags else " lost" if 701 in tags else " neutral"))
    elif kind == "Shot" or sub in ("Penalty", "Free kick shot"):
        actions.append("Shot attempt")
    elif kind == "Foul":
        actions.append("Foul")
        actions.extend(label for tag, label in ((1702, "Yellow card"), (1701, "Red card"),
                                               (1703, "Second yellow")) if tag in tags)
    elif kind == "Free Kick":
        actions.append(sub)
    if sub == "Save attempt" and 1801 in tags and 101 not in tags:
        actions.append("Successful save attempt")
    if 1401 in tags:
        actions.append("Interception")
    if 1501 in tags:
        actions.append("Clearance")
    from collections import Counter
    features = Counter(actions)
    features.update(role + "|" + action for action in actions)
    if "Shot attempt" in actions:
        features["xG"] = xg[str(event["id"])]
    if kind == "Pass" and 1801 in tags and len(event["positions"]) >= 2:
        a, b = event["positions"][:2]
        def value(p):
            return grid[min(7, int(p["y"] * 8 / 100))][min(11, int(p["x"] * 12 / 100))]
        features["xT"] = value(b) - value(a)
    return {k: v for k, v in features.items() if k in WEIGHTS}


def team_score(features):
    """Original team decision margin, not a probability."""
    return _MODEL["intercept"] + contribution(features)
