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
