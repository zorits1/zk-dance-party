"""Offline movement descriptors. Run from repository root with Python + NumPy."""
import base64
import hashlib
import json
from pathlib import Path

import numpy as np

FILES = ('pro_moves', 'mixamo_moves', 'moves_aist', 'move_tags')
FEATURES = ('foot', 'arm', 'bounce', 'shift', 'twist', 'accent', 'offbeat', 'pace')
# Editorial priors, not probabilities. Only documented dance families get a prior.
FAMILIES = {
    'gHO': {'house': 5, 'deephouse': 4, 'edm': 3, 'techno': 3},
    'gMH': {'hiphop': 5, 'rap': 4, 'rnb': 3},
    'gLH': {'hiphop': 4, 'pop': 3, 'rnb': 3},
    'gBR': {'hiphop': 4, 'rap': 4}, 'gPO': {'hiphop': 4, 'funk': 3},
    'gLO': {'funk': 5, 'disco': 4, 'hiphop': 3},
    'gWA': {'disco': 5, 'funk': 4}, 'gLT': {'latin': 4},
}
# Relative movement preferences. Missing features are neutral.
PREFER = {
    'house': {'foot': 2, 'bounce': 1}, 'deephouse': {'foot': 1, 'accent': -1},
    'techno': {'pace': 1, 'bounce': 1}, 'edm': {'arm': 1, 'pace': 1},
    'hiphop': {'bounce': 1, 'accent': 1}, 'rap': {'bounce': 1, 'accent': 1},
    'rnb': {'twist': 1, 'accent': -1}, 'trap': {'accent': 1, 'offbeat': 1},
    'latin': {'shift': 1, 'twist': 1}, 'disco': {'arm': 1, 'shift': 1},
    'funk': {'offbeat': 1, 'accent': 1}, 'pop': {'arm': 1, 'pace': -1},
    'rock': {'arm': 1, 'accent': 1}, 'metal': {'accent': 1, 'pace': 1},
    'retro': {'shift': 1, 'arm': 1}
}


def features(m):
    p = np.frombuffer(base64.b64decode(m['j3'], validate=True), '<i2').reshape(-1, 17, 3).astype(float)
    if len(p) < 8 or len(p) != m.get('j3n', len(p)):
        raise ValueError(m['id'])
    hip = p[:, 11:13].mean(1)
    shoulder = p[:, 5:7].mean(1)
    scale = np.median(np.linalg.norm(shoulder - hip, axis=1))
    if scale <= 0:
        raise ValueError(m['id'])
    beats = m.get('len', 8)
    q = (p - hip[:, None]) / scale
    speed = np.linalg.norm(np.diff(q, axis=0), axis=2) * len(p) / beats
    foot, arm = speed[:, 15:17].mean(1), speed[:, 9:11].mean(1)
    pulse = (foot + arm) / 2
    # Ratio of motion near half beats vs whole beats. Phase is clip-relative.
    phase = (np.arange(len(pulse)) + .5) * beats / len(p)
    off = np.average(-np.cos(phase * 2 * np.pi), weights=pulse + 1e-8)
    shift = (hip[:, 0] - p[:, 15:17, 0].mean(1)) / scale
    twist = (q[:, 5, 2] - q[:, 6, 2]) - (q[:, 11, 2] - q[:, 12, 2])
    return [foot.mean(), arm.mean(), hip[:, 1].std()/scale, shift.std(), twist.std(),
            pulse.std() / (pulse.mean()+1e-8), off, pulse.mean()]


def score(m, tags, ranks):
    votes = {}
    for part in tags.get(m['id'], {}).get('st', m['st']).split(','):
        key, _, value = part.partition(':')
        votes[key] = min(5, max(0, float(value or 3)))
    for key, prior in FAMILIES.get(m['g'], {}).items():
        votes[key] = max(votes.get(key, 0), prior)
    # Specific, named sources take precedence over broad family labels.
    if m.get('src') == 'mx_NorthernSoulFloorCombo':
        votes = {'retro': 4, 'disco': 3, 'funk': 3}
    elif m.get('src') == 'mx_SwingDancing':
        votes = {'swing': 5, 'retro': 4}
    elif m.get('src') in ('mx_SambaDancing', 'mx_SalsaDancing'):
        votes = {'latin': 5, 'samba' if 'Samba' in m['src'] else 'salsa': 5}
    result = {}
    for key, vote in votes.items():
        w = PREFER.get(key, {})
        drift = sum((ranks[k]-50)*v for k, v in w.items()) / max(1, sum(map(abs, w.values())))
        result[key] = min(100, round(20*vote*(1+drift/200)))
    return result


def build(root=Path('data')):
    inputs = [(root / (f+'.json')).read_bytes() for f in FILES]
    a, b, c, labels = map(json.loads, inputs)
    moves = a['moves'] + b['moves'] + c['moves']
    raw = np.array([features(m) for m in moves])
    # Ties (including duplicate clips) get the same percentile.
    ranks = np.array([np.searchsorted(np.sort(col), col) for col in raw.T]).T
    ranks = np.rint(ranks * 100 / (len(moves)-1)).astype(int)
    out, seen = {}, {}
    for m, row in zip(moves, ranks.tolist()):
        mid = m['id']
        if mid in out:
            raise ValueError('duplicate id '+mid)
        canonical = seen.setdefault(m['j3'], mid)
        out[mid] = dict(base=canonical, f=row, styles=score(m, labels['tags'], dict(zip(FEATURES, row))))
    digest = hashlib.sha256(b'\0'.join(inputs)).hexdigest()
    meta = dict(schema='movement_profiles', version=1, created='2026-12-19',
                generator='tools/choreo/movement_profiles.py', sourceHash=digest)
    return dict(meta=meta, features=list(FEATURES), moves=out)


if __name__ == '__main__':
    payload = json.dumps(build(), sort_keys=True, separators=(',', ':')) + '\n'
    if len(payload.encode()) > 1_000_000:
        raise ValueError('profile budget')
    Path('data/choreo/movement_profiles_v1.json').write_text(payload, encoding='utf8')
