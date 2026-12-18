import base64
import hashlib
import json
import unittest

import numpy as np

from tools.choreo import motion_graph_v3 as graph
from tools.choreo.compare_v3 import bands, sample


class GraphV3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.base, cls.matrix, cls.ix, cls.modes = graph.build()

    def test_artifact(self):
        self.assertEqual(self.raw, graph.OUT.read_bytes())
        self.assertLessEqual(len(self.raw), 1_000_000)
        obj = json.loads(self.raw)
        payload = base64.b64decode(obj['matrix'], validate=True)
        self.assertEqual(payload, self.matrix.tobytes())
        self.assertEqual(hashlib.sha256(payload).hexdigest(), obj['meta']['sha256'])
        self.assertEqual(len(obj['ids']), 366)
        self.assertEqual(self.matrix.shape, (732, 732))

    def test_unknown_and_fallback(self):
        self.assertEqual(len(self.ix), 472)
        np.testing.assert_array_equal(self.matrix == 255, self.base == 255)
        self.assertTrue(np.all(self.matrix[self.matrix != 255] <= 100))
        missing = np.setdiff1d(np.arange(732), self.ix)
        np.testing.assert_array_equal(self.matrix[missing], self.base[missing])
        np.testing.assert_array_equal(self.matrix[:, missing], self.base[:, missing])
        self.assertTrue(np.any(self.matrix != self.base))

    def test_direction_and_mirror(self):
        self.assertFalse(np.array_equal(self.matrix, self.matrix.T))
        for mode in self.modes:
            for c in graph.components(mode):
                np.testing.assert_allclose(c[::2, ::2], c[1::2, 1::2])
                np.testing.assert_allclose(c[1::2, ::2], c[::2, 1::2])
        self.assertEqual(graph.distance(179, -179), 2)
        self.assertEqual(graph.distance(360, 0), 0)

    def test_jlim_separate(self):
        self.assertEqual(sum(graph.WEIGHTS.values()), 100)
        self.assertFalse(np.array_equal(self.modes[0], self.modes[1]))

    def test_draw(self):
        m = self.matrix[::2, ::2]
        np.testing.assert_allclose(bands(m).sum(axis=1), 1)
        p = sample(m, count=20)
        self.assertTrue((p[:, 1:] != p[:, :-1]).all())
        np.testing.assert_array_equal(p, sample(m, count=20))
