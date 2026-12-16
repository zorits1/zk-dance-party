"""Motion Graph egységtesztek (python3 tests/test_motion_graph.py): determinizmus, tükrözés-szimmetria, forma, konfigurálható súlyok, önkapcsolat kizárása."""
import hashlib, json, os, subprocess, sys, tempfile, unittest
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build_motion_graph as B

TOOL = os.path.join(ROOT, 'tools', 'build_motion_graph.py')


def run(out, extra=()):
    os.makedirs(os.path.join(out, 'data')); os.makedirs(os.path.join(out, 'docs'))
    subprocess.run([sys.executable, TOOL, '--out-dir', out, '--baseline', os.path.join(ROOT, 'tests', 'motion_graph_a_baseline.json'), *extra], check=True, capture_output=True)
    h = lambda f: hashlib.sha256(open(os.path.join(out, f), 'rb').read()).hexdigest()
    return h('data/motion_graph_v1.json'), h('data/motion_graph_v1.bin'), h('docs/motion_graph_report.md')


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d1, cls.d2 = tempfile.mkdtemp(), tempfile.mkdtemp()
        cls.h1, cls.h2 = run(cls.d1), run(cls.d2)
        cls.g = json.load(open(os.path.join(cls.d1, 'data', 'motion_graph_v1.json')))
        n = len(cls.g['ids']) * 2
        cls.S = np.frombuffer(open(os.path.join(cls.d1, 'data', 'motion_graph_v1.bin'), 'rb').read(), np.uint8).reshape(n, n)

    def test_determinisztikus(self):
        self.assertEqual(self.h1, self.h2)   # két futás: bitre azonos json, bin, riport

    def test_alak(self):
        n = len(self.g['ids']) * 2
        self.assertEqual(self.S.shape, (n, n)); self.assertEqual(len(self.g['g']), n)
        for row in self.g['g'][:50]:
            self.assertLessEqual(len(row), 2 * self.g['meta']['topk'])
            cs = row[1::2]; self.assertEqual(cs, sorted(cs, reverse=True))   # csökkenő kompatibilitás

    def test_onkapcsolat_kimarad(self):
        for i in range(0, 40, 1):
            self.assertEqual(self.S[i, (i // 2) * 2], 255); self.assertEqual(self.S[i, (i // 2) * 2 + 1], 255)
        for i, row in enumerate(self.g['g']):
            for t in row[0::2]: self.assertNotEqual(t // 2, i // 2)

    def test_tukrozes_szimmetria(self):   # a tükrözött→tükrözött pár ugyanaz, mint az eredeti→eredeti (tükörkép); eredeti→tükrözött = tükrözött→eredeti
        n = self.S.shape[0]
        for i in range(0, 60, 2):
            for j in range(0, 60, 2):
                if i // 2 == j // 2: continue
                self.assertLessEqual(abs(int(self.S[i, j]) - int(self.S[i + 1, j + 1])), 1)
                self.assertLessEqual(abs(int(self.S[i, j + 1]) - int(self.S[i + 1, j])), 1)

    def test_tartomany(self):
        v = self.S[self.S != 255]
        self.assertTrue(((v >= 0) & (v <= 100)).all())

    def test_sulyok_konfiguralhatok(self):
        w = os.path.join(self.d1, 'w.json'); json.dump(dict(pose=1, jvel=0, foot=0, com=0, torso=0, intensity=0, rhythm=0), open(w, 'w'))
        d = tempfile.mkdtemp(); h = run(d, ['--weights', w])
        self.assertNotEqual(h[1], self.h1[1])   # más súly → más mátrix

    def test_mozgas_megbizhatosag(self):
        moves, _ = B.load_moves(); V = B.build_variants(moves, B.DEFAULTS)
        self.assertEqual(len(V), 2 * len(moves))
        self.assertTrue(all(v['W'] >= 2 for v in V))


unittest.main(verbosity=1)
