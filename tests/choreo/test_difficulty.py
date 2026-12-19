"""Offline difficulty regression tests."""
import shutil
import subprocess
import unittest


@unittest.skipUnless(shutil.which('node'), 'Node unavailable')
class Difficulty(unittest.TestCase):
    def test_scoring_and_planning(self):
        subprocess.run(['node', 'tests/choreo/test_difficulty.js'], check=True)
