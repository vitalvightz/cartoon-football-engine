"""Train independent xG on locally downloaded StatsBomb open-data event JSON.

Usage:
    python -m stats.train_statsbomb_xg /path/to/open-data/data/events model.pkl

Matches are separated in the held-out evaluation. Penalties and shoot-outs are
excluded from model training, as their nearly fixed xG needs separate treatment.
"""
import json
import math
import sys
from pathlib import Path

from .xg import features, train


def rows(events_dir):
    for path in sorted(Path(events_dir).glob("*.json")):
        with path.open(encoding="utf-8") as file:
            events = json.load(file)
        for event in events:
            if event.get("type", {}).get("name") != "Shot" or event.get("period") == 5:
                continue
            shot = event["shot"]
            if shot.get("type", {}).get("name") == "Penalty":
                continue
            x, y = event["location"][:2]
            # StatsBomb locations run 0..120 by 0..80; use 105x68 metric geometry.
            x, y = x*105/120, y*68/80
            defenders = [{"x": p["location"][0]*105/120,
                          "y": p["location"][1]*68/80,
                          "keeper": p.get("position", {}).get("name") == "Goalkeeper"}
                         for p in shot.get("freeze_frame", []) if not p.get("teammate")]
            situation = {"x": x, "y": y,
                         "header": shot.get("body_part", {}).get("name") == "Head",
                         "free_kick": shot.get("type", {}).get("name") == "Free Kick"}
            yield path.stem, features(situation, defenders), int(shot["outcome"]["name"] == "Goal")


if __name__ == "__main__":
    print(train(rows(sys.argv[1]), sys.argv[2]))
