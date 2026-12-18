"""INT-002 · A videós koreográfiai idővonal privát mentése (Claude; az adatforma: docs/choreo/choreo_timeline_spec.md, ASTRA-001/002).

Útvonal (csak admin olvashatja / írhatja, firebase-rules.json):
  privateChoreo/v1/{sourceId}/revisions/{sourceRevision}/payload   – az idővonal (egyszer írható, felülírni tilos)
  privateChoreo/v1/{sourceId}/activeRevision                       – az érvényes revízió (feltételes írással vált)
  privateChoreo/v1/{sourceId}/reviews/{sourceRevision}/{occId}     – emberi döntések (később, a stúdióból)
A játék kliense ezt NEM tölti le. Videó, nyers pont, letöltési URL nincs benne.

Szabály: a tanítás akkor is sikeres, ha ez a mentés hibázik (csak naplózunk).
"""
import json, os, sys, urllib.error, urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'choreo'))
import timeline_build as TB  # noqa: E402  (Astra, ASTRA-002)

BASE = 'privateChoreo/v1'


def beat_grid(duration_ms, bpm, t0):
    """Egész ms ütemhatárok a videóban (záróhatárral), ugyanazon a rácson, amelyen a lépések kezdődnek."""
    p = 60000.0 / bpm
    first = (t0 or 0.0) * 1000.0 % p
    out, k = [], 0
    while True:
        b = int(round(first + k * p))
        if b > duration_ms: break
        if not out or b > out[-1]: out.append(b)
        k += 1
    return out


def assign_moves(doc, saved, bpm):
    """A sikeresen elmentett lépések (moveId, kezdés mp) hozzárendelése a legközelebbi, fél ütésen belüli jelölthöz.
    Csak a moveId kerül rá – a reviewState marad 'pending' (a gép javaslata nem jóváhagyás)."""
    half = 30000.0 / bpm
    used = set()
    for mid, t in saved:
        st = t * 1000.0
        best = min((c for c in doc['candidates'] if c['occurrenceId'] not in used), default=None,
                   key=lambda c: abs(c['startMs'] - st))
        if best is not None and abs(best['startMs'] - st) <= half:
            best['moveId'] = mid
            used.add(best['occurrenceId'])
    return len(used)


def build(npz, *, source_id, created, duration_ms, bpm, t0, tracker_version, saved, first_one=None):
    beats = beat_grid(duration_ms, bpm, t0)
    doc = TB.build(npz, source_id=source_id, created=created, beat_ms=beats, tracker_version=tracker_version,
                   dancer_id='sam-main', first_one=first_one)
    n = assign_moves(doc, saved, bpm)
    return doc, n


def save(fb, fb_etag, doc):
    """fb(method, path, data) – a tanító Firebase-hívása; fb_etag(path, value) – feltételes írás (ETag) a mutatóhoz.
    Visszatér: 'saved' | 'exists' (idempotens)."""
    sid, rev = TB.key(doc['sourceId']), doc['sourceRevision']
    if not doc.get('selected'): return 'no_steps'
    base = f'{BASE}/{sid}'
    have = fb('GET', f'{base}/revisions/{rev}/payload/meta', None)
    if have is None:
        fb('PUT', f'{base}/revisions/{rev}/payload', doc)
        res = 'saved'
    else:
        if have.get('sourceHash') != doc['meta']['sourceHash']: raise RuntimeError('revízió-ütközés: eltérő tartalom, nem írom felül')
        res = 'exists'
    fb_etag(f'{base}/activeRevision', rev)
    return res


def etag_put(fb_url, path, value, timeout=30):
    """A mutató váltása csak a várt előző értékről (RTDB REST ETag + if-match). Ütközésnél egyszer újrapróbál."""
    for _ in range(2):
        r = urllib.request.Request(fb_url(path), headers={'X-Firebase-ETag': 'true'})
        with urllib.request.urlopen(r, timeout=timeout) as h: tag = h.headers.get('ETag')
        w = urllib.request.Request(fb_url(path), method='PUT', data=json.dumps(value).encode(),
                                   headers={'Content-Type': 'application/json', 'if-match': tag})
        try:
            with urllib.request.urlopen(w, timeout=timeout): return True
        except urllib.error.HTTPError as e:
            if e.code != 412: raise
    raise RuntimeError('az aktív revízió közben megváltozott')
