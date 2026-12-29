"""Offline possession reporting using the supplied Karun Singh 12x8 grid."""
from collections import Counter
from math import isfinite


def _validate(grid):
    if (len(grid) != 8 or any(len(row) != 12 for row in grid)
            or any(not isfinite(v) or not 0 <= v <= 1 for row in grid for v in row)):
        raise ValueError("Expected 8x12 xT probability grid")


def _value(grid, point, away):
    x, y = point
    if not (0 <= x <= 105 and 0 <= y <= 68):
        raise ValueError("Invalid pitch coordinate")
    if away:
        x, y = 105-x, 68-y
    return grid[min(7, int(y*8/68))][min(11, int(x*12/105))]


def expected_threat(report, grid, *, kinds=("pass_events", "dribble_events", "carry_events")):
    """Value observed completed moves; separate zeros from missing coordinates.

    Use kinds=("pass_events",) for the frozen passing-only rating feature.
    """
    _validate(grid)
    teams, players, by_kind = {}, {}, {}
    skipped = 0

    for kind in kinds:
        breakdown = by_kind[kind] = dict(teams={}, players={}, completed=0,
                                         stationary=0, skipped=0, incomplete=0)
        for event in report.get(kind, ()):
            if not event.get("completed"):
                breakdown["incomplete"] += 1
                continue
            team = event.get("team")
            player = event.get("player_id") or event.get("player")
            try:
                if team not in (report["home"], report["away"]) or not player:
                    raise ValueError("Unknown player or team")
                start, end = event["start_xy"], event["end_xy"]
                away = team == report["away"]
                delta = _value(grid, end, away) - _value(grid, start, away)
            except (KeyError, TypeError, ValueError):
                skipped += 1
                breakdown["skipped"] += 1
                continue
            key = player if event.get("player_id") or (isinstance(player, str) and player.startswith(team + "/")) else f"{team}/{player}"
            breakdown["completed"] += 1
            breakdown["stationary"] += tuple(start) == tuple(end)
            for totals, identity in ((teams, team), (players, key),
                                     (breakdown["teams"], team), (breakdown["players"], key)):
                row = totals.setdefault(identity, {"created": 0., "reduced": 0., "net": 0., "actions": 0})
                row["created"] += max(0., delta)
                row["reduced"] += min(0., delta)
                row["net"] += delta
                row["actions"] += 1
    return {"teams": teams, "players": players, "skipped": skipped, "by_kind": by_kind}


def physical_possession_value(report, grid, home, away):
    """Score authoritative bounded-run pass/carry/take-on events.

    Loss = own threat at the start; regain = new team's threat at the endpoint.
    These are separate descriptors, not additive xT or defensive skill ratings.
    Restarts, loose balls and unknown owners are not assumed to be turnovers.
    """
    _validate(grid)
    if not home or not away or home == away:
        raise ValueError("Distinct home and away teams required")
    moves = dict(home=home, away=away)
    losses, recoveries = {}, {}
    audit = Counter()

    def team_of(player):
        matches = [t for t in (home, away) if isinstance(player, str) and player.startswith(t + "/")]
        return matches[0] if len(matches) == 1 else None

    for event in report["actions"]:
        kind = event.get("action", "pass" if "completed" in event else None)
        if kind not in ("pass", "carry", "dribble"):
            continue
        actor, holder = event.get("carrier") or event.get("player_id"), event.get("actual_holder")
        team, owner = team_of(actor), team_of(holder)
        if not team:
            audit["unknown_actor"] += 1
            continue
        if event.get("restart_type") or event.get("restart") or (event.get("terminal") or {}).get("side"):
            audit["restart"] += 1
            continue
        if not owner:
            audit["unresolved"] += 1
            continue
        try:
            start, end = event["physical_start"][:2], event["physical_end"][:2]
            before = _value(grid, start, team == away)
            after = _value(grid, end, owner == away)
        except (KeyError, TypeError, ValueError):
            audit["invalid_coordinates"] += 1
            continue
        if owner != team:
            audit["lost"] += 1
            for totals, player, value in ((losses, actor, before), (recoveries, holder, after)):
                row = totals.setdefault(player, {"actions": 0, "value": 0.})
                row["actions"] += 1
                row["value"] += value
        elif ((kind == "pass" and event.get("completed") and holder != actor)
              or (kind != "pass" and holder == actor
                  and not any(team_of(t.get("player")) == (away if team == home else home)
                              for t in event.get("touches", ())))):
            audit["valued_move"] += 1
            moves.setdefault(kind + "_events", []).append(dict(
                team=team, player_id=actor, completed=True, start_xy=start, end_xy=end))
        else:
            audit["team_retained"] += 1

    return dict(xt=expected_threat(moves, grid), losses=losses,
                recoveries=recoveries, audit=dict(audit))
