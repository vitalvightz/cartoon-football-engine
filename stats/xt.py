"""Offline xT using the supplied Karun Singh 12x8 grid."""

def expected_threat(report, grid):
    if len(grid) != 8 or any(len(row) != 12 for row in grid):
        raise ValueError("Expected 8x12 xT grid")
    teams, players = {}, {}
    skipped = 0

    def value(point, away):
        x, y = point
        if not (0 <= x <= 105 and 0 <= y <= 68):
            raise ValueError("Invalid pitch coordinate")
        if away:
            x, y = 105-x, 68-y
        return grid[min(7, int(y*8/68))][min(11, int(x*12/105))]

    for kind in ("pass_events", "dribble_events"):
        for event in report[kind]:
            if not event.get("completed"):
                continue
            team = event.get("team")
            player = event.get("player")
            if team not in (report["home"], report["away"]) or not player:
                skipped += 1
                continue
            try:
                delta = value(event["end_xy"], team == report["away"]) - value(event["start_xy"], team == report["away"])
            except (KeyError, TypeError, ValueError):
                skipped += 1
                continue
            key = event.get("player_id") or (player if player.startswith(team + "/") else f"{team}/{player}")
            for totals, key in ((teams, team), (players, key)):
                row = totals.setdefault(key, {"created": 0., "reduced": 0., "net": 0., "actions": 0})
                row["created"] += max(0., delta)
                row["reduced"] += min(0., delta)
                row["net"] += delta
                row["actions"] += 1
    return {"teams": teams, "players": players, "skipped": skipped}

