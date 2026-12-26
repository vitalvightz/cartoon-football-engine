import copy
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from stats.analytics import analyse, attach_analytics, season_totals
from stats.player_ratings import rate_players
from ratings import match_rating


class TestAnalytics(unittest.TestCase):
    def setUp(self):
        self.report = dict(home='A', away='B', score=[1, 0], stats={
            'A/P': dict(minutes=90, goals=1, tackles=2),
            'A/Q': dict(minutes=90, interceptions=2),
            'B/K': dict(minutes=90, saves=1, goals_conceded=1)},
            shot_events=[dict(action_order=2, team='A', player='P', type='open_play')],
            pass_events=[dict(action_order=1, shot_index=0, team='A', player='Q',
                              player_id='A/Q', recipient='P', completed=True,
                              start_xy=[0, 34], end_xy=[105, 34])],
            dribble_events=[dict(team='A', player='A/P', completed=True,
                                 start_xy=[0, 34], end_xy=[105, 34])], action_events=[])
        for st in self.report['stats'].values():
            for field in ('passes_completed passes interceptions tackles aerials tackle_attempts aerial_attempts key_passes assists dribbles_completed dribbles goals on_target big_chances_missed penalties_missed saves xg_faced goals_conceded yellow red penalties_conceded errors_to_shot errors_to_goal xg xa').split():
                st.setdefault(field, 0)
        self.positions = {'A/P': 'ST', 'A/Q': 'CM', 'B/K': 'GK'}
        self.prediction = dict(model='basic', predictions=[dict(action_order=2, xg=.25)])
        self.grid = [[x / 100 for x in range(12)] for _ in range(8)]

    def analytics(self):
        return analyse(self.report, self.positions, self.prediction, self.grid)

    def season(self):
        return dict(players={k: dict(pos=v) for k, v in self.positions.items()}, history=[])

    def test_totals_and_identity(self):
        original = copy.deepcopy(self.report)
        a = self.analytics()
        self.assertEqual(self.report, original)
        self.assertEqual(a['status'], 'complete')
        self.assertEqual(a['players']['A/P']['xg'], .25)
        self.assertEqual(a['players']['A/P']['xt_net'], .11)
        self.assertEqual(a['players']['A/Q']['xg_assisted'], .25)
        self.assertEqual(a['teams']['A']['xt_net'], .22)
        self.assertEqual(a['teams']['B']['xg'], 0)
        self.assertNotIn('A/A/P', a['players'])
        saved = dict(self.report, analytics=a)
        total = season_totals([saved, saved, {}])
        self.assertEqual(total['coverage'], {'complete': 2, 'not_run': 1})
        self.assertEqual(total['groups'][0]['players']['A/P']['xg'], .5)

    def test_partial_and_invalid(self):
        self.prediction['predictions'] = []
        a = self.analytics()
        self.assertEqual(a['status'], 'partial')
        self.assertEqual(a['coverage']['shots_predicted'], 0)
        self.assertEqual(rate_players(self.report, a, [])['players'], {})
        self.prediction['predictions'] = [dict(action_order=2, xg=1.5)]
        with self.assertRaises(ValueError):
            self.analytics()

    def test_ratings_reference_and_ties(self):
        a = self.analytics()
        a['ratings'] = rate_players(self.report, a, [])
        self.assertIn('rating', a['ratings']['players']['A/P'])
        self.assertNotIn('percentile', a['ratings']['players']['A/P'])
        old = dict(analytics=a)
        ratings = rate_players(self.report, a, [old] * 30)['players']
        self.assertEqual(ratings['A/P']['percentile'], 50)
        self.assertEqual(ratings['A/P']['reference_apps'], 30)
        self.assertEqual(ratings['B/K']['role'], 'GK')
        a['ratings']['players'] = ratings
        totals = season_totals([old])['groups'][0]['players']['A/P']
        self.assertEqual(totals['mean_rating_percentile'], 50)
        self.report['stats']['A/P']['minutes'] = 10
        self.assertNotIn('percentile', rate_players(self.report, a, [old] * 30)['players']['A/P'])
        a['status'] = 'partial'
        self.assertFalse(rate_players(self.report, a, [old] * 30)['players'])

    def test_preserve_legacy_penalties(self):
        st = self.report['stats']['A/P']
        neutral = dict(xg=st['xg'], xg_assisted=st['xa'], xt_net=0)
        self.assertEqual(match_rating(st, 'ST', 1, 0), match_rating(st, 'ST', 1, 0, analytics=neutral))
        before = match_rating(st, 'ST', 1, 0, analytics=neutral)
        st['yellow'] = 1
        self.assertLess(match_rating(st, 'ST', 1, 0, analytics=neutral), before)

    def test_sparse_stats_and_keeper_attribution(self):
        self.report['stats']['A/P'] = dict(minutes=90, goals=1)
        self.report['shot_events'][0].update(keeper_id='B/K', keeper_xg_counted=True)
        a = self.analytics()
        self.assertEqual(a['players']['B/K']['xg_faced'], .25)
        grades = rate_players(self.report, a, [])['players']
        self.assertIn('A/P', grades)
        self.assertGreater(grades['B/K']['rating'], grades['B/K']['legacy_rating'])
        self.report['shot_events'][0]['keeper_xg_counted'] = False
        self.assertEqual(self.analytics()['players']['B/K']['xg_faced'], 0)
        self.report['shot_events'][0].update(keeper_id='unknown', keeper_xg_counted=True)
        self.assertNotIn('xg_faced', self.analytics()['players']['B/K'])
        del self.report['shot_events'][0]['keeper_xg_counted']
        self.assertNotIn('xg_faced', self.analytics()['players']['B/K'])

    def test_model_missed_chances(self):
        shot = self.report['shot_events'][0]
        shot['outcome'] = 'wide'
        self.prediction['predictions'][0]['xg'] = .5
        a = self.analytics()
        self.assertEqual(a['players']['A/P']['model_big_chances_missed'], 1)
        grades = rate_players(self.report, a, [])['players']['A/P']
        self.assertLess(grades['rating'], grades['legacy_rating'])
        shot['type'] = 'penalty'
        self.assertEqual(self.analytics()['players']['A/P']['model_big_chances_missed'], 0)
        shot['type'] = 'open_play'
        shot['outcome'] = 'goal'
        self.assertEqual(self.analytics()['players']['A/P']['model_big_chances_missed'], 0)

    def test_rating_versions(self):
        a = self.analytics()
        a['ratings'] = rate_players(self.report, a, [])
        old = copy.deepcopy(a)
        old['ratings'] = dict(method='position_percentile_v1_experimental',
                              players={'A/P': dict(percentile=50)})
        groups = season_totals([dict(analytics=a), dict(analytics=old)])['groups']
        self.assertEqual(len(groups), 2)
        self.assertEqual(groups[1]['players']['A/P']['mean_rating_percentile'], 50)

    def test_worker_configuration_and_failure(self):
        season = self.season()
        with patch.dict(os.environ, {}, clear=True):
            self.assertIs(attach_analytics(self.report, season), self.report)
            self.assertNotIn('analytics', self.report)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'grid.json'
            path.write_text(json.dumps(self.grid))
            argv = [sys.executable, '-c', 'import sys; sys.stdin.read(); print(' + repr(json.dumps(self.prediction)) + ')']
            with patch.dict(os.environ, dict(FOOTBALL_XG_COMMAND=json.dumps(argv), FOOTBALL_XT_GRID=str(path))):
                original = copy.deepcopy(self.report)
                report = attach_analytics(self.report, season)
                self.assertEqual(report['analytics']['status'], 'complete')
                self.assertIn('playerank_v7c', report['analytics'])
                self.assertEqual({k:v for k,v in report.items() if k != 'analytics'}, original)
            with patch.dict(os.environ, dict(FOOTBALL_XG_COMMAND='[]', FOOTBALL_XT_GRID=str(path))):
                self.assertEqual(attach_analytics(self.report, season)['analytics']['status'], 'error')

