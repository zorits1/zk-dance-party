"""Offline Motion Graph v3 candidate. Run python -m tools.choreo.motion_graph_v3."""
import base64
import csv
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np

from tools import build_motion_graph as v2
from tools.choreo import move_audit

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data'
OUT = DATA / 'choreo/motion_graph_v3.json'
WEIGHTS = dict(pose=20, jvel=18, foot=18, com=12, torso=12, twist=10,
               intensity=5, rhythm=5)
SCALES = dict(pitch=20, roll=20, twist=60)


def distance(a, b):
    return np.abs((a - b + 180) % 360 - 180)


def edges(ids, quality):
    """Two JLIM modes, two ends, both variants. Last sample is exclusive."""
    usable = [k for k in ids if quality[k]['path'] == 'rot']
    idx = {key: i for i, key in enumerate(usable)}
    window = np.full((2, 2, len(idx), 6, 4), np.nan)
    with gzip.open(move_audit.CSV, 'rt') as stream:
        for r in csv.DictReader(stream):
            if r['id'] not in idx:
                continue
            frame = int(r['frame'])
            if not (0 <= frame < 6 or 186 <= frame < 192):
                continue
            slot = window[int(r['jlim']), int(frame >= 186), idx[r['id']], frame % 6]
            if r['path'] != 'rot' or np.isfinite(slot).any():
                raise ValueError('invalid boundary')
            slot[:] = [float(r[k]) for k in ('torsoPitch', 'torsoRoll', 'armTwistUL', 'armTwistUR')]
    if not np.isfinite(window).all():
        raise ValueError('missing boundary')
    raw = np.median(window, axis=3)
    mirror = raw[..., [0, 1, 3, 2]] * [1, -1, -1, -1]
    variants = np.stack((raw, mirror), axis=3).reshape(2, 2, -1, 4)
    indices = [2*i + m for i, key in enumerate(ids) if key in idx for m in (0, 1)]
    return np.array(indices), variants


def components(mode):
    start, end = mode
    d = distance(end[:, None], start[None, :])
    tilt = np.exp(-.5 * (d[..., 0]/SCALES['pitch'] + d[..., 1]/SCALES['roll']))
    twist = np.exp(-d[..., 2:].mean(axis=2)/SCALES['twist'])
    return tilt, twist


def score(base, indices, features, modes):
    block = np.ix_(indices, indices)
    f = {k: v[block].astype(float) for k, v in features.items()}
    tilt, f['twist'] = np.mean([components(m) for m in modes], axis=0)
    f['torso'] = (tilt + f['torso']) / 2
    total = sum(w*np.nan_to_num(f[k]) for k, w in WEIGHTS.items())
    valid = sum(w*np.isfinite(f[k]) for k, w in WEIGHTS.items())
    result = base.copy()
    known = (base[block] != 255) & (valid >= 60)
    values = np.rint(100*total/np.maximum(valid, 1))
    result[block] = np.where(known, values, base[block])
    return result


def build():
    moves, _ = v2.load_moves(str(ROOT))
    ids = [m['id'] for m in moves]
    old = json.loads((DATA / 'motion_graph_v1.json').read_bytes())
    quality = json.loads(move_audit.OUTPUT.read_bytes())['moves']
    if ids != old['ids'] or set(ids) != set(quality):
        raise ValueError('catalog mismatch')
    n = 2*len(ids)
    base = np.fromfile(DATA / 'motion_graph_v1.bin', dtype=np.uint8).reshape(n, n)
    ix, modes = edges(ids, quality)
    # Reuse the published features only where both endpoints have poseQ data.
    variants = v2.build_variants(moves, v2.DEFAULTS)
    features = {k: np.full((n, n), np.nan) for k in v2.FEATS}
    for i in ix:
        for j in ix:
            if base[i, j] == 255:
                continue
            f = v2.pair_feats(variants[i], variants[j], v2.DEFAULTS)
            if round(100*v2.score(f, v2.DEFAULTS)[0]) != base[i, j]:
                raise ValueError('v2 reference mismatch')
            for k, value in f.items():
                features[k][i, j] = value
    matrix = score(base, ix, features, modes)
    source = hashlib.sha256()
    for path in (DATA/'pro_moves.json', DATA/'mixamo_moves.json', DATA/'motion_graph_v1.json',
                 DATA/'motion_graph_v1.bin', move_audit.CSV, move_audit.OUTPUT):
        source.update(hashlib.sha256(path.read_bytes()).digest())
    meta = dict(schema='motion_graph_v3', version=3, created='2026-12-18',
                generator='tools/choreo/motion_graph_v3.py', sourceHash=source.hexdigest(),
                weights=WEIGHTS, scales=SCALES, variants=old['meta']['variants'],
                modes=['off', 'on'], size=n, unknown=255, source=old['meta']['source'],
                sha256=hashlib.sha256(matrix.tobytes()).hexdigest())
    obj = dict(meta=meta, ids=ids, chain=old['chain'],
               matrix=base64.b64encode(matrix.tobytes()).decode('ascii'))
    raw = (json.dumps(obj, sort_keys=True, separators=(',', ':')) + '\n').encode()
    if len(raw) > 1_000_000:
        raise ValueError('oversize')
    return raw, base, matrix, ix, modes


if __name__ == '__main__':
    raw, *_ = build()
    OUT.write_bytes(raw)
