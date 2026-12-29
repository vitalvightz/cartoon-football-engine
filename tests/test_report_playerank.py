import copy
import unittest
from unittest.mock import patch

from stats.report_playerank import playerank_report
from stats.playerank import WEIGHTS


class TestReportPlayerank(unittest.TestCase):
    def test_partial_report(self):
        report = dict(home="H", away="A", stats={"H/p": {}, "A/p": {}, "A/q": {}},
                      ratings={"H/p": 7, "A/p": 6, "A/q": 6},
                      player_positions={"H/p": "ST", "A/p": "ST"},
                      shot_events=[
                          dict(team="H", player="p", type="open_play", body_part="foot", shot_xy=[90, 30]),
                          dict(team="A", player="p", type="open_play", body_part="foot", shot_xy=[15, 38])],
                      pass_events=[
                          dict(team="H", player="p", completed=True, start_xy=[20, 34], end_xy=[90, 34]),
                          dict(team="H", player="p", completed=True, wyscout_event_name="Pass",
                               start_xy=[20, 34], end_xy=[90, 34])])
        original = copy.deepcopy(report)
        with patch("stats.report_playerank.shot_xg", return_value=.2) as predict:
            result = playerank_report(report)
        self.assertEqual(report, original)
        self.assertTrue(result["partial"])
        self.assertEqual(predict.call_args_list[0], predict.call_args_list[1])
        self.assertEqual(result["audit"]["shot_xg_scored"], 2)
        self.assertEqual(result["audit"]["pass_xt_unverified_class"], 1)
        self.assertEqual(result["audit"]["pass_xt_scored"], 1)
        self.assertIsNone(result["players"]["A/q"]["contribution"])
        self.assertEqual(result["players"]["H/p"]["existing_rating"], 7)
        self.assertAlmostEqual(result["players"]["A/p"]["contribution"],
                               WEIGHTS["Shot attempt"] + WEIGHTS["Forward|Shot attempt"] + .2 * WEIGHTS["xG"])

    def test_restart_excluded_from_xt(self):
        events = [dict(team="H", player="p", completed=True, technique="short",
                       stage="build_up", start_xy=[20, 34], end_xy=[90, 34],
                       wyscout_event_name="Pass", restart_type=kind)
                  for kind in ("goal_kick", "corner", "indirect_free_kick", "throw_in")]
        events.append(dict(events[0], restart_type=None))
        result = playerank_report(dict(home="H", away="A", stats={"H/p": {}}, pass_events=events))
        self.assertEqual(result["audit"]["pass_xt_scored"], 1)
        self.assertEqual(result["audit"]["pass_xt_unverified_class"], 4)

    def test_kickoff_delivery_counts_as_pass_but_not_open_play_xt(self):
        events = [dict(team="H", player="p", completed=complete, technique="short",
                       stage="build_up", start_xy=[52.5, 34], end_xy=[50, 34],
                       wyscout_event_name=name, restart_type="kick_off")
                  for complete, name in ((True, "Free Kick"), (False, "Pass"))]
        for model in ("V7c", "V8", "V8.1"):
            with self.subTest(model=model):
                result = playerank_report(dict(home="H", away="A", stats={"H/p": {}}, pass_events=events), model)
                features = result["players"]["H/p"]["features"]
                self.assertEqual(features["Simple pass accurate"], 1)
                self.assertEqual(features["Simple pass inaccurate"], 1)
                self.assertEqual(result["audit"]["pass_subtype_mapped"], 2)
                self.assertEqual(result["audit"]["pass_xt_unverified_class"], 1)
                self.assertNotIn("pass_xt_scored", result["audit"])

    def test_key_pass(self):
        shot = dict(team="H", player="q", type="open_play", body_part="foot",
                    shot_xy=[95, 34], origin="delivery", outcome="saved")
        delivery = dict(team="H", player="p", recipient="q", completed=True,
                        technique="through_ball", stage="chance_creation", shot_index=0,
                        start_xy=[70, 34], end_xy=[95, 34])
        report = dict(home="H", away="A", stats={"H/p": {}, "H/q": {}},
                      shot_events=[shot], pass_events=[delivery, delivery.copy()])
        with patch("stats.report_playerank.shot_xg", return_value=.4):
            result = playerank_report(report)
            self.assertEqual(result["audit"]["key_pass_mapped"], 1)
            self.assertEqual(result["players"]["H/p"]["features"]["Key pass"], 1)
            for change in ({"outcome": "goal"}, {"origin": "second_ball"}, {"player": "p"}):
                report["shot_events"] = [dict(shot, **change)]
                self.assertNotIn("key_pass_mapped", playerank_report(report)["audit"])
            report["shot_events"] = [shot]
            report["pass_events"] = [dict(delivery, goal_assist=True)]
            self.assertNotIn("key_pass_mapped", playerank_report(report)["audit"])
        report["pass_events"] = [delivery]
        for technique, threshold in (("through_ball", .02), ("short", .07),
                                     ("chipped", .03), ("ground_cross", .03), ("switch", .07)):
            report["pass_events"] = [dict(delivery, technique=technique, delivery_height="ground")]
            with self.subTest(technique=technique):
                with patch("stats.report_playerank.shot_xg", return_value=threshold - .001):
                    self.assertNotIn("key_pass_mapped", playerank_report(report)["audit"])
                with patch("stats.report_playerank.shot_xg", return_value=threshold):
                    self.assertEqual(playerank_report(report)["audit"]["key_pass_mapped"], 1)

    def test_key_pass_uses_recipient_id_when_supplied(self):
        shot=dict(team="H",player="Same",player_id="H/q",type="open_play",body_part="foot",
                  shot_xy=[95,34],origin="delivery",outcome="saved")
        delivery=dict(team="H",player="Same",player_id="H/p",recipient="Same",recipient_id="H/q",
                      completed=True,technique="through_ball",stage="chance_creation",shot_index=0,
                      start_xy=[70,34],end_xy=[95,34])
        report=dict(home="H",away="A",stats={"H/p":{},"H/q":{}},shot_events=[shot],pass_events=[delivery])
        with patch("stats.report_playerank.shot_xg",return_value=.4):
            self.assertEqual(playerank_report(report)["audit"]["key_pass_mapped"],1)
            delivery["recipient_id"]="H/other"
            self.assertNotIn("key_pass_mapped",playerank_report(report)["audit"])

    def test_ground_duel_recovery(self):
        report = dict(home="H", away="A", stats={"H/p": {}, "A/p": {}, "A/q": {}},
                      tackle_events=[dict(attacker="H/p", defender="A/p", outcome="won", recovery_player="A/q"),
                                     dict(attacker="H/p", defender="A/p", outcome="won", recovery_player="A/p"),
                                     dict(attacker="H/p", defender="A/p", outcome="lost", recovery_player="H/p"),
                                     dict(attacker="H/p", defender="A/p", outcome="missed"),
                                     dict(attacker="H/p", defender="A/p", outcome="won")])
        result = playerank_report(report)
        self.assertEqual(result["audit"]["tackle_mapped"], 4)
        self.assertEqual(result["audit"]["tackle_unmapped"], 1)
        for player, action, counts in (("H/p", "Ground attacking duel ", (2, 1, 1)),
                                       ("A/p", "Ground defending duel ", (1, 2, 1))):
            for outcome, count in zip(("won", "lost", "neutral"), counts):
                if action + outcome in WEIGHTS:
                    self.assertEqual(result["players"][player]["features"][action + outcome], count)

    def test_switch_classification(self):
        events = [dict(team="H", player="p", technique="switch", stage="build_up",
                       completed=complete, delivery_height=height)
                  for complete, height in ((True, "ground"), (False, "high"), (True, None))]
        result = playerank_report(dict(home="H", away="A", stats={"H/p": {}}, pass_events=events))
        self.assertEqual(result["audit"]["pass_subtype_mapped"], 2)
        self.assertEqual(result["audit"]["switch_height_unknown"], 1)
        self.assertEqual(result["players"]["H/p"]["features"]["Simple pass accurate"], 1)
        self.assertEqual(result["players"]["H/p"]["features"]["High pass inaccurate"], 1)

    def test_free_kick_delivery(self):
        events = [dict(team="H", player="p", completed=True, stage="cross",
                       technique=technique, restart_type="indirect_free_kick")
                  for technique in ("short", "lofted_cross")]
        result = playerank_report(dict(home="H", away="A", stats={"H/p": {}},
                                       pass_events=events, restart_events=[dict(type="indirect_free_kick")]))
        self.assertEqual(result["audit"]["restart_delivery_mapped_Free Kick"], 1)
        self.assertEqual(result["audit"]["restart_delivery_mapped_Free kick cross"], 1)
        self.assertEqual(result["audit"]["restart_record_indirect_free_kick"], 1)
        self.assertNotIn("restart_unmapped", result["audit"])

    def test_launch_and_event_position(self):
        report = dict(home="H", away="A", stats={"H/p": {}},
                      player_positions={"H/p": "CB"},
                      pass_events=[dict(team="H", player="p", technique="chipped",
                                        stage="build_up", completed=True,
                                        wyscout_pass_subtype="Launch", position="GK")])
        features = playerank_report(report)["players"]["H/p"]["features"]
        self.assertEqual(features["Launch accurate"], 1)
        self.assertNotIn("High pass accurate", features)
        self.assertNotIn("Defender|Launch accurate", features)
        if "Goalkeeper|Launch accurate" in WEIGHTS:
            self.assertEqual(features["Goalkeeper|Launch accurate"], 1)

    def test_save_attribution(self):
        report = dict(home="H", away="A", stats={"H/p": {}, "A/g": {"saves": 2}},
                      shot_events=[dict(team="H", player="p", outcome="saved", save_player_id="A/g"),
                                   dict(team="H", player="p", outcome="saved")])
        result = playerank_report(report)
        self.assertEqual(result["audit"]["save_mapped"], 1)
        self.assertEqual(result["audit"]["save_unmapped"], 1)
        self.assertEqual(result["players"]["A/g"]["features"]["Successful save attempt"], 1)

    def test_future_event_types(self):
        report = dict(home="H", away="A", stats={"H/p": {}, "A/p": {}},
                      pass_events=[dict(team="H", player="p", stage="build_up", technique=kind, completed=True)
                                   for kind in ("head_pass", "hand_pass", "launch")],
                      loose_ball_duel_events=[dict(player="H/p", opponent="A/p", outcome="won")])
        result = playerank_report(report)
        for action in ("Head pass accurate", "Hand pass accurate", "Launch accurate", "Ground loose ball duel won"):
            self.assertEqual(result["players"]["H/p"]["features"][action], 1)
        self.assertEqual(result["players"]["A/p"]["features"]["Ground loose ball duel lost"], 1)

    def test_loose_ball_duel_pairing(self):
        report = dict(home='H', away='A', stats={'H/p': {}, 'A/p': {}},
                      loose_ball_duel_events=[dict(player='H/p', opponent='A/p', outcome='lost')])
        result = playerank_report(report)
        self.assertEqual(result['audit']['loose_ball_duel_mapped'], 1)
        self.assertEqual(result['players']['H/p']['features']['Ground loose ball duel lost'], 1)
        self.assertEqual(result['players']['A/p']['features']['Ground loose ball duel won'], 1)

    def test_two_cautions_in_same_minute_keep_first_booking(self):
        from collections import Counter
        from discipline import caution_player, dismiss

        player = {"name": "p", "ban": 0, "yellows": 0}
        other = {"name": "q", "ban": 0, "yellows": 0}
        players = {"H/p": player, "A/q": other}
        stats = {key: Counter() for key in players}
        lineup = [["H/p"], ["A/q"]]
        events = []
        sides = ["H", "A"]
        for _ in range(2):
            caution_player(stats, players.__getitem__, events, 80, sides, lineup, "H/p", 0, "holding")
        dismiss(stats, players.__getitem__, events, 80, sides, lineup, "A/q", 1, "serious foul play", 3)

        report = dict(home="H", away="A", stats=stats, events=events)
        result = playerank_report(report)["players"]
        self.assertEqual(stats["H/p"]["yellow"], 2)
        self.assertEqual(result["H/p"]["features"]["Yellow card"], 1)
        self.assertEqual(result["H/p"]["features"]["Second yellow"], 1)
        self.assertEqual(result["A/q"]["features"]["Red card"], 1)

    def test_match_event_consistency(self):
        import engine
        import random
        home, away = engine.fixtures()[0][0]
        report = engine.match(engine.new(), home, away, random.Random(0))
        stats = report["stats"]
        for team in (home, away):
            players = [st for k, st in stats.items() if k.startswith(team + "/")]
            for action in ("shots", "saves", "passes", "passes_completed"):
                self.assertEqual(report["team_stats"][team].get(action, 0),
                                 sum(st.get(action, 0) for st in players))
        for k, st in stats.items():
            self.assertEqual(st.get("saves", 0),
                             sum(e.get("outcome") == "saved" and e.get("save_player_id") == k
                                 for e in report["shot_events"]), k)
        # Reconcile independent event records, not only team sums of the same counters.
        passes=report["pass_events"]; shots=report["shot_events"]
        dribbles=report["dribble_events"]; tackles=report["tackle_events"]
        aerials=report["aerial_events"]; defenses=report["defensive_events"]
        from collections import Counter
        per_player_offsides=Counter(p["offside_player_id"] for p in passes if p.get("outcome")=="offside")
        for k, st in stats.items():
            pp=[p for p in passes if p["player_id"]==k and p["stage"]!="cross" and p["technique"]!="throw_in"]
            ss=[p for p in shots if p["player_id"]==k]
            dd=[p for p in dribbles if p["player"]==k]
            self.assertEqual(st.get("passes",0),len(pp),k)
            self.assertEqual(st.get("passes_completed",0),sum(p["completed"] for p in pp),k)
            self.assertEqual(st.get("dribbles",0),len(dd),k)
            self.assertEqual(st.get("dribbles_completed",0),sum(p["completed"] for p in dd),k)
            self.assertEqual(st.get("shots",0),len(ss),k)
            self.assertAlmostEqual(st.get("xg",0),sum(p["xg"] for p in ss))
            self.assertEqual(st.get("on_target",0),sum(p["outcome"] in ("goal","saved") for p in ss))
            self.assertEqual(st.get("shots_blocked",0),sum(p["outcome"]=="blocked" for p in ss))
            self.assertEqual(st.get("ground_duels",0),sum(k in (p["defender"],p["attacker"]) for p in tackles))
            self.assertEqual(st.get("tackles",0),sum(p["defender"]==k and p["outcome"]=="won" for p in tackles))
            self.assertEqual(st.get("aerial_duels",0),sum(k in (p["winner"],p["loser"]) for p in aerials))
            self.assertEqual(st.get("aerial_duels_won",0),sum(p["winner"]==k for p in aerials))
            self.assertEqual(st.get("offsides",0),per_player_offsides[k])
            for technique,n in Counter(p["technique"] for p in defenses if p["player"]==k).items():
                self.assertEqual(st.get(technique,0),n,(k,technique))
        for p in passes:
            physical=p.get("contact_shadow",{}).get("outcomes",{}).get("mid_mass",{})
            if p["stage"]=="build_up" and "touches" in physical:
                holder=physical["holder"]
                # Check the contract against the independent recorded contacts.
                same_team=bool(holder and holder.startswith(p["team"]+"/"))
                clean=all(x["player"].startswith(p["team"]+"/") for x in physical["touches"])
                self.assertEqual(p["completed"],same_team and holder!=p["player_id"] and clean)
                if p["completed"]:
                    self.assertEqual(p["recipient_id"],holder)
                self.assertEqual(p["actual_holder"],holder)
        for i,team in enumerate((home,away)):
            self.assertEqual(report["score"][i],sum(g["team"]==team for g in report["goals"]))
            self.assertAlmostEqual(report["xg"][i],round(sum(s["xg"] for s in shots if s["team"]==team),2))
            self.assertEqual(report["possession"][i],round(100*report["possession_counts"][i]/sum(report["possession_counts"])))
        self.assertEqual(report["possession_basis"],"attack_starts")
        self.assertEqual(len({p["action_order"] for p in passes+shots+dribbles}),len(passes+shots+dribbles))
        original = copy.deepcopy(report)
        with patch("stats.report_playerank.shot_xg", return_value=.2):
            result = playerank_report(report)
        self.assertEqual(report, original)
        self.assertEqual(result["audit"].get("save_mapped", 0),
                         sum(st.get("saves", 0) for st in stats.values()))

    def test_v8_1(self):
        shot = dict(team="H", player="p", type="open_play", body_part="foot", shot_xy=[90, 30], xg=.2)
        report = dict(home="H", away="A", player_positions={"H/p": "ST", "A/g": "GK", "A/d": "CB"},
                      stats={"H/p": {"goals": 1}, "A/g": {"xg_faced": .6, "goals_conceded": 2}, "A/d": {}},
                      shot_events=[dict(shot, outcome="goal"), dict(shot, outcome="wide"),
                                   dict(shot, outcome="saved", save_player_id="A/g")],
                      defensive_events=[dict(technique="interceptions", player="A/d")])
        score = {m: {k: row["contribution"] for k, row in playerank_report(report, m)["players"].items()}
                 for m in ("V8", "V8.1")}
        # Three chances of .2, one scored; one of the two goals he let in was an own goal.
        self.assertAlmostEqual(score["V8.1"]["H/p"], .25 + .6*.10)
        self.assertAlmostEqual(score["V8.1"]["A/g"], .15*(.6 - 1))
        self.assertAlmostEqual(score["V8.1"]["A/d"], .005)
        self.assertAlmostEqual(score["V8"]["H/p"], .25 - .6*.10)
        self.assertAlmostEqual(score["V8"]["A/g"], .036)
        self.assertNotIn("xG faced", playerank_report(report, "V8")["players"]["A/g"]["features"])
        with self.assertRaises(ValueError):
            playerank_report(report, "V9")
