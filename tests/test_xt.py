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


    def test_identity_stationary_and_frozen_passes(self):
        grid = [[x / 100 for x in range(12)] for _ in range(8)]
        report = dict(home="A", away="B", pass_events=[
            dict(team="A", player="P", player_id="A/P", completed=True,
                 start_xy=[0, 34], end_xy=[105, 34])],
            dribble_events=[dict(team="A", player="A/P", completed=True,
                                 start_xy=[50, 34], end_xy=[50, 34])])
        result = expected_threat(report, grid)
        self.assertEqual(list(result["players"]), ["A/P"])
        self.assertEqual(result["players"]["A/P"]["actions"], 2)
        self.assertEqual(result["by_kind"]["dribble_events"]["stationary"], 1)
        self.assertEqual(expected_threat(report, grid, kinds=("pass_events",))["players"]["A/P"]["actions"], 1)
        self.assertEqual(result["by_kind"]["carry_events"]["completed"], 0)

    def test_physical_possession(self):
        from stats.xt import physical_possession_value
        grid = [[x / 100 for x in range(12)] for _ in range(8)]
        def event(kind, actor, holder, start, end, **extra):
            return dict(action=kind, carrier=actor, actual_holder=holder,
                        physical_start=(*start, 0), physical_end=(*end, 0), **extra)
        report = dict(actions=[
            event("carry", "A/P", "A/P", (0, 34), (105, 34)),
            event("dribble", "B/P", "B/P", (105, 34), (0, 34), outcome="not_beaten"),
            event("pass", "A/P", "A/Q", (0, 34), (105, 34), completed=True),
            event("dribble", "A/P", "B/Q", (105, 34), (0, 34)),
            event("pass", "A/P", "A/Q", (0, 34), (105, 34), completed=False),
            event("carry", "A/P", "A/Q", (0, 34), (105, 34)),
            event("dribble", "A/P", None, (105, 34), (0, 34)),
            event("pass", "A/P", "B/Q", (105, 34), (0, 34), restart=["throw_in", 1]),
            event("pass", "A/P", "A/Q", (0, 34), (105, 34), completed=True, restart_type="kick_off"),
            event("dribble", "A/P", "A/P", (0, 34), (105, 34), touches=[{"player": "B/Q"}]),
        ])
        original = copy.deepcopy(report)
        result = physical_possession_value(report, grid, "A", "B")
        self.assertEqual(result["audit"], {"valued_move": 3, "lost": 1,
                                          "team_retained": 3, "unresolved": 1, "restart": 2})
        self.assertAlmostEqual(result["xt"]["players"]["A/P"]["net"], .22)
        self.assertAlmostEqual(result["xt"]["players"]["B/P"]["net"], .11)
        self.assertEqual(result["losses"]["A/P"], {"actions": 1, "value": .11})
        self.assertEqual(result["recoveries"]["B/Q"], {"actions": 1, "value": .11})
        self.assertEqual(report, original)

    def test_invalid_probability(self):
        for v in (float("nan"), -1, 2):
            with self.assertRaises(ValueError):
                expected_threat({}, [[v] * 12 for _ in range(8)])

    def test_bounded_pass_only_export(self):
        from stats.report_xt import with_xt
        grid = [[x / 100 for x in range(12)] for _ in range(8)]
        report = dict(mode="physical_pass_validation", actions=[
            dict(player_id="A/P", actual_holder="A/Q", completed=True,
                 physical_start=[0, 34, 0], physical_end=[105, 34, 0])])
        result = with_xt(report, grid, home="A", away="B")
        self.assertAlmostEqual(result["possession_value"]["xt"]["players"]["A/P"]["net"], .11)
        self.assertNotIn("possession_value", report)
