#!/usr/bin/env python3
"""
cutrug – ízületi FORGÁSOK a profi mozdulatokhoz (AIST++ SMPL, Google LLC, CC BY 4.0).

A data/pro_moves.json minden mozdulatához (ahol a forrás-felvételnek van SMPL-mozgása) pontosan ugyanazt a nyolcast vágjuk ki,
amit a pro_moves.py: ugyanaz az ütemrács, ugyanaz az ablak, ugyanaz a tükrözés és ugyanaz a körbezárás (az utolsó 2 ütem).
Ellenőrzés: a kulcspontokból újraszámolt j3 egyezik a JSON-ban tárolttal (különben a mozdulatot kihagyjuk).

Kimenet:
  data/pro_rot.bin  – mozdulatonként 96 minta × 20 ízület × (x, y, z) int16 (kvaternió, w ≥ 0, ×32767) – a színpad keretében
                      (x = a néző jobbja, y = fel, z = a néző felé), mint a j3.
  data/pro_rot.json – sorrend (id-k), ízületlista, a forrás nyugalmi végtag-irányai (rd, az összes mozdulatból kalibrálva),
                      mozdulatonként a láb hossza a játék egységében (legS) és a kalibrációs hiba.
Használat: python tools/build_pro_rot.py <kulcspont_npz_könyvtár> <smpl_npz_könyvtár> <pro_moves.json> <kimenet.bin> <kimenet.json>
"""
import base64, json, math, os, sys
import numpy as np
from scipy.spatial.transform import Rotation as Rot, Slerp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pro_moves as PM

PAR = [-1, 0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 9, 12, 13, 14, 16, 17, 18, 19, 20, 21]
JOINTS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21]          # a karakterhez használt SMPL-ízületek
SWAP = {1: 2, 2: 1, 4: 5, 5: 4, 7: 8, 8: 7, 10: 11, 11: 10, 13: 14, 14: 13, 16: 17, 17: 16, 18: 19, 19: 18, 20: 21, 21: 20, 22: 23, 23: 22}
LIMBS = [('leftUpperArm', 16, 5, 7), ('leftLowerArm', 18, 7, 9), ('rightUpperArm', 17, 6, 8), ('rightLowerArm', 19, 8, 10),
         ('leftUpperLeg', 1, 11, 13), ('leftLowerLeg', 4, 13, 15), ('rightUpperLeg', 2, 12, 14), ('rightLowerLeg', 5, 14, 16)]
M = np.diag([-1.0, 1.0, 1.0])


def fk(P):
    N = len(P); L = Rot.from_rotvec(P.reshape(N * 24, 3)).as_matrix().reshape(N, 24, 3, 3); G = np.zeros_like(L)
    for j in range(24): G[:, j] = L[:, j] if PAR[j] < 0 else G[:, PAR[j]] @ L[:, j]
    return G


def dec_j3(s):
    return (np.frombuffer(base64.b64decode(s), '<i2').astype(np.float64) / 100).reshape(-1, 17, 3)


def qmul(a, b):
    x1, y1, z1, w1 = np.moveaxis(a, -1, 0); x2, y2, z2, w2 = np.moveaxis(b, -1, 0)
    return np.stack([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2], -1)


def qinv(q):
    return q * np.array([-1, -1, -1, 1.0])


def qpow(q, w):
    """q^w (a legrövidebb úton): w = 0 → egység, w = 1 → q."""
    q = np.where(q[..., 3:4] < 0, -q, q)
    ang = 2 * np.arccos(np.clip(q[..., 3], -1, 1)); s = np.sin(ang / 2)
    ax = np.where(s[..., None] > 1e-8, q[..., :3] / np.maximum(s[..., None], 1e-8), 0)
    a2 = ang * w / 2
    return np.concatenate([ax * np.sin(a2)[..., None], np.cos(a2)[..., None]], -1)


def rot_window(G, F, st, period, n_kp, beats=8):
    """A pro_moves.window() időpontjaiban a globális forgások (színpad-keret), két szomszédos kép közti gömbi interpolációval."""
    ts = st + np.arange(beats * PM.SPB + 1) * period / PM.SPB
    fi = ts * PM.FPS
    if fi[-1] > min(n_kp, len(G)) - 1.01 or fi[0] < 0: return None
    i0 = np.floor(fi).astype(int); fr = fi - i0
    fac = F['facing'][i0]
    fbar = PM.unit(np.nanmean(fac, axis=0)); fbar[1] = 0; fbar = PM.unit(fbar)
    right = -PM.unit(np.cross(fbar, F['up']))
    Rw = np.stack([right, F['up'], fbar])
    out = np.zeros((len(ts), 24, 4))
    for j in range(24):
        a = Rot.from_matrix(Rw @ G[i0, j]); b = Rot.from_matrix(Rw @ G[i0 + 1, j])
        qa, qb = a.as_quat(), b.as_quat()
        flip = (qa * qb).sum(-1) < 0; qb[flip] *= -1
        d = qmul(qinv(qa), qb)                                    # a → b helyi különbség
        out[:, j] = qmul(qa, qpow(d, fr))
    return out


def mirror_q(Q):
    """Tükrözés a néző x tengelyére (a jobb és a bal oldal cseréjével): R' = M R M → (x, −y, −z, w)."""
    O = Q.copy()
    for j in range(Q.shape[1]): O[:, j] = Q[:, SWAP.get(j, j)]
    return O * np.array([1, -1, -1, 1.0])


def continuity(Q):
    for t in range(1, len(Q)):
        flip = (Q[t] * Q[t - 1]).sum(-1) < 0; Q[t, flip] *= -1
    return Q


def loopfix_q(Q):
    """Körbezárás mint a pro_moves.loopfix: az utolsó 2 ütemen a vég simán az elejébe fordul (minden ízület a saját világ-forgásában)."""
    Q = Q.copy(); T = len(Q) - 1; n = 2 * PM.SPB
    d = qmul(Q[0], qinv(Q[T]))
    for i in range(n + 1):
        x = i / n; w = x * x * (3 - 2 * x)
        Q[T - n + i] = qmul(qpow(d, w), Q[T - n + i])
    return Q[:T]


# A körbezárt szakaszon (az utolsó 2 ütem) a pro_moves.py a PONTOKAT keveri lineárisan a nyolcas elejébe – ettől a kar át tud „menni” a vállon,
# és ez eltér attól, amit a forgásadat (a forgások gömbi keverése) mutat. Ezért itt a j3 végtagjait a forgásokból számoljuk újra
# (a váll / csípő helye a körbezárt pontoké, a csonthossz a mozdulat mediánja), a szakasz két szélén lágyan be- és kifutva;
# a pontozás szögkulcsai (k) is ebből készülnek – amit a figura mutat, azt kell utánozni.
CHAINS = [((5, 7, 9), ('leftUpperArm', 16), ('leftLowerArm', 18)), ((6, 8, 10), ('rightUpperArm', 17), ('rightLowerArm', 19)),
          ((11, 13, 15), ('leftUpperLeg', 1), ('leftLowerLeg', 4)), ((12, 14, 16), ('rightUpperLeg', 2), ('rightLowerLeg', 5))]


def loop_fk(J, Q, rd):
    """J: az ablak 97 mintája (körbezárás előtt), Q: a körbezárt forgások (96). Vissza: az új, körbezárt j3 (96) és a legnagyobb végtag-eltérés (°)."""
    JL = PM.loopfix(J); T = len(JL); n = 2 * PM.SPB; out = JL.copy(); worst = 0.0
    L = {(a, b): float(np.median(np.linalg.norm(J[:, b] - J[:, a], axis=1))) for (a, b, c), *_ in CHAINS for a, b in ((a, b), (b, c))}
    for i in range(T - n, T):
        x = (i - (T - n)) / n; w = min(1.0, min(x, 1 - x) / .15); w = w * w * (3 - 2 * w)
        for (a, b, c), (n1, j1), (n2, j2) in CHAINS:
            d1 = Rot.from_quat(Q[i, j1]).apply(rd[n1]); d2 = Rot.from_quat(Q[i, j2]).apply(rd[n2])
            e = JL[i, a] + d1 * L[(a, b)]; f = e + d2 * L[(b, c)]
            for k, v in ((b, e), (c, f)):
                u0 = JL[i, k] - JL[i, a if k == b else b]; u1 = v - (JL[i, a] if k == b else e)
                worst = max(worst, math.degrees(math.acos(np.clip(PM.unit(u0) @ PM.unit(u1), -1, 1))))
            out[i, b] = JL[i, b] * (1 - w) + e * w; out[i, c] = JL[i, c] * (1 - w) + f * w
    return out, worst


def main():
    kdir, sdir, pjson, obin, ojson = sys.argv[1:6]
    omoves = sys.argv[6] if len(sys.argv) > 6 else None      # a frissített pro_moves.json (körbezárt szakasz a forgásokból)
    D = json.load(open(pjson))
    kz, sz = {}, {}
    def KP(name):
        g = name.split('_')[0]
        if g not in kz: kz[g] = np.load(os.path.join(kdir, g + '.npz'))
        return kz[g][name].astype(np.float64) if name in kz[g].files else None
    def SM(name):
        g = name.split('_')[0]
        if g not in sz:
            p = os.path.join(sdir, g + '.npz'); sz[g] = np.load(p) if os.path.exists(p) else None
        Z = sz[g]
        return Z[name + '__poses'].astype(np.float64) if Z is not None and name + '__poses' in Z.files else None
    cache = {}
    items, skipped = [], []
    rd_sum = {nm: np.zeros(3) for nm, *_ in LIMBS}
    for m in D['moves']:
        name = m['src']; P = SM(name)
        if P is None: skipped.append((m['id'], 'nincs SMPL')); continue
        if name not in cache:
            kp = KP(name)
            F = PM.seq_frame(kp)
            mus = [x for x in name.split('_') if x.startswith('m') and len(x) == 4]
            bpm, period, t0 = PM.beat_grid(F, PM.music_bpm(mus[0]), kp.shape[0])
            cache = {name: (kp, F, bpm, period, t0, fk(P))}
        kp, F, bpm, period, t0, G = cache[name]
        if abs(round(bpm, 2) - m['bpm']) > .011: skipped.append((m['id'], f'tempó {bpm:.2f} ≠ {m["bpm"]}')); continue
        beat = int(m['id'][7:]); st0 = t0 + (beat - (1 if m['kind'] == 'm' else 2)) * period
        w = PM.window(kp, F, st0, period)
        if w is None: skipped.append((m['id'], 'ablak')); continue
        J, yaw = w
        mir = not PM.mirror_check(J)
        if mir: J[..., 0] *= -1
        J0 = dec_j3(m['j3']); E = 8 * PM.SPB - 2 * PM.SPB; err = float(np.abs(PM.loopfix(J)[:E] - J0[:E]).max())   # a körbezárt szakasz előtt pontosan egyeznie kell
        if err > .02: skipped.append((m['id'], f'j3 eltérés {err:.3f}')); continue
        Q = rot_window(G, F, st0, period, kp.shape[0])
        if Q is None: skipped.append((m['id'], 'SMPL rövid')); continue
        if mir: Q = mirror_q(Q)
        Q = continuity(Q)
        Gm = Rot.from_quat(Q.reshape(-1, 4)).as_matrix().reshape(len(Q), 24, 3, 3)
        loc = {}
        for nm, j, a, b in LIMBS:
            v = PM.unit(J[:, b] - J[:, a]); l = np.einsum('nba,nb->na', Gm[:, j], v); loc[nm] = l; rd_sum[nm] += l.sum(0)
        legS = float(np.median((np.linalg.norm(J[:, 11] - J[:, 13], axis=1) + np.linalg.norm(J[:, 13] - J[:, 15], axis=1) +
                                np.linalg.norm(J[:, 12] - J[:, 14], axis=1) + np.linalg.norm(J[:, 14] - J[:, 16], axis=1)) / 2))
        items.append(dict(id=m['id'], Q=loopfix_q(Q), loc=loc, legS=legS, mir=mir, src=name, J=J, m=m))
    rd = {nm: PM.unit(rd_sum[nm]) for nm in rd_sum}
    buf, idx = [], []
    errs = []
    fixw, dk = [], []
    for it in items:
        Jn, wv = loop_fk(it['J'], it['Q'], rd); fixw.append(wv); m = it['m']
        k = [[q / 4] + [PM.angles(Jn[q * PM.SPB // 4])[a] for a in D['keys'][1:]] for q in range(32)]
        dk.append(max(abs(x - y) for a, b in zip(k, m['k']) for x, y in zip(a[1:], b[1:])))
        m['j3'] = PM.enc(Jn); m['k'] = k
        e = {nm: float(np.degrees(np.median(np.arccos(np.clip(it['loc'][nm] @ rd[nm], -1, 1))))) for nm in rd}
        errs.append(max(e.values()))
        Q = it['Q'][:, JOINTS]
        Q = np.where(Q[..., 3:4] < 0, -Q, Q)
        buf.append(np.clip(np.round(Q[..., :3] * 32767), -32767, 32767).astype('<i2'))
        idx.append(dict(id=it['id'], legS=round(it['legS'], 3), err=round(max(e.values()), 1)))
    data = np.concatenate([b.reshape(-1) for b in buf]) if buf else np.zeros(0, '<i2')
    data.tofile(obin)
    json.dump(dict(source='AIST++ Dance Motion Dataset (Google LLC), CC BY 4.0 – SMPL joint rotations, https://google.github.io/aistplusplus_dataset',
                   spb=PM.SPB, n=8 * PM.SPB, joints=JOINTS, rd={k: [round(float(x), 4) for x in v] for k, v in rd.items()}, moves=idx),
              open(ojson, 'w'), separators=(',', ':'))
    print('forgásadat:', len(items), 'mozdulat ·', os.path.getsize(obin) // 1024, 'kB · kihagyva:', len(skipped))
    if fixw: print('körbezárt szakasz (pontok ↔ forgások) legnagyobb végtag-eltérése mozdulatonként: medián', round(float(np.median(fixw)), 1), '° · max', round(float(np.max(fixw)), 1), '° · szögkulcs-változás max', int(max(dk)), '°')
    if omoves:
        json.dump(D, open(omoves, 'w'), separators=(',', ':')); print('frissített mozdulatfájl:', omoves, os.path.getsize(omoves) // 1024, 'kB')
    if errs: print('kalibrációs hiba (a legrosszabb végtag mediánja, °): medián', round(float(np.median(errs)), 1), 'max', round(float(np.max(errs)), 1))
    from collections import Counter
    print('kihagyás okai:', Counter(r.split(' ')[0] for _, r in skipped))
    for s in skipped[:8]: print('  ', *s)


if __name__ == '__main__':
    main()
