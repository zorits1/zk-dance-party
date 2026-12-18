"""Az Astra-terület alapellenőrzése (Claude, INT-001): a data/choreo/ JSON-fájlok a szerződés szerinti meta-blokkal rendelkeznek, és nem nagyobbak 1 MB-nál."""
import json, os, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
D = os.path.join(ROOT, 'data', 'choreo')


class Layout(unittest.TestCase):
    def test_data_meta(self):
        for f in sorted(os.listdir(D)) if os.path.isdir(D) else []:
            if not f.endswith('.json'):
                continue
            p = os.path.join(D, f)
            self.assertLessEqual(os.path.getsize(p), 1 << 20, f'{f}: >1 MB')
            j = json.load(open(p, encoding='utf8'))
            m = j.get('meta') if isinstance(j, dict) else None
            self.assertIsInstance(m, dict, f'{f}: hiányzó meta')
            for k in ('schema', 'version', 'generator', 'sourceHash'):
                self.assertIn(k, m, f'{f}: meta.{k} hiányzik')

    def test_no_videos(self):
        bad = []
        for base, _, files in os.walk(ROOT):
            if '/.git' in base or 'node_modules' in base:
                continue
            bad += [os.path.join(base, f) for f in files if f.lower().endswith(('.mp4', '.mov', '.webm', '.mkv', '.avi')) and not (base == ROOT and f.startswith('promo-'))]   # a nyitóoldali saját promóvideó (promo-*.mp4) engedélyezett
        self.assertEqual(bad, [], 'videófájl a repóban')


if __name__ == '__main__':
    unittest.main()
