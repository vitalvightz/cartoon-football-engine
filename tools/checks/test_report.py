"""Run unittest with a compact report; compare reports without accepting failures."""
import argparse
from collections import Counter
import json
from importlib.metadata import PackageNotFoundError, version
import os
from pathlib import Path
import platform
import subprocess
import sys
import unittest


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def package_version(name):
    try:
        return version(name)
    except PackageNotFoundError:
        return 'not installed'


def provenance():
    compiler = os.environ.get('CXX', 'c++')
    try:
        compiler_version = subprocess.check_output([compiler, '--version'], text=True).splitlines()[0]
    except (OSError, subprocess.CalledProcessError):
        compiler_version = 'unavailable'
    return dict(commit=git('rev-parse', 'HEAD'),
                dirty=bool(git('status', '--porcelain')),
                environment=[platform.python_version(), platform.system(),
                             platform.machine(), compiler, compiler_version,
                             package_version('numpy'), package_version('xgboost'),
                             os.environ.get('NATIVE_CHECKS', '')])


def failure_rows(result):
    rows = []
    for kind, cases in (('failure', result.failures), ('error', result.errors),
                        ('expected failure', result.expectedFailures)):
        for test, trace in cases:
            # Ignore stack line numbers, but distinguish changed assertions and subtests.
            rows.append([test.id(), kind, trace.split('\nStdout:', 1)[0].split('\nStderr:', 1)[0].strip().splitlines()[-1]])
    rows.extend([test.id(), 'unexpected success', ''] for test in result.unexpectedSuccesses)
    return sorted(rows)


def run(names, output):
    info = provenance()
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromNames(names) if names else loader.discover('tests', top_level_dir='.')
    ids = sorted(test_ids(suite))
    result = unittest.TextTestRunner(verbosity=0, buffer=True).run(suite)
    report = dict(schema=1, **info, scope=names or ['discover:tests'], tests=ids,
                  ran=result.testsRun, issues=failure_rows(result),
                  skips=sorted([test.id(), reason] for test, reason in result.skipped),
                  successful=result.wasSuccessful())
    Path(output).write_text(json.dumps(report, indent=2) + '\n')
    print(f"Report: {output}; {result.testsRun} run, "
          f"{len(result.failures)} failures, {len(result.errors)} errors, "
          f"{len(result.expectedFailures)} expected failures, "
          f"{len(result.unexpectedSuccesses)} unexpected successes, {len(result.skipped)} skipped")
    return not result.wasSuccessful()


def test_ids(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from test_ids(test)
        else:
            yield test.id()


def compare(before, after, base_sha):
    if (before['schema'] != 1 or after['schema'] != 1 or
        before['commit'] != base_sha or before['dirty'] or after['dirty'] or
        before['scope'] != after['scope'] or before['environment'] != after['environment']):
        raise ValueError('Reports are not comparable: require expected clean base, clean candidate, same scope and environment')
    def unresolved(report):
        return Counter(tuple(row) for row in report['issues'] if row[1] != 'expected failure')
    old, new = unresolved(before), unresolved(after)
    for label, rows in (('BASELINE', old & new), ('NEW/CHANGED', new - old),
                        ('NO LONGER REPORTED', old - new)):
        for row, count in sorted(rows.items()):
            print(label, count, *row, sep=' | ')
    removed = set(before['tests']) - set(after['tests'])
    added = set(after['tests']) - set(before['tests'])
    for label, ids in (('REMOVED TEST', removed), ('ADDED TEST', added)):
        for test in sorted(ids):
            print(label, test)
    old_skips = set(map(tuple, before['skips']))
    new_skips = set(map(tuple, after['skips'])) - old_skips
    for test, reason in sorted(new_skips):
        print('NEW SKIP', test, reason)
    expected = lambda r: {tuple(row) for row in r['issues'] if row[1] == 'expected failure'}
    new_expected = expected(after) - expected(before)
    for row in sorted(new_expected):
        print('NEW/CHANGED EXPECTED FAILURE', *row)
    print(f"{sum((old & new).values())} baseline, {sum((new - old).values())} new/changed, "
          f"{sum((old - new).values())} no longer reported; "
          f"{len(removed)} removed, {len(added)} added, {len(new_skips)} new skips, "
          f"{len(new_expected)} new/changed expected failures")
    # Comparison is diagnostic; never turn a dirty test run into a passing gate.
    return bool(new or removed or new_skips or new_expected or not after['successful'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='mode', required=True)
    runner = sub.add_parser('run')
    runner.add_argument('--out', required=True)
    runner.add_argument('names', nargs='*')
    comparison = sub.add_parser('compare')
    comparison.add_argument('before')
    comparison.add_argument('after')
    comparison.add_argument('--base-sha', required=True)
    args = parser.parse_args()
    if args.mode == 'run':
        return run(args.names, args.out)
    try:
        return compare(json.loads(Path(args.before).read_text()),
                       json.loads(Path(args.after).read_text()), args.base_sha)
    except (ValueError, KeyError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    sys.exit(main())
