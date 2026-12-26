"""Suggest a safe first test pass from changes relative to a Git base.

Full discovery remains mandatory for integration/merge validation.
"""
import argparse
from pathlib import PurePosixPath
import subprocess


def recommend(paths):
    tests = set()
    topics = {
        'ball/': ('test_ball_contact', 'test_ball_control', 'test_ball_flight', 'test_touches',
                  'test_keeper', 'test_shared_clock', 'test_match', 'test_native'),
        'body/': ('test_anatomy', 'test_arms_hands', 'test_body_shape', 'test_feet', 'test_gait',
                  'test_jumps', 'test_contacts', 'test_movement', 'test_native'),
        'movement/': ('test_movement', 'test_gait', 'test_jumps', 'test_contacts', 'test_keeper',
                      'test_touches', 'test_shared_clock', 'test_native'),
        'physics/': ('test_contacts', 'test_ball_contact', 'test_ball_control', 'test_keeper',
                     'test_touches', 'test_shared_clock', 'test_tackles_fouls', 'test_match', 'test_native'),
        'match/': ('test_match', 'test_touches', 'test_keeper', 'test_tackles_fouls',
                   'test_duel_statistics', 'test_styles', 'test_shared_clock'),
    }
    for path in paths:
        p = PurePosixPath(path)
        # Shared helpers, fixtures, native code and unknown dependencies require full discovery.
        if len(p.parts) == 2 and p.parts[0] == 'tests' and p.name.startswith('test_') and p.suffix == '.py':
            tests.add('tests.' + p.stem)
        elif path == 'tools/checks/test_report.py' or path == 'tools/checks/affected.py' or path == 'benchmarks/benchmark_detailed.py':
            tests.add('tests.test_validation_tools')
        elif p.suffix == '.py' and p.name != '__init__.py' and p.parts[0] + '/' in topics:
            tests.update('tests.' + name for name in topics[p.parts[0] + '/'])
        elif p.suffix == '.md':
            continue
        else:
            return ['python -m unittest discover -s tests -t .']
    return ['python -m unittest ' + ' '.join(sorted(tests))] if tests else ['python -m unittest discover -s tests -t .']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    args = parser.parse_args()
    # Include staged, unstaged, added, deleted, renamed (both paths) and untracked files.
    changed = subprocess.check_output(['git', 'diff', '--name-only', '--no-renames', '-z', args.base], text=True)
    untracked = subprocess.check_output(['git', 'ls-files', '--others', '--exclude-standard', '-z'], text=True)
    for command in recommend(filter(None, (changed + untracked).split('\0'))):
        print(command)
    print('First pass only; run full discovery and relevant integration checks before merging.')


if __name__ == '__main__':
    main()
