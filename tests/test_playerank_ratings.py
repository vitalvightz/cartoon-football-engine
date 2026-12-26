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
