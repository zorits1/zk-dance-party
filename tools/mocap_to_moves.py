#!/usr/bin/env python3
"""
cutrug – profi lépések egy TETSZŐLEGES táncvideóból: 3D mozgáskövetés (GVHMR, SMPL-24 ízület, világkoordináta) → nyolcasok
ugyanabban a formátumban, mint a profi (AIST++) lépések (data/pro_moves.json), így a játék ugyanúgy, ugyanolyan simán táncolja őket –
OLDALRA LÉPÉSSEL együtt (a csípő útja megmarad a nyolcason belül).

A Google Colab jegyzetfüzet (tools/cutrug_mocap.ipynb) hívja; helyben is futtatható, ha megvannak az ízületek (.npz):
    python tools/mocap_to_moves.py joints.npz out.json --fps 30 --bpm 120 --style House --title "Shuffle tutorial" [--yt VIDEOID]
A kimenetet a Tanuló stúdió (index.html?studio) tölti be: ott 3D figurán átnézed, elnevezed, stílusba teszed, és elmented.
"""
import argparse, hashlib, json, math, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pro_moves as PM   # ugyanaz a feldolgozás, mint az AIST++ profi lépéseknél (ablak, ütemrács, minőség, név, szögek)

# SMPL-24: 0 medence, 1 bal csípő, 2 jobb csípő, 4/5 térd, 7/8 boka, 12 nyak, 15 fej, 16/17 váll, 18/19 könyök, 20/21 csukló
SMPL2COCO = {5: 16, 6: 17, 7: 18, 8: 19, 9: 20, 10: 21, 11: 1, 12: 2, 13: 4, 14: 5, 15: 7, 16: 8}
STYLE_CODE = {'House': 'house', 'Deep House': 'deephouse', 'Techno': 'techno', 'EDM': 'edm', 'Drum & Bass': 'edm', 'Hip-hop / Rap': 'hiphop',
              'Trap': 'trap', 'R&B': 'rnb', 'Pop': 'pop', 'Rock': 'rock', 'Metal': 'metal', 'Latin / Reggaeton': 'latin', 'Disco / Funk': 'disco',
              'Retro': 'disco', 'Magyar': 'pop', 'Gyerekdal': 'kids'}


def rot_to(u, v):
    """Forgatás, amely az u irányt a v-be viszi (a kézirányítás – jobbkezes rendszer – megmarad)."""
    u, v = u / np.linalg.norm(u), v / np.linalg.norm(v)
    c = float(u @ v); w = np.cross(u, v); s = np.linalg.norm(w)
    if s < 1e-8:
        return np.eye(3) if c > 0 else np.diag([1.0, -1.0, -1.0])
    K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
    return np.eye(3) + K + K @ K * ((1 - c) / s ** 2)


def smpl_to_coco(J):
    """(L,24,3) SMPL ízületek (méter, bármilyen „fel” tengely) → (L,17,3) COCO-17, cm, y = fel (mint az AIST++)."""
    J = np.asarray(J, dtype=np.float64)
    if J.shape[1] < 22: raise ValueError('SMPL-24 (vagy legalább 22) ízület kell, kaptam: %s' % (J.shape,))
    up_raw = np.nanmedian(J[:, 15] - J[:, 0], axis=0)          # medence → fej: ez a „fel”
    J = J @ rot_to(up_raw, np.array([0.0, 1.0, 0.0])).T
    if np.nanmedian(np.linalg.norm(J[:, 15] - J[:, 0], axis=-1)) < 5: J = J * 100.0   # méter → cm
    L = J.shape[0]; K = np.zeros((L, 17, 3))
    for c, s in SMPL2COCO.items(): K[:, c] = J[:, s]
    up = np.array([0.0, 1.0, 0.0])
    left = (J[:, 16] - J[:, 17]) + (J[:, 1] - J[:, 2]); left[:, 1] = 0
    left = left / np.maximum(np.linalg.norm(left, axis=-1, keepdims=True), 1e-9)
    fwd = np.cross(left, up); fwd = fwd / np.maximum(np.linalg.norm(fwd, axis=-1, keepdims=True), 1e-9)
    head, neck = J[:, 15], J[:, 12]
    hl = np.maximum(np.linalg.norm(head - neck, axis=-1, keepdims=True), 1.0)     # fej mérete (cm) – az arcpontok ehhez arányosak
    k = hl / 10.0
    K[:, 0] = head + fwd * 9 * k + up * 1 * k                                       # orr
    K[:, 1] = head + fwd * 7 * k + left * 3 * k + up * 3 * k                         # bal szem
    K[:, 2] = head + fwd * 7 * k - left * 3 * k + up * 3 * k                         # jobb szem
    K[:, 3] = head + left * 7 * k + up * 1 * k                                       # bal fül
    K[:, 4] = head - left * 7 * k + up * 1 * k                                       # jobb fül
    return K


def resample(K, fps, to=PM.FPS):
    L = K.shape[0]; T = (L - 1) / fps; n = int(T * to) + 1
    t = np.arange(n) / to * fps; i0 = np.floor(t).astype(int); i1 = np.minimum(i0 + 1, L - 1); f = (t - i0)[:, None, None]
    return K[i0] * (1 - f) + K[i1] * f


def smooth(K, win=5):
    """Enyhe időbeli simítás (a követés remegése ellen) – a gyors ütemes mozdulatokat megtartja."""
    if win < 2: return K
    k = np.hanning(win + 2)[1:-1]; k /= k.sum(); pad = win // 2
    P = np.pad(K, ((pad, pad), (0, 0), (0, 0)), mode='edge')
    return sum(P[i:i + K.shape[0]] * k[i] for i in range(win))


JERK_REF = np.array([.022, .033, .024])   # a profi (AIST++) nyolcasok medián „remegése” (2. különbség, x/y/z) – ehhez mérjük a videóból tanultakat


def body_ok(J):
    """Ép-e a test: a törzs és a comb aránya emberi-e, a váll a csípő fölött van-e (hibás felismerés kiszűrése).
    A mély, rugózó alapállás (hip-hop, house) NEM hiba – a guggolást / padlómunkát a hívó a „stand” és „upright” jellemzőkkel szűri."""
    g = J[:, :17]
    d3 = lambda a, b: np.maximum(np.linalg.norm(g[:, a] - g[:, b], axis=-1), 1e-9)
    sh = (g[:, 5] + g[:, 6]) / 2; hp = (g[:, 11] + g[:, 12]) / 2; tor = np.maximum(np.linalg.norm(sh - hp, axis=-1), 1e-9)
    tl = (sh[:, 1] - hp[:, 1]) / tor; th = (d3(11, 13) + d3(12, 14)) / 2 / tor; shn = (d3(13, 15) + d3(14, 16)) / 2 / tor; shw = d3(5, 6) / tor
    pc = lambda a, q: float(np.sort(a)[min(len(a) - 1, int(q * len(a)))])
    return pc(tl, .05) >= .7 and 1.1 < pc(tor, .5) < 2.1 and .5 < pc(th, .5) < 1.2 and .5 < pc(shn, .5) < 1.25 and .3 < pc(shw, .5) < 1.1


def quality(J, f, v):
    """Automatikus osztályzat (a játék „csillagja”): 0 = nem mentjük, 3 = jó, 4 = kiváló (magától bekerül a táncokba).
    Szempontok: láthatóság, simaság a profi felvételekhez képest, kiugrás, a kar mélységi csapkodása (a 3D-becslés tipikus hibája), ütemre ülés."""
    g = J[:, :17]; d2 = np.abs(g[2:] - 2 * g[1:-1] + g[:-2]).mean(axis=(0, 1)); jr = float((d2 / JERK_REF).max())
    sh = (g[:, 5] + g[:, 6]) / 2; wz = float((g[:, 9:11, 2] - sh[:, None, 2]).std())
    info = dict(jerk=round(jr, 2), vis=round(float(v), 2), wz=round(wz, 2), glitch=round(f['glitch'], 2), onbeat=round(f['onbeat'], 2), per=round(max(f['armPer'], f['legPer']), 2), en=round(f['energy'], 2))
    if v < .62 or jr > 2.6 or f['glitch'] > 1.5 or wz > 1.25 or f['energy'] < .55 or not body_ok(J): return 0, info
    top = v >= .8 and jr <= 1.7 and f['glitch'] <= 1.0 and wz <= .95 and f['onbeat'] >= .5 and max(f['armPer'], f['legPer']) >= .35 and f['energy'] >= .8
    return (4 if top else 3), info


def xdirs(P):
    """Egy póz (23 pont) → a lábfejek (sarok → lábujj) és a kézfejek (csukló → ujjak) iránya: 12 egész (4 egységvektor × 100); 0,0,0 = nincs adat."""
    o = []
    for a, b in ((17, 19), (18, 20), (9, 21), (10, 22)):
        d = P[b] - P[a]; l = float(np.linalg.norm(d))
        o += [0, 0, 0] if l < .05 else [int(round(x * 100)) for x in d / l]
    return o


def extract(K, bpm0, style='Pop', title='', yt='', stride=2, maxn=12, t0=None, gap=6, vis=None, source='cutrug-mocap (GVHMR)', recognition=False):
    """K: (L,17|23,3) cm, y fel, 30 kép/mp. vis: (L,) láthatóság képkockánként (ha van) – a gyengén látszó részek kimaradnak."""
    F = PM.seq_frame(K[:, :17])
    bpm, period, t0h = PM.beat_grid(F, bpm0, K.shape[0])
    if t0 is not None: t0h = t0 % period
    n = K.shape[0]; cands = []; has_x = K.shape[1] >= 23
    b = 0
    while True:
        st0 = t0h + b * period
        if st0 + 8 * period > n / PM.FPS - .05: break
        w = PM.window(K, F, st0, period)
        b += stride
        if w is None: continue
        J, yaw = w
        if not PM.mirror_check(J): J[..., 0] *= -1
        J17 = J[:, :17]
        f = PM.features(J17, yaw); y90 = float(np.percentile(yaw, 90))
        v = 1.0 if vis is None else float(np.nanmean(vis[int(st0 * PM.FPS):int((st0 + 8 * period) * PM.FPS) + 1]))
        strict = f['stand'] > .7 and f['upright'] > .75 and f['yaw'] < 60 and f['glitch'] < 1.2 and f['travel'] < 3.2 and f['depth'] < 2.2
        # KOREOGRÁFIA: tánciskolai koreográfiában nincs ismétlődő alaplépés – ezeket is átengedjük, ha a követés tiszta, a táncos tényleg
        # táncol (elég mozgás, ütemre érkező pózok) és szemből látszik; pontozás: mozgásgazdagság + ütemre ülés
        loose = f['stand'] > .55 and f['upright'] > .6 and y90 < 75 and f['glitch'] < 1.5 and f['travel'] < 5 and f['depth'] < 4 and f['energy'] > .7 and f['onbeat'] >= .4
        if not loose: continue
        q, qi = quality(J, f, v)
        if not q: continue
        sc_ch = 1.4 * min(1.0, f['armAmp'] / 1.1) + .8 * f['onbeat'] + .6 * min(1, f['legAct'] / .5) - .8 * max(0, f['glitch'] - .9) - .02 * max(0, y90 - 45) + .5 * (q - 3)
        cands.append(dict(st=st0, beat=b - stride, J=J, f=f, strict=strict, q=q, qi=qi, sc=(PM.score_teach(f) + .5 * (q - 3)) if strict else sc_ch - 1.5, sc_ch=sc_ch))
    choreo = sum(c['strict'] for c in cands) < 3          # alig van ismétlődő alaplépés → koreográfia-mód
    if recognition:
        from choreo.recognition import choose, identify, reference_bank
        ref_path = os.environ.get("CUTRUG_STEP_REFERENCES")
        bank = reference_bank(ref_path) if ref_path else []
        picked = choose(cands, maxn)
    else:
        if choreo:
            for c in cands: c['sc'] = c['sc_ch']
            gap = max(gap, 7.5)                                # egymás utáni, nem átfedő nyolcasok: a koreográfia sorban
            maxn = min(maxn, 8)
        else:
            cands = [c for c in cands if c['strict']]
        cands.sort(key=lambda c: -c['sc'])
        picked = []
        for c in cands:                                   # különböző és nem átfedő nyolcasok
            if any(abs(c['st'] - p['st']) < gap * period for p in picked): continue
            if any(np.linalg.norm(PM.loopfix(c['J'][:, :17])[::12] - PM.loopfix(p['J'][:, :17])[::12], axis=-1).mean() < (.25 if choreo else .35) for p in picked): continue
            picked.append(c)
            if len(picked) >= maxn: break
        picked.sort(key=lambda c: c['st'])
    code = STYLE_CODE.get(style, 'pop'); stl = style.split(' / ')[0]
    h = hashlib.md5((title + yt + str(bpm)).encode()).hexdigest()[:6]
    res = []
    for i, c in enumerate(picked):
        J = PM.loopfix(c['J']); f = c['f']; J17 = J[:, :17]
        k = [[q / 4] + [PM.angles(J17[q * PM.SPB // 4])[a] for a in ['rU', 'rF', 'lU', 'lF', 'lean', 'rT', 'lT', 'rS', 'lS']] + (xdirs(J[q * PM.SPB // 4]) if has_x else []) for q in range(32)]
        e = 1 if f['energy'] < 2.2 else 2 if f['energy'] < 3.4 else 3
        leg, arm = PM.describe(J17, f, 'x')
        res.append(dict(id='M%s%02d' % (h, i), n=f'{stl} {leg.lower()} · {arm}', tip=f'{leg}, {arm} – videóból tanult profi lépés. Kövesd tükörként!',
                        kind='m', st=code + ('' if code == 'pop' else ',pop'), e=e, bpm=round(bpm, 2), len=8, sc=round(c['sc'], 2), q=c['q'], qi=c['qi'],
                        per=round(f['armPer'], 2), amp=round(f['armAmp'], 2), jump=round(f['jump'], 2), trav=round(f['travel'], 2),
                        t=round(c['st'], 2), src=yt[:11], k=k, j3=PM.enc(J17), j3n=8 * PM.SPB))
        if recognition:
            res[-1]['occurrenceTimes'] = sorted(c['times'])
            label = identify(J17, bank)
            if label:
                res[-1]['n'] = label + ' · ' + arm
    return dict(source=source, title=title, yt=yt, style=style, bpm=round(bpm, 2), choreo=bool(choreo), keys=['b', 'rU', 'rF', 'lU', 'lF', 'lean', 'rT', 'lT', 'rS', 'lS'],
                spb=PM.SPB, candidates=len(cands), moves=res)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('joints'); ap.add_argument('out')
    ap.add_argument('--fps', type=float, default=30); ap.add_argument('--bpm', type=float, default=120)
    ap.add_argument('--t0', type=float, default=None); ap.add_argument('--style', default='Pop')
    ap.add_argument('--title', default=''); ap.add_argument('--yt', default='')
    a = ap.parse_args()
    Z = np.load(a.joints); J = Z['joints'] if 'joints' in Z.files else Z[Z.files[0]]
    K = smooth(resample(smpl_to_coco(J), a.fps))
    out = extract(K, a.bpm, a.style, a.title, a.yt, t0=a.t0)
    json.dump(out, open(a.out, 'w'), separators=(',', ':'))
    print(f"{len(out['moves'])} lépés (jelölt: {out['candidates']}), {out['bpm']} BPM →", a.out)


if __name__ == '__main__':
    main()
