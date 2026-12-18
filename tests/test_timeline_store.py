"""INT-002: a privát idővonal-mentés offline tesztje (hamis Firebase, szintetikus SAM-kimenet)."""
import json, os, sys, tempfile, unittest
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import timeline_store as TS  # noqa: E402


def npz(n=300, fps=30.0, cut_at=None):
    d = tempfile.mkdtemp(); p = os.path.join(d, 'sam.npz')
    rng = np.random.default_rng(1)
    cut = np.zeros(n, bool)
    if cut_at: cut[cut_at] = True
    np.savez(p, kp3d=rng.normal(size=(n, 70, 3)).astype(np.float32), kp2d=rng.normal(size=(n, 70, 2)).astype(np.float32),
             camt=np.zeros((n, 3), np.float32), ok=np.ones(n, bool), cut=cut, fps=np.float32(fps))
    return p


class FakeFB:
    def __init__(self): self.d = {}; self.puts = []
    def __call__(self, m, path, data=None):
        if m == 'GET':
            cur = self.d
            for k in path.split('/'):
                if not isinstance(cur, dict) or k not in cur: return None
                cur = cur[k]
            return cur
        self.puts.append(path); cur = self.d; ks = path.split('/')
        for k in ks[:-1]: cur = cur.setdefault(k, {})
        cur[ks[-1]] = json.loads(json.dumps(data))   # mint a valódi RTDB: másolat
    def etag(self, path, v): self('PUT', path, v)


class T(unittest.TestCase):
    def test_grid(self):
        g = TS.beat_grid(10000, 120, 0.25)
        self.assertEqual(g[:3], [250, 750, 1250]); self.assertLessEqual(g[-1], 10000)
        self.assertTrue(all(b > a for a, b in zip(g, g[1:])))

    def test_build_assign_save_idempotent(self):
        p = npz()
        saved = [('vabc00', 0.25), ('vabc01', 4.26)]   # 2 lépés, fél ütésen belül a rácshoz
        doc, n = TS.build(p, source_id='abc_DEF-123', created='2026-12-18T00:00:00Z', duration_ms=10000, bpm=120, t0=0.25,
                          tracker_version='x/cutrug-mocap', saved=saved)
        self.assertEqual(n, 2)
        mids = {c.get('moveId') for c in doc['candidates']} - {None}
        self.assertEqual(mids, {'vabc00', 'vabc01'})
        self.assertTrue(all(c['reviewState'] == 'pending' for c in doc['candidates']))   # nincs automatikus jóváhagyás
        self.assertEqual(doc['rights'], 'pending')
        fb = FakeFB()
        self.assertEqual(TS.save(fb, fb.etag, doc), 'saved')
        rev = doc['sourceRevision']
        self.assertEqual(fb.d['privateChoreo']['v1']['abc_DEF-123']['activeRevision'], rev)
        self.assertEqual(TS.save(fb, fb.etag, doc), 'exists')   # újrafuttatás: nem ír felül
        self.assertEqual(sum(1 for x in fb.puts if x.endswith('/payload')), 1)

    def test_conflict_not_overwritten(self):
        doc, _ = TS.build(npz(), source_id='abc', created='c', duration_ms=10000, bpm=120, t0=0, tracker_version='v', saved=[])
        fb = FakeFB(); TS.save(fb, fb.etag, doc)
        fb.d['privateChoreo']['v1']['abc']['revisions'][doc['sourceRevision']]['payload']['meta'] = dict(doc['meta'], sourceHash='x' * 64)
        with self.assertRaises(RuntimeError): TS.save(fb, fb.etag, doc)

    def test_far_move_not_assigned(self):
        doc, n = TS.build(npz(), source_id='abc', created='c', duration_ms=10000, bpm=120, t0=0, tracker_version='v', saved=[('vx', 0.4)])
        self.assertEqual(n, 1)   # 0,4 mp: fél ütésen (0,25 mp) belül a 0,5 mp-es jelölthöz
        doc, n = TS.build(npz(), source_id='abc', created='c', duration_ms=10000, bpm=120, t0=0, tracker_version='v', saved=[('vx', 99)])
        self.assertEqual(n, 0)

    def test_cut_breaks_transition(self):
        doc, _ = TS.build(npz(cut_at=150), source_id='abc', created='c', duration_ms=10000, bpm=120, t0=0, tracker_version='v', saved=[])
        self.assertEqual(len(doc['runs']), 2)
        self.assertTrue(all(k == 'join' or a.split('_')[0] != b.split('_')[0] for a, b, k in doc['transitions']))

    def test_bad_source_id(self):
        with self.assertRaises(ValueError):
            TS.build(npz(), source_id='a/b', created='c', duration_ms=10000, bpm=120, t0=0, tracker_version='v', saved=[])


if __name__ == '__main__':
    unittest.main()
