from collections import Counter
from random import Random
import unittest

from duels import aerial_duel, ground_duel


class TestDuelStatistics(unittest.TestCase):
    def test_aerial_contest(self):
        stats = {k: Counter() for k in ('a', 'b')}
        events = []
        winner, _ = aerial_duel(lambda *args: False, Random(1), stats, 1, events, 'a', 'b', 'test', 1)
        self.assertEqual(winner, 'a')
        self.assertEqual(sum(s['aerial_duels'] for s in stats.values()), 2)
        self.assertEqual(sum(s['aerial_duels_won'] for s in stats.values()), 1)
        self.assertEqual(len(events), 1)

    def test_ground_contests(self):
        for outcome in ('won', 'lost', 'missed', 'foul', 'contained'):
            with self.subTest(outcome=outcome):
                stats = {k: Counter() for k in ('a', 'b')}
                events = []
                ground_duel(stats, 1, events, 'a', 'b', 'standing', outcome)
                self.assertEqual(sum(s['ground_duels'] for s in stats.values()), 2)
                self.assertEqual(sum(s['ground_duels_won'] for s in stats.values()), 1)
                self.assertEqual(stats['a']['tackles_total'], int(outcome in ('won', 'lost')))
                self.assertEqual(len(events), 1)
