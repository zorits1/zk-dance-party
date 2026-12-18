"""Private, read-only video phrase learner. Rebuild on every admin request."""
from collections import Counter, defaultdict
from random import Random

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
    prev = None
    for oid in selected:
        c = candidates[oid]
        i, mid = c['beatStart'], c.get('moveId')
        if (type(i) is not int or not 0 <= i < len(beats)-8 or c['beatCount'] != 8
                or (c['startMs'], c['endMs']) != (beats[i], beats[i+8])):
            raise ValueError('candidate outside beat grid')
        ban = bans.get(mid) or {}
        codes = ban.get('codes') or {}
        if (i < one or (i-one) % 8 or not mid or not c.get('poseHash')
                or c.get('reviewState') in ('rejected', 'revoked')
                or reviews.get(oid, {}).get('state') != 'approved'
                or catalog.get(mid, {}).get('ok') is not True
                or ban.get('all') or codes.get(style) or (not style and any(codes.values()))):
            prev = None
            continue
        if not (prev and (prev['occurrenceId'], oid) in joins
                and prev['cutId'] == c['cutId'] and prev['endMs'] == c['startMs']):
            runs.append([])
        runs[-1].append((key(mid), beats[i+8]-beats[i], c['poseHash']))
        prev = c
    if get(root + '/activeRevision') != rev:
        return 'changed', []
    return ('learned' if runs else 'no_approved_steps'), runs


def train(get, ids, permissions, style=None):
    """get(path) must raise on read failure. permissions come from trusted admin state."""
    catalog = get('movemeta') or {}
    bans = get('moveban') or {}
    phrases, pairs, variants = Counter(), Counter(), defaultdict(Counter)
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
            for i, (mid, duration, pose) in enumerate(run):
                variants[mid][pose] += 1
                if i:
                    pairs[run[i-1][0], mid] += 1
                for length in (1, 2, 4):
                    if i+1 >= length:
                        part = run[i+1-length:i+1]
                        phrases[tuple(x[0] for x in part), tuple(x[1] for x in part)] += 1
    return dict(phrases=phrases, transitions=pairs, variants=variants, statuses=statuses)


def propose(get, ids, permissions, beat_ms, *, first_one, style=None, seed=0):
    """Generate an unpublished draft. No learned link is invented across sections."""
    beats = grid(beat_ms)
    if type(first_one) is not int or not 0 <= first_one <= len(beats)-9:
        raise ValueError('target downbeat required')
    model = train(get, ids, permissions, style)
    rng = Random(seed)
    used = Counter()
    plan = []
    pos = first_one
    last = None
    while pos+8 < len(beats) and model['phrases']:
        room = min(4, (len(beats)-1-pos)//8)
        options = [(seq, ms, count) for (seq, ms), count in model['phrases'].items()
                   if len(seq) <= room]
        linked = [x for x in options if model['transitions'][last, x[0][0]]]
        choices = linked or options
        size = max(len(x[0]) for x in choices)
        weights, seqs = [], []
        for seq, ms, count in choices:
            if len(seq) != size:
                continue
            target = [beats[pos+8*j+8]-beats[pos+8*j] for j in range(size)]
            fit = sum(min(a, b)/max(a, b) for a, b in zip(ms, target))/size
            strength = model['transitions'][last, seq[0]] if linked else 1
            weights.append(count * strength * fit**4 / (1+used[seq]))
            seqs.append(seq)
        seq = rng.choices(seqs, weights=weights)[0]
        used[seq] += 1
        for j, mid in enumerate(seq):
            plan.append(dict(moveId=mid, beatStart=pos, startMs=beats[pos],
                             endMs=beats[pos+8], phraseBeats=size*8 if not j else 0,
                             boundary='join' if j or linked else 'section'))
            pos += 8
        last = seq[-1]
    return dict(statuses=model['statuses'], draft=plan, approved=False,
                remainingBeats=len(beats)-1-pos)


def from_worker(fb, ids, permissions, beat_ms, **options):
    """Adapter for learn_worker.fb. The caller must be an authenticated admin."""
    def read(path):
        return fb('GET', path, None)
    return propose(read, ids, permissions, beat_ms, **options)
