#!/usr/bin/env python3
"""
Cut The Rug – EGYLÉPÉSES TANÍTÁS VIDEÓBÓL (felhőben, GitHub Actions-ön fut, ingyen).

Forrás: CSAK saját vagy engedélyezett videó, amelyet az admin a Tanulás Managerben feltölt (darabokban: mocap/c_<id>_<k>, a sor: mocap_idx/q_<id>, bpm = -1).
2026-12-11 (P0-03): a YouTube-ból letöltő / felvevő utak (yt-dlp, laptop-segéd, lapfelvétel) megszűntek – a YouTube feltételei ezt nem engedik.
Ez a program 5 percenként ránéz a sorra, és minden feltöltött videóra:
  1. összerakja a feltöltött darabokból;
  2. a zenéből méri a tempót és az első ütemet (librosa);
  3. képkockánként megkeresi a táncost (MediaPipe Pose – „heavy” modell, 3D világkoordináták), követi, ha többen vannak,
     a vágásokat (jelenetváltás) felismeri és ott megszakítja a mozgást;
     2026-12-03: TÖBB PONT – a 17 testpont mellett a sarok, a lábujj és a kézfej is (23 pont), pontonkénti láthatóság-szűréssel
     (a takart / képből kilógó végtagot nem „találja ki”), a csípő magassága a talajfogásból (a kamera mozgása nem számít);
  4. a csípő útját a képből és a test méretéből 3D-ben visszaszámolja (oldalra lépés, ugrás megmarad; kameramozgás kiszűrve);
  5. ugyanazzal a nyolcas-kereső / minőség-szűrő eljárással bontja lépésekre, mint a profi (AIST++) lépéseket;
  6. a jó lépéseket EGYENESEN a közös stílus-könyvtárba menti (Firebase „moves”) – a játék azonnal használja őket.
A sorbejegyzésen jelzi az állapotot (n = -1 dolgozik, n > 0 kész: ennyi lépés, n = -2 hiba – a címben az ok).

Helyi próba:  python tools/learn_worker.py --file sajat_video.mp4 --style House
"""
import argparse, json, math, os, re, subprocess, sys, tempfile, time, urllib.request, urllib.error, urllib.parse
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pro_moves as PM

# Felismerés V2 (Astra, #146): 2026-12-18 óta az ALAP. Kikapcsolás: a Tanulás Managerben „Régi feldolgozás” (Firebase cfg/learn/v2 = false),
# vagy a környezetben CUTRUG_RECOGNITION_V2=0. Feladatonként frissen olvassuk (learn_mode).
RECOGNITION = os.environ.get('CUTRUG_RECOGNITION_V2', '1') != '0'
from choreo import recognition as recognition_v2
from mocap_to_moves import resample, smooth, extract, STYLE_CODE

FB = os.environ.get('FB_URL', 'https://zk-dance-party-default-rtdb.europe-west1.firebasedatabase.app').rstrip('/')
MODEL_URL = 'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_heavy/float16/latest/pose_landmarker_heavy.task'
MAX_JOBS = 3
# MediaPipe-33 → COCO-17 (+ 6 kiegészítő pont: 17/18 bal/jobb sarok, 19/20 bal/jobb lábujj, 21/22 bal/jobb kézfej = a mutató- és a kisujj töve közepe)
MP2COCO = [0, 2, 5, 7, 8, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28]
NJ = 23
VIS_MIN = np.array([.12] * 5 + [.3] * 2 + [.22] * 4 + [.3] * 2 + [.28] * 4 + [.3] * 4 + [.3] * 2)   # ez alatt a pontot NEM hisszük el (takarás / képen kívül)


def to23(a33):
    """(33,3) → (23,3): COCO-17 + sarok, lábujj, kézfej. A 3. oszlop lehet z (világ) vagy láthatóság (kép) – a kézfejnél átlag."""
    o = np.empty((NJ, 3), dtype=np.float32)
    o[:17] = a33[MP2COCO]; o[17] = a33[29]; o[18] = a33[30]; o[19] = a33[31]; o[20] = a33[32]
    o[21] = (a33[19] + a33[17]) / 2; o[22] = (a33[20] + a33[18]) / 2
    return o


def note(msg):
    print('::notice::' + str(msg).replace('\n', ' ')[:900], flush=True)


# ---------------- Firebase (REST, a szabályok szerint) ----------------
# Belépés (2026-12-05): ha a GitHub-titkokban megvan az admin fiók (FB_ADMIN_EMAIL / FB_ADMIN_PASSWORD), azzal lép be
# (a régi lépések leminősítése és az osztályzat csak adminnak engedett); különben névtelenül; API-kulcs nélkül token nélkül.
FB_API_KEY = os.environ.get('FB_API_KEY') or 'AIzaSyBaw3zePXoLyQkOvRDwh9XaMDUUNYEisug'
_TOK = {'t': '', 'exp': 0.0, 'fail': 0.0}


def fb_token(force=False):
    if not FB_API_KEY or not FB.startswith('https://zk-dance-party-'): return ''
    now = time.time()
    if not force and _TOK['t'] and now < _TOK['exp'] - 120: return _TOK['t']
    if not force and now < _TOK['fail']: return ''
    em, pw = os.environ.get('FB_ADMIN_EMAIL', ''), os.environ.get('FB_ADMIN_PASSWORD', '')
    body = {'returnSecureToken': True}
    if em and pw: body.update(email=em, password=pw)
    url = 'https://identitytoolkit.googleapis.com/v1/accounts:' + ('signInWithPassword' if em and pw else 'signUp') + '?key=' + urllib.parse.quote(FB_API_KEY)
    try:
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=30) as r: j = json.loads(r.read())
        _TOK.update(t=j['idToken'], exp=now + int(j.get('expiresIn', 3600)))
        if not _TOK.get('said'): print('Firebase-belépés:', 'admin' if em and pw else 'névtelen'); _TOK['said'] = 1
        return _TOK['t']
    except Exception as e:
        print('Firebase-belépés sikertelen:', e); _TOK.update(t='', fail=now + 60); return ''


def _fb_url(path, query=''):
    t = fb_token()
    q = '&'.join(x for x in (query, ('auth=' + urllib.parse.quote(t)) if t else '') if x)
    return f'{FB}/{path}.json' + ('?' + q if q else '')


def _fb_open(make, timeout):
    try:
        with urllib.request.urlopen(make(), timeout=timeout) as r: return json.loads(r.read() or b'null')
    except urllib.error.HTTPError as e:
        if e.code != 401 or not _TOK['t']: raise
        _TOK.update(t='', exp=0); fb_token(force=True)          # lejárt token: egyszer újra, frissel
        with urllib.request.urlopen(make(), timeout=timeout) as r: return json.loads(r.read() or b'null')


def fb(method, path, data=None):
    return _fb_open(lambda: urllib.request.Request(_fb_url(path), method=method, data=None if data is None else json.dumps(data).encode(),
                                                   headers={'Content-Type': 'application/json'}), 30)


def fb_q(path, query):
    return _fb_open(lambda: _fb_url(path, query), 60)


def fetch_chunks(vid, out):
    """A feltöltött videó (base64 darabok: mocap/c_<id>_0, _1, …) összerakása; utána a darabok törlése."""
    import base64
    n = 0
    with open(out, 'wb') as f:
        while n < 400:
            d = fb('GET', f'mocap/c_{vid}_{n}')
            if not d: break
            f.write(base64.b64decode(d)); n += 1
    if not n: raise RuntimeError('nem érkezett meg a feltöltött videó')
    return n


# ---------------- Videó linkről (2026-12-12) ----------------
# A Tanulás Managerben a videó linkkel is beküldhető (Google Drive, Dropbox vagy közvetlen videófájl-link). A link és a jogosultság
# (saját felvétel / engedély / nyílt licenc + jogtulajdonos) a csak adminnak olvasható mocap/p_<id> ágban van (a sor nyilvános, ezért ott nincs link).
# YouTube-, TikTok-, Instagram-oldalról NEM töltünk le: a feltételeik ezt engedély nélkül tiltják (saját YouTube-videónál a YouTube Studio
# „Letöltés” gombja a jogszerű út, utána a fájl Drive-linkje jöhet ide).
YT_HOSTS = ('youtube.com', 'youtu.be')   # 2026-12-13 (Zori döntése): YouTube-link yt-dlp-vel, saját felelősségre
BLOCKED_HOSTS = ('tiktok.com', 'instagram.com', 'facebook.com', 'fb.watch', 'vimeo.com')
MAX_DL = 400 * 1024 * 1024


def direct_link(url):
    """Megosztási link → letölthető fájl-link. Visszaadja (link, hiba)."""
    u = urllib.parse.urlparse(url.strip())
    host = (u.hostname or '').lower()
    if u.scheme not in ('http', 'https') or not host: return None, 'ez nem webes link'
    if any(host == h or host.endswith('.' + h) for h in BLOCKED_HOSTS):
        return None, 'YouTube / közösségi oldal linkjéről nem töltünk le – saját videónál YouTube Studio → Letöltés, majd a fájl Drive-linkje'
    if host.endswith('drive.google.com') or host.endswith('docs.google.com'):
        m = re.search(r'/d/([\w-]{20,})', u.path) or re.search(r'(?:^|&)id=([\w-]{20,})', u.query)
        if not m: return None, 'a Google Drive-linkből nem olvasható ki a fájl azonosítója'
        return f'https://drive.usercontent.google.com/download?id={m.group(1)}&export=download&confirm=t', None
    if host.endswith('dropbox.com'):
        q = urllib.parse.parse_qs(u.query); q['dl'] = ['1']
        return urllib.parse.urlunparse(u._replace(query=urllib.parse.urlencode({k: v[0] for k, v in q.items()}))), None
    return url.strip(), None


def fetch_youtube(url, out):
    import subprocess
    r = subprocess.run(['yt-dlp', '--no-playlist', '--max-filesize', '400M', '-f', 'bv*[height<=480]+ba/b[height<=480]/b',
                        '--merge-output-format', 'mp4', '-o', out, url], capture_output=True, text=True, timeout=1500)
    if r.returncode != 0 or not os.path.exists(out) or os.path.getsize(out) < 50 * 1024:
        msg = (r.stderr or r.stdout or '').strip().splitlines()[-1:] or ['ismeretlen hiba']
        raise RuntimeError('a YouTube-letöltés nem sikerült (a felhő IP-jét a YouTube sokszor tiltja): ' + msg[0][:200])
    return os.path.getsize(out)


def fetch_link(url, out):
    host = (urllib.parse.urlparse(url.strip()).hostname or '').lower()
    if any(host == h or host.endswith('.' + h) for h in YT_HOSTS):
        return fetch_youtube(url, out)
    link, err = direct_link(url)
    if err: raise RuntimeError(err)
    req = urllib.request.Request(link, headers={'User-Agent': 'Mozilla/5.0 (CutTheRug-tanito)'})
    with urllib.request.urlopen(req, timeout=120) as r, open(out, 'wb') as f:
        ct = (r.headers.get('Content-Type') or '').lower()
        if 'text/html' in ct:
            raise RuntimeError('a link nem videófájlra mutat – Drive-nál: Megosztás → „Bárki, aki rendelkezik a linkkel”, és a fájl linkjét add meg (ne mappáét)')
        n = 0
        while True:
            b = r.read(1 << 20)
            if not b: break
            n += len(b)
            if n > MAX_DL: raise RuntimeError('túl nagy videó (max. 400 MB) – vágd rövidebbre')
            f.write(b)
    if n < 50 * 1024: raise RuntimeError('a letöltött fájl túl kicsi – nem videó, vagy a link nem nyilvános')
    return n


def get_prov(vid):
    """A beküldés jogosultsági adatai (mocap/p_<id>, JSON szöveg) – None, ha régi, adat nélküli feltöltés."""
    try: d = fb('GET', f'mocap/p_{vid}')
    except Exception: return None
    if not d: return None
    try: return json.loads(d) if isinstance(d, str) else None
    except Exception: return None


def drop_chunks(vid, n):
    for i in range(n + 2):
        try: fb('DELETE', f'mocap/c_{vid}_{i}')
        except Exception: pass


def set_status(key, **kw):
    try: fb('PATCH', f'mocap_idx/{key}', kw)
    except Exception as e: print('állapot írása sikertelen', key, e)


# ---------------- zene: tempó, első ütem ----------------
def motion_bpm(K, fps=PM.FPS):
    """Ha nincs (használható) hang: tempó a csípő függőleges rugózásából (autokorreláció, 80–160 BPM)."""
    h = (K[:, 11, 1] + K[:, 12, 1]) / 2
    ok = ~np.isnan(h)
    if ok.sum() < fps * 8: return 120.0
    h = np.where(ok, h - np.nanmean(h), 0)
    ac = np.correlate(h, h, 'full')[len(h) - 1:]
    lags = np.arange(len(ac)) / fps
    best, bv = 120.0, -1e18
    for bpm in np.arange(80, 160.5, .5):
        L = int(round(60 / bpm * fps))
        if L < len(ac) and ac[L] > bv: bv, best = ac[L], bpm
    return float(best)


def music_grid(path):
    import librosa
    wav = path + '.wav'
    r = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-vn', '-ac', '1', '-ar', '22050', wav])
    if r.returncode or not os.path.exists(wav) or os.path.getsize(wav) < 50000: return None, None
    y, sr = librosa.load(wav, sr=22050, mono=True)
    if float(np.sqrt((y ** 2).mean())) < .005: return None, None
    env = librosa.onset.onset_strength(y=y, sr=sr)
    tempo, beats = librosa.beat.beat_track(onset_envelope=env, sr=sr, start_bpm=120, tightness=120)
    bpm = float(np.atleast_1d(tempo)[0])
    while bpm < 80: bpm *= 2
    while bpm > 165: bpm /= 2
    bt = librosa.frames_to_time(beats, sr=sr)
    t0 = None
    if len(bt) > 8:   # az ütemrács fázisa: a sok ütemre illesztett legjobb eltolás
        p = 60.0 / bpm
        ph = np.angle(np.exp(2j * np.pi * bt / p).mean())
        t0 = float((ph / (2 * np.pi) * p) % p)
    return bpm, t0


# ---------------- póz: MediaPipe, követés, vágások ----------------
def get_model(d):
    m = os.path.join(d, 'pose_heavy.task')
    if not os.path.exists(m): urllib.request.urlretrieve(MODEL_URL, m)
    return m


def track_raw(path, model):
    """Képkockánként MINDEN megtalált ember (max. 4) képpontjai (33×[x,y,láthatóság]) és világkoordinátái + vágás-jelzés."""
    import cv2, mediapipe as mp
    from mediapipe.tasks import python as mpt
    from mediapipe.tasks.python import vision
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    opts = vision.PoseLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=model), running_mode=vision.RunningMode.VIDEO,
                                        num_poses=4, min_pose_detection_confidence=.5, min_pose_presence_confidence=.5, min_tracking_confidence=.5)
    det = vision.PoseLandmarker.create_from_options(opts)
    cands, cut = [], []
    prev_hist, i = None, 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        small = cv2.resize(fr, (64, 36))
        hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1], None, [16, 8], [0, 180, 0, 256]); cv2.normalize(hist, hist)
        c = prev_hist is not None and cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL) < .55
        prev_hist = hist
        res = det.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)), int(i * 1000 / fps))
        cs = []
        for k, lm in enumerate(res.pose_landmarks or []):
            xs = np.array([[p.x * W, p.y * H, p.visibility] for p in lm], dtype=np.float32)
            ws = np.array([[p.x, p.y, p.z] for p in res.pose_world_landmarks[k]], dtype=np.float32)
            cs.append((xs, ws))
        cands.append(cs); cut.append(bool(c)); i += 1
    cap.release(); det.close()
    return cands, np.array(cut), fps, W, H


LR = [(1, 2), (3, 4), (5, 6), (7, 8), (9, 10), (11, 12), (13, 14), (15, 16), (17, 18), (19, 20), (21, 22)]


def select_person(cands, cut, W, H):
    """EGY táncos követése végig (2026-11-27): a kiválasztott táncos helye és mérete alapján képkockáról képkockára ugyanazt keressük;
    ha elveszik, fél mp-ig várunk, utána új táncost választunk (a legnagyobb, legközépsőbb) – a váltás helyén megszakítjuk a mozgást,
    így két táncos mozdulata sosem keveredik. Utána a bal-jobb felcserélések javítása (a felismerő néha felcseréli az oldalakat)."""
    L = len(cands); world = np.full((L, NJ, 3), np.nan); img = np.full((L, NJ, 3), np.nan); brk = np.array(cut, dtype=bool).copy()
    tgt, miss = None, 99
    velocity = np.zeros(2)
    for t, cs in enumerate(cands):
        info = []
        for xs, ws in cs:
            vis = xs[[11, 12, 23, 24, 25, 26], 2].mean()
            if vis < (.3 if tgt is not None else .5): continue      # a már követett táncost gyengébb láthatóságnál is megtartjuk
            ctr = xs[[11, 12, 23, 24], :2].mean(0)
            size = float(np.linalg.norm(xs[[11, 12], :2].mean(0) - xs[[23, 24], :2].mean(0)))
            info.append((ctr, size, xs, ws))
        pick = None
        if cut[t]: tgt = None
        if tgt is not None and miss <= 15:
            best = None
            runner_up = float('inf')
            for ctr, size, xs, ws in info:
                d = float(np.linalg.norm(ctr - tgt[0]))
                if d < max(.55 * tgt[1], .03 * W) and abs(size - tgt[1]) < .35 * tgt[1]:
                    score = recognition_v2.association(ctr, size, xs, tgt, velocity, miss) if RECOGNITION else d
                    if best is None or score < best[0]:
                        if best is not None: runner_up = best[0]
                        best = (score, ctr, size, xs, ws)
                    else:
                        runner_up = min(runner_up, score)
            if best:
                if RECOGNITION and (runner_up - best[0] < .08 or best[0] > 1.0):
                    brk[t] = True
                else:
                    pick = best[1:]
        if pick is None and (tgt is None or miss > 15) and info:
            ctr, size, xs, ws = max(info, key=lambda c: c[1] * 3 - abs(c[0][0] / W - .5) * .3 * H)
            pick = (ctr, size, xs, ws)
            if tgt is not None: brk[t] = True                         # másik táncos: itt megszakad a mozgás
        if pick is None: miss += 1; continue
        ctr, size, xs, ws = pick
        if RECOGNITION:
            velocity = (np.zeros(2) if tgt is None or brk[t] else
                        .5 * velocity + .5 * (ctr - tgt[0]) / (miss + 1))
            shape = (xs[[11, 12, 23, 24, 25, 26], :2] - ctr) / max(size, 1)
        miss = 0
        tgt = (ctr, size if tgt is None else .8 * tgt[1] + .2 * size, shape if RECOGNITION else None)
        world[t] = to23(ws); img[t] = to23(xs)
    if RECOGNITION:
        return world, img, brk  # common 2D + 3D correction below
    # bal-jobb felcserélés javítása: ha a felcserélt változat sokkal közelebb van az előző képkockához, cseréljük
    perm = np.arange(NJ)
    for a, b in LR: perm[a], perm[b] = b, a
    for t in range(1, L):
        if np.isnan(img[t, 0, 0]) or np.isnan(img[t - 1, 0, 0]) or brk[t]: continue
        keep = np.linalg.norm(img[t, 5:17, :2] - img[t - 1, 5:17, :2], axis=-1).sum()
        swap = np.linalg.norm(img[t, perm][5:17, :2] - img[t - 1, 5:17, :2], axis=-1).sum()
        if swap < .6 * keep: img[t] = img[t, perm]; world[t] = world[t, perm]
    # rövid kiesések (≤ 0,5 mp, ugyanannál a táncosnál) pótlása – takarás, gyenge láthatóság miatt
    miss_ = np.isnan(img[:, 0, 0]); t = 0
    while t < L:
        if not miss_[t]: t += 1; continue
        k = t
        while k < L and miss_[k]: k += 1
        if 0 < t and k < L and k - t <= 15 and not brk[t:k + 1].any():
            w = ((np.arange(t, k) - (t - 1)) / (k - (t - 1)))[:, None, None]
            img[t:k] = img[t - 1] * (1 - w) + img[k] * w; world[t:k] = world[t - 1] * (1 - w) + world[k] * w
        t = k
    return world, img, brk


# ---------------- póz 2026-12-12: SAM 3D Body a Hugging Face Space-en (ZeroGPU) ----------------
# Ha van HF_TOKEN, a követés a <felhasználó>/cutrug-mocap Space-en fut (Meta SAM 3D Body – egy kamerás videón is pontos 3D,
# kereskedelmi licenccel); a MediaPipe-út csak tartalék, ha nincs token. A Space kimenete MHR-70 pont, ezt alakítjuk a megszokott 23 pontra.
HF_TOKEN = os.environ.get('HF_TOKEN', '').strip()
MHR2COCO = [0, 1, 2, 3, 4, 5, 6, 7, 8, 62, 41, 9, 10, 11, 12, 13, 14]   # orr, szemek, fülek, vállak, könyökök, csuklók (bal 62, jobb 41), csípők, térdek, bokák


def mhr_to23(a):
    """(…,70,k) → (…,23,k): COCO-17 + sarok (17, 20), lábujj (a nagy- és kislábujj hegye közepe), kézfej (mutató- és kisujj töve közepe)."""
    o = np.empty(a.shape[:-2] + (NJ, a.shape[-1]), dtype=np.float32)
    o[..., :17, :] = a[..., MHR2COCO, :]
    o[..., 17, :] = a[..., 17, :]; o[..., 18, :] = a[..., 20, :]
    o[..., 19, :] = (a[..., 15, :] + a[..., 16, :]) / 2; o[..., 20, :] = (a[..., 18, :] + a[..., 19, :]) / 2
    o[..., 21, :] = (a[..., 49, :] + a[..., 61, :]) / 2; o[..., 22, :] = (a[..., 28, :] + a[..., 40, :]) / 2
    return o


LAST_SAM = {}


def space_track(path):
    """Videó → (world, img, cut, fps, W, H) a SAM 3D Body Space-szel – ugyanabban a formában, mint a MediaPipe-út (select_person kimenete)."""
    from huggingface_hub import HfApi
    from gradio_client import Client, handle_file
    sid = HfApi(token=HF_TOKEN).whoami()['name'] + '/cutrug-mocap'
    t = time.time()
    try: cl = Client(sid, token=HF_TOKEN, verbose=False)            # újabb gradio_client
    except TypeError: cl = Client(sid, hf_token=HF_TOKEN, verbose=False)   # régebbi
    out = cl.predict(handle_file(path), api_name='/analyze')
    z = np.load(out if isinstance(out, str) else out['path'])
    LAST_SAM.update(path=out if isinstance(out, str) else out['path'], ver=sid)   # INT-002: a privát idővonalhoz (törlés előtt)
    ok = z['ok'].astype(bool); L = len(ok)
    k3 = mhr_to23(z['kp3d']); k2 = mhr_to23(z['kp2d'])
    hip = (k3[:, 11] + k3[:, 12]) / 2
    world = k3 - hip[:, None, :]                                   # csípő-középpont az origó, kamera-tengelyek (x jobbra, y le, z befelé) – mint a MediaPipe
    torso = np.nanmedian(np.linalg.norm((world[:, 5] + world[:, 6]) / 2, axis=-1)[ok]) if ok.any() else .5
    if torso > 30: world = world / 1000.0                          # mm → m
    elif torso > 3: world = world / 100.0                          # cm → m
    img = np.concatenate([k2, np.full(k2.shape[:-1] + (1,), .95, np.float32)], -1)
    world[~ok] = np.nan; img[~ok] = np.nan
    note(f'SAM 3D Body: {L} kép, a táncos látszik: {ok.mean()*100:.0f}%, GPU {float(z["secs"]):.0f} mp, összesen {time.time()-t:.0f} mp')
    return world.astype(np.float32), img.astype(np.float32), z['cut'].astype(bool), float(z['fps']), int(z['W']), int(z['H'])


def track(path, model):
    cands, cut, fps, W, H = track_raw(path, model)
    world, img, brk = select_person(cands, cut, W, H)
    return world, img, brk, fps, W, H


def tracks_from_arrays(img4, world4, cut, W, H):
    """A labor (learn_lab.py) nyers mentéséből (képkocka × ember × 33 pont) ugyanaz, mint track() – helyi finomításhoz."""
    cands = []
    for t in range(img4.shape[0]):
        cs = []
        for k in range(img4.shape[1]):
            if not np.isnan(img4[t, k, 0, 0]): cs.append((img4[t, k].astype(np.float32), world4[t, k].astype(np.float32)))
        cands.append(cs)
    return select_person(cands, np.asarray(cut, dtype=bool), W, H)


def fill_gaps(v, maxgap, stop=None):
    """(L,) sor NaN-lyukainak lineáris pótlása, ha a lyuk ≤ maxgap és nem megy át vágáson."""
    L = len(v); n = np.isnan(v); i = 0
    while i < L:
        if not n[i]: i += 1; continue
        k = i
        while k < L and n[k]: k += 1
        if 0 < i and k < L and k - i <= maxgap and not (stop is not None and stop[i:k + 1].any()):
            v[i:k] = np.interp(np.arange(i, k), [i - 1, k], [v[i - 1], v[k]])
        i = k
    return v


def _filt(x, fps, fc, kind):
    from scipy.signal import butter, filtfilt
    if len(x) < 16: return x - x.mean() if kind == 'high' else x
    b, a = butter(1, min(.95, fc / (fps / 2)), kind)
    return filtfilt(b, a, x, padlen=min(3 * max(len(a), len(b)), len(x) - 1))


def to_kp(world, img, cut, W, H, fps=30.0):
    """MediaPipe világkoordináták (m, csípő-középpont, y lefelé) + képpontok → (L,23,3) cm, y = fel, a csípő valódi útjával.
    2026-12-03 (újraírva):
      * PONTONKÉNTI LÁTHATÓSÁG: amit a felismerő nem lát biztosan (takarás, képből kilógó láb), azt nem hisszük el – rövid kiesést (≤ 1/3 mp)
        a szomszédokból pótolunk, hosszabbnál az a rész kimarad (eddig a „kitalált” végtagok adták a fura, esetlen mozdulatokat);
      * A CSÍPŐ MAGASSÁGA A TALAJFOGÁSBÓL: a lejjebb lévő láb a padlón van → a rugózás pontos, és a kamera mozgása (svenk, ráközelítés) nem számít;
        az ugrást a képbeli emelkedés gyors része adja hozzá;
      * OLDALIRÁNY: a képből, de a lassú elmozdulás (kameramozgás, vándorlás) kiszűrve – a lépések megmaradnak.
    Vissza: K (L,23,3) és V (L,) – a 12 fő testpont átlagos láthatósága képkockánként (minőségméréshez)."""
    L = world.shape[0]
    J = world.astype(np.float64) * 100.0
    J[..., 1] *= -1; J[..., 2] *= -1                               # y fel, z a néző felé (két tengely tükrözése: a kézirányítás marad)
    vis = img[..., 2].astype(np.float64)
    V = np.nanmean(vis[:, 5:17], axis=1)
    have = ~np.isnan(J[:, 11, 0])
    # 1) láthatóság-szűrés pontonként, rövid lyukak pótlása
    low = have[:, None] & (vis < VIS_MIN[None, :])
    J[low] = np.nan
    g = max(2, int(round(fps * .12 if RECOGNITION else fps / 3)))
    for j in range(NJ):
        for a in range(3): fill_gaps(J[:, j, a], g, cut)
    # arc (0–4): ha nem látszik (elfordított fej), a vállközéphez képest az utolsó ismert helyén marad
    shc = (J[:, 5] + J[:, 6]) / 2
    for j in range(5):
        off = J[:, j] - shc; last = None
        for t in range(L):
            if RECOGNITION and cut[t]: last = None
            if np.isnan(shc[t, 0]): last = None; continue
            if np.isnan(off[t, 0]):
                if last is not None: J[t, j] = shc[t] + last
            else: last = off[t]
        m = np.isnan(J[:, j, 0]) & ~np.isnan(shc[:, 0])            # az elején sem látszott: alaphelyzet a váll fölött
        base = np.array([0, 22.0, 6.0]) + (np.array([[0, 0, 5], [3, 3, 3], [-3, 3, 3], [7, 0, -3], [-7, 0, -3]])[j])
        J[m, j] = shc[m] + base
    # kiegészítő pontok (sarok, lábujj, kézfej): ha nem látszanak, a szülő ízületre esnek (irány = nincs → a játék számolja)
    for j, par in ((17, 15), (18, 16), (19, 15), (20, 16), (21, 9), (22, 10)):
        m = np.isnan(J[:, j, 0]); J[m, j] = J[m, par]
    core_ok = ~np.isnan(J[:, 5:17]).any(axis=(1, 2))
    # 2) a csípő útja
    shp = (img[:, 5, :2] + img[:, 6, :2]) / 2; hpp = (img[:, 11, :2] + img[:, 12, :2]) / 2
    tor_px = np.linalg.norm(shp - hpp, axis=-1)
    tor_w = np.linalg.norm((J[:, 5] + J[:, 6]) / 2 - (J[:, 11] + J[:, 12]) / 2, axis=-1)
    Lt = np.nanmedian(tor_w)
    # túl kicsi alak (távoli totál: a törzs a képmagasság 7%-ánál kisebb) – ebből nem lehet pontos mozgást tanulni
    bad = ~core_ok | np.isnan(hpp).any(-1) | np.isnan(tor_px) | (np.nan_to_num(tor_px) < .07 * H)
    seg = np.cumsum(np.r_[0, (cut[1:] | bad[1:] | bad[:-1]).astype(int)])
    out = np.full_like(J, np.nan)
    for s_ in np.unique(seg):
        idx = np.where((seg == s_) & ~bad)[0]
        if len(idx) < int(2 * fps): continue                          # 2 mp-nél rövidebb snitt: nem használható
        sc = Lt / max(1.0, float(np.nanmedian(tor_px[idx])))           # cm / képpont (a snitten belül állandó távolság)
        xi = (hpp[idx, 0] - W / 2) * sc; yi = -(hpp[idx, 1] - H / 2) * sc
        feet = J[idx][:, [15, 16, 17, 18, 19, 20], 1]
        hc = -np.nanmin(feet, axis=1)                                 # a csípő magassága a lejjebb lévő láb(fej) fölött
        hc = _filt(hc, fps, 5.0, 'low')
        jump = np.clip(_filt(yi, fps, .5, 'high') - _filt(hc, fps, .5, 'high') - 4.0, 0, 60)   # ami a rugózáson felül gyorsan emelkedik: ugrás
        jump = _filt(jump, fps, 5.0, 'low') if jump.max() > 0 else jump
        x = _filt(_filt(xi, fps, .12, 'high'), fps, 5.0, 'low')
        r = np.stack([x, hc + np.clip(jump, 0, None), np.zeros(len(idx))], -1)
        out[idx] = J[idx] + r[:, None, :]
    for c in np.where(cut)[0]: out[max(0, c - 1):c + 2] = np.nan     # vágáson átnyúló nyolcas nem lehet
    return out, V


BONES = [(5, 7), (7, 9), (6, 8), (8, 10), (11, 13), (13, 15), (12, 14), (14, 16)]
XBONES = [(15, 17), (16, 18), (15, 19), (16, 20), (9, 21), (10, 22)]   # boka→sarok, boka→lábujj, csukló→kézfej


def clean(K, fps):
    """Remegés-mentesítés (2026-11-27): a MediaPipe főleg MÉLYSÉGBEN remeg, és a végtaghossz ingadozik – ettől „rángatózott” a figura.
    Snittenként: kiugrás-szűrés (Hampel), fázistorzítás nélküli aluláteresztő szűrő (x,y: 6 Hz, z: 2 Hz), rögzített végtaghossz."""
    from scipy.signal import butter, filtfilt
    K = K.copy(); L = len(K)
    ok = ~np.isnan(K).any(axis=(1, 2))
    i = 0
    while i < L:
        if not ok[i]: i += 1; continue
        j = i
        while j < L and ok[j]: j += 1
        seg = K[i:j]
        if j - i >= 30:
            # Hampel: a 7 képes medián körüli 3×MAD-nál nagyobb kiugrás → medián
            pad = np.pad(seg, ((3, 3), (0, 0), (0, 0)), mode='edge')
            win = np.stack([pad[k:k + len(seg)] for k in range(7)])
            med = np.median(win, 0); mad = np.median(np.abs(win - med), 0) * 1.4826 + 1e-6
            seg = np.where(np.abs(seg - med) > 3 * mad, med, seg)
            for ax, fc in ((0, 7.0), (1, 7.0), (2, 3.0)):
                b, a = butter(2, min(.95, fc / (fps / 2)))
                seg[..., ax] = filtfilt(b, a, seg[..., ax], axis=0, padlen=min(3 * max(len(a), len(b)), len(seg) - 1))
            if seg.shape[1] > 17:                                  # a láb- és kézfej pontjai zajosabbak: erősebb simítás a szülőhöz képesti eltolásra
                b, a = butter(2, min(.95, 3.0 / (fps / 2)))
                for pa, ch in XBONES:
                    seg[:, ch] = seg[:, pa] + filtfilt(b, a, seg[:, ch] - seg[:, pa], axis=0, padlen=min(3 * max(len(a), len(b)), len(seg) - 1))
            for pa, ch in BONES:                                   # végtaghossz: a snitt mediánja, az irány marad
                d = seg[:, ch] - seg[:, pa]; l = np.linalg.norm(d, axis=-1, keepdims=True)
                nb = seg[:, pa] + d / np.maximum(l, 1e-6) * np.median(l)
                delta = nb - seg[:, ch]; seg[:, ch] = nb
                if ch in (7, 8, 13, 14):
                    seg[:, ch + 2] += delta
                    if seg.shape[1] > 17:                           # a végtag végén ülő pontok vele mozdulnak
                        for pa2, ch2 in XBONES:
                            if pa2 == ch + 2: seg[:, ch2] += delta
                elif seg.shape[1] > 17:
                    for pa2, ch2 in XBONES:
                        if pa2 == ch: seg[:, ch2] += delta
            K[i:j] = seg
        i = j
    return K


def jitter_stats(K):
    K = K[:, :17]; ok = ~np.isnan(K).any(axis=(1, 2)); J = K[ok]
    if len(J) < 10: return ''
    tor = np.nanmedian(np.linalg.norm((J[:, 5] + J[:, 6]) / 2 - (J[:, 11] + J[:, 12]) / 2, axis=-1)) or 1
    d2 = np.abs(J[2:] - 2 * J[1:-1] + J[:-2]) / tor
    bl = np.array([np.linalg.norm(J[:, a] - J[:, b], axis=-1) for a, b in BONES]); cv = float((bl.std(1) / bl.mean(1)).mean())
    return f'remegés x {d2[..., 0].mean():.4f} · y {d2[..., 1].mean():.4f} · z {d2[..., 2].mean():.4f} · végtaghossz-ingadozás {cv*100:.1f}%'


def ensure_style(style, title):
    if style in STYLE_CODE: return style
    t = (title or '').lower()
    for k, ws in [('House', ['house', 'shuffle', 'cutting shapes']), ('Hip-hop / Rap', ['hip hop', 'hiphop', 'hip-hop', 'rap', 'krump', 'popping', 'locking']),
                  ('Latin / Reggaeton', ['salsa', 'bachata', 'reggaeton', 'latin', 'zumba', 'merengue', 'cumbia']), ('Techno', ['techno']),
                  ('Disco / Funk', ['disco', 'funk', 'waacking']), ('Gyerekdal', ['kids', 'gyerek', 'children']), ('R&B', ['r&b', 'rnb']),
                  ('Rock', ['rock']), ('EDM', ['edm', 'electro']), ('Trap', ['trap'])]:
        if any(w in t for w in ws): return k
    return 'Pop'


def learn_tracks(world, img, cut, fps, W, H, bpm, t0, style, title, src, log=lambda m: None):
    """A követés eredményéből (23 pont / képkocka) lépések: 3D-visszaállítás → tisztítás → nyolcasok, minőségi osztályzattal."""
    if RECOGNITION:
        world, img, cut = recognition_v2.observations(world, img, cut, W, H, fps, BONES, LR)
        if LAST_SAM.get('path'):
            LAST_SAM['breaks_ms'] = [round(1000 * int(i) / fps) for i in np.flatnonzero(cut)]
        log(f'Felismerés v2 · megszakítások: {int(cut.sum())}')
    K0, V = to_kp(world, img, cut, W, H, fps)
    log('nyers: ' + jitter_stats(K0))
    K = resample(clean(K0, fps), fps)
    Vr = resample(np.nan_to_num(V, nan=0.0)[:, None, None], fps)[:, 0, 0]
    log('tisztítva: ' + jitter_stats(K) + f' · használható képkocka: {float((~np.isnan(K[:, :17]).any(axis=(1, 2))).mean())*100:.0f}%')
    if not bpm: bpm = motion_bpm(K); log(f'tempó a mozgásból: {bpm:.1f} BPM')
    tracker = 'SAM 3D Body' if LAST_SAM.get('path') else 'MediaPipe'
    out = extract(K, bpm, style, title, src, t0=t0, gap=4, vis=Vr,
                  source=f'cutrug-felhő ({tracker}, 23 pont)',
                  stride=1 if RECOGNITION else 2, recognition=RECOGNITION)   # fél nyolcasnyi átfedés megengedett: egy videóból több lépés
    return out


def process(yt, style, title, dry=False, work=None, path=None, src=None):
    work = work or tempfile.mkdtemp()
    if not path: raise RuntimeError('nincs feltöltött videó (YouTube-letöltés nincs)')
    vid = path
    title = title or yt
    style = ensure_style(style, title)
    note(f'{yt}: videó kész – „{title[:80]}”, {os.path.getsize(vid)//1024} kB, stílus: {style}')
    bpm, t0 = music_grid(vid)
    note(f'{yt}: zene: ' + (f'{bpm:.1f} BPM, első ütem {t0 if t0 is None else round(t0, 2)} mp' if bpm else 'nincs használható hang – a tempót a mozgásból mérem'))
    t = time.time()
    LAST_SAM.clear()
    if HF_TOKEN:
        try: world, img, cut, fps, W, H = space_track(vid)
        except Exception as e: raise RuntimeError(f'a mozgáskövető (Hugging Face) most nem érhető el – próbáld később újra (↻): {str(e)[:160]}')
    else:
        world, img, cut, fps, W, H = track(vid, get_model(work))
    if len(world) < 30: raise RuntimeError('a videó nem olvasható (üres vagy sérült fájl) – töltsd fel / vedd fel újra')
    seen = float((~np.isnan(world[:, :17]).any(axis=(1, 2))).mean())
    note(f'{yt}: követés: {len(world)} kép ({fps:.0f} kép/mp, {W}x{H}), a táncos látszik: {seen*100:.0f}%, vágás: {int(cut.sum())}, {time.time()-t:.0f} mp')
    if seen < .25: raise RuntimeError('alig látszik táncos a videón (tetőtől talpig kell)')
    out = learn_tracks(world, img, cut, fps, W, H, bpm, t0, style, title, yt if src is None else src, log=lambda m: note(f'{yt}: {m}'))
    mv = out['moves']
    note(f'{yt}: {len(mv)} lépés (jelölt: {out["candidates"]}, {"koreográfia" if out["choreo"] else "alaplépések"}), {out["bpm"]} BPM: ' + ' | '.join(f"{m['n']} ★{m['q']}" for m in mv[:12]))
    if not mv: raise RuntimeError('nem találtam elég tiszta, ütemes nyolcast (jó videó: egy táncos, tetőtől talpig, szemből, álló kamera)')
    saved = 0
    saved_ids = []   # INT-002: (moveId, kezdés mp) a privát idővonalhoz
    if not dry:
        # újrafeldolgozás: a videó KORÁBBI lépései (régi eljárással) 1 csillagot kapnak → a játék nem használja őket (kivéve, amit az admin 4–5 csillagra értékelt)
        try:
            kq = urllib.parse.quote(json.dumps('v' + yt.replace('-', '_')))
            old = fb_q('moves', f'orderBy=%22%24key%22&startAt={kq}&endAt={urllib.parse.quote(json.dumps("v" + yt.replace("-", "_") + chr(0xf8ff)))}') or {}
            for oid, om in old.items():
                mm = None
                try: mm = fb('GET', f'movemeta/{oid}')
                except Exception: pass
                if not (isinstance(mm, dict) and mm.get('q', 0) >= 4):
                    try: fb('PUT', f'movemeta/{oid}', {'n': str((mm or {}).get('n') or (om or {}).get('n') or oid)[:80], 'q': 1})
                    except Exception as e: print('régi lépés leminősítése sikertelen', oid, e)
        except Exception as e: print('régi lépések lekérdezése sikertelen:', e)
        for i, m in enumerate(mv):
            mid = f'v{yt}{i:02d}'.replace('-', '_')
            pk = {'n': m['n'][:80], 'lv': 'jhsp', 'st': m['st'][:40], 'e': int(m['e']), 'src': yt[:11], 'b': max(40, min(240, int(round(m['bpm'])))),
                  'j3': m['j3'], 'k': [[round(a[0], 2)] + [int(round(x)) for x in a[1:]] for a in m['k']], 'aq': max(1, min(5, int(m['q'])))}   # aq = a gép javaslata (★); a játékba csak Zori jóváhagyásával kerül
            if len(pk['j3']) >= 20000: continue
            try:
                try: fb('PUT', f'moves/{mid}', pk)
                except urllib.error.HTTPError as e:
                    # a lépések csak létrehozhatók (nem írhatók felül): újrafeldolgozásnál új sorszámmal mentünk
                    if e.code not in (401, 403): raise
                    mid = f'v{yt}{i:02d}{int(time.time()) % 100000:05d}'.replace('-', '_'); fb('PUT', f'moves/{mid}', pk)
                saved += 1
                for occurrence in m.get('occurrenceTimes', [m.get('t') or 0]):
                    saved_ids.append((mid, float(occurrence)))
                # 2026-12-12: NINCS automatikus beemelés – a lépés „jóváhagyásra vár” (movemeta.ok hiányzik); a Tanulás Managerben Zori nézi meg 3D-ben és hagyja jóvá
                try: fb('PUT', f'movemeta/{mid}', {'n': m['n'][:80]})
                except Exception as e: print('osztályzat mentése sikertelen', mid, e)
            except urllib.error.HTTPError as e:
                print('mentés sikertelen', mid, e.code, e.read()[:200])
    if not dry and saved_ids and LAST_SAM.get('path'):
        save_timeline(yt if src is None else src, LAST_SAM, len(world), fps, out['bpm'], t0, saved_ids)
    return dict(title=title, style=style, bpm=out['bpm'], n=saved if not dry else len(mv), top=sum(1 for m in mv if m['q'] >= 4))


def save_timeline(src, sam, nframes, fps, bpm, t0, saved_ids):
    """INT-002: a videó eredeti lépéssorrendje privát idővonalként (privateChoreo/v1, csak admin). Hiba esetén a tanítás attól még sikeres."""
    try:
        import timeline_store as TS
        if t0 is None and saved_ids: t0 = min(t for _, t in saved_ids)   # a lépések rácsa
        doc, n = TS.build(sam['path'], source_id=re.sub(r'[^A-Za-z0-9_-]', '_', str(src))[:128], created=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                          duration_ms=int(round(1000 * nframes / fps)), bpm=float(bpm), t0=t0, tracker_version=str(sam.get('ver') or 'sam3d'), saved=saved_ids)
        if RECOGNITION:
            recognition_v2.align(doc, sam.get('breaks_ms', []))
        r = TS.save(lambda m, pth, d=None: fb(m, pth, d), lambda pth, v: TS.etag_put(_fb_url, pth, v), doc)
        note(f'{src}: idővonal ({r}): {len(doc["selected"])} előfordulás, {len(doc["candidates"])} jelölt, ebből {n} mentett lépéshez rendelve')
    except Exception as e:
        note(f'{src}: az idővonal mentése nem sikerült (a lépések megvannak): {str(e)[:160]}')



NTFY = os.environ.get('NTFY_TOPIC', 'cutrug-683683966fb7')   # értesítés a telefonra: ntfy app → feliratkozás erre a témára


def notify(title, msg, click=''):
    try:
        h = {'Title': title, 'Tags': 'dancer'}
        if click: h['Click'] = click
        import base64
        h['Title'] = '=?UTF-8?B?' + base64.b64encode(title.encode('utf-8')).decode() + '?='   # ékezetes cím (RFC 2047 – az ntfy érti)
        req = urllib.request.Request('https://ntfy.sh/' + NTFY, data=msg.encode('utf-8'), method='POST', headers=h)
        urllib.request.urlopen(req, timeout=15).read()
    except Exception as e: print('értesítés sikertelen:', e)


def pending():
    try: idx = fb('GET', 'mocap_idx') or {}
    except Exception as e: print('A sor nem olvasható:', e); return []
    q = sorted([(k, v) for k, v in idx.items() if k.startswith('q_') and isinstance(v, dict) and v.get('n', 0) == 0 and v.get('bpm') == -1], key=lambda kv: kv[1].get('ts', 0))
    drafts = [(k, v) for k, v in idx.items() if k.startswith('r_') and isinstance(v, dict) and v.get('n', 0) == 0 and v.get('bpm') == -5]   # videós koreó-javaslat kérése (phrase_job)
    stale = [(k, v) for k, v in idx.items() if k.startswith('q_') and isinstance(v, dict) and v.get('n') == -1 and time.time() * 1000 - v.get('ts', 0) > 3 * 3600e3]
    return drafts + q + stale                                      # a javaslat gyors (mp-ek), előre; 3 óránál régebbi, félbemaradt feldolgozás: újra


def run_draft(key, v):
    rid = key[2:]
    set_status(key, n=-1, ts=int(time.time() * 1000))
    try:
        import phrase_job
        n = phrase_job.run(fb, rid, note=note)
        set_status(key, n=n if n > 0 else -2, title=(v.get('title') or 'Koreó-javaslat')[:150] if n > 0 else 'Koreó-javaslat: nincs jóváhagyott, engedélyezett videós lépés', ts=int(time.time() * 1000))
    except Exception as e:
        note(f'koreó-javaslat {rid}: hiba: {str(e)[:200]}')
        set_status(key, n=-2, title=('Koreó-javaslat hiba: ' + str(e))[:150], ts=int(time.time() * 1000))


_REFS = {'t': 0, 'path': '', 'n': 0}


def learn_mode():
    """V2 be/ki a Firebase-ből (cfg/learn/v2); ha jóváhagyott lépések vannak, privát mintatár a név szerinti felismeréshez."""
    global RECOGNITION
    try: flag = fb('GET', 'cfg/learn/v2')
    except Exception: flag = None
    RECOGNITION = os.environ.get('CUTRUG_RECOGNITION_V2', '1') != '0' and flag is not False
    if RECOGNITION and time.time() - _REFS['t'] > 1800:
        try: build_refs()
        except Exception as e: note(f'mintatár: nem épült fel ({str(e)[:120]}) – név szerinti felismerés nélkül')
    note('feldolgozás: ' + (f'felismerés V2' + (f', mintatár: {_REFS["n"]} jóváhagyott lépés' if _REFS['n'] else '') if RECOGNITION else 'régi (V1)'))


def build_refs():
    """Privát referenciatár a jóváhagyott (movemeta.ok) videós lépésekből – csak a tanító ideiglenes mappájában, a repóba nem kerül."""
    meta = fb('GET', 'movemeta') or {}
    rows = []
    for mid, m in sorted(meta.items()):
        if not (isinstance(m, dict) and m.get('ok') is True): continue
        try: mv = fb('GET', f'moves/{mid}')
        except Exception: continue
        if not isinstance(mv, dict) or not isinstance(mv.get('j3'), str): continue
        name = str(m.get('n') or mv.get('n') or '').split(' · ')[0].strip()[:48]
        if name: rows.append({'name': name, 'j3': mv['j3'], 'approved': True, 'rights': 'allowed'})
    path = os.path.join(tempfile.gettempdir(), 'cutrug_step_refs.json')
    with open(path, 'w', encoding='utf8') as f: json.dump(rows, f)
    if rows: os.environ['CUTRUG_STEP_REFERENCES'] = path
    else: os.environ.pop('CUTRUG_STEP_REFERENCES', None)
    _REFS.update(t=time.time(), path=path, n=len(rows))


def run_job(key, v):
    if key.startswith('r_'): return run_draft(key, v)
    learn_mode()
    yt = key[2:]
    if not re.fullmatch(r'[\w-]{11}', yt): set_status(key, n=-2, title='Hibás videóazonosító'); return
    t0 = v.get('title') or yt
    set_status(key, n=-1, ts=int(time.time() * 1000))
    nch = 0
    link = 'https://cutrug.pages.dev/?studio&job=' + yt
    try:
        work = tempfile.mkdtemp(); raw = os.path.join(work, yt + '.bin'); path = os.path.join(work, yt + '.mp4')
        prov = get_prov(yt) or {}
        if prov.get('url'):
            note(f'{yt}: videó linkről ({prov.get("lic", "?")}, jogtulajdonos: {str(prov.get("who", ""))[:40]})')
            fetch_link(prov['url'], raw)
        else:
            nch = fetch_chunks(yt, raw)
        # egységesítés: a böngészős lapfelvétel (webm, változó képkocka-szám) és a telefonos videó is 30 kép/mp-es, ≤480p mp4 lesz
        r0 = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-vf', f"scale=-2:'min({720 if HF_TOKEN else 480},ih)'", '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22',
                             '-c:a', 'aac', '-b:a', '128k', path], capture_output=True, text=True)
        if r0.returncode or not os.path.exists(path): note(f'{yt}: átkódolás nem sikerült ({r0.stderr[-200:]}), az eredetivel próbálom'); path = raw
        r = process(yt, v.get('style') or '', '' if t0 == yt else t0, work=work, path=path)
        set_status(key, n=max(r['n'], 0) or -2, title=r['title'][:150] if r['n'] else ('Nem lett mentett lépés – ' + r['title'])[:150],
                   style=r['style'][:30], bpm=float(r['bpm']), ts=int(time.time() * 1000))
        if r['n']: notify('Cut The Rug – kész a tanulás', f'✓ {r["n"]} új lépés ({r["style"]}) jóváhagyásra vár, a gép szerint {r.get("top", 0)} kiváló – nézd meg a Tanulás Managerben: {r["title"][:80]}', link)
        else: notify('Cut The Rug – tanulás', f'Nem lett jó lépés ebből: {r["title"][:80]}', link); return
    except Exception as e:
        note(f'{yt}: HIBA: {e}')
        set_status(key, n=-2, title=('Hiba: ' + str(e))[:150], ts=int(time.time() * 1000))
        notify('Cut The Rug – tanulás hiba', f'✕ {t0[:60]}: {str(e)[:140]}', link)
        return
    drop_chunks(yt, nch)                                          # csak sikernél törlünk: hibánál a feltöltés megmarad az „↻ Újrafeldolgozás”-hoz


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file'); ap.add_argument('--style', default=''); ap.add_argument('--dry', action='store_true')
    ap.add_argument('--linger', type=int, default=0, help='ennyi mp-ig vár még új videóra az utolsó feladat után (gyors válasz)')
    ap.add_argument('--maxrun', type=int, default=0, help='ennyi mp után új videóba már nem kezd (a futás időkorlátja előtt szabályosan kilép; a munkafolyamat újraindítja magát)')
    a = ap.parse_args()
    if a.file:
        r = process('proba000000', a.style, os.path.basename(a.file), dry=True, path=a.file); note(f'kész: {r}'); sys.exit(0 if r['n'] else 1)
    last = time.time(); done = 0; start = time.time()
    while True:
        if a.maxrun and time.time() - start > a.maxrun: print('Időkeret vége – a következő futás folytatja.'); break
        # „él a felhő” jelzés a Tanulás Managernek (mocap_idx/h_cloud): látszik, hogy most figyel-e, és mikor nézett rá utoljára a sorra
        try: fb('PUT', 'mocap_idx/h_cloud', {'title': 'felhő: figyel' if not done else f'felhő: figyel ({done} videó kész)', 'ts': int(time.time() * 1000)})
        except Exception: pass
        q = pending()
        if q:
            for key, v in q[:MAX_JOBS]:
                if a.maxrun and time.time() - start > a.maxrun: break
                run_job(key, v); done += 1
            last = time.time(); continue
        if time.time() - last > a.linger: break
        time.sleep(30)
    print(f'Kész: {done} videó feldolgozva.' if done else 'Nincs új videó a sorban.')


if __name__ == '__main__':
    main()
