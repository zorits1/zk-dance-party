#!/usr/bin/env python3
"""PRÓBA: laboradat egy AIST++ szekvenciához – ugyanaz a mozgás KÉTFÉLE ábrázolásban:
  A (mai út): 17 COCO-pont helyzete a játék egységében (törzs = 1,55), a játék szokásos átalakításával;
  B (próba):  24 SMPL-ízület globális forgása (kvaternió) a színpad koordinátáiban + a csípő pályája + a talaj.
Mindkettő ugyanabból a felvételből, ugyanazzal a színpad-igazítással és ugyanazzal a vándorlás-kiszűréssel.
Használat: python tools/proto/build_lab_data.py <kulcspont_npz_könyvtár> <smpl_npz_könyvtár> <szekvencia> <címke> <kimenet.json> [<hang.wav>]"""
import base64, json, math, os, sys, wave
import numpy as np
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import pro_moves as PM

PAR = [-1, 0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 9, 12, 13, 14, 16, 17, 18, 19, 20, 21]
# a karakter végtagjai: (név, SMPL-ízület, COCO szülő, COCO gyerek) – a nyugalmi irányt az adatból kalibráljuk
LIMBS = [('leftUpperArm', 16, 5, 7), ('leftLowerArm', 18, 7, 9), ('rightUpperArm', 17, 6, 8), ('rightLowerArm', 19, 8, 10),
         ('leftUpperLeg', 1, 11, 13), ('leftLowerLeg', 4, 13, 15), ('rightUpperLeg', 2, 12, 14), ('rightLowerLeg', 5, 14, 16)]


def enc(a, k):
    return base64.b64encode(np.clip(np.round(np.asarray(a, np.float64).reshape(-1) * k), -32768, 32767).astype('<i2').tobytes()).decode()


def fk(P):
    N = len(P); L = Rot.from_rotvec(P.reshape(N * 24, 3)).as_matrix().reshape(N, 24, 3, 3); G = np.zeros_like(L)
    for j in range(24): G[:, j] = L[:, j] if PAR[j] < 0 else G[:, PAR[j]] @ L[:, j]
    return G


def smooth_zero_phase(x, win):
    k = np.ones(win) / win; pad = win // 2
    return np.convolve(np.pad(x, (pad, pad), mode='edge'), k, mode='same')[pad:pad + len(x)]


def load(dirn, name, suffix=''):
    g = name.split('_')[0]; Z = np.load(os.path.join(dirn, g + '.npz'))
    return Z[name + suffix]


def main():
    kdir, sdir, name, label, out = sys.argv[1:6]; wav = sys.argv[6] if len(sys.argv) > 6 else None
    kp = load(kdir, name).astype(np.float64)                       # (N,17,3) cm, 30 kép/mp
    P = load(sdir, name, '__poses').astype(np.float64)              # (N,72) tengely-szög
    N = min(len(kp), len(P)); kp = kp[:N]; P = P[:N]
    F = PM.seq_frame(kp)
    fbar = PM.unit(np.nanmean(F['facing'], axis=0)); fbar[1] = 0; fbar = PM.unit(fbar)
    up = F['up']; right = -PM.unit(np.cross(fbar, up))               # x = a NÉZŐ jobbja (mint a játékban)
    Rw = np.stack([right, up, fbar])                                # AIST-világ → színpad (sorok: x, y, z)
    # színpad-koordináták, padló = 0, a lassú vándorlás (4 mp-es átlag) kiszűrve – A-ban és B-ben ugyanígy
    S = np.stack([kp @ right, kp[..., 1] - F['floor'], kp @ fbar], -1) / 100.0          # m
    hip = (S[:, 11] + S[:, 12]) / 2
    drift = np.stack([smooth_zero_phase(hip[:, 0], 120), np.zeros(N), smooth_zero_phase(hip[:, 2], 120)], -1)
    S = S - drift[:, None, :]
    hip = (S[:, 11] + S[:, 12]) / 2
    # A: játék-egység (törzs = 1,55), x a néző jobbja, y fel a padlótól, z a néző felé
    u = F['u'] / 100.0
    JA = S / u
    if not PM.mirror_check(JA): JA[..., 0] *= -1
    # B: globális forgások a színpad-keretben
    G = np.einsum('ab,nkbc->nkac', Rw, fk(P))
    Q = Rot.from_matrix(G.reshape(-1, 3, 3)).as_quat().reshape(N, 24, 4)               # x, y, z, w
    for t in range(1, N):                                                                # folytonos előjel
        flip = (Q[t] * Q[t - 1]).sum(-1) < 0; Q[t, flip] *= -1
    # a nyugalmi (T-póz) végtag-irányok kalibrálása: a felvett csontirány az ízület saját keretében, átlagolva
    rd = {}
    for nm, j, a, b in LIMBS:
        v = S[:, b] - S[:, a]; v /= np.linalg.norm(v, axis=1, keepdims=True)
        loc = np.einsum('nba,nb->na', G[:, j], v); m = loc.mean(0); rd[nm] = [round(float(x), 4) for x in m / np.linalg.norm(m)]
    err = {}
    for nm, j, a, b in LIMBS:
        v = S[:, b] - S[:, a]; v /= np.linalg.norm(v, axis=1, keepdims=True); w = G[:, j] @ np.array(rd[nm])
        err[nm] = round(float(np.degrees(np.median(np.arccos(np.clip((v * w).sum(1), -1, 1))))), 1)
    legS = float(np.median((np.linalg.norm(S[:, 11] - S[:, 13], axis=1) + np.linalg.norm(S[:, 13] - S[:, 15], axis=1) +
                            np.linalg.norm(S[:, 12] - S[:, 14], axis=1) + np.linalg.norm(S[:, 14] - S[:, 16], axis=1)) / 2))
    ank = np.minimum(S[:, 15, 1], S[:, 16, 1]); lift = np.clip(ank - np.percentile(ank, 3), 0, None)
    root = hip.copy(); root[:, 1] = hip[:, 1] - np.percentile(ank, 3)                    # a csípő magassága a talajon álló boka fölött
    # ütem: a zene névleges tempója (AIST++: mHO = 110 + 5·i, egyébként 80 + 10·i), a fázis a csípő rugózásából
    mus = [x for x in name.split('_') if x.startswith('m') and len(x) == 4][0]
    bpm, period, t0 = PM.beat_grid(F, PM.music_bpm(mus), N)
    d = dict(name=name, label=label, fps=30, n=N, bpm=round(float(bpm), 3), t0=round(float(t0), 4), legS=round(legS, 4), rd=rd, rdErr=err,
             jA=enc(JA, 100), qB=enc(Q, 32767), rootB=enc(root, 1000), liftB=enc(lift, 1000),
             source='AIST++ Dance Motion Dataset (Google LLC), CC BY 4.0')
    json.dump(d, open(out, 'w'), separators=(',', ':'))
    print(name, N, 'kép', f'{bpm:.2f} BPM, t0 {t0:.2f} mp, láb {legS:.3f} m, kalibrált irányhiba (medián °):', err, os.path.getsize(out) // 1024, 'kB')
    if wav:   # ütemhang: lábdob minden ütemre, taps 2-re és 4-re, cin a félütemekre (a felvétel zenéje nem szabad licencű)
        sr = 44100; L = int(N / 30 * sr) + sr; y = np.zeros(L)
        def kick(t0s):
            i = int(t0s * sr); n = int(.18 * sr); tt = np.arange(n) / sr; f = 55 + 70 * np.exp(-tt * 30)
            s = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 14); y[i:i + n] += s[:max(0, min(n, L - i))]
        def noise(t0s, dur, dec, g, hp=True):
            i = int(t0s * sr); n = int(dur * sr); r = np.random.default_rng(i).standard_normal(n)
            if hp: r = np.diff(np.r_[0, r])
            s = r * np.exp(-np.arange(n) / sr * dec) * g; y[i:i + n] += s[:max(0, min(n, L - i))]
        b = 0; tb = t0 - math.ceil(t0 / period) * period
        while tb < N / 30:
            if tb >= 0:
                kick(tb); noise(tb + period / 2, .05, 60, .18)
                if b % 2 == 1: noise(tb, .12, 25, .35, hp=False)
            tb += period; b += 1
        y = y / (np.abs(y).max() + 1e-9) * .8
        with wave.open(wav, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    main()
