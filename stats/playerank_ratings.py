"""Display V7c contributions on a common 1–10 scale."""
from statistics import quantiles

from stats.report_playerank import playerank_report


def reference(reports):
    values = [row["contribution"] for report in reports
              for player, row in playerank_report(report)["players"].items()
              if report["stats"][player].get("minutes", 0) >= 60
              and row["contribution"] is not None]
    if len(values) < 100:
        raise ValueError("At least 100 reference performances required")
    low, _, high = quantiles(values, n=4)
    if high <= low:
        raise ValueError("Reference scores have insufficient spread")
    return low, high


def ratings(report, baseline):
    low, high = baseline
    return {player: round(max(1, min(10, 6.5 + 2*(row["contribution"]-(low+high)/2)/(high-low))), 1)
            if row["contribution"] is not None else None
            for player, row in playerank_report(report)["players"].items()}
