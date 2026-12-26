"""Checks that the standalone xG features use shot-time geometry."""
import math
import unittest

from stats.xg import features


class XGFeaturesTests(unittest.TestCase):
    def test_distance_and_angle(self):
        near = features({"x": 94, "y": 34})
        far = features({"x": 60, "y": 34})
        self.assertLess(near[0], far[0])
        self.assertGreater(near[1], far[1])

    def test_defender_and_keeper_features(self):
        shot = {"x": 80, "y": 34, "header": True}
        players = [{"x": 90, "y": 34},
                   {"x": 103, "y": 35, "keeper": True}]
        result = features(shot, players)
        self.assertEqual(result[2], 1)
        self.assertEqual(result[5], 1)
        self.assertAlmostEqual(result[6], math.sqrt(5))

    def test_missing_freeze_frame(self):
        self.assertEqual(len(features({"x": 75, "y": 36})), 8)


if __name__ == "__main__":
    unittest.main()
