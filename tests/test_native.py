"""The C++ library: built once, built again when its source changes, and plain about what is missing."""
import math
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import native
from body import leg_gives, rising_speed, steady_gait, step_gait
from movement import PhysicalPlayer, PlayerIntent, Swung
from physics import body_zones, with_gait
from utils import replace


class BuildTests(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory(); self.addCleanup(folder.cleanup)
        self.here=Path(folder.name,'native'); shutil.copytree(native.HERE,self.here,ignore=shutil.ignore_patterns('__pycache__'))

    def test_library_is_built_once(self):
        self.assertIs(native.library(),native.library())
        built=native.build()
        with patch('subprocess.run',side_effect=AssertionError('built again')): self.assertEqual(native.build(),built)

    def test_changed_source_is_built_again(self):
        source=self.here/'movement'/'stepping.cpp'; was=native.build(self.here)
        source.write_text(source.read_text()+'// changed\n')
        now=native.build(self.here)
        self.assertNotEqual(now,was); self.assertTrue(now.exists())

    def test_no_compiler_says_so(self):
        with patch.dict(os.environ,CXX='/nowhere/c++'), self.assertRaisesRegex(RuntimeError,r'needs a C\+\+ compiler'): native.build(self.here)

    def test_broken_source_shows_the_compiler_error(self):
        (self.here/'broken.cpp').write_text('int broken( {')
        with self.assertRaisesRegex(RuntimeError,'broken.cpp.*error'): native.build(self.here)

    def test_two_processes_may_build_at_once(self):
        code=f'import native,ctypes; from pathlib import Path; ctypes.CDLL(str(native.build(Path({str(self.here)!r}))))'
        runs=[subprocess.Popen([sys.executable,'-c',code],stderr=subprocess.PIPE,text=True) for _ in range(2)]
        for run in runs: self.assertEqual((run.communicate()[1],run.returncode),('',0))


class StrideTests(unittest.TestCase):
    """Rounding decides nothing, and nothing is worked out twice."""
    def test_a_torque_limited_leg_can_resist_more_when_braking(self):
        """Software behaviour: eccentric capacity applies when force opposes motion."""
        position = (20., 34.)
        gait = steady_gait(position, (7., 0.), 0., 1.8, 0., 0.)
        # Keep the contact geometry and force direction fixed. The force is
        # along -x, so reversing the body velocity changes braking to propulsion.
        def allowed(speed):
            return leg_gives(gait, 'left', (1., 0.), 2.5, .9, .4, position, (speed, 0.), 0., 1.8, 1.)

        self.assertGreater(allowed(7.), allowed(-7.))

    def test_rounding_neither_slows_a_body_nor_strengthens_its_leg(self):
        # (Its hips a little low, a body that can keep its speed was once told to run that speed less one last digit, and slowed for it.)
        for tenths in range(20,90):
            for turned in range(12):
                speed,way=tenths/10,turned/12*math.tau; velocity=speed*math.cos(way),speed*math.sin(way)
                gait=steady_gait((20.,34.),velocity,way,1.8,.1,1.)
                slower=rising_speed(replace(gait,rise=(gait.rise[0]-.03,*gait.rise[1:])),(20.,34.),velocity,way,1.8)
                self.assertTrue(slower is None or slower<speed-1e-3,(speed,way,slower))
                # Pushing square across its way does not slow it, whichever way the last digit falls.
                side='left' if gait.left.lift is None else 'right'
                if getattr(gait,side).lift is not None: continue
                across=-math.sin(way),math.cos(way)
                gives=[leg_gives(gait,side,(across[0]+e*math.cos(way),across[1]+e*math.sin(way)),1.,.7,.2,(20.,34.),velocity,way,1.8,1.) for e in (-1e-12,0.,1e-12)]
                self.assertAlmostEqual(min(gives),max(gives),places=6)

    def test_the_same_question_has_the_same_answer(self):
        gait=steady_gait((20.,34.),(6.,0.),0.,1.8,.1,1.); asked=(gait,(20.025,34.),(6.,0.),0.,1.8,1.,1+1/240)
        self.assertIs(step_gait(*asked),step_gait(*asked))
        with self.assertRaisesRegex(ValueError,'Invalid stride'): step_gait(*asked[:2],(math.nan,0.),*asked[3:])


class PlayerTests(unittest.TestCase):
    def test_a_player_goes_to_c_whole(self):
        """Software behaviour: the row Python packs is as long as the player C++ reads, whatever of it is given."""
        from movement import Jump, player_row
        stands=PhysicalPlayer((20.,34.,5.,0.),0.,PlayerIntent((60.,34.),0.,0.,0.)); runs=with_gait('a',stands,0.)
        falls=runs.advance(0.,1/240,top=8.,accel=4.,brake=6.,side_speed=4.,back_speed=3.)._fall((1.,0.),1/240)
        for player in (stands,runs,falls,replace(runs,jump=Jump(1.,3.,.2),pending=runs.active,hurt=('left_shin',.5,0.),swerve=(runs.active,1.))):
            self.assertEqual(len(player_row(player)),native.library().movement_size())

    def test_batched_prediction_respects_airborne_gait_for_a_live_tick(self):
        """Software behaviour: a batch uses the same physics as a single query."""
        from tests.body_helpers import footballer

        time = 0.
        player = with_gait('k', PhysicalPlayer((10., 34., 6., 0.), 0., PlayerIntent((100., 34.), 0., time, 0.)), time)
        gait = steady_gait(player.position, player.state[2:], player.facing, player.height, 7/24, time, player.gait.style)
        self.assertEqual(gait.rise[2], 0.)
        player = replace(player, gait=gait)
        times = (1/480, 1/240, .05)
        limits = footballer(65)
        expected = [player.advance(time, t, **limits).state for t in times]
        self.assertEqual(expected[1][2:], player.state[2:])
        self.assertEqual([p.state for p in player.advance_many(time, times, **limits)], expected)

    def test_what_is_no_number_is_refused(self):
        player=with_gait('a',PhysicalPlayer((20.,34.,5.,0.),0.,PlayerIntent((60.,34.),0.,0.,0.)),0.)
        with self.assertRaisesRegex(ValueError,'state or limits'): replace(player,state=(20.,34.,math.nan,0.)).advance(0.,1/240,top=8.,accel=4.,brake=6.,side_speed=4.,back_speed=3.)


class BodyTests(unittest.TestCase):
    """A body is built once for all it is, and anew for whatever of that has changed."""
    def setUp(self):
        connected=patch('physics.settings.CONNECTED_LEG_GEOMETRY',True); connected.start(); self.addCleanup(connected.stop)
        self.player=with_gait('a',PhysicalPlayer((20.,34.,5.,0.),0.,PlayerIntent((60.,34.),0.,0.,5.)),0.)

    def test_a_body_that_has_not_changed_is_not_built_again(self):
        body=body_zones('a',self.player,0.)
        with patch('physics.zones._parts',side_effect=AssertionError('built again')): self.assertIs(body_zones('a',replace(self.player),0.),body)

    def test_a_body_is_never_a_stale_one(self):
        # Whatever moved it: its run, a correction, a push that bends it or a limb of its own.
        was=body_zones('a',self.player,0.); far=lambda other,time=0.: max(math.dist(p.centre,q.centre) for p,q in zip(was,body_zones('a',other,time)))
        hand,foot=(Swung(turn=(0.,1e-5,0.)),None),((0.,0.,1e-6),(0.,0.,0.))
        for what,changed in dict(moved=dict(state=(20.000001,34.,5.,0.)),turned=dict(facing=1e-6),bent=dict(bent=(1e-6,0.)),looks=dict(gaze=(.5,.1,0.,0.)),hand=dict(swung=hand),foot=dict(aside=foot),
                                 hurried=dict(gait=replace(self.player.gait,phase=self.player.gait.phase+1e-5))).items():
            self.assertGreater(far(replace(self.player,**changed)),1e-8,what)
        faster=body_zones('a',replace(self.player,state=(20.,34.,6.,0.)),0.)
        self.assertEqual({z.velocity[0] for z in faster},{6.})

    def test_a_body_that_is_nowhere_is_refused(self):
        bad=(math.nan,0.,0.)
        for changed in (dict(bent=bad[:2]),dict(state=(20.,34.,*bad[:2])),dict(swung=(Swung(turn=bad),None)),dict(aside=((0.,0.,0.),bad)),dict(swung=(Swung(turn=(math.inf,0.,0.)),None))):
            with self.assertRaises(ValueError,msg=changed): body_zones('a',replace(self.player,**changed),0.)
