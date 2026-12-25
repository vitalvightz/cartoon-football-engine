"""Regression checks for the reporting-only SPADL adapter."""
import unittest
from stats.spadl import action_rows


class TestSpadlExport(unittest.TestCase):
    def test_equal_time_preserves_recorded_order(self):
        report = {"action_events": [
            {"kind": "shot", "event": {"action_order": 2, "time_s": 12,
                "team": "A", "shot_xy": [95, 34], "body_part": "foot",
                "outcome": "goal"}},
            {"kind": "pass", "event": {"action_order": 0, "time_s": 12,
                "team": "A", "start_xy": [75, 34], "end_xy": [80, 34],
                "completed": True}},
            {"kind": "dribble", "event": {"action_order": 1, "time_s": 12,
                "team": "A", "start_xy": [80, 34], "end_xy": [82, 34],
                "completed": True}},
        ]}
        rows, skipped = action_rows(report)
        self.assertEqual([r["type_name"] for r in rows], ["pass", "take_on", "shot"])
        self.assertEqual(rows[1]["end_x"], 82)
        self.assertIsNone(rows[2]["end_x"])
        self.assertEqual(skipped, [])

    def test_missing_coordinates_are_not_guessed(self):
        rows, skipped = action_rows({"action_events": [
            {"kind": "pass", "event": {"action_order": 3, "time_s": 15,
                "team": "A", "start_xy": [10, 20], "completed": False}},
        ]})
        self.assertEqual(rows, [])
        self.assertEqual(skipped, [3])

    def test_unknown_bodypart_stays_missing(self):
        rows, _ = action_rows({"action_events": [
            {"kind": "pass", "event": {"action_order": 0, "time_s": 2,
                "team": "A", "start_xy": [10, 20],
                "end_xy": [15, 20], "completed": True}},
        ]})
        self.assertIsNone(rows[0]["bodypart_name"])


if __name__ == "__main__":
    unittest.main()
