"""Synthetic recognition cases for repository CI. No video or external services."""
import unittest

import numpy as np

from tools.choreo import recognition as rec


class Recognition(unittest.TestCase):
    def setUp(self):
        self.p = np.zeros((96, 17, 3))
        self.p[:, 5:7, 1] = 1
        self.p[:, 9, 0] = np.sin(np.arange(96)/8)

    def test_timing(self):
        candidates = [dict(J=self.p.copy(), q=3, sc_ch=1, beat=i*8, st=i*4)
                      for i in range(3)]
        chosen = rec.choose(candidates, 12)
        self.assertEqual(len(chosen), 1)
        self.assertEqual(chosen[0]['times'], [0, 4, 8])

    def test_ambiguous_template(self):
        sig = rec.descriptor(self.p)
        self.assertEqual(rec.identify(self.p*2, [('A', sig)]), 'A')
        self.assertIsNone(rec.identify(self.p, [('A', sig), ('B', sig)]))

    def test_gap(self):
        rows = [dict(occurrenceId=str(i), moveId='A', startMs=i*4000,
                     endMs=(i+1)*4000, cutId='same') for i in range(4)]
        doc = dict(candidates=rows, meta={}, sourceRevision='original')
        rec.align(doc, [5000])
        self.assertEqual(doc['selected'], ['0','2','3'])
        self.assertEqual(doc['transitions'], [['0','2','break'], ['2','3','join']])
        self.assertNotIn('firstOne', doc)

    def test_reject_spike_and_offscreen(self):
        world = np.zeros((10, 23, 3))
        img = np.ones_like(world)
        img[:, 11:13, 1] = 50
        world[:, 7, 0] = .3
        world[4, 7, 0] = 1.6
        img[7, 9, 0] = 200
        _, result, _ = rec.observations(world, img, np.zeros(10), 100, 100,
                                        30, [(5, 7)], [])
        self.assertEqual(result[4, 7, 2], 0)
        self.assertEqual(result[7, 9, 2], 0)
        self.assertEqual(result[3, 7, 2], 1)
