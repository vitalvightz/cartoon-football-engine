"""Offline diagnostic. Run from root with PYTHONPATH=. Output to stdout."""

import csv
import gzip
import json
from pathlib import Path

import numpy as np
from matches import TEAM, lab

D = Path(__file__).resolve().parent
with gzip.open(D / "PURPOSE_SHOTS.csv.gz", "rt") as f:
    shots = list(csv.DictReader(f))


def medium(r):
    return 20 <= float(r["origin_x"]) <= 35


def sample():
    yield from filter(medium, shots)
    saves = [r for r in shots if r["outcome"] == "saved" and not medium(r)]
    for g in [r for r in shots if r["outcome"] == "goal" and not medium(r)][:10]:
        s = min(
            saves,
            key=lambda r: np.hypot(
                *(float(r[k]) - float(g[k]) for k in ("origin_x", "origin_y"))
            ),
        )
        saves.remove(s)
        yield g
        yield s


def trace(row):
    t = float(row["t"])
    team = lab.side(**TEAM)
    run = lab.Run(team, team, int(row["seed"]), sees_all=False).go(min(120, int(t) + 1))
    frames, thoughts, events, _ = run.told()
    (e,) = [e for e in events if e.what == 1 and e.kind == 5 and abs(e.t - t) < 1e-5]
    k = 11 if e.who < 11 else 0
    flip = lambda x, y: (105 - x, 68 - y) if k else (x, y)
    frame = [f for f in frames if f.t < t][-1]
    for pair, keys in [
        (flip(e.x, e.y), ("origin_x", "origin_y")),
        (flip(frame.x[k], frame.y[k]), ("keeper_x", "keeper_y")),
    ]:
        assert np.allclose(pair, [float(row[key]) for key in keys], atol=0.0001)
    at = [v.t for v in thoughts if v.who == k and v.t < t - 1e-5][-1]
    info = run.inside(k, at - 1e-5)
    assert abs(info.t - at) < 0.002
    n = info.notes
    options = [
        [o.x, o.y, o.gain, o.price, o.effort, o.worth, n.felt[i], o.kind, o.pace]
        for i, o in enumerate(n.options[: n.n])
    ]
    return {
        "seed": int(row["seed"]),
        "release": t,
        "outcome": row["outcome"],
        "medium": medium(row),
        "at": at,
        "shooter": e.who if not k else e.who + 11,
        "holder": n.holder,
        "ball": [n.ball_x, n.ball_y],
        "keeper": [n.x[0], n.y[0]],
        "future": n.future_holder,
        "weight": n.future_weight,
        "chosen": n.chosen,
        "kept": n.kept,
        "options": options,
        "forecasts": [
            {
                "t": n.when[h],
                "holder": n.next_holder[h],
                "xy": list(zip(n.next_x, n.next_y))[22 * h : 22 * h + 22],
            }
            for h in range(2)
        ],
    }


if __name__ == "__main__":
    for r in sample():
        print(json.dumps(trace(r)), flush=True)
