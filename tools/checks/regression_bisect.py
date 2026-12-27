"""Locate a reproducible unittest assertion regression using native Git bisection."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def git(*args, cwd=None):
    return subprocess.check_output(['git', *args], cwd=cwd, text=True).strip()


def classify(report, test, signature):
    if report['tests'] != [test] or report['ran'] != 1 or report['skips']:
        return 125
    if report['successful'] and not report['issues']:
        return 0
    if report['issues'] == [[test, 'failure', signature]]:
        return 1
    return 125


def probe(directory, test, signature):
    directory = Path(directory)
    output = directory / 'report.json'
    output.unlink(missing_ok=True)
    env = dict(os.environ, PYTHONPATH=str(Path.cwd()))
    result = subprocess.run([sys.executable, str(directory / 'test_report.py'),
                             'run', '--out', str(output), test], env=env)
    if result.returncode not in (0, 1) or not output.exists():
        return 125
    report = json.loads(output.read_text())
    if report['commit'] != git('rev-parse', 'HEAD') or report['dirty']:
        return 125
    return classify(report, test, signature)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--good', required=True)
    parser.add_argument('--bad', required=True)
    parser.add_argument('--test', required=True, help='fully qualified unittest method')
    parser.add_argument('--signature', required=True, help='exact assertion signature from test_report JSON')
    args = parser.parse_args()
    root = git('rev-parse', '--show-toplevel')
    good, bad = (git('rev-parse', '--verify', ref + '^{commit}', cwd=root)
                 for ref in (args.good, args.bad))
    if good == bad or subprocess.run(['git', 'merge-base', '--is-ancestor', good, bad], cwd=root).returncode:
        parser.error('good must be an ancestor of bad')
    with tempfile.TemporaryDirectory(prefix='football-bisect-') as temp:
        directory = Path(temp)
        shutil.copyfile(Path(__file__).with_name('test_report.py'), directory / 'test_report.py')
        shutil.copyfile(__file__, directory / 'regression_bisect.py')
        work = directory / 'checkout'
        git('worktree', 'add', '--detach', str(work), bad, cwd=root)
        command = [sys.executable, str(directory / 'regression_bisect.py'), '_probe',
                   temp, args.test, args.signature]

        def check(revision):
            git('checkout', '--detach', revision, cwd=work)
            return subprocess.run(command, cwd=work).returncode

        try:
            if check(good) != 0 or check(bad) != 1:
                parser.error('endpoints do not reproduce the selected regression')
            git('bisect', 'start', bad, good, cwd=work)
            result = subprocess.run(['git', 'bisect', 'run', *command], cwd=work)
            print(git('bisect', 'log', cwd=work))
            if result.returncode:
                return result.returncode
            culprit = git('rev-parse', 'refs/bisect/bad', cwd=work)
            git('bisect', 'reset', cwd=work)
            parents = git('rev-list', '--parents', '-n', '1', culprit, cwd=work).split()[1:]
            if not parents or check(culprit) != 1 or any(check(p) != 0 for p in parents):
                print('Candidate not verified against all parents:', culprit)
                return 2
            print('Verified first bad commit:', culprit)
            return 0
        finally:
            git('worktree', 'remove', '--force', str(work), cwd=root)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '_probe':
        try:
            sys.exit(probe(*sys.argv[2:]))
        except (OSError, ValueError, KeyError, subprocess.CalledProcessError):
            sys.exit(125)
    sys.exit(main())
