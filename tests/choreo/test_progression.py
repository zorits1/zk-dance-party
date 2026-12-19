"""ASTRA-009 runs against the host code in memory, without external services."""
import shutil
import subprocess
import unittest


@unittest.skipUnless(shutil.which('node'), 'Node unavailable')
class Progression(unittest.TestCase):
    def test_planner(self):
        for mode in ('guard', 'bench'):
            with self.subTest(mode=mode):
                subprocess.run(['node', 'tools/choreo/benchmark_progression.js', mode, 'on'],
                               check=True, timeout=180)
