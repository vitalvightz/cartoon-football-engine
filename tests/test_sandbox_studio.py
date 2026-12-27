"""Software behaviour tests for the Football Physics Sandbox Local Web Studio."""
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VIZ = ROOT / 'tools' / 'viz'
if str(VIZ) not in sys.path:
    sys.path.insert(0, str(VIZ))

import controls
import geometry
import mesh


class SandboxStudioTests(unittest.TestCase):
    def test_archetypes_complete_and_idempotent(self):
        required = {
            'Speedster', 'Powerhouse', 'Explosive', 'Agile',
            'Tall and lean', 'Short and stocky', 'Balanced',
            'Endurance runner', 'Technically gifted', 'Physically weak',
        }
        self.assertTrue(required.issubset(controls.ARCHETYPES.keys()))
        original = copy.deepcopy(controls.ARCHETYPES['Speedster'])
        cfg = controls.default_config()
        for _ in range(8):
            cfg['players']['a'].update(copy.deepcopy(controls.ARCHETYPES['Speedster']))
        self.assertEqual(cfg['players']['a']['ratings'], original['ratings'])
        self.assertEqual(cfg['players']['b']['archetype'], 'Balanced')

    def test_all_eight_preset_categories_discovered_and_editable(self):
        presets = controls.discover_presets()
        cats = {p['category'] for p in presets}
        self.assertEqual(cats, set(controls.CATEGORY_ORDER))
        self.assertGreaterEqual(len(presets), 80)

        # Load a scenes.py preset and an engine preset, edit both, and run
        for pid in ('slide_scissors', 'eng_driven_shot_keeper'):
            extracted = controls.extract_preset_config(pid)
            cfg = extracted['config']
            cfg['duration_s'] = 0.8
            cfg['players']['a']['ratings']['strength'] = 91
            cfg['use_preset_script'] = False
            rows, pushes, meta = controls.simulate_config(cfg)
            buf, ov, tel = geometry.pack_simulation(rows, pushes, fps=30, detail='fast', action_meta=meta)
            self.assertGreater(len(ov['times']), 10)
            self.assertEqual(buf.shape[1], 10)
            self.assertIn('a', tel['players'])

    def test_straight_sprint_turn_rate_and_telemetry(self):
        cfg = controls.extract_preset_config('eng_sprint_30m')['config']
        cfg['player_count'] = 1
        cfg['duration_s'] = 2.5
        rows, pushes, meta = controls.simulate_config(cfg)
        _, _, tel = geometry.pack_simulation(rows, pushes, fps=30, detail='fast', action_meta=meta)
        pa = tel['players']['a']
        self.assertGreater(pa['peak_speed_kmh'], 25.0)
        self.assertIsNotNone(pa['splits_s']['10m'])
        self.assertIsNotNone(pa['stride']['mean_stride_length_m'])
        self.assertIsNotNone(pa['stride']['mean_gct_ms'])
        # Straight-line sprint must not have wrap-around 86400 deg/s artefact
        self.assertLess(pa['turning']['peak_turn_rate_dps'], 15.0)

    def test_three_players_and_unique_non_overlapping_video_export(self):
        cfg = controls.default_config()
        cfg['player_count'] = 3
        cfg['duration_s'] = 0.6
        rows, pushes, meta = controls.simulate_config(cfg)
        buf, ov, tel = geometry.pack_simulation(rows, pushes, fps=30, detail='fast', action_meta=meta)
        self.assertEqual(set(tel['players'].keys()), {'a', 'b', 'c'})

        exporter = mesh.VideoExporter()
        out1 = exporter.export_headless_mp4(buf, ov, cfg, width=320, height=180)
        out2 = exporter.export_headless_mp4(buf, ov, cfg, width=320, height=180)
        try:
            self.assertTrue(out1.exists() and out2.exists())
            self.assertNotEqual(out1.name, out2.name)
            self.assertGreater(out1.stat().st_size, 800)
        finally:
            out1.unlink(missing_ok=True)
            out2.unlink(missing_ok=True)


if __name__ == '__main__':
    unittest.main()
