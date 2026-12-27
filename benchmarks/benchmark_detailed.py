"""Detailed-engine behaviour benchmark: bounded diagnostic sequences, not matches.

Run:      python -m benchmarks.benchmark_detailed run --scenarios all --seeds 0-5 --actions 8 --out result.json
Merge:    python -m benchmarks.benchmark_detailed summary result*.json

Every run asserts physical invariants (finite states, monotonic clock). Outcomes
are classified from what physics produced; nothing here feeds back into play.
"""
import argparse, json, math, os, random, sys, time
from tools.checks.test_report import provenance
from collections import Counter, defaultdict
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

SCENARIOS = ('deep_build_up', 'midfield_possession', 'high_press', 'attacking_third', 'box_possession')
SUCCESS = ('intended', 'retained', 'beaten')


def sequence(job):
    scenario, seed, actions = job
    import engine
    started = time.perf_counter()
    fixtures = engine.fixtures()[0]
    home, away = fixtures[seed % len(fixtures)]
    result = engine.match(engine.new(), home, away, random.Random(seed), physical_pass_limit=actions,
                          physical_mixed_actions=True, physical_scenario=scenario)
    assert result['mode'] == 'physical_mixed_actions'
    previous, records = 0., []
    for n, e in enumerate(result['actions']):
        assert e['physical_clock'] >= e['start_clock'] >= previous - 1e-8
        previous = e['physical_clock']
        assert all(math.isfinite(x) for x in (*e['physical_start'], *e['physical_end']))
        record = dict(index=n, action=e.get('action', 'pass'), outcome=e.get('outcome'),
                      pressure=e.get('nearest_defender', 0.))
        if record['action'] == 'pass':
            d = e['intended_distance']
            forward = (1 if e['team'] == home else -1) * (e['intended_target'][0] - e['physical_start'][0])
            record.update(delivery=e.get('delivery', 'ground'),
                          length='short' if d < 10 else 'medium' if d <= 30 else 'long',
                          direction='forward' if forward > 3 else 'backward' if forward < -3 else 'sideways')
        preferences = e.get('preferences') or {}
        if preferences:
            # Did perception/instructions change the preferred option? Was the preference taken?
            record.update(candidates=len(e.get('decision_scores') or []),
                          attributes_changed=preferences.get('preferred') != preferences.get('preferred_neutral'),
                          chose_preferred=preferences.get('preferred') == e.get('selected_route'))
        records.append(record)
    return dict(scenario=scenario, seed=seed, stop=result['stop_reason'],
                seconds=time.perf_counter() - started, records=records)


def seeds(text):
    lo, _, hi = text.partition('-')
    return range(int(lo), int(hi or lo) + 1)


def summary(runs):
    counts, outcomes, pressure, stops = Counter(), defaultdict(Counter), defaultdict(list), Counter()
    for run in runs:
        stops[run['stop']] += 1
        for r in run['records']:
            counts[r['action']] += 1
            keys = [r['action']] + (['pass:' + r[k] for k in ('delivery', 'length', 'direction')] +
                                    ['pass:' + run['scenario']] if r['action'] == 'pass' else [])
            for key in keys: outcomes[key][r['outcome']] += 1
            pressure[run['scenario'], min(r['index'], 3)].append(r['pressure'])
            if 'candidates' in r:
                counts['decisions'] += 1
                counts['attributes_changed'] += r['attributes_changed']
                counts['chose_preferred'] += r['chose_preferred']
    lines = [f"actions {sum(counts[a] for a in ('pass', 'carry', 'dribble', 'shot'))}: " +
             ', '.join(f'{a} {counts[a]}' for a in ('pass', 'carry', 'dribble', 'shot')) +
             f"; stops {dict(stops)}; slowest {max(r['seconds'] for r in runs):.0f}s",
             f"decisions {counts['decisions']}: preferred option taken {counts['chose_preferred']}, "
             f"attributes/instructions changed the preference {counts['attributes_changed']}",
             '', '| group | n | success | kept by team | outcomes |', '|---|---|---|---|---|']
    for key in sorted(outcomes):
        o = outcomes[key]; n = sum(o.values())
        ok = sum(o[k] for k in SUCCESS)
        lines.append(f"| {key} | {n} | {100*ok/n:.1f}% | {100*(ok+o['teammate'])/n:.1f}% | "
                     + ', '.join(f'{k} {v}' for k, v in o.most_common()) + ' |')
    lines += ['', '| scenario | nearest defender at action 0 / 1 / 2 / 3+ (m) |', '|---|---|']
    for scenario in SCENARIOS:
        values = [pressure[scenario, n] for n in range(4)]
        if any(values):
            lines.append(f'| {scenario} | ' + ' / '.join(f'{sum(v)/len(v):.2f}' if v else '-' for v in values) + ' |')
    return '\n'.join(lines)


def read_runs(path):
    path = Path(path)
    files = sorted(path.rglob('result.json')) if path.is_dir() else [path]
    return [run for file in files for run in json.loads(file.read_text())]


def paired_changes(before, after, base_sha):
    """Compare only like-for-like workloads; differences are evidence, not tolerances."""
    def indexed(runs):
        if not runs:
            raise ValueError('Empty benchmark')
        indexed = {}
        for run in runs:
            meta = run['provenance']
            if meta['dirty']:
                raise ValueError('Dirty benchmark checkout')
            key = (run['scenario'], run['seed'], run['actions_limit'])
            if key in indexed:
                raise ValueError('Duplicate benchmark configuration')
            indexed[key] = run
        if len({(r['provenance']['commit'], tuple(r['provenance']['environment']))
                for r in runs}) != 1:
            raise ValueError('Mixed commits or environments in benchmark')
        return indexed
    old, new = indexed(before), indexed(after)
    if (before[0]['provenance']['commit'] != base_sha or
        before[0]['provenance']['environment'] != after[0]['provenance']['environment'] or
        old.keys() != new.keys()):
        raise ValueError('Expected base commit, environment or benchmark configurations differ')
    lines = []
    for key in sorted(old):
        a, b = old[key], new[key]
        if (a['stop'], a['records']) != (b['stop'], b['records']):
            def outcomes(run):
                return Counter((r['action'], r['outcome']) for r in run['records'])
            aa, bb = outcomes(a), outcomes(b)
            delta = ', '.join(f'{action}/{outcome}: {bb[action, outcome]-aa[action, outcome]:+d}'
                              for action, outcome in sorted(aa.keys() | bb.keys(), key=str)
                              if aa[action, outcome] != bb[action, outcome])
            lines.append(f'{key}: stop {a["stop"]} -> {b["stop"]}; ' +
                         (delta or 'same outcome counts; other record fields changed'))
    if all(old[k].get('workers') == new[k].get('workers') == 1 for k in old):
        from statistics import median
        ratios = [new[k]['seconds'] / old[k]['seconds'] for k in old
                  if old[k]['seconds'] > 0 and new[k]['seconds'] > 0
                  and (old[k]['stop'], old[k]['records']) == (new[k]['stop'], new[k]['records'])]
        if ratios:
            lines.append(f"Runtime (unchanged records, {len(ratios)} pairs): median {median(ratios):.3f}x; "
                         f"range {min(ratios):.3f}–{max(ratios):.3f}x; indicative only, shared-runner noise possible")
    return f'{sum((old[k]["stop"], old[k]["records"]) != (new[k]["stop"], new[k]["records"]) for k in old)}/{len(old)} paired runs changed\n' + '\n'.join(lines)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=('run', 'summary', 'compare'))
    parser.add_argument('files', nargs='*')
    parser.add_argument('--scenarios', default='all')
    parser.add_argument('--seeds', default='0-5')
    parser.add_argument('--actions', type=int, default=8)
    parser.add_argument('--workers', type=int, default=os.cpu_count())
    parser.add_argument('--out')
    parser.add_argument('--base-sha')
    args = parser.parse_args()
    if args.mode == 'summary':
        print(summary([run for path in args.files for run in json.load(open(path))]))
        sys.exit()
    if args.mode == 'compare':
        if len(args.files) != 2 or not args.base_sha:
            parser.error('compare requires BEFORE AFTER --base-sha SHA')
        try:
            before, after = [read_runs(path) for path in args.files]
            print(paired_changes(before, after, args.base_sha))
        except (ValueError, KeyError) as error:
            parser.error(str(error))
        sys.exit()
    info = provenance() if args.out else None
    chosen = SCENARIOS if args.scenarios == 'all' else args.scenarios.split(',')
    jobs = [(s, n, args.actions) for s in chosen for n in seeds(args.seeds)]
    with ProcessPoolExecutor(args.workers) as pool:
        runs = list(pool.map(sequence, jobs))
    assert all(run['records'] for run in runs)
    if args.out:
        for run in runs:
            run.update(provenance=info, actions_limit=args.actions, workers=args.workers)
        json.dump(runs, open(args.out, 'w'))
    print(summary(runs))
