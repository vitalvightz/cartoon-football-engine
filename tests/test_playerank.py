import unittest
from stats.playerank import contribution, WEIGHTS


class TestPlayerRank(unittest.TestCase):
    def test_frozen_weights(self):
        self.assertEqual(len(WEIGHTS), 158)
        self.assertEqual(contribution({"xG": 1}), 0.3681650612831403)
        self.assertEqual(contribution({"xT": 1}), -0.028356760234882067)
        self.assertEqual(contribution({}), 0)

    def test_additive(self):
        self.assertAlmostEqual(contribution({"xG": 2, "xT": 1}),
                               2 * WEIGHTS["xG"] + WEIGHTS["xT"])

    def test_invalid(self):
        for features in ({"carry_xT": 1}, {"xG": float("nan")}):
            with self.assertRaises(ValueError):
                contribution(features)
