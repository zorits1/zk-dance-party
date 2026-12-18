import io
import unittest

import numpy as np

from tools.choreo.timeline_build import build, playlist
from test_timeline_spec import check


def sample(sid="demo", *, cut=None, lost=None, variant=False, **kwargs):
    n = 200
    xyz = np.zeros((n, 70, 3), dtype=np.float32)
    xyz[:, 0, 0] = np.arange(n) % 40
    if variant:
        xyz[60, 0, 1] = 3
    data = io.BytesIO()
    np.savez(data, kp3d=xyz, kp2d=xyz[:, :, :2], camt=xyz[:, 1, :],
             fps=10, ok=np.arange(n) != lost, cut=np.arange(n) == cut)
    data.seek(0)
    opts = dict(beat_ms=list(range(0, 20001, 500)), first_one=0)
    opts.update(kwargs)
    return build(data, source_id=sid, tracker_version="demo", dancer_id="one",
                 created="2026-12-18T00:00:00Z", **opts)


class TimelineBuild(unittest.TestCase):
    def test_motion_and_repeats(self):
        doc = sample(variant=True)
        self.assertEqual(doc, sample(variant=True))
        self.assertNotEqual(doc["sourceRevision"], sample()["sourceRevision"])
        check(doc)
        self.assertEqual(len(doc["selected"]), 5)
        self.assertEqual({p[2] for p in doc["phrases"]}, {8, 16, 32})
        self.assertEqual(doc["rights"], "pending")
        a, b, c = [x for x in doc["candidates"] if x["beatStart"] in (0, 8, 16)]
        self.assertEqual(a["poseHash"], c["poseHash"])
        self.assertNotEqual(a["poseHash"], b["poseHash"])
        self.assertTrue(all(x["reviewState"] == "pending" for x in doc["candidates"]))

    def test_cut_on_beat(self):
        doc = sample(cut=80)
        check(doc)
        self.assertEqual(doc["transitions"][1][-1], "break")
        self.assertNotIn(32, [p[2] for p in doc["phrases"]])

    def test_tracking_loss(self):
        doc = sample(lost=50)
        check(doc)
        self.assertEqual(len(doc["selected"]), 4)
        self.assertEqual(doc["transitions"][0][-1], "break")

    def test_irregular_grid(self):
        beats = list(range(0, 20001, 500))
        beats[8] = 4100
        doc = sample(beat_ms=beats, pts_ms=list(range(0, 20001, 100)))
        check(doc)
        self.assertEqual(doc["candidates"][0]["endMs"], 4100)
        self.assertEqual(doc["timebase"], "pts")

    def test_unknown_one(self):
        self.assertEqual(sample(first_one=None)["phrases"], [])

    def test_invalid_grid(self):
        with self.assertRaises(ValueError):
            sample(beat_ms=[0, 500, 500])

    def test_playlist_resume(self):
        calls = []

        def process(sid):
            calls.append(sid)
            if sid == "missing":
                raise PermissionError("private URL")
            if sid == "bad":
                raise ValueError("private URL")
            return sample(sid)

        ids = ["A", "missing", "A", "bad", "B"]
        out = playlist(ids, process)
        self.assertEqual(calls, ["A", "missing", "bad", "B"])
        self.assertEqual([x["sourceId"] for x in out["items"]], ids)
        self.assertEqual([x["status"] for x in out["items"]],
                         ["processed", "unavailable", "duplicate", "error", "processed"])
        self.assertNotIn("private URL", str(out))
        self.assertEqual(list(out["timelines"]), ["A", "B"])
        self.assertEqual(sum(len(x["transitions"]) for x in out["timelines"].values()), 8)
        calls.clear()
        retry = playlist(ids, process, out["timelines"])
        self.assertEqual(calls, ["missing", "bad"])
        self.assertEqual(retry["items"][4]["status"], "resumed")
