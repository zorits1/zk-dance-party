"""Videós koreó-javaslat a felhős tanítóban (Claude; a modell: tools/choreo/phrase_model.py, Astra).

A stúdió (admin) kérése:  privateChoreo/req/{id} = {vid, sids:[...], beatMs:[...], firstOne, style, seed, ts}
                 jelző:  mocap_idx/r_{id} = {title, n:0, bpm:-5, ts}   (a munkafolyamat ebből tudja, hogy van munka)
Eredmény (privát):        privateChoreo/draft/{id} = {vid, ts, statuses, draft, remainingBeats, ...}, a jelzőn n = lépésszám, hiba: -2.
Az engedélyeket MINDIG frissen, a tárolt admin-döntésből (privateChoreo/v1/{sid}/perm) olvassuk – a kérésben küldött nem számít.
A javaslat csak előnézet (approved = false); a játék nem olvassa.
"""
import os, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path: sys.path.insert(0, ROOT)
from tools.choreo.phrase_model import from_worker  # noqa: E402
from tools.choreo.timeline_build import key  # noqa: E402


# Forrásonkénti olvasási hiba (INT-002, Astra #157): egy elérhetetlen / hibás videó nem állítja le a kérést; a sor „unavailable”, külön újrapróbálható.
# A közös olvasások (a kérés, a tiltólista a modellben) hibája továbbra is leállítja a tanulást.
SOURCE_ERRORS = (OSError, KeyError, TypeError, ValueError, AttributeError, IndexError, RuntimeError)


def permissions(fb, sids, failed=None):
    out = {}
    for sid in dict.fromkeys(sids):   # ismételt sor egyszer olvas
        try: p = fb('GET', f'privateChoreo/v1/{key(sid)}/perm', None) or {}
        except SOURCE_ERRORS as e:
            if failed is not None: failed[sid] = f'perm: {type(e).__name__}'
            continue
        if not isinstance(p, dict): p = {}
        if p.get('rights') == 'allowed' and isinstance(p.get('revision'), str):
            e = {'revision': p['revision'], 'rights': 'allowed'}
            if isinstance(p.get('firstOne'), (int, float)) and int(p['firstOne']) == p['firstOne']: e['firstOne'] = int(p['firstOne'])
            out[sid] = e
        elif p.get('rights') == 'denied':
            out[sid] = {'revision': p.get('revision'), 'rights': 'denied'}
    return out


def move_cache(fb, sids, perms, failed=None):
    """A forrásokban szereplő, jóváhagyott (movemeta.ok) lépések j3-adata a 3D-folytonosság pontozásához (opcionális: hiányában nincs 3D-összevetés)."""
    ids = set()
    for sid in dict.fromkeys(sids):
        p = perms.get(sid)
        if not p or p.get('rights') != 'allowed' or (failed and sid in failed): continue
        try:
            doc = fb('GET', f'privateChoreo/v1/{key(sid)}/revisions/{p["revision"]}/payload', None) or {}
            ids |= {c['moveId'] for c in doc.get('candidates') or [] if isinstance(c, dict) and c.get('moveId')}
        except SOURCE_ERRORS as e:
            if failed is not None: failed[sid] = f'payload: {type(e).__name__}'
    out = {}
    for mid in sorted(ids):
        try:
            meta = fb('GET', f'movemeta/{mid}', None) or {}
            if meta.get('ok') is not True: continue
            j3 = fb('GET', f'moves/{mid}/j3', None)
        except SOURCE_ERRORS: continue   # csak a 3D-összevetésből marad ki ez a lépés
        if isinstance(j3, str) and j3: out[mid] = {'j3': j3}
    return out


def rows(sids, statuses, failed):
    """Soronkénti eredmény a lista sorrendjében. Ismételt sor: „duplicate” + hivatkozás az első sorra (súlyt nem ad).
    Az előzetes olvasásban elbukott forrás első sora „unavailable” (újrapróbálható), akkor is, ha a modell jogosultság-hiányt látna."""
    first, out = {}, []
    for i, (sid, st) in enumerate(zip(sids, statuses)):
        r = {'i': i, 'sourceId': sid, 'status': st}
        if sid in first:
            r['status'], r['original'] = 'duplicate', first[sid]
        else:
            first[sid] = i
            if failed and sid in failed: r['status'], r['retry'], r['error'] = 'unavailable', True, failed[sid]
            elif st == 'unavailable': r['retry'] = True
        out.append(r)
    return out


def audio(req):
    """A dal hangtérképe (másodpercenként e = hangerő, p = ütősség) – ha a stúdió küldte."""
    a = req.get('audio')
    if not isinstance(a, dict): return None
    out = {k: [float(x) for x in a.get(k) or [] if isinstance(x, (int, float))][:3600] for k in ('e', 'p')}
    return out if out['e'] else None


def chorus(req):
    """A refrén [kezdés, vég] időpárjai másodpercben (a játék chz-je)."""
    out = []
    for x in req.get('chorus') or []:
        if isinstance(x, (list, tuple)) and len(x) == 2 and all(isinstance(v, (int, float)) for v in x) and x[1] > x[0]: out.append((float(x[0]), float(x[1])))
    return out[:64]


def run(fb, rid, note=print):
    req = fb('GET', f'privateChoreo/req/{rid}', None)
    if not isinstance(req, dict): raise RuntimeError('a kérés nem olvasható')
    sids = [key(s) for s in (req.get('sids') or [])][:50]
    beats = [int(b) for b in req.get('beatMs') or []]
    failed = {}
    perms = permissions(fb, sids, failed)
    moves = move_cache(fb, sids, perms, failed)
    for sid in failed: perms.pop(sid, None)   # a modell se olvassa félig: a sor „unavailable”
    res = from_worker(fb, sids, perms, beats, first_one=int(req.get('firstOne') or 0), style=req.get('style') or None,
                      seed=int(req.get('seed') or 0), moves=moves or None, audio=audio(req), chorus=chorus(req))   # üres tár = nincs 3D-összevetés (különben minden jelölt kiesne)
    R = rows(sids, res['statuses'], failed)
    by_id = {}
    for r in R: by_id.setdefault(r['sourceId'], r['status'])   # régi, azonosító szerinti nézet: az ELSŐ sor eredménye marad
    out = dict(vid=str(req.get('vid') or '')[:40], ts=int(time.time() * 1000), rows=R, statuses=by_id, draft=res['draft'],
               remainingBeats=res['remainingBeats'], motionCompared=res['motionCompared'], energyMatched=res['energyMatched'], approved=False)
    fb('PUT', f'privateChoreo/draft/{rid}', out)
    note(f'koreó-javaslat {rid}: {len(res["draft"])} nyolcas, sorok: ' + ', '.join(f'{r["sourceId"]}={r["status"]}' for r in R)[:300])
    return len(res['draft'])
