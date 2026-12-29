"""Software behaviour tests for the Football Physics Sandbox Local Web Studio."""
import copy
import math
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
VIZ = ROOT / 'tools' / 'viz'
if str(VIZ) not in sys.path:
    sys.path.insert(0, str(VIZ))

import physics.settings

# The sandbox switches the connected body on as it loads. Its tests want that; the rest of the run does not.
_DEFAULT_GEOMETRY = physics.settings.CONNECTED_LEG_GEOMETRY
import controls
import scenes
import geometry
import mesh
physics.settings.CONNECTED_LEG_GEOMETRY = _DEFAULT_GEOMETRY


class SandboxStudioTests(unittest.TestCase):
    def setUp(self):
        connected = patch('physics.settings.CONNECTED_LEG_GEOMETRY', True)
        connected.start()
        self.addCleanup(connected.stop)

    def test_a_jostling_arm_goes_from_barring_to_holding_no_faster_than_arms_move(self):
        from physics.constants import ARM_SPEED
        config=copy.deepcopy(controls.extract_preset_config('eng_jostle')['config']); config['players']['b']['x']+=.02
        rows,_,_=controls.simulate_config(config); steps=[]
        for (_,before,_),(_,after,_) in zip(rows,rows[1:]):
            for key in 'ab':
                for one,other in zip(before[key].hands,after[key].hands):
                    if one and other and one.share>.2 and other.share>.2 and one.player==other.player: steps.append(math.dist(one.goal,other.goal)*240)
        self.assertGreater(len(steps),100); self.assertLess(max(steps),ARM_SPEED*1.001)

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

    def _bodies_touch(self, rows):
        """Seconds the two bodies spend against each other, looked at 60 times a second."""
        import physics as pc
        touching = 0
        for t, pl, _ in rows[::4]:
            zones = [pc.body_zones(k, pl[k], t) for k in 'ab']
            touching += any(pc.thick(x, m[0]) + pc.thick(y, m[1]) - m[3] > -.004 for x in zones[0] for y in zones[1] for m in pc.meeting(x, y))
        return touching / 60

    def test_side_by_side_shielding_and_jostling_bodies_meet_and_stay_together(self):
        """Software behaviour: a scene named after a contest holds one, for its whole length."""
        for pid in ('eng_shoulder_race', 'eng_barge', 'eng_shield', 'eng_jostle', 'shield_rear', 'shield_side', 'arm_rear'):
            with self.subTest(pid):
                cfg = controls.extract_preset_config(pid)['config']
                rows, _, _ = controls.simulate_config(cfg)
                self.assertGreater(self._bodies_touch(rows), .8)

    def test_a_ball_touched_in_a_scene_does_not_stop_its_clock(self):
        """Software behaviour: a touch answers itself, so a scene lasts as long as it says and time always moves."""
        rows = scenes.SCN['shield_rear'][3]()
        times = [r[0] for r in rows]
        self.assertTrue(all(b > a for a, b in zip(times, times[1:])))
        self.assertAlmostEqual(times[-1], 2.6, delta=.02)

    def test_editing_a_scene_changes_only_what_was_edited(self):
        """Software behaviour: an edit that means nothing here (passing) leaves the scene's movement as it was, and a
        rating that does reaches the player."""
        base = controls.extract_preset_config('shield_hold')['config']
        shown, _, _ = controls.simulate_config(copy.deepcopy(base))
        idle, strong = copy.deepcopy(base), copy.deepcopy(base)
        idle['players']['a']['ratings']['passing'] += 1
        strong['players']['a']['ratings'].update(strength=99, balance=99)
        same, _, _ = controls.simulate_config(idle)
        for k in 'ab':
            self.assertLess(math.dist(shown[-1][1][k].position, same[-1][1][k].position), .02)
        first = controls.simulate_config(strong)[0][0][1]
        self.assertEqual((first['a'].strength, first['a'].balance), (99, 99))
        self.assertEqual((first['b'].strength, first['b'].balance), (shown[0][1]['b'].strength, shown[0][1]['b'].balance))
        self.assertEqual((first['a'].pose, first['a'].capacity['top']), (shown[0][1]['a'].pose, scenes.L['top']))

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

        # 3. The 505 runner attacks the line at speed and plants a foot on it, 15 m from the start gate.
        cfg_505 = controls.extract_preset_config('eng_505_agility')['config']
        self.assertEqual(cfg_505['players']['a']['speed_kmh'], 0.0)
        res_505 = controls.run(cfg_505, fps=30, build_geometry=False)
        pa_505 = res_505['telemetry']['players']['a']
        self.assertIsNotNone(pa_505['turning']['cod_505_s'])
        self.assertIsNotNone(pa_505['splits_s']['20m'])
        self.assertIsNone(pa_505['gate_splits_s']['20m'])
        self.assertTrue(res_505['benchmark']['protocol_verified'])
        self.assertAlmostEqual(pa_505['turning']['turn_approach_m'], 15., delta=.5)
        gate = 20.3 + pa_505['turning']['turn_approach_m'] - 5.
        entry = next(p['a'] for _, p, *_ in res_505['rows'] if p['a'].position[0] >= gate)
        self.assertGreater(entry.state[2] * 3.6, 20.)       # not creeping up to a stop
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



class UnrealCoordinateContractTests(unittest.TestCase):
    """Reference checks for the documented coordinate contract, not an Unreal adapter."""

    S = np.diag([1., -1., 1.])
    origin = np.array([52.5, 34., 0.])

    def assertVector(self, actual, expected):
        np.testing.assert_allclose(actual, expected, rtol=0., atol=1e-9)

    def point(self, xyz):
        return 100. * self.S @ (np.asarray(xyz) - self.origin)

    def test_position_and_pitch_origin(self):
        for source, expected in (
            ((52.5, 34., 0.), (0., 0., 0.)),
            ((0., 0., 0.), (-5250., 3400., 0.)),
            ((0., 68., 0.), (-5250., -3400., 0.)),
            ((105., 0., 0.), (5250., 3400., 0.)),
            ((105., 68., 0.), (5250., -3400., 0.)),
            ((60., 30., 1.25), (750., 400., 125.)),
        ):
            with self.subTest(source=source):
                actual = self.point(source)
                self.assertVector(actual, expected)
                self.assertVector(self.origin + self.S @ actual / 100., source)

    def test_scale_and_velocity(self):
        displacement = self.point((55.5, 38., 0.)) - self.point((52.5, 34., 0.))
        self.assertVector(displacement, (300., -400., 0.))
        self.assertAlmostEqual(np.linalg.norm(displacement), 500.)
        # Directions have no unit conversion; velocity does, but no origin offset.
        self.assertVector(self.S @ np.array([.6, .8, 0.]), (.6, -.8, 0.))
        self.assertVector(100. * self.S @ np.array([3., -4., 2.]), (300., 400., 200.))

    def test_left_right_and_facing_use_anatomical_labels(self):
        from tests.body_helpers import standing
        for heading, expected in (
            (0., (1., 0., 0.)), (math.pi/2, (0., -1., 0.)),
            (-math.pi/2, (0., 1., 0.)), (math.pi, (-1., 0., 0.)),
        ):
            with self.subTest(heading=heading):
                forward = self.S @ np.array([math.cos(heading), math.sin(heading), 0.])
                self.assertVector(forward, expected)
                right = np.array([-forward[1], forward[0], 0.])
                joints = geometry.joints(standing(facing=heading))
                for joint in ('hip', 'shoulder'):
                    left = self.point(joints['left', joint])
                    other = self.point(joints['right', joint])
                    self.assertLess(np.dot(left-other, right), 0.)

    def test_height_and_ball_radius(self):
        from ball import BALL_RADIUS, BallState
        from tests.body_helpers import standing
        self.assertVector(self.point((52.5, 34., 1.93)), (0., 0., 193.))
        self.assertVector(self.point(BallState().position), (0., 0., 11.))
        self.assertAlmostEqual(100. * BALL_RADIUS, 11.)
        for height in (1.70, 1.95):
            joints = geometry.joints(standing(height=height))
            head, pelvis = joints['head'], joints['pelvis']
            # Actual body landmarks, not an assumption that the head centre is stature.
            self.assertAlmostEqual(self.point(head)[2], 100. * head[2])
            self.assertGreater(self.point(head)[2], self.point(pelvis)[2])
            self.assertAlmostEqual(np.linalg.norm(self.point(head)-self.point(pelvis)),
                                   100. * math.dist(head, pelvis))

    def test_body_rotation_is_proper_and_changes_basis(self):
        # Right-hand +90 degree rotations around X, Y and Z, with independently
        # specified reflected-basis results. Test a composed pose as well.
        x = np.array([[1., 0., 0.], [0., 0., -1.], [0., 1., 0.]])
        y = np.array([[0., 0., 1.], [0., 1., 0.], [-1., 0., 0.]])
        z = np.array([[0., -1., 0.], [1., 0., 0.], [0., 0., 1.]])
        for source, expected in ((x, x.T), (y, y), (z, z.T), (z @ y @ x, z.T @ y @ x.T)):
            mapped = self.S @ source @ self.S
            self.assertVector(mapped, expected)
            self.assertVector(mapped.T @ mapped, np.eye(3))
            self.assertAlmostEqual(np.linalg.det(mapped), 1.)
            marked = np.array([.2, -.3, .7])
            self.assertVector(mapped @ (self.S @ marked), self.S @ (source @ marked))

    def test_ball_spin_is_axial_not_a_scaled_direction(self):
        from ball import BallState, BALL_RADIUS
        ball = BallState(velocity=(3., -4., 2.), spin=(2., 3., -4.))
        spin = -self.S @ np.array(ball.spin)
        self.assertVector(spin, (-2., 3., 4.))
        self.assertAlmostEqual(np.linalg.norm(spin), np.linalg.norm(ball.spin))
        for marker in ((1., 0., 0.), (0., 1., 0.), (0., 0., -1.), (.3, -.6, .2)):
            radius = BALL_RADIUS * np.array(marker)
            self.assertVector(np.cross(spin, 100. * self.S @ radius),
                              100. * self.S @ np.cross(ball.spin, radius))
        # A ball rolling +X without slipping has +Y spin in engine convention.
        rolling = -self.S @ np.array([0., 3./BALL_RADIUS, 0.])
        self.assertVector(np.cross(rolling, (0., 0., -100.*BALL_RADIUS)), (-300., 0., 0.))


if __name__ == '__main__':
    unittest.main()
