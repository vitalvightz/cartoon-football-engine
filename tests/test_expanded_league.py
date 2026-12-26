import unittest
from collections import Counter
from players import new, ROSTERS, BENCHES
from tactics import MANAGERS, TACTICS, START_SHAPES
from league import fixtures

class ExpandedLeagueTests(unittest.TestCase):
    def test_squads(self):
        state = new()
        self.assertEqual(len(ROSTERS), 20)
        self.assertEqual(len(state['players']), 404)
        for team in ROSTERS:
            self.assertEqual(len(state['teams'][team]), 11)
            self.assertIn(len(BENCHES[team].split(',')), range(7, 12))
            self.assertGreaterEqual(sum(p['pos'] == 'GK' for k, p in state['players'].items() if k.startswith(team + '/')), 2)
            self.assertIn(team, MANAGERS)
            self.assertIn(team, TACTICS)
            self.assertIn(team, START_SHAPES)
    def test_fixtures(self):
        rounds = fixtures()
        self.assertEqual(len(rounds), 38)
        for games in rounds:
            self.assertEqual(len(games), 10)
            self.assertEqual(set(t for game in games for t in game), set(ROSTERS))
        counts = Counter(game for games in rounds for game in games)
        self.assertEqual(len(counts), 380)
        self.assertTrue(all(n == 1 for n in counts.values()))
