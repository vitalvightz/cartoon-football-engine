import copy
import unittest
from stats.xt import expected_threat


class TestXT(unittest.TestCase):
    def test_aggregation(self):
        grid = [[x / 100 for x in range(12)] for _ in range(8)]
        def event(team, start, end, completed=True):
            return dict(team=team, player="P", start_xy=start, end_xy=end, completed=completed)
        report = dict(home="A", away="B", pass_events=[
            event("A", [0, 34], [105, 34]),
            event("B", [105, 34], [0, 34]),
            event("A", [105, 34], [0, 34], False),
            event("A", None, [0, 34]),
        ], dribble_events=[event("A", [105, 34], [0, 34])])
        original = copy.deepcopy(report)
        result = expected_threat(report, grid)
        self.assertAlmostEqual(result["teams"]["A"]["created"], .11)
        self.assertAlmostEqual(result["teams"]["A"]["reduced"], -.11)
        self.assertAlmostEqual(result["teams"]["A"]["net"], 0)
        self.assertAlmostEqual(result["players"]["B/P"]["net"], .11)
        self.assertEqual(result["teams"]["A"]["actions"], 2)
        self.assertEqual(result["skipped"], 1)
        self.assertEqual(report, original)

    def test_invalid_grid(self):
        with self.assertRaises(ValueError):
            expected_threat({}, [])
