import unittest
from unittest.mock import patch

from stats.playerank_ratings import ratings, reference


class RatingTests(unittest.TestCase):
    @patch("stats.playerank_ratings.playerank_report")
    def test_scale(self, score):
        score.return_value = {"players": {k: {"contribution": v}
                              for k, v in enumerate((-100, 0, 1, 2, 100, None))}}
        self.assertEqual(list(ratings({}, (0, 2)).values()), [1, 5.5, 6.5, 7.5, 10, None])

    @patch("stats.playerank_ratings.playerank_report")
    def test_reference(self, score):
        score.return_value = {"players": {"p": {"contribution": 1}}}
        with self.assertRaises(ValueError):
            reference([{"stats": {"p": {"minutes": 90}}}])


    @patch("stats.playerank_ratings.playerank_report")
    def test_reference_and_reuse(self, score):
        players = {str(i): {"contribution": i} for i in range(100)}
        scored = {"players": players}
        score.return_value = scored
        report = {"stats": {k: {"minutes": 90} for k in players}, "playerank_v7c": scored}
        baseline = reference([report])
        self.assertEqual(baseline, (24.25, 74.75))
        score.reset_mock()
        self.assertEqual(len(ratings(report, baseline)), 100)
        score.assert_not_called()
        for invalid in ((1, 1), (2, 1), (0, float("nan"))):
            with self.assertRaises(ValueError):
                ratings(report, invalid)
