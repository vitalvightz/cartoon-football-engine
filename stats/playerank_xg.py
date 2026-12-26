"""Original V7c shot features; independent of gameplay xG."""
import json
import math
from functools import lru_cache
from pathlib import Path

_ROOT = Path(__file__).parent
_PRE = json.loads((_ROOT / "playerank_xg_preprocessing.json").read_text())


@lru_cache(maxsize=1)
def _booster():
    import xgboost
    model = xgboost.Booster()
    model.load_model(str(_ROOT / "playerank_xg.json"))
    return model


def shot_xg(x, y, header=False, kind="Shot"):
    """Attacking-relative metres, 105 x 68 pitch; no gameplay side effects."""
    if not (0 <= x <= 105 and 0 <= y <= 68):
        raise ValueError("Invalid shot coordinates")
    if kind == "Penalty":
        return .7554
    dx, dy = 105 - x, 34 - y
    distance = math.hypot(dx, dy)
    angle = math.atan2(7.3 * dx, dx * dx + dy * dy - 3.65 ** 2) if dx else (
        math.pi if abs(dy) <= 3.65 else 0)
    if kind == "Free kick shot":
        return 1 / (1 + math.exp(1.544 - .032 * math.degrees(angle) + .084 * distance))
    import xgboost
    row = [int(header)] + [(v - m) / s for v, m, s in zip(
        (x, y, distance, angle), _PRE["mean"], _PRE["scale"])]
    return float(_booster().predict(xgboost.DMatrix([row]))[0])
