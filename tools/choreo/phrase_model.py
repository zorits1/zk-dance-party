"""Private, read-only video phrase learner. Rebuild on every admin request."""
from collections import Counter, defaultdict
from random import Random
from math import log, log1p
from statistics import median
from functools import lru_cache
from heapq import nlargest
from base64 import b64decode

import numpy as np

from .timeline_build import key


def grid(times):
    if (len(times) < 9 or any(type(t) is not int or t < 0 for t in times)
            or any(a >= b for a, b in zip(times, times[1:]))):
        raise ValueError('invalid beat grid')
    return times


def load_source(get, sid, permission, catalog, bans, style):
    root = 'privateChoreo/v1/' + key(sid)
    rev = key(get(root + '/activeRevision'))
    if permission.get('revision') != rev or permission.get('rights') != 'allowed':
        return 'permission_required', []
    doc = get(f'{root}/revisions/{rev}/payload')
    if (doc['sourceId'] != sid or doc['sourceRevision'] != rev
            or doc['meta']['sourceHash'] != rev or doc['meta']['version'] != 1
            or doc['meta']['schema'] != 'choreo_timeline_spec' or doc['tracker'] != 'sam3d'
            or doc['meta']['generator'] != 'tools/choreo/timeline_build.py'):
        raise ValueError('not an active SAM timeline')
    if doc.get('rights') not in ('allowed', 'pending'):
        return 'denied', []
    beats = grid(doc['beatMs'])
    one = doc.get('firstOne', permission.get('firstOne'))
    if type(one) is not int or not 0 <= one < len(beats)-1:
        return 'downbeat_required', []
    reviews = get(f'{root}/reviews/{rev}') or {}
    candidates = {c['occurrenceId']: c for c in doc['candidates']}
    selected = doc['selected']
    if len(candidates) != len(doc['candidates']) or len(set(selected)) != len(selected):
        raise ValueError('duplicate occurrence')
    joins = {(a, b) for a, b, state in doc.get('transitions', []) if state == 'join'}
    runs = []
    last_end = 0
    prev = None
    for oid in selected:
        c = candidates[oid]
        i, mid = c['beatStart'], c.get('moveId')
        if (type(i) is not int or not last_end <= i < len(beats)-8 or c['beatCount'] != 8
                or (c['startMs'], c['endMs']) != (beats[i], beats[i+8])):
            raise ValueError('candidate outside beat grid')
        last_end = i + 8
        ban = bans.get(mid) or {}
        codes = ban.get('codes') or {}
        if (i < one or (i-one) % 8 or not mid or not c.get('poseHash')
                or c.get('reviewState') in ('rejected', 'revoked')
                or reviews.get(oid, {}).get('state') != 'approved'
                or catalog.get(mid, {}).get('ok') is not True
                or ban.get('all') or codes.get(style) or (not style and any(codes.values()))):
            prev = None
            continue
        # Validate before aggregation so a corrupt late occurrence cannot
        # leave partial counts or abort processing the remaining videos.
        pose = c['poseHash']
        if (not isinstance(pose, str) or len(pose) != 64
                or any(ch not in '0123456789abcdef' for ch in pose)):
            raise ValueError('invalid SAM pose fingerprint')
        key(c['cutId'])
        if not (prev and (prev['occurrenceId'], oid) in joins
                and prev['cutId'] == c['cutId'] and prev['endMs'] == c['startMs']):
            runs.append([])
        runs[-1].append((key(mid), beats[i+8]-beats[i], c['poseHash'], c.get('deltaRmsMicro')))
        prev = c
    if get(root + '/activeRevision') != rev:
        return 'changed', []
    return ('learned' if runs else 'no_approved_steps'), runs


def train(get, ids, permissions, style=None):
    """get(path) must raise on read failure. permissions come from trusted admin state."""
    catalog = get('movemeta') or {}
    bans = get('moveban') or {}
    phrases, pairs, variants = Counter(), Counter(), defaultdict(Counter)
    activity, triples = defaultdict(list), Counter()
    statuses = []
    seen = set()
    for sid in ids:
        try:
            key(sid)
            if sid in seen:
                statuses.append('duplicate')
                continue
            seen.add(sid)
            status, runs = load_source(get, sid, permissions.get(sid, {}), catalog, bans, style)
        except (OSError, KeyError, TypeError, ValueError, AttributeError, IndexError):
            statuses.append('unavailable')
            continue
        statuses.append(status)
        for run in runs:
            for i, (mid, duration, pose, speed) in enumerate(run):
                if type(speed) in (float, int) and 0 <= speed < 1e15:
                    activity[mid].append(speed)
                if i >= 2:
                    triples[run[i-2][0], run[i-1][0], mid] += 1
                variants[mid][pose] += 1
                if i:
                    pairs[run[i-1][0], mid] += 1
                for length in (1, 2, 4):
                    if i+1 >= length:
                        part = run[i+1-length:i+1]
                        phrases[tuple(x[0] for x in part), tuple(x[1] for x in part)] += 1
    return dict(phrases=phrases, transitions=pairs, triples=triples,
                activity={m: median(v) for m, v in activity.items()}, variants=variants, statuses=statuses)


def _motion(move):
    """Match the game's decodeJ3. Compare root-relative positions and velocities."""
    raw = b64decode(move['j3'], validate=True)
    if not 6*102 <= len(raw) <= 20000 or len(raw) % 102:
        raise ValueError('bad motion')
    p = np.frombuffer(raw, dtype='<i2').reshape(-1, 17, 3).astype(float)/100
    p -= p[:, [11, 12]].mean(axis=1, keepdims=True)
    v = np.diff(p, axis=0)*len(p)/8
    return p[:3].mean(0), p[-3:].mean(0), v[:3].mean(0), v[-3:].mean(0)


def _song(beats, first, audio, chorus):
    power = audio.get('e') or []
    pulse = audio.get('p') or power
    levels = [(a+b)/2 for a, b in zip(power, pulse)]
    ref = (median(levels) or 1) if levels else 1
    slots = []
    for i in range(first, len(beats)-8, 8):
        a, b = beats[i], beats[i+8]
        block = levels[a//1000:(b+999)//1000]
        energy = None if not block else min(1., max(0., median(block)/ref-.5))
        hook = next((j for j, (lo, hi) in enumerate(chorus)
                     if lo <= (a+b)/2000 < hi), None)
        slots.append((i, b-a, energy, hook))
    return slots


def propose(get, ids, permissions, beat_ms, *, first_one, style=None, seed=0,
            audio=None, chorus=(), moves=None):
    """Plan a private draft over the song. Chorus bounds use seconds."""
    beats = grid(beat_ms)
    if type(first_one) is not int or not 0 <= first_one <= len(beats)-9:
        raise ValueError('target downbeat required')
    model = train(get, ids, permissions, style)
    slots = _song(beats, first_one, audio or {}, chorus)
    rng = Random(seed)
    activity = model['activity']
    scale = sorted(activity.values())
    if scale and scale[-1] > scale[0]:
        ranks = {x: j/(len(scale)-1) for j, x in enumerate(scale)}
        energy = {mid: ranks[x] for mid, x in activity.items()}
    else:
        energy = {}
    motion = {}
    if moves is not None:
        for mid in model['variants']:
            try:
                motion[mid] = _motion(moves[mid])
            except (KeyError, ValueError, TypeError):
                continue

    @lru_cache(maxsize=8192)
    def cost(a, b):
        if a not in motion or b not in motion:
            return 0.
        _, pos, _, vel = motion[a]
        start, _, speed, _ = motion[b]
        return (np.linalg.norm(pos-start, axis=1).mean() +
                .25*np.linalg.norm(vel-speed, axis=1).mean())

    groups = defaultdict(list)
    for (seq, ms), count in sorted(model['phrases'].items()):
        if moves is None or all(m in motion for m in seq):
            groups[len(seq)].append((seq, ms, count))
    # Each hypothesis carries its own refrain, history and repetition counts.
    beam = [(0., (), {}, Counter(), ())]
    offset = pos = 0
    while pos < len(slots) and groups:
        hook = slots[pos][3]
        if not pos or slots[pos-1][3] != hook:
            offset = 0
        room = 1
        while room < 4 and pos+room < len(slots) and slots[pos+room][3] == hook:
            room += 1
        size = max(k for k in groups if k <= room)
        theme = (offset, size) if hook is not None else None
        local = {}
        for seq, ms, freq in groups[size]:
            value = .4*log1p(freq)
            for j, mid in enumerate(seq):
                _, duration, target, _ = slots[pos+j]
                value -= 3*abs(log(duration/ms[j]))
                if target is not None and mid in energy:
                    value -= 2*abs(target-energy[mid])
                if j:
                    value -= cost(seq[j-1], mid)
            local[seq] = max(local.get(seq, -float('inf')), value)
        candidates = []
        for score, history, hooks, used, path in beam:
            remembered = hooks.get(theme)
            options = [remembered] if remembered else local
            def rank(seq):
                joined = bool(history and model['transitions'][history[-1], seq[0]])
                delta = local[seq] + rng.random()*.025
                if history:
                    delta -= cost(history[-1], seq[0])
                    if joined:
                        delta += .7*log1p(model['transitions'][history[-1], seq[0]])
                        if len(history) >= 2:
                            delta += .7*log1p(model['triples'][history[-2], history[-1], seq[0]])
                    else:
                        delta -= 1.5
                if not remembered:
                    delta -= 1.25*log1p(used[seq])
                    delta -= .25*sum(mid in history for mid in seq)
                return score+delta, seq, joined
            for total, seq, joined in nlargest(12, map(rank, options)):
                next_hooks = hooks
                if theme is not None and not remembered:
                    next_hooks = hooks.copy()
                    next_hooks[theme] = seq
                counts = used.copy()
                counts[seq] += 1
                tail = ((history if joined else ()) + seq)[-4:]
                candidates.append((total, tail, next_hooks, counts, path+((seq, joined),)))
        beam = nlargest(12, candidates, key=lambda x: x[0])
        pos += size
        offset += size

    plan = []
    pos = first_one
    for seq, joined in beam[0][-1]:
        for j, mid in enumerate(seq):
            plan.append(dict(moveId=mid, beatStart=pos, startMs=beats[pos],
                             endMs=beats[pos+8], phraseBeats=len(seq)*8 if not j else 0,
                             boundary='join' if j or joined else 'section'))
            pos += 8
    return dict(statuses=model['statuses'], draft=plan, approved=False,
                remainingBeats=len(beats)-1-pos, motionCompared=bool(motion),
                energyMatched=bool(energy and any(s[2] is not None for s in slots)))


def from_worker(fb, ids, permissions, beat_ms, **options):
    """Adapter for learn_worker.fb. The caller must be an authenticated admin."""
    def read(path):
        return fb('GET', path, None)
    return propose(read, ids, permissions, beat_ms, **options)
