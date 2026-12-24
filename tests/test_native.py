"""The C++ library: built once, built again when its source changes, and plain about what is missing."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import native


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
