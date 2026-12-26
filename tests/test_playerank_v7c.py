import copy
import unittest

from stats.playerank_v7c import MODEL, playerank, score_actions


class TestPlayerRankV7c(unittest.TestCase):
    def test_exact_frozen_weights(self):
        self.assertEqual(len(MODEL['weights']), 158)
        w = MODEL['weights']
        self.assertAlmostEqual(score_actions({'Shot attempt': 2, 'xG': .7}, 'Forward'),
                               2 * (w['Shot attempt'] + w['Forward|Shot attempt']) + .7*w['xG'])

    def test_pass_only_and_team_sum(self):
        report = dict(home='A', away='B', stats={'A/P': {'minutes': 90}, 'B/Q': {'minutes': 90}},
                      pass_events=[
                          dict(player_id='A/P', team='A', player='P', technique='short',
                               completed=True, start_xy=[0, 34], end_xy=[105, 34]),
                          dict(player_id='A/P', team='A', player='P', technique='short',
                               restart='goal_kick', completed=True, start_xy=[0, 34], end_xy=[105, 34])],
                      dribble_events=[dict(player_id='A/P', completed=True)],
                      tackle_events=[dict(defender='B/Q', attacker='A/P', outcome='won')])
        analytics = dict(coverage=dict(shots=1, shots_predicted=1), positions={'A/P': 'ST', 'B/Q': 'CB'},
                         players={'A/P': dict(shots=1, xg=.4), 'B/Q': dict(shots=0, xg=0)})
        grid = [[x/100 for x in range(12)] for _ in range(8)]
        original = copy.deepcopy(report)
        result = playerank(report, analytics, grid)
        self.assertEqual(result['status'], 'mapped')
        expected = score_actions({'Simple pass accurate': 1, 'Goal kick': 1,
                                  'Ground attacking duel lost': 1, 'Shot attempt': 1, 'xG': .4, 'xT': .11}, 'Forward')
        self.assertAlmostEqual(result['players']['A/P']['score'], expected)
        self.assertAlmostEqual(result['teams']['A'], expected + MODEL['intercept'])
        self.assertEqual(report, original)
        analytics['coverage']['shots_predicted'] = 0
        self.assertEqual(playerank(report, analytics, grid)['players'], {})
