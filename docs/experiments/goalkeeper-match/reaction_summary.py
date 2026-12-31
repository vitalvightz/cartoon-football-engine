"""Keeper-only local sensitivity on archived releases, and professional paired contrasts."""

from pathlib import Path

import numpy as np
from flight import probe
from reaction import shots

D = Path(__file__).resolve().parent


def describe(seeds, v):
    blocks = np.unique(seeds)
    # Paired differences. Resample games with all their observations.
    samples = np.random.default_rng(0).integers(len(blocks), size=(5000, len(blocks)))
    totals = np.array([v[seeds == s].sum() for s in blocks])
    counts = np.array([(seeds == s).sum() for s in blocks])
    lo, hi = np.quantile(
        totals[samples].sum(1) / counts[samples].sum(1), [0.025, 0.975]
    )
    print(
        f"{len(blocks)} games, {len(v)} rows, mean {v.mean():.6f} [{lo:.6f}, {hi:.6f}]"
    )


def local():
    f = probe()
    p = np.zeros((11, 2), np.float32)

    def sensitivity(r, step):
        b, k = np.array(
            [r[x] for x in ("origin_x", "origin_y", "keeper_x", "keeper_y")], np.float32
        ).reshape(2, 2)
        ray = b - [0, 34]
        back = np.float32(k - step * ray / np.linalg.norm(ray))

        def value(position, clock):
            return f(p, b, position, clock, 0, 12)

        return value(k, k), value(k, back), value(back, back)

    for step in (0.01, 0.05):
        kk, kd, dd = np.array([sensitivity(r, step) for r in shots]).T
        valid = (kk > 0.01) & (dd > 0.01)
        flips = valid & (kd < dd - 1e-6) & (kk > dd + 1e-6)
        print(
            "step, eligible, time effect, reversal",
            step,
            valid.sum(),
            (valid & (kk > kd + 1e-6)).sum(),
            flips.sum(),
        )
        seeds = np.array([int(r["seed"]) for r in shots])
        describe(seeds[valid], flips[valid].astype(float))
        for group in ("goal", "saved", "other"):
            mask = valid & np.array([r["outcome"] == group for r in shots])
            print(group, mask.sum(), (mask & flips).sum())
        print(
            "traced reversals",
            [
                (r["seed"], r["t"])
                for r, m in zip(shots, flips)
                if m and (r["seed"], r["t"]) in selected
            ],
        )


if __name__ == "__main__":
    from reaction import sample

    selected = {(r["seed"], r["t"]) for r in sample()}
    local()
    a = np.genfromtxt(D / "FLIGHT.csv", delimiter=",", names=True).view(np.recarray)
    for m in ((a.bx >= 20) & (a.bx <= 35), a.bx < 20):
        r = a[m & (a.kx > a.rx)]
        print(
            "eligible, further forward, distinct clips",
            m.sum(),
            len(r),
            len(set(r.seed)),
        )
        for label, v in [
            ("time", r.KK - r.KD),
            ("geometry", r.KD - r.DD),
            ("net", r.KK - r.DD),
            ("alone", r.aloneKK - r.aloneDD),
            ("full pose", r.KK - r.RR),
        ]:
            print(label, (v > 1e-6).sum(), (v < -1e-6).sum())
            describe(r.game, v)
        print("both omitted", sum(np.maximum(r.KK, r.DD) <= 0.01))

    import gzip
    import json

    with (
        gzip.open(D / "DECISIONS.jsonl.gz", "rt") as traces,
        gzip.open(D / "CLOCKS.jsonl.gz", "rt") as clocks,
    ):
        rows = list(zip(map(json.loads, traces), map(json.loads, clocks), strict=True))
    assert len(rows) == 30
    for group in ("medium", "goal", "saved"):
        pairs = [
            (r, q)
            for r, q in rows
            if ("medium" if r["medium"] else r["outcome"]) == group
        ]
        for idx, label in enumerate(("clock", "block")):
            changed = [r["seed"] for r, q in pairs if q[idx][0] != r["chosen"]]
            spreads = [np.ptp(np.subtract(q[idx][1], q[2][1])) for r, q in pairs]
            print(
                group,
                label,
                "gain spread changed",
                sum(x > 1e-6 for x in spreads),
                "choice changed",
                changed,
            )
    print(
        "max control gain error",
        max(abs(o[2] - v) for r, q in rows for o, v in zip(r["options"], q[2][1])),
    )

    tracks = np.genfromtxt(D / "PURPOSE_TRACKS.csv.gz", delimiter=",", names=True).view(
        np.recarray
    )
    for new, old in zip(
        (a.t, a.bx, a.by, a.kx, a.ky, a.rx, a.ry, a.KK),
        (
            tracks.t,
            tracks.ball_x,
            tracks.ball_y,
            tracks.practice_x,
            tracks.practice_y,
            tracks.real_x,
            tracks.real_y,
            tracks.practice_shot,
        ),
    ):
        np.testing.assert_allclose(new, old, atol=1e-6, rtol=0)
    mask = (tracks.lo == 20) & (tracks.cover >= 5)
    r = a[mask]
    print(
        "original motion subset",
        len(r),
        len(set(r.seed)),
        sum(r.kx > r.rx),
        sum(abs(r.KK - r.KD) > 1e-6),
        sum(abs(r.KK - r.KR) > 1e-6),
        sum(tracks.shot_both_omitted[mask]),
        sum(abs(r.aloneKK - r.KK) > 1e-6),
    )
    for group in (rows[:10], rows[10::2], rows[11::2]):
        trace = [r for r, _ in group]
        print(
            "median to shot, correctly identified, forward target",
            np.median([r["release"] - r["at"] for r in trace]),
            sum(r["holder"] == r["shooter"] for r in trace),
            sum(r["options"][r["chosen"]][0] > r["keeper"][0] + 1e-6 for r in trace),
        )
