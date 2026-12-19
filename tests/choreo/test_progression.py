"""Verify the exact ASTRA-009 proposal without editing index.html."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

from tools.choreo.progression_patch import render


class Progression(unittest.TestCase):
    def test_integration_contract(self):
        html = Path('index.html').read_text(encoding='utf8')
        out = render(html)
        self.assertEqual(render(out), out)
        self.assertIn('if(useProgression9(a))return progressionHost9(a);', out)
        self.assertIn('clipTime9(s,(t-s.start)/s.bd)', out)
        self.assertIn('return buildPro({vid,bpm,t0,duration,energy,level,style,chz,alt})', out)
        self.assertIn("useProgression9({level})?(['junior','senior'].includes(level)?'df9js':'df9')", out)
        with self.assertRaises(ValueError):
            render(out.replace('if(relief)', 'if(false)'))
        with self.assertRaises(ValueError):
            render(out.replace("'df9js'", "'stale'"))
        self.assertNotIn('örökliif(!learnApproved', out)
        self.assertIn('if(!learnApproved(m)){if(MMFRESH)', out)
        if 'function clipTime9(' not in html:
            with self.assertRaises(ValueError):
                render(html.replace('function segCyc3(', 'function changedCyc3('))

    @unittest.skipUnless(shutil.which('node'), 'Node unavailable')
    def test_planner(self):
        for mode in ('guard', 'bench', 'qa'):
            with self.subTest(mode=mode):
                subprocess.run(['node', 'tools/choreo/benchmark_progression.js', mode, 'on'],
                               check=True, timeout=180, env={**os.environ, 'PYTHON': sys.executable})
