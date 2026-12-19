import json
import shutil
import subprocess
import unittest
from pathlib import Path

from tools.choreo.movement_profiles import build


class MovementProfiles(unittest.TestCase):
    def test_artifact(self):
        blob = Path('data/choreo/movement_profiles_v1.json').read_bytes()
        self.assertLessEqual(len(blob), 1_000_000)
        data = build()
        self.assertEqual(blob, (json.dumps(data, sort_keys=True, separators=(',', ':'))+'\n').encode())
        for key, row in data['moves'].items():
            self.assertIn(row['base'], data['moves'])
            self.assertEqual(len(row['f']), len(data['features']))
            self.assertTrue(all(0 <= x <= 100 for x in row['f'] + list(row['styles'].values())))

    def test_named_sources(self):
        data = json.loads(Path('data/choreo/movement_profiles_v1.json').read_text())
        for m in json.loads(Path('data/mixamo_moves.json').read_text())['moves']:
            styles = data['moves'][m['id']]['styles']
            if m['src'] == 'mx_NorthernSoulFloorCombo':
                self.assertNotIn('hiphop', styles)
            if m['src'] == 'mx_SalsaDancing':
                self.assertIn('salsa', styles)
                self.assertNotIn('samba', styles)

    @unittest.skipUnless(shutil.which('node'), 'Node unavailable')
    def test_runtime(self):
        subprocess.run(['node', 'tests/choreo/test_movement_selector.js'], check=True)
