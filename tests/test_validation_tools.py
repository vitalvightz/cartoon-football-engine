"""Software tests for diagnostics; no engine outcomes or ratings are changed."""
import contextlib
import copy
import io
import unittest

from benchmarks.benchmark_detailed import paired_changes
from tools.checks.affected import recommend
from tools.checks.test_report import compare, failure_rows


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.base = dict(schema=1, commit='base', dirty=False, scope=['discover:tests'],
                         environment=['same'], tests=['a', 'b'], skips=[], successful=False,
                         issues=[['a', 'failure', 'AssertionError: old']])
        self.new = copy.deepcopy(self.base)
        self.new['commit'] = 'head'

    def comparison(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            bad = compare(self.base, self.new, 'base')
        return bad, out.getvalue()

    def test_baseline_does_not_pass(self):
        bad, output = self.comparison()
        self.assertTrue(bad)
        self.assertIn('1 baseline, 0 new/changed', output)

    def test_changed_failure_and_removed_test(self):
        self.new['issues'][0][-1] = 'AssertionError: new'
        self.new['tests'].remove('b')
        bad, output = self.comparison()
        self.assertTrue(bad)
        self.assertIn('NEW/CHANGED', output)
        self.assertIn('REMOVED TEST b', output)

    def test_fixed_failure(self):
        self.new.update(issues=[], successful=True)
        self.assertFalse(self.comparison()[0])

    def test_new_skip_and_expected_failure(self):
        self.new.update(issues=[['a', 'expected failure', 'AssertionError: old']],
                        skips=[['b', 'reason']], successful=True)
        self.assertTrue(self.comparison()[0])

    def test_incompatible_reports_rejected(self):
        for key, value in [('dirty', True), ('scope', ['other']), ('environment', ['other'])]:
            with self.subTest(key=key):
                self.new[key] = value
                with self.assertRaises(ValueError):
                    self.comparison()
                self.new[key] = self.base[key]
        with self.assertRaises(ValueError):
            compare(self.base, self.new, 'wrong')

    def test_result_records_subtest_and_expected_failure(self):
        class Fixture(unittest.TestCase):
            def test_sub(self):
                with self.subTest(number=1):
                    self.fail('detail')

            @unittest.expectedFailure
            def test_expected(self):
                self.fail('expected')

        stream = io.StringIO()
        result = unittest.TextTestRunner(stream=stream).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(Fixture))
        rows = failure_rows(result)
        self.assertEqual({row[1] for row in rows}, {'failure', 'expected failure'})
        self.assertTrue(any('number=1' in row[0] for row in rows))


class SelectionTests(unittest.TestCase):
    def test_shared_and_unknown_fall_back(self):
        for name in ('native/body/gait.cpp', 'native/constants.hpp', 'tests/body_helpers.py',
                     'movement/player_row.pyx', 'utils.py', 'body/__init__.py', 'tests/data/a.json'):
            self.assertIn('discover', recommend([name])[0])

    def test_targeted(self):
        self.assertEqual(recommend(['tests/test_keeper.py', 'README.md']),
                         ['python -m unittest tests.test_keeper'])
        self.assertIn('tests.test_shared_clock', recommend(['ball/delivery.py'])[0])
        self.assertIn('tests.test_native', recommend(['movement/stepping.py'])[0])


class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.base = [dict(scenario='box', seed=0, actions_limit=4, stop='limit',
                          records=[dict(action='pass', outcome='intended')],
                          seconds=1, provenance=dict(commit='base', dirty=False, environment=['same']))]
        self.new = copy.deepcopy(self.base)
        self.new[0]['provenance']['commit'] = 'head'

    def test_timing_noise_not_behaviour_change(self):
        self.new[0]['seconds'] = 999
        self.assertIn('0/1', paired_changes(self.base, self.new, 'base'))

    def test_changed_outcome(self):
        self.new[0]['records'][0]['outcome'] = 'lost'
        self.assertIn('pass/lost: +1', paired_changes(self.base, self.new, 'base'))

    def test_incompatible_or_duplicate_runs_rejected(self):
        for key, value in [('seed', 2), ('actions_limit', 8)]:
            self.new[0][key] = value
            with self.assertRaises(ValueError):
                paired_changes(self.base, self.new, 'base')
            self.new[0][key] = self.base[0][key]
        with self.assertRaises(ValueError):
            paired_changes(self.base, self.new * 2, 'base')
        self.new[0]['provenance']['dirty'] = True
        with self.assertRaises(ValueError):
            paired_changes(self.base, self.new, 'base')


class DivergenceTests(unittest.TestCase):
    def test_first_changed_frame_and_field(self):
        from tools.checks.same import compare_trace
        base = [dict(time=str(i), players={'a': {'state': 'old'}}, ball={}) for i in range(4)]
        candidate = copy.deepcopy(base)
        candidate[2]['players']['a']['state'] = 'new'
        candidate[3]['ball']['velocity'] = 'changed'
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertTrue(compare_trace(base, candidate))
        self.assertIn('frame 2 (time 2 s): players.a.state', out.getvalue())
        self.assertIn('Base: old', out.getvalue())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(compare_trace(base, base))
            self.assertTrue(compare_trace(base, base[:-1]))

    def test_details_only_at_first_difference(self):
        from tools.checks.same import compare_trace
        base = [dict(time='0', ball={'position': 'old', 'velocity': 'slow'}),
                dict(time='1', ball={'position': 'old'})]
        candidate = copy.deepcopy(base)
        candidate[0]['ball'].update(position='new', velocity='fast')
        candidate[1]['ball']['position'] = 'later'
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertTrue(compare_trace(base, candidate, details=True))
        self.assertIn('ball.velocity: slow -> fast', out.getvalue())
        self.assertNotIn('later', out.getvalue())

    def test_nested_trace_and_json_round_trip(self):
        import json
        from dataclasses import dataclass
        from tools.checks.same import trace_value, differences

        @dataclass
        class Foot:
            lift: float

        before = trace_value({'left': Foot(0.1)})
        after = trace_value({'left': Foot(0.2)})
        self.assertEqual(json.loads(json.dumps(before)), before)
        self.assertEqual(list(differences(before, after)),
                         [('left.lift', '0.1', '0.2')])

    def test_real_scene_trace(self):
        import json
        from tools.checks.same import scene_trace, compare_trace
        before = scene_trace('lone_start')
        self.assertTrue(before)
        self.assertIn('state', before[0]['players']['a'])
        self.assertIn('position', before[0]['ball'])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(compare_trace(json.loads(json.dumps(before)),
                                           scene_trace('lone_start')))

    def test_empty_trace_rejected(self):
        from tools.checks.same import compare_trace
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(compare_trace([], []))

    def test_dataclass_type_difference(self):
        from dataclasses import dataclass
        from tools.checks.same import trace_value, differences

        @dataclass
        class A:
            value: int = 1

        @dataclass
        class B:
            value: int = 1

        self.assertEqual(next(differences(trace_value(A()), trace_value(B())))[0], '$type')
