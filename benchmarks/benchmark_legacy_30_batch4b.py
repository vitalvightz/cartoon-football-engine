"""Canonical 30-match legacy regression for Batch 4B validation."""
import hashlib
import json
import random
import time
from pathlib import Path

import engine


def run():
    fixtures = [fixture for round_ in engine.fixtures() for fixture in round_][:30]
    started = time.perf_counter()
    matches = []
    for seed, (home, away) in enumerate(fixtures):
        result = engine.match(engine.new(), home, away, random.Random(seed))
        matches.append(result)
    canonical = json.dumps(matches, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=False).encode("utf-8")
    passes = [event for result in matches for event in result["pass_events"]]
    completed = sum(event["completed"] for event in passes)
    summary = dict(
        matches=len(matches), seeds=list(range(len(matches))),
        passes=len(passes), completed=completed,
        completion_pct=round(100 * completed / len(passes), 2),
        canonical_json_sha256=hashlib.sha256(canonical).hexdigest(),
        runtime_seconds=round(time.perf_counter() - started, 3),
        per_match=[dict(home=result["home"], away=result["away"],
                        score=result["score"], passes=len(result["pass_events"]),
                        completed=sum(event["completed"]
                                      for event in result["pass_events"]))
                   for result in matches])
    return summary


if __name__ == "__main__":
    summary = run()
    Path("benchmarks/results/benchmark_legacy_30_batch4b.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
