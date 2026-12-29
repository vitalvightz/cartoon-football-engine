import unittest
from copy import deepcopy
from stats.assisted_xg import assisted_xg


class TestAssistedXG(unittest.TestCase):
    def setUp(self):
        self.report = dict(home="A", away="B", shot_events=[
            dict(action_order=2, team="A", player="Shooter", type="open_play"),
            dict(action_order=4, team="A", player="Shooter", type="open_play")],
            pass_events=[dict(action_order=1, shot_index=0, team="A",
                player="Creator", player_id="p1", recipient="Shooter", completed=True),
                dict(action_order=3, shot_index=1, team="A",
                player="Creator", player_id="p1", recipient="Shooter", completed=True)])
        self.predictions = [dict(action_order=2, xg=.25), dict(action_order=4, xg=.5)]

    def test_totals_and_no_mutation(self):
        original = deepcopy(self.report)
        result = assisted_xg(self.report, self.predictions)
        self.assertEqual(result["players"], {"p1": .75})
        self.assertEqual(result["teams"], {"A": .75, "B": 0})
        self.assertEqual(self.report, original)

    def test_missing_prediction(self):
        result = assisted_xg(self.report, self.predictions[:1])
        self.assertEqual(result["skipped"], [1])
        self.assertEqual(result["players"], {"p1": .25})

    def test_incomplete_pass(self):
        self.report["pass_events"][0]["completed"] = False
        self.assertEqual(assisted_xg(self.report, self.predictions)["skipped"], [0])

    def test_duplicate_link(self):
        self.report["pass_events"][1]["shot_index"] = 0
        with self.assertRaises(ValueError):
            assisted_xg(self.report, self.predictions)

    def test_unassisted_shot(self):
        self.report["pass_events"] = []
        self.assertEqual(assisted_xg(self.report, self.predictions)["players"], {})

    def test_canonical_recipient_identity_over_display_name(self):
        p=self.report["pass_events"][0]
        shot=self.report["shot_events"][0]
        p.update(player="Same",recipient="Same",player_id="p1",recipient_id="p2")
        shot.update(player="Same",player_id="p2")
        self.assertEqual(assisted_xg(self.report,self.predictions)["players"]["p1"],.75)
        p["recipient_id"]="p3"
        self.assertEqual(assisted_xg(self.report,self.predictions)["skipped"],[0])
