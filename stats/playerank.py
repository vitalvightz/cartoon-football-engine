"""Frozen V7c scoring for already encoded training-compatible features."""
import json
from pathlib import Path
from math import isfinite

_MODEL = json.loads(Path(__file__).with_name("playerank_v7c.json").read_text())
WEIGHTS = _MODEL["weights"]


def contribution(features):
    """Raw additive contribution, not a calibrated individual match rating."""
    if set(features) - WEIGHTS.keys():
        raise ValueError("Unknown V7c feature")
    if not all(isfinite(v) for v in features.values()):
        raise ValueError("Non-finite V7c feature")
    return sum(WEIGHTS[k] * v for k, v in features.items())
