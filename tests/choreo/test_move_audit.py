import json
import unittest
from collections import Counter

from tools.choreo import move_audit as audit


class MoveAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = audit.build()
        cls.moves = json.loads(cls.raw)['moves']

    def test_artifact(self):
        self.assertEqual(self.raw.encode(), audit.OUTPUT.read_bytes())
        self.assertLessEqual(len(self.raw.encode()), 1_000_000)

    def test_paths(self):
        self.assertEqual(Counter(x['path'] for x in self.moves.values()),
                         {'rot': 236, 'ik': 4, 'missing': 126})
        self.assertEqual(self.moves['FJS030116']['path'], 'ik')
        for x in self.moves.values():
            if x['path'] != 'rot':
                self.assertEqual(x['status'], 'REVIEW')
                self.assertNotIn('off', x)

    def test_spikes(self):
        found = {key: event for key, x in self.moves.items() if x['path'] == 'rot'
                 for side in 'LR' if (event := x['on']['elbow30'+side])[1]}
        self.assertEqual(found, {'FMH042248': [181, 1], 'PLO10131': [152, 1],
                                 'PWA06262': [115, 1]})
        self.assertFalse(any('on_elbow30' in x['reasons'] for x in self.moves.values()))

    def test_twist(self):
        self.assertEqual(audit.longest(audit.twist(a) > 140
                                      for a in (140, 179, 181, 200, 360, -540)), [1, 3])

    def test_separate_intervals(self):
        self.assertEqual(audit.longest([True, True, False, True, True]), [0, 2])
        with self.assertRaises(ValueError):
            audit.measure({})

    def test_style_and_spike(self):
        m = self.moves['PLO10131']['on'].copy()
        m.update(lean25=[0, 49], lean40=[0, 0], lean55=[0, 0])
        self.assertEqual(audit.classify(m, m, 48)[0], 'REVIEW')
        self.assertEqual(audit.classify(m, m, 60)[0], 'KEEP')

    def test_return_and_endpoint(self):
        rows = {i: dict.fromkeys(audit.FIELDS, 0) for i in range(193)}
        for i in range(168, 192):
            rows[i].update(torsoPitch=60, hipHeight=.7, kneeL=65, kneeR=65)
        held = audit.measure(rows)
        rows[192]['hipHeight'] = 1
        back = audit.measure(rows)
        self.assertEqual(held['drop'], [168, 24])
        self.assertTrue(back['return'])
        self.assertEqual(audit.classify(held, held, 48)[0], 'BAN_CANDIDATE')
        self.assertEqual(audit.classify(held, back, 48)[0], 'REVIEW')
