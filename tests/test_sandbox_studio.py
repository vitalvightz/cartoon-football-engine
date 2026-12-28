"""Software behaviour tests for the Football Physics Sandbox Local Web Studio."""
import copy
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from physics import settings

ROOT = Path(__file__).resolve().parents[1]
VIZ = ROOT / 'tools' / 'viz'
if str(VIZ) not in sys.path:
    sys.path.insert(0, str(VIZ))

# The sandbox's tools switch the connected geometry on as they are imported, and unittest imports every test file before
# it runs any test: left on, the rest of the suite would be run with it.
with patch.object(settings, 'CONNECTED_LEG_GEOMETRY', settings.CONNECTED_LEG_GEOMETRY):
    import controls
    import geometry
    import mesh


class SwitchIsolationTests(unittest.TestCase):
    def test_finding_the_tests_leaves_the_switches_as_they_were(self):
        found = subprocess.run(
            [sys.executable, '-c', "import unittest; unittest.TestLoader().discover('tests', top_level_dir='.'); "
             "from physics import settings; print(settings.CONNECTED_LEG_GEOMETRY)"],
            cwd=ROOT, capture_output=True, text=True, check=True)
        self.assertEqual(found.stdout.split()[-1], 'False')


@patch.object(settings, 'CONNECTED_LEG_GEOMETRY', True)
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

    def test_benchmark_library_tiers_domains_and_exploratory_preservation(self):
        import scientific_benchmarks as benchmarks
        presets = controls.discover_presets()
        by_id = {p['id']: p for p in presets}
        self.assertGreaterEqual(len(presets), 130)
        for p in presets:
            self.assertIn(p.get('tier'), ('validated', 'estimate', 'exploratory'))
            if p['tier'] in ('validated', 'estimate'):
                bmk = p.get('benchmark')
                self.assertIsInstance(bmk, dict, p['id'])
                self.assertTrue(bmk.get('citation') and bmk.get('population') and bmk.get('protocol'), p['id'])
                self.assertTrue(bmk.get('limitations'), p['id'])
                self.assertGreaterEqual(len(bmk.get('checks', [])), 1, p['id'])
                for chk in bmk['checks']:
                    lo, hi = chk['range']
                    self.assertLess(lo, hi, f"{p['id']} must use an empirical range, not a point target")

        covered_domains = {
            dom
            for p in presets
            if p.get('benchmark')
            for dom in p['benchmark'].get('domains', ())
        }
        required_domains = {
            'sprinting', 'acceleration', 'braking', 'turning',
            'agility', 'jumping', 'balance', 'collisions', 'fatigue',
        }
        self.assertTrue(required_domains.issubset(covered_domains), covered_domains)
        # Exploratory scenes remain intact
        self.assertEqual(by_id['slide_scissors']['tier'], 'exploratory')
        self.assertEqual(by_id['eng_chipped_pass']['tier'], 'exploratory')
        self.assertGreaterEqual(len(benchmarks.STRATA_SUITES), 4)

    def test_scn_rating_extraction_and_keeper_engine_mapping_fidelity(self):
        import math
        c40 = controls.extract_preset_config('lone_touch_40')['config']
        c95 = controls.extract_preset_config('lone_touch_95')['config']
        ch0 = controls.extract_preset_config('lone_header_0')['config']
        ctimid = controls.extract_preset_config('av_timid')['config']
        self.assertEqual(c40['players']['a']['ratings']['first_touch'], 40)
        self.assertEqual(c95['players']['a']['ratings']['first_touch'], 95)
        self.assertEqual(ch0['players']['a']['ratings']['balance'], 35)
        self.assertLessEqual(ctimid['players']['b']['ratings']['bravery'], 15)

        gk_params = controls.keeper_plan_params({'gk_reflexes': 65, 'gk_handling': 65, 'gk_diving': 65})
        self.assertAlmostEqual(gk_params['delay'], 0.35 - 0.002 * 65, places=6)
        self.assertAlmostEqual(gk_params['quality'], 0.65, places=6)
        self.assertAlmostEqual(gk_params['dive_speed'], math.sqrt(2.0 * 9.81 * (0.2 + 0.4 * 0.65)), places=6)

    def test_protocol_telemetry_across_sprint_braking_505_jump_balance_push_and_collision(self):
        # 1. Gate-offset sprint splits vs first-movement splits + flying 10 m
        res_b1 = controls.run(controls.extract_preset_config('bmk_accel_5m_loturco')['config'], fps=30, build_geometry=False)
        pa_b1 = res_b1['telemetry']['players']['a']
        self.assertIsNotNone(pa_b1['gate_splits_s']['5m'])
        self.assertLess(pa_b1['gate_splits_s']['5m'], pa_b1['splits_s']['5m'])
        rows = res_b1['rows']
        gate_x = rows[0][1]['a'].position[0] + .3
        crossing = next(i for i, (_, players, _) in enumerate(rows) if players['a'].position[0] >= gate_x)
        elapsed = pa_b1['gate_entry']['time_s'] + rows[0][0]
        self.assertGreaterEqual(elapsed, rows[crossing - 1][0] - .0005)
        self.assertLessEqual(elapsed, rows[crossing][0] + .0005)
        self.assertGreater(pa_b1['gate_entry']['speed_kmh'], 0.)

        res_30 = controls.run(controls.extract_preset_config('bmk_sprint_30m_haugen')['config'], fps=30, build_geometry=False)
        pa_30 = res_30['telemetry']['players']['a']
        self.assertIsNotNone(pa_30['flying_10m_kmh'])
        self.assertIsNone(pa_30['gate_entry'])
        self.assertGreater(pa_30['flying_10m_kmh'], 25.0)

        # 2. 15 m sprint-to-stop radar braking protocol (B3)
        res_b3 = controls.run(controls.extract_preset_config('bmk_brake_15m_lin')['config'], fps=30, build_geometry=False)
        pa_b3 = res_b3['telemetry']['players']['a']
        self.assertTrue(pa_b3['braking']['stopped'])
        self.assertIsNotNone(pa_b3['braking']['radar_decel_mps2'])
        self.assertGreater(pa_b3['braking']['radar_decel_mps2'], 2.0)

        # 3. Keep the stopping-target 505 diagnostic separate from a verified protocol.
        cfg_505 = controls.extract_preset_config('eng_505_agility')['config']
        self.assertEqual(cfg_505['players']['a']['speed_kmh'], 0.0)
        res_505 = controls.run(cfg_505, fps=30, build_geometry=False)
        pa_505 = res_505['telemetry']['players']['a']
        self.assertIsNotNone(pa_505['turning']['cod_505_s'])
        self.assertIsNotNone(pa_505['splits_s']['20m'])
        self.assertIsNone(pa_505['gate_splits_s']['20m'])
        self.assertFalse(res_505['benchmark']['protocol_verified'])
        self.assertFalse(res_505['benchmark']['all_in_range'])
        peak = max(res_505['rows'], key=lambda row: row[1]['a'].position[0])
        t, player = round(peak[0], 4), peak[1]['a']
        side = max(('left', 'right'), key=lambda s: getattr(player.gait, s).anchor[0]
                   if getattr(player.gait, s).lift is None else -float('inf'))
        plant = next(f for f in res_505['overlays']['footsteps']
                     if f['player'] == 'a' and f['side'] == side and f['t_land'] <= t < f['t_lift'])
        self.assertTrue(plant['complete'])
        self.assertAlmostEqual(pa_505['turning']['plant_gct_ms'],
                               (plant['t_lift'] - plant['t_land']) * 1000, delta=.05)

        # 4. Jump rise & flight time + B6 lateral step + B4 fixed push + Seminati contact duration
        res_jmp = controls.run(controls.extract_preset_config('bmk_cmj_standing_haugen')['config'], fps=30, build_geometry=False)
        pa_jmp = res_jmp['telemetry']['players']['a']
        self.assertTrue(pa_jmp['jump']['jumped'])
        self.assertGreater(pa_jmp['jump']['com_rise_cm'], 25.0)
        self.assertGreater(pa_jmp['jump']['flight_time_ms'], 350.0)

        res_b6 = controls.run(controls.extract_preset_config('bmk_balance_lateral_step')['config'], fps=30, build_geometry=False)
        pa_b6 = res_b6['telemetry']['players']['a']
        self.assertIsNotNone(pa_b6['balance']['step_lift_latency_s'])
        self.assertIsNotNone(pa_b6['balance']['step_duration_s'])

        res_b4 = controls.run(controls.extract_preset_config('bmk_push_fixed_halim')['config'], fps=30, build_geometry=False)
        tel_b4 = res_b4['telemetry']
        self.assertEqual(tel_b4['players']['b']['distance_m'], 0.0)
        self.assertGreater(tel_b4['players']['a']['forces']['peak_hand_push_n'], 150.0)

        res_col = controls.run(controls.extract_preset_config('bmk_collision_tackle_seminati')['config'], fps=30, build_geometry=False)
        self.assertGreater(res_col['telemetry']['players']['a']['forces']['contact_duration_ms'], 40.0)

    def test_suite_validation_keeps_required_metrics_with_display_filter(self):
        import io
        import json
        from contextlib import redirect_stdout
        import lab

        buf = io.StringIO()
        with redirect_stdout(buf):
            lab.main(['validate', '--suite', 'surface_grip_braking', '--metrics', 'a.peak_speed_kmh'])
        cases = json.loads(buf.getvalue())['cases']
        self.assertEqual(len(cases), 3)
        for case in cases:
            name = 'a.braking.radar_decel_mps2'
            self.assertIn('a.peak_speed_kmh', case['metrics'])
            self.assertIsInstance(case['metrics'][name], float)
            self.assertEqual(case['checks'][0]['actual'], case['metrics'][name])

    def test_cli_validate_and_web_studio_api_shared_benchmarks(self):
        import io
        import json
        import threading
        import urllib.request
        from contextlib import redirect_stdout
        from http.server import ThreadingHTTPServer
        import lab
        import sandbox

        buf = io.StringIO()
        with redirect_stdout(buf):
            lab.main(['validate', 'bmk_turn180_onspot_khobkhun', 'bmk_accel_5m_loturco'])
        out = json.loads(buf.getvalue().strip())
        self.assertEqual(len(out['benchmarks']), 2)
        for item in out['benchmarks']:
            self.assertTrue(item['protocol_verified'])
            self.assertIn(item['tier'], ('validated', 'estimate'))
            self.assertTrue(item['checks'])

        srv = ThreadingHTTPServer(('127.0.0.1', 0), sandbox.StudioHandler)
        port = srv.server_address[1]
        th = threading.Thread(target=srv.serve_forever, daemon=True)
        th.start()
        try:
            init_data = json.loads(urllib.request.urlopen(f'http://127.0.0.1:{port}/api/init', timeout=10).read())
            self.assertTrue(init_data['ok'])
            self.assertIn('tiers', init_data)
            preset_data = json.loads(urllib.request.urlopen(f'http://127.0.0.1:{port}/api/preset?id=bmk_accel_5m_loturco', timeout=10).read())
            self.assertTrue(preset_data['ok'])
            self.assertEqual(preset_data['tier'], 'validated')
            self.assertIn('checks', preset_data['benchmark'])
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == '__main__':
    unittest.main()
