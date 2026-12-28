"""Software behaviour: loading the tests changes no shared engine setting."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ImportIsolationTests(unittest.TestCase):
    def test_loading_every_test_leaves_the_connected_body_off(self):
        """``discover`` imports every file before it runs any, so one import that turns the connected
        body on changes the matches all the others play."""
        check = ('import importlib, pathlib, physics.settings as s\n'
                 'for p in sorted(pathlib.Path("tests").glob("test_*.py")):\n'
                 '    importlib.import_module("tests." + p.stem)\n'
                 '    assert not s.CONNECTED_LEG_GEOMETRY, p.name + " leaves it on"\n')
        ran = subprocess.run([sys.executable, '-c', check], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(ran.returncode, 0, ran.stderr[-600:])


if __name__ == '__main__':
    unittest.main()
