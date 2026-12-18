"""Opt-in observation repair and beat-aligned recognition, no network or writes."""
import hashlib
import json

import numpy as np


def association(center, size, xs, target, velocity, missed):
    """MediaPipe candidate cost in torso units, including predicted translation."""
    old, scale, shape = target
    residual = np.linalg.norm(center - old - velocity * min(4, missed + 1))
    pose = (xs[[11, 12, 23, 24, 25, 26], :2] - center) / max(size, 1)
    return (residual / max(scale, 1) + abs(size / max(scale, 1) - 1)
            + .35 * np.median(np.linalg.norm(pose - shape, axis=1)))


def observations(world, img, cut, width, height, fps, bones, pairs):
    """Flag improbable observations before the worker interpolates short gaps."""
    xyz, xy, split = world.copy(), img.copy(), cut.astype(bool).copy()
    visible = xy[..., 2]
    outside = ((xy[..., 0] < 0) | (xy[..., 0] >= width) |
               (xy[..., 1] < 0) | (xy[..., 1] >= height))
    visible[outside | ~np.isfinite(xy).all(-1) | ~np.isfinite(xyz).all(-1)] = 0
    torso = [5, 6, 11, 12]
    centers = xy[:, torso, :2].mean(1)
    size = np.linalg.norm(xy[:, 5:7, :2].mean(1)-xy[:, 11:13, :2].mean(1), axis=1)
    good = (visible[:, torso] > .3).all(1) & (size > .07 * height)
    perm = np.arange(xyz.shape[1])
    for a, b in pairs:
        perm[a], perm[b] = b, a
    prev = None
    for i in range(len(xyz)):
        if split[i]:
            prev = None
        if not good[i]:
            continue
        if prev is not None:
            gap = i-prev
            scale = size[i]/size[prev]
            shift = np.linalg.norm(centers[i]-centers[prev])/size[prev]
            if gap > max(2, round(.18*fps)) or shift > .8+.15*gap or not .55 < scale < 1.8:
                split[i] = True
            elif gap == 1:
                # A label inversion should improve both camera and body-space fits.
                core = np.arange(5, 17)
                def inverted(points):
                    before = points[prev, core]
                    stay = np.linalg.norm(points[i, core]-before, axis=1)
                    flip = np.linalg.norm(points[i, perm[core]]-before, axis=1)
                    return (flip < .55*stay).sum() >= 9
                if inverted(xy[..., :2]) and inverted(xyz):
                    xy[i], xyz[i] = xy[i, perm], xyz[i, perm]
        prev = i

    boundaries = np.r_[0, np.flatnonzero(split[1:])+1, len(xyz)]
    for start, stop in zip(boundaries, boundaries[1:]):
        if stop-start < 4:
            continue
        p = xyz[start:stop]
        vis = visible[start:stop]
        for a, b in bones:
            lengths = np.linalg.norm(p[:, a]-p[:, b], axis=1)
            usable = (vis[:, a] >= .3) & (vis[:, b] >= .3) & (lengths > .01)
            if usable.sum() < 3:
                continue
            typical = np.median(lengths[usable])
            bad = (lengths < .58*typical) | (lengths > 1.48*typical)
            vis[bad, b] = 0
            # Reject a spike only if the two neighbours agree.
            x = p[:, b]
            offset = np.linalg.norm(x[1:-1]-(x[2:]+x[:-2])/2, axis=1)
            span = np.linalg.norm(x[2:]-x[:-2], axis=1)
            vis[1:-1, b][(offset > .65*typical) & (span < .4*typical)] = 0
    # Keep unreliable runs missing. Do not copy hands/feet from rejected parents.
    for parent, child in ((9,21), (10,22), (15,17), (16,18), (15,19), (16,20)):
        visible[visible[:, parent] < .22, child] = 0
    return xyz, xy, split


def descriptor(joints):
    """Normalised 3D trajectory and support changes in a facing-aligned window."""
    p = joints[:, :17].astype(float)
    hips = p[:, 11:13].mean(1)
    scale = max(1e-6, np.median(np.linalg.norm(p[:, 5:7].mean(1)-hips, axis=1)))
    ankles = p[:, 15:17] / scale
    speed = np.linalg.norm(np.diff(ankles, axis=0, prepend=ankles[:1]), axis=2)
    height = ankles[..., 1] - np.percentile(ankles[..., 1], 5)
    planted = (speed < .065) & (height < .16)
    shape = (p[:, [7,8,9,10,13,14,15,16]]-hips[:, None])/scale
    return shape, planted


def distance(a, b):
    # Compare in beat time after the existing body-facing and tempo normalization.
    x, feet = a
    y, other = b
    error = np.linalg.norm(x-y, axis=-1)
    # Downweight one-sample timing drift without discarding the aligned distance.
    nearby = np.pad(y, ((1,1),(0,0),(0,0)), mode='edge')
    best = np.minimum(np.linalg.norm(x-nearby[:-2], axis=-1),
                      np.linalg.norm(x-nearby[2:], axis=-1))
    error = .5*(error + np.minimum(best, error))
    return float(error.mean() + .4*np.percentile(error, 90) + .25*(feet != other).mean())


def choose(candidates, limit):
    """Find a common eight-count phase before selecting unique representatives."""
    if not candidates:
        return []
    phases = [[c for c in candidates if c['beat'] % 8 == k] for k in range(8)]
    def merit(group):
        total = 0.
        for c in group:
            shape, support = descriptor(c['J'])
            c['signature'] = shape, support
            # Prefer a supported landing and a clean start, not only high amplitude.
            onset = float(support[:3].any(axis=1).mean())
            total += 1 + .2*c['q'] + .25*onset + .1*np.clip(c['sc_ch'], -2, 3)
        return total
    windows = max(phases, key=merit)
    picked = []
    for c in sorted(windows, key=lambda x: (-x['q'], -x['sc_ch'], x['st'])):
        matches = [(distance(c['signature'], p['signature']), i) for i, p in enumerate(picked)]
        if matches and min(matches)[0] < .18:
            picked[min(matches)[1]]['times'].append(c['st'])
        elif len(picked) < limit:
            c['times'] = [c['st']]
            picked.append(c)
    return sorted(picked, key=lambda x: x['st'])


def align(doc, breaks_ms):
    """Select mapped occurrences and preserve gaps without guessing a downbeat."""
    chosen = sorted((c for c in doc['candidates'] if c.get('moveId')),
                    key=lambda c: c['startMs'])
    doc['selected'], doc['transitions'], doc['phrases'] = [], [], []
    prev = None
    for c in chosen:
        if any(c['startMs'] < t < c['endMs'] for t in breaks_ms):
            continue
        if prev and c['startMs'] < prev['endMs']:
            continue
        oid = c['occurrenceId']
        if prev:
            join = (c['cutId'] == prev['cutId'] and c['startMs'] == prev['endMs']
                    and c['startMs'] not in breaks_ms)
            doc['transitions'].append([prev['occurrenceId'], oid, 'join' if join else 'break'])
        doc['selected'].append(oid)
        prev = c
    inputs = [doc['sourceRevision'], 'recognition-v1', doc['selected'], doc['transitions'],
              [(c['occurrenceId'], c['moveId']) for c in chosen]]
    rev = hashlib.sha256(json.dumps(inputs, separators=(',', ':')).encode()).hexdigest()
    doc['sourceRevision'] = doc['meta']['sourceHash'] = rev


def reference_bank(path):
    """Optional private, human-labelled examples in the game's J3 format."""
    import base64
    with open(path, encoding='utf8') as stream:
        samples = json.load(stream)
    bank = []
    for sample in samples:
        if sample.get('approved') is not True or sample.get('rights') != 'allowed':
            continue
        label = sample.get('name', '').strip()
        if not label or len(label) > 48 or not label.isprintable():
            continue
        blob = base64.b64decode(sample['j3'], validate=True)
        if len(blob) != 96*17*3*2:
            continue
        pose = np.frombuffer(blob, dtype='<i2').reshape(96, 17, 3).astype(float)/100
        if np.median(np.linalg.norm(pose[:, 5:7].mean(1)-pose[:, 11:13].mean(1), axis=1)) > .01:
            bank.append((label, descriptor(pose)))
    return bank


def identify(joints, bank):
    if not bank:
        return None
    signature = descriptor(joints)
    scores = {}
    for label, template in bank:
        scores[label] = min(scores.get(label, float('inf')), distance(signature, template))
    best = sorted((value, label) for label, value in scores.items())
    if best[0][0] > .32 or (len(best) > 1 and best[1][0] - best[0][0] < .07):
        return None
    return best[0][1]
