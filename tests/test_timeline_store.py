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


class PhraseJob(unittest.TestCase):
    """A stúdió-kérés → frázismodell → privát javaslat út (hamis Firebase)."""
    def setUp(self):
        import phrase_job
        self.PJ = phrase_job
        saved = [(f'vabc{i:02d}', 0.0 + 4.0 * i) for i in range(4)]   # 4 egymást követő nyolcas, 120 BPM
        self.doc, _ = TS.build(npz(n=600), source_id='abc', created='c', duration_ms=20000, bpm=120, t0=0, tracker_version='v', saved=saved)
        self.fb = FakeFB(); TS.save(self.fb, self.fb.etag, self.doc)
        rev = self.doc['sourceRevision']; self.rev = rev
        sel = [c for c in self.doc['candidates'] if c['occurrenceId'] in self.doc['selected'] and c.get('moveId')]
        self.assertGreaterEqual(len(sel), 3)
        for c in sel:
            self.fb('PUT', f'privateChoreo/v1/abc/reviews/{rev}/{c["occurrenceId"]}', {'state': 'approved', 'ts': 1})
            self.fb('PUT', f'movemeta/{c["moveId"]}', {'n': 'x', 'ok': True})
        self.first = sel[0]['beatStart']
        self.fb('PUT', 'privateChoreo/req/r1', {'vid': 'song', 'sids': ['abc'], 'beatMs': [i * 500 for i in range(41)], 'firstOne': 0, 'ts': 1})

    def test_needs_permission(self):
        n = self.PJ.run(self.fb, 'r1', note=lambda m: None)
        self.assertEqual(n, 0)
        self.assertEqual(self.fb.d['privateChoreo']['draft']['r1']['statuses'], {'abc': 'permission_required'})

    def test_allowed_gives_draft(self):
        self.fb('PUT', 'privateChoreo/v1/abc/perm', {'revision': self.rev, 'rights': 'allowed', 'firstOne': self.first, 'ts': 1})
        n = self.PJ.run(self.fb, 'r1', note=lambda m: None)
        d = self.fb.d['privateChoreo']['draft']['r1']
        self.assertEqual(d['statuses'], {'abc': 'learned'})
        self.assertGreater(n, 0); self.assertFalse(d['approved'])
        self.assertTrue(all(x['moveId'].startswith('vabc') and x['beatStart'] % 8 == 0 for x in d['draft']))

    def test_denied(self):
        self.fb('PUT', 'privateChoreo/v1/abc/perm', {'revision': self.rev, 'rights': 'denied', 'ts': 1})
        self.assertEqual(self.PJ.run(self.fb, 'r1', note=lambda m: None), 0)

    def test_audio_and_chorus_passed(self):
        self.fb('PUT', 'privateChoreo/v1/abc/perm', {'revision': self.rev, 'rights': 'allowed', 'firstOne': self.first, 'ts': 1})
        req = self.fb('GET', 'privateChoreo/req/r1'); req['audio'] = {'e': [0.5] * 20, 'p': [0.4] * 20}; req['chorus'] = [[4.0, 12.0], 'rossz']
        self.fb('PUT', 'privateChoreo/req/r1', req)
        self.assertEqual(self.PJ.chorus(req), [(4.0, 12.0)])
        self.assertGreater(self.PJ.run(self.fb, 'r1', note=lambda m: None), 0)
        self.assertTrue(self.fb.d['privateChoreo']['draft']['r1']['energyMatched'] in (True, False))


if __name__ == '__main__':
    unittest.main()
