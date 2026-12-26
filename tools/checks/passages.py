"""Benchmark existing bounded passages with connected bodies enabled.

Run with PYTHONHASHSEED=0 for comparable replay hashes across processes.
The timer excludes compilation, fixture/season construction and hashing.
Batch wall time includes setup, hashing and the cost of dispatching jobs.
"""
import argparse
import cProfile
import hashlib
import json
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import engine
from native import library
from physics import settings

SCENARIOS = ('deep_build_up', 'midfield_possession', 'high_press', 'attacking_third', 'box_possession', 'kickoff')


def run(job):
    scenario, seed = job
    settings.CONNECTED_LEG_GEOMETRY = True
    home, away = engine.fixtures()[0][seed % 5]
    season = engine.new()
    wall, cpu = time.perf_counter(), time.process_time()
    result = engine.match(season, home, away, random.Random(seed),
                          physical_pass_limit=3 if scenario == 'kickoff' else 1,
                          physical_mixed_actions=True,
                          physical_scenario=None if scenario == 'kickoff' else scenario)
    wall, cpu = time.perf_counter() - wall, time.process_time() - cpu
    actions = result['actions']
    played = result['clock'] - actions[0]['start_clock'] if actions else 0.
    return dict(scene=scenario, seed=seed, cpu=cpu, wall=wall, played=played,
                stop=result['stop_reason'], actions=[event['action'] for event in actions],
                digest=hashlib.sha256(repr(result).encode()).hexdigest())


def main():
    parser = argparse.ArgumentParser(description='Time bounded connected-body passages.')
    parser.add_argument('scenarios', nargs='*', default=SCENARIOS)
    parser.add_argument('--seed', type=int, default=1)
    parser.add_argument('--repeat', type=int, default=1)
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--profile')
    args = parser.parse_args()
    if args.repeat < 1 or args.workers < 1:
        parser.error('--repeat and --workers must be positive')
    if args.profile and args.workers != 1:
        parser.error('--profile requires a single worker')
    if unknown := set(args.scenarios).difference(SCENARIOS):
        parser.error(f'unknown scenarios: {", ".join(sorted(unknown))}')
    library()
    jobs = [(scene, args.seed) for scene in args.scenarios] * args.repeat
    start = time.perf_counter()
    if args.profile:
        profiler = cProfile.Profile()
        rows = profiler.runcall(lambda: list(map(run, jobs)))
        profiler.dump_stats(args.profile)
    elif args.workers == 1:
        rows = list(map(run, jobs))
    else:
        with ProcessPoolExecutor(args.workers) as pool:
            rows = list(pool.map(run, jobs))
    print(json.dumps(dict(wall=time.perf_counter() - start, workers=args.workers, rows=rows)))


if __name__ == '__main__':
    main()
