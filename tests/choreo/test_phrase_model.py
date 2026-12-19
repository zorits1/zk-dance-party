import io
import unittest

import numpy as np

from tools import timeline_store
from tools.choreo import phrase_model as model


class VideoLearning(unittest.TestCase):
    def setUp(self):
        self.db = {'movemeta': {k: {'ok': True} for k in 'ABCD'}, 'moveban': {}}
        self.access = {}
        self.grid = [500*i for i in range(33)]
        self.add('one', 'AABA')
        self.add('two', 'CDCD')

    def add(self, sid, seq, cut=None):
        data = io.BytesIO()
        n = len(seq)*40
        cuts = np.zeros(n)
        if cut is not None:
            cuts[cut] = 1
        xyz = np.zeros((n, 70, 3))
        xyz[:, 0, 0] = np.arange(n)
        np.savez(data, kp3d=xyz, kp2d=np.zeros((n, 70, 2)), camt=np.zeros((n, 3)),
                 ok=np.ones(n), cut=cuts, fps=10.)
        data.seek(0)
        doc, _ = timeline_store.build(data, source_id=sid, created='fixture', duration_ms=n*100,
                                      bpm=120, t0=0, tracker_version='fixture',
                                      saved=[(k, i*4) for i, k in enumerate(seq)])
        rev = doc['sourceRevision']
        root = f'privateChoreo/v1/{sid}'
        self.db[root+'/activeRevision'] = rev
        self.db[f'{root}/revisions/{rev}/payload'] = doc
        self.db[f'{root}/reviews/{rev}'] = {
            k: {'state': 'approved', 'ts': 1} for k in doc['selected']}
        self.access[sid] = dict(revision=rev, rights='allowed', firstOne=0)

    def test_corrupt_source_is_atomic(self):
        rev = self.access['one']['revision']
        doc = self.db[f'privateChoreo/v1/one/revisions/{rev}/payload']
        last = next(c for c in doc['candidates'] if c['occurrenceId'] == doc['selected'][-1])
        for bad in ({'poseHash': ['broken']}, {'cutId': None},
                    {'beatStart': 0, 'startMs': 0, 'endMs': 4000}):
            with self.subTest(field=next(iter(bad))):
                saved = last.copy()
                last.update(bad)
                result = model.train(self.db.get, ['one', 'one', 'two'], self.access)
                self.assertEqual(result['statuses'], ['unavailable', 'duplicate', 'learned'])
                self.assertEqual(result['transitions'], {('C','D'): 2, ('D','C'): 1})
                self.assertEqual(set(result['variants']), {'C', 'D'})
                self.assertEqual(sum(result['phrases'].values()), 8)
                last.update(saved)

    def test_batch(self):
        m = model.train(self.db.get, ['one', 'lost', 'one', 'two'], self.access)
        self.assertEqual(m['statuses'], ['learned', 'unavailable', 'duplicate', 'learned'])
        self.assertEqual(m['transitions'], {('A','A'): 1, ('A','B'): 1, ('B','A'): 1,
                                            ('C','D'): 2, ('D','C'): 1})
        self.assertEqual(len(m['variants']['A']), 3)
        for size, total in [(1, 8), (2, 6), (4, 2)]:
            self.assertEqual(sum(v for (s, _), v in m['phrases'].items() if len(s)==size), total)

    def test_cut(self):
        self.add('cut', 'ABCD', 80)
        m = model.train(self.db.get, ['cut'], self.access)
        self.assertNotIn(('B','C'), m['transitions'])
        self.assertEqual(max(len(k[0]) for k in m['phrases']), 2)

    def test_revocation(self):
        rev = self.access['one']['revision']
        self.db[f'privateChoreo/v1/one/reviews/{rev}']['s0_b16']['state'] = 'revoked'
        m = model.train(self.db.get, ['one'], self.access)
        self.assertEqual(m['transitions'], {('A','A'): 1})
        self.db['movemeta']['A']['ok'] = 1
        self.assertFalse(model.train(self.db.get, ['one'], self.access)['phrases'])

    def test_fresh_permission(self):
        del self.access['one']['firstOne']
        self.access['two']['revision'] = 'stale'
        m = model.train(self.db.get, ['one','two'], self.access)
        self.assertEqual(m['statuses'], ['downbeat_required','permission_required'])
        self.assertFalse(m['phrases'])

    def test_worker(self):
        def fb(method, path, value):
            self.assertEqual(method, 'GET')
            return self.db.get(path)
        target = [i*600 for i in range(57)]
        target[16] += 37
        r = model.from_worker(fb, ['one'], self.access, target, first_one=0)
        self.assertFalse(r['approved'])
        self.assertEqual([x['phraseBeats'] for x in r['draft']], [32,0,0,0,16,0,8])
        self.assertEqual([x['moveId'] for x in r['draft'][:4]], list('AABA'))
        self.assertEqual(r['draft'][1]['endMs'], target[16])
        self.assertEqual(r['remainingBeats'], 0)
        self.db['moveban']['B'] = {'all': True}
        self.db['moveban']['A'] = {'codes': {'house': True}}
        self.assertFalse(model.from_worker(fb, ['one'], self.access, target,
                                           style='house', first_one=0)['draft'])
