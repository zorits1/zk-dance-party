import json
import unittest
from pathlib import Path

import numpy as np

from tools.choreo.catalog_graph import build, matrix


class CatalogGraph(unittest.TestCase):
    def test_artifact(self):
        path = Path('data/choreo/catalog_graph_v1.json')
        self.assertLessEqual(path.stat().st_size, 1_000_000)
        self.assertEqual(build(), json.loads(path.read_bytes()))

    def test_direction_and_relative_mirror(self):
        z = np.zeros((12, 3))
        left = z.copy()
        left[::2, 0] = 2
        right = left[np.arange(12) ^ 1] * [-1, 1, 1]
        a = matrix([(z,z,left,z), (left,z,left,z), (right,z,z,z)])
        self.assertEqual(a[0,1] & 15, 15)
        self.assertLess(a[1,0] & 15, 15)
        self.assertEqual(a[0,2] >> 4, 15)
        self.assertLess(a[0,2] & 15, 15)
