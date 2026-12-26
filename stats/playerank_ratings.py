"""Experimental role-relative V7c ratings using independent reference matches."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from math import isfinite

from stats.report_playerank import playerank_report, _ROLES


def samples(report):
    scored = playerank_report(report)
    for player, row in scored["players"].items():
        minutes = report["stats"][player].get("minutes", 0)
        role = _ROLES.get(report.get("player_positions", {}).get(player))
        value = row["contribution"]
        if role and minutes >= 15 and value is not None and isfinite(value):
            yield player, role, minutes, value * 90 / minutes


def reference(reports):
    groups = defaultdict(list)
    for report in reports:
        for _, role, minutes, rate in samples(report):
            if minutes >= 60:
                groups[role].append(rate)
    return {role: sorted(values) for role, values in groups.items()}


def ratings(report, baseline):
    """Use prior matches only. Median = 6.5; short appearances shrink to median."""
    result = {player: None for player in report["stats"]}
    for player, role, minutes, rate in samples(report):
        values = baseline.get(role, ())
        if len(values) < 50:
            continue
        p = (bisect_left(values, rate) + bisect_right(values, rate)) / (2 * len(values))
        # Piecewise percentile scale: 10th=5, median=6.5, 90th=8.
        anchors = ((0, 1), (.1, 5), (.5, 6.5), (.9, 8), (1, 10))
        for (lo, a), (hi, b) in zip(anchors, anchors[1:]):
            if p <= hi:
                score = a + (b-a)*(p-lo)/(hi-lo)
                break
        result[player] = round(6.5 + (score-6.5)*min(minutes/90, 1), 1)
    return result
