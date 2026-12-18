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


def permissions(fb, sids):
    out = {}
    for sid in sids:
        p = fb('GET', f'privateChoreo/v1/{key(sid)}/perm', None) or {}
        if p.get('rights') == 'allowed' and isinstance(p.get('revision'), str):
            e = {'revision': p['revision'], 'rights': 'allowed'}
            if isinstance(p.get('firstOne'), (int, float)) and int(p['firstOne']) == p['firstOne']: e['firstOne'] = int(p['firstOne'])
            out[sid] = e
        elif p.get('rights') == 'denied':
            out[sid] = {'revision': p.get('revision'), 'rights': 'denied'}
    return out


def move_cache(fb, sids, perms):
    """A forrásokban szereplő, jóváhagyott (movemeta.ok) lépések j3-adata a 3D-folytonosság pontozásához."""
    ids = set()
    for sid in sids:
        p = perms.get(sid)
        if not p or p.get('rights') != 'allowed': continue
        doc = fb('GET', f'privateChoreo/v1/{key(sid)}/revisions/{p["revision"]}/payload', None) or {}
        ids |= {c['moveId'] for c in doc.get('candidates') or [] if c.get('moveId')}
    out = {}
    for mid in sorted(ids):
        meta = fb('GET', f'movemeta/{mid}', None) or {}
        if meta.get('ok') is not True: continue
        j3 = fb('GET', f'moves/{mid}/j3', None)
        if isinstance(j3, str) and j3: out[mid] = {'j3': j3}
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
    perms = permissions(fb, sids)
    moves = move_cache(fb, sids, perms)
    res = from_worker(fb, sids, perms, beats, first_one=int(req.get('firstOne') or 0), style=req.get('style') or None,
                      seed=int(req.get('seed') or 0), moves=moves or None, audio=audio(req), chorus=chorus(req))   # üres tár = nincs 3D-összevetés (különben minden jelölt kiesne)
    out = dict(vid=str(req.get('vid') or '')[:40], ts=int(time.time() * 1000), statuses=dict(zip(sids, res['statuses'])), draft=res['draft'],
               remainingBeats=res['remainingBeats'], motionCompared=res['motionCompared'], energyMatched=res['energyMatched'], approved=False)
    fb('PUT', f'privateChoreo/draft/{rid}', out)
    note(f'koreó-javaslat {rid}: {len(res["draft"])} nyolcas, források: ' + ', '.join(f'{a}={b}' for a, b in zip(sids, res['statuses']))[:300])
    return len(res['draft'])
