"""Directed clip boundary scores for the unified catalogue."""
import base64
import json
from pathlib import Path

import numpy as np

from tools.choreo import movement_profiles as profiles


def boundary(m):
    p = np.frombuffer(base64.b64decode(m['j3'], validate=True), '<i2').reshape(-1, 17, 3).astype(float)
    hip = p[:, 11:13].mean(1)
    scale = np.median(np.linalg.norm(p[:, 5:7].mean(1)-hip, axis=1))
    # Preserve foot height relative to the clip floor, discard horizontal travel.
    p[:, :, 1] -= p[:, 15:17, 1].min()
    p[:, :, (0, 2)] -= hip[:, None, (0, 2)]
    p = p[:, 5:17] / scale
    step = m.get('len', 8) / len(p)
    n = max(1, round(.25 / step))
    return (p[0], (p[n]-p[0])/(step*n), p[-1], (p[-1]-p[-1-n])/(step*n))


def matrix(samples):
    start, vin, end, vout = np.asarray(samples).transpose(1, 0, 2, 3)
    weights = np.repeat([1, 1, 1, 1, 2, 3], 2)
    result = np.zeros((len(samples), len(samples)), dtype=np.uint8)
    for mirror in (0, 1):
        ids = np.arange(12) ^ mirror
        s, v = (x[:, ids] * [1-2*mirror, 1, 1] for x in (start, vin))
        for i, (pose, vel) in enumerate(zip(end, vout)):
            gap = np.linalg.norm(s-pose, axis=2)
            speed = np.linalg.norm(v-vel, axis=2)
            cost = np.average(gap + .125*speed, axis=1, weights=weights)
            # One nibble per relative mirror state. Neutral near 0.6 torso lengths.
            result[i] |= np.rint(15*np.exp(-cost/.85)).astype(np.uint8) << (4*mirror)
    return result


def build(root=Path('data')):
    profile = profiles.build(root)
    clips = {}
    for name in profiles.FILES[:3]:
        for m in json.loads((root / (name+'.json')).read_bytes())['moves']:
            clips.setdefault(profile['moves'][m['id']]['base'], m)
    ids = sorted(clips)
    scores = matrix([boundary(clips[k]) for k in ids])
    meta = dict(profile['meta'], schema='catalog_graph', generator='tools/choreo/catalog_graph.py')
    return dict(meta=meta, ids=ids, scores=base64.b64encode(scores.tobytes()).decode())


if __name__ == '__main__':
    payload = json.dumps(build(), separators=(',', ':'), sort_keys=True)+'\n'
    if len(payload.encode()) > 1_000_000:
        raise ValueError('graph budget')
    Path('data/choreo/catalog_graph_v1.json').write_text(payload, encoding='utf8')
