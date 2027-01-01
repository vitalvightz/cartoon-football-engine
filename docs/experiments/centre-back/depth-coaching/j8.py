import unittest,importlib.util
from pathlib import Path
p=Path(__file__).resolve().parent.parent/'candidate'/'practice'/'test_practice.py'
spec=importlib.util.spec_from_file_location('j8_fixture',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
suite=unittest.TestSuite([m.ChangedWhileItRuns('test_only_what_was_changed_changes_at_that_moment')])
if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():raise SystemExit(1)
