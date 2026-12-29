"""Display V7c contributions on a common 1–10 scale."""
from statistics import quantiles
from math import isfinite

from stats.playerank import MODELS
from stats.report_playerank import playerank_report


def reference(reports, model="V7c"):
    values = [row["contribution"] for report in reports
              for player, row in playerank_report(report, model)["players"].items()
              if report["stats"][player].get("minutes", 0) >= 60
              and row["contribution"] is not None]
    if len(values) < 100:
        raise ValueError("At least 100 reference performances required")
    low, _, high = quantiles(values, n=4)
    if high <= low:
        raise ValueError("Reference scores have insufficient spread")
    return low, high


def ratings(report, baseline, model="V7c"):
    if model not in MODELS:
        raise ValueError("Unknown rating model")
    multiplier = 2 if model == "V7c" else 1.5
    low, high = baseline
    if not (isfinite(low) and isfinite(high) and low < high):
        raise ValueError('Invalid V7c calibration baseline')
    return {player: round(max(1, min(10, 6.5 + multiplier*(row["contribution"]-(low+high)/2)/(high-low))), 1)
            if row["contribution"] is not None else None
            for player, row in (report.get("playerank_" + model.lower()) or playerank_report(report, model))["players"].items()}
