"""Regression tests for single-source-of-truth match reports and diagnostic sidecars."""
import contextlib
import copy
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main

from league import (
    attach_diagnostics,
    compact_report,
    diagnostics_dir_for,
    extract_diagnostics,
    load_diagnostics,
    load_game,
    player_totals,
    save_game,
    table,
)
from players import new
from stats.spadl import action_events, action_rows


def _sample_report():
    p0 = {
        "action_order": 0,
        "time_s": 10.0,
        "team": "Omnitrix",
        "player": "Ben 10",
        "player_id": "Omnitrix/Ben 10",
        "start_xy": [20.0, 34.0],
        "end_xy": [40.0, 30.0],
        "completed": True,
        "contact_shadow": {"action": "short_pass", "terminal": {"kind": "controlled"}},
    }
    d0 = {
        "action_order": 1,
        "time_s": 12.0,
        "team": "Omnitrix",
        "player": "Omnitrix/Ben 10",
        "start_xy": [40.0, 30.0],
        "end_xy": [50.0, 32.0],
        "completed": True,
    }
    s0 = {
        "action_order": 2,
        "time_s": 15.0,
        "team": "Omnitrix",
        "player": "Ben 10",
        "shot_xy": [92.0, 34.0],
        "body_part": "foot",
        "outcome": "goal",
        "contact_shadow": {"action": "shot", "keeper_contact": None},
    }
    return {
        "day": 1,
        "home": "Omnitrix",
        "away": "Titans",
        "score": [1, 0],
        "pass_events": [p0],
        "dribble_events": [d0],
        "shot_events": [s0],
        "tackle_events": [],
        "stats": {"Omnitrix/Ben 10": {"goals": 1, "passes": 1, "passes_completed": 1}},
    }


class MatchStorageTests(unittest.TestCase):
    def test_action_events_reconstructs_sorted_view_without_duplication(self):
        report = _sample_report()
        self.assertNotIn("action_events", report)
        derived = action_events(report)
        self.assertEqual([item["kind"] for item in derived], ["pass", "dribble", "shot"])
        self.assertEqual([item["event"]["action_order"] for item in derived], [0, 1, 2])
        rows, skipped = action_rows(report)
        self.assertEqual(skipped, [])
        self.assertEqual([row["type_name"] for row in rows], ["pass", "take_on", "shot"])

    def test_action_events_preserves_legacy_inline_list(self):
        legacy = {
            "action_events": [
                {"kind": "pass", "event": {"action_order": 5, "time_s": 1.0, "team": "A", "start_xy": [1, 2], "end_xy": [3, 4], "completed": True}}
            ]
        }
        self.assertIs(action_events(legacy), legacy["action_events"])
        rows, skipped = action_rows(legacy)
        self.assertEqual(skipped, [])
        self.assertEqual(rows[0]["action_order"], 5)

    def test_extract_and_attach_diagnostics_is_lossless(self):
        report = _sample_report()
        original = copy.deepcopy(report)
        diagnostics = extract_diagnostics(report)
        self.assertNotIn("contact_shadow", report["pass_events"][0])
        self.assertNotIn("contact_shadow", report["shot_events"][0])
        self.assertEqual(set(diagnostics), {"pass_events", "shot_events"})
        restored = attach_diagnostics(report, diagnostics)
        self.assertEqual(restored, original)

    def test_save_game_migrates_legacy_save_losslessly(self):
        state = new()
        report = _sample_report()
        original_report = copy.deepcopy(report)
        # Simulate a legacy save with duplicated action_events and inline contact_shadow.
        report["action_events"] = copy.deepcopy(action_events(report))
        state["history"] = [report]
        state["day"] = 1

        before_table = table(state)
        before_totals = player_totals(state)

        with tempfile.TemporaryDirectory() as tmp:
            save_path = Path(tmp) / "save.json"
            save_path.write_text(json.dumps(state, indent=2), encoding="utf-8")

            loaded_legacy = load_game(save_path)
            self.assertEqual(table(loaded_legacy), before_table)
            self.assertEqual(player_totals(loaded_legacy), before_totals)

            save_game(save_path, loaded_legacy)
            raw = save_path.read_text(encoding="utf-8")
            self.assertNotIn("\n", raw)

            reloaded = load_game(save_path)
            saved_report = reloaded["history"][0]
            self.assertNotIn("action_events", saved_report)
            self.assertNotIn("contact_shadow", saved_report["pass_events"][0])
            self.assertNotIn("contact_shadow", saved_report["shot_events"][0])
            self.assertIn("diagnostics_ref", saved_report)
            self.assertEqual(table(reloaded), before_table)
            self.assertEqual(player_totals(reloaded), before_totals)

            diag_file = save_path.parent / saved_report["diagnostics_ref"]
            self.assertTrue(diag_file.exists())
            self.assertTrue(str(diag_file).startswith(str(diagnostics_dir_for(save_path))))

            loaded_diag = load_diagnostics(save_path, saved_report)
            restored = attach_diagnostics(saved_report, loaded_diag)
            restored.pop("diagnostics_ref", None)
            self.assertEqual(restored, original_report)

    def test_compact_report_is_idempotent(self):
        report = _sample_report()
        with tempfile.TemporaryDirectory() as tmp:
            diag_dir = Path(tmp) / "save.diagnostics"
            compact_report(report, diag_dir)
            ref = report["diagnostics_ref"]
            content = (Path(tmp) / ref).read_bytes()
            compact_report(report, diag_dir)
            self.assertEqual(report["diagnostics_ref"], ref)
            self.assertEqual((Path(tmp) / ref).read_bytes(), content)

    def test_missing_sidecar_fails_loudly(self):
        state = new()
        state["history"] = [_sample_report()]
        state["day"] = 1
        with tempfile.TemporaryDirectory() as tmp:
            save_path = Path(tmp) / "save.json"
            save_game(save_path, state)
            reloaded = load_game(save_path)
            saved_report = reloaded["history"][0]
            sidecar = save_path.parent / saved_report["diagnostics_ref"]
            sidecar.unlink()
            with self.assertRaises(FileNotFoundError):
                load_diagnostics(save_path, saved_report)
            with self.assertRaises(FileNotFoundError):
                save_game(save_path, reloaded)
            with self.assertRaises(ValueError):
                attach_diagnostics(saved_report, {})

    def test_attach_diagnostics_rejects_mismatched_targets(self):
        report = _sample_report()
        with self.assertRaises(KeyError):
            attach_diagnostics(report, {"missing_events": {"0": {}}})
        with self.assertRaises(IndexError):
            attach_diagnostics(report, {"pass_events": {"99": {}}})

    def test_sidecar_write_failure_preserves_inline_diagnostics(self):
        from unittest.mock import patch

        report = _sample_report()
        with tempfile.TemporaryDirectory() as tmp:
            with patch("league.save_diagnostics", side_effect=OSError("disk full")):
                with self.assertRaises(OSError):
                    compact_report(report, Path(tmp) / "save.diagnostics")
        self.assertIn("contact_shadow", report["pass_events"][0])
        self.assertIn("contact_shadow", report["shot_events"][0])
        self.assertNotIn("diagnostics_ref", report)


class SeasonSavingTests(unittest.TestCase):
    def test_a_stopped_season_carries_on_from_the_last_whole_round(self):
        def play(path, stop_after=None):
            played = []

            def match(s, h, a, r):
                if len(played) == stop_after:
                    raise KeyboardInterrupt
                played.append((h, a))
                s["players"][s["teams"][h][0]]["apps"] += 1
                return dict(day=s["day"], home=h, away=a, score=[r.randrange(5), r.randrange(5)], stats={})
            with patch("engine.match", match), patch("sys.argv", ["main.py", "season", "--save", str(path)]), \
                    contextlib.redirect_stdout(io.StringIO()):
                main.main()
            return played

        with tempfile.TemporaryDirectory() as tmp:
            whole, stopped = Path(tmp, "whole.json"), Path(tmp, "stopped.json")
            fixtures = play(whole)
            with self.assertRaises(KeyboardInterrupt):
                play(stopped, stop_after=len(fixtures) // 2)
            rest = play(stopped)
            self.assertLessEqual(len(rest) - len(fixtures) // 2, 10)    # one round played again at most
            self.assertEqual(load_game(stopped), load_game(whole))


if __name__ == "__main__":
    unittest.main()
