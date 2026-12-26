import unittest
from unittest.mock import patch

from stats.playerank_ratings import ratings, reference


class RatingTests(unittest.TestCase):
    @patch("stats.playerank_ratings.samples")
    def test_scale(self, samples):
        samples.return_value = [("a", "Forward", 90, 49.5),
                                ("b", "Forward", 90, 100),
                                ("c", "Forward", 90, -1),
                                ("d", "Forward", 45, 100),
                                ("e", "Defender", 90, 100)]
        report = {"stats": dict.fromkeys("abcdef")}
        self.assertEqual(ratings(report, {"Forward": list(range(100))}),
                         dict(a=6.5, b=10, c=1, d=8.2, e=None, f=None))

    @patch("stats.playerank_ratings.samples")
    def test_reference(self, samples):
        samples.return_value = [("a", "Forward", 90, 2),
                                ("b", "Forward", 60, 1),
                                ("c", "Forward", 15, 3)]
        self.assertEqual(reference([{}]), {"Forward": [1, 2]})
