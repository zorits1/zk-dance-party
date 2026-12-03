#!/usr/bin/env python3
"""Önellenőrzés videó nélkül (pár másodperc): egy profi (AIST++) nyolcasból „felismerő-szerű” bemenetet gyártunk (33 pont, képpontok + világkoordináták,
zajjal és lassú kameramozgással), és megnézzük, hogy a tanuló eljárás (learn_worker.learn_tracks) visszaadja-e lépésként – a lábfej- és kézfej-adattal együtt.
Ha a tanítás kódja elromlana, ez a próba hibával áll meg (a „Tanítás videóból” munkafolyamat öntesztje futtatja)."""
import base64, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import learn_worker as LW, pro_moves as PM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def synth(P, rng, noise=1.0, znoise=2.5, pan=40.0, W=854, H=480):
    """P: (L,17,3) cm, x = a néző jobbja, y = fel (padló = 0), z = a néző felé → képkockánként [(kép33, világ33)]."""
    L = len(P); X = np.zeros((L, 23, 3)); X[:, :17] = P
    for a, h, t in ((15, 17, 19), (16, 18, 20)): X[:, h] = P[:, a] + np.array([0, -6, -5]); X[:, t] = P[:, a] + np.array([0, -8, 15])
    for e, w, hd in ((7, 9, 21), (8, 10, 22)): X[:, hd] = P[:, w] + PM.unit(P[:, w] - P[:, e]) * 8
    X[..., 1] -= X[..., 1].min() - .5
    hip = (X[:, 11] + X[:, 12]) / 2
    world = (X - hip[:, None]) / 100.0; world[..., 1] *= -1; world[..., 2] *= -1
    world += rng.normal(0, noise / 100, world.shape); world[..., 2] += rng.normal(0, znoise / 100, world.shape[:2])
    f, D = float(W), 420.0; cam = pan * np.sin(np.arange(L) / 30 * .35)[:, None]
    u = W / 2 + f * X[..., 0] / (D - X[..., 2]) + cam; v = H * .92 - f * X[..., 1] / (D - X[..., 2]) + cam * .4
    img = np.stack([u + rng.normal(0, noise * .5, u.shape), v + rng.normal(0, noise * .5, v.shape), np.full(u.shape, .95)], -1)
    w33 = np.zeros((L, 33, 3)); i33 = np.zeros((L, 33, 3)); i33[..., 2] = .95
    for c, m in enumerate(LW.MP2COCO): w33[:, m] = world[:, c]; i33[:, m] = img[:, c]
    for c, m in ((17, 29), (18, 30), (19, 31), (20, 32)): w33[:, m] = world[:, c]; i33[:, m] = img[:, c]
    for c, ms in ((21, (19, 17)), (22, (20, 18))):
        for m in ms: w33[:, m] = world[:, c]; i33[:, m] = img[:, c]
    return [[(i33[t].astype(np.float32), w33[t].astype(np.float32))] for t in range(L)], W, H


def main():
    pro = [m for m in json.load(open(os.path.join(ROOT, 'data', 'pro_moves.json')))['moves'] if m['kind'] == 'm' and m.get('j3')]
    rng = np.random.default_rng(7); ok = 0; n = 0
    for m in pro[::max(1, len(pro) // 6)][:6]:
        J = (np.frombuffer(base64.b64decode(m['j3']), '<i2').astype(float) / 100).reshape(-1, 17, 3) * (50 / 1.55)   # egység → cm
        bpm = float(m['bpm']); spb = 60 / bpm * 30                                  # képkocka / ütem 30 kép/mp-nél
        T = int(6 * 8 * spb); src = (np.arange(T) / spb * PM.SPB) % len(J); i0 = np.floor(src).astype(int); fr = (src - i0)[:, None, None]
        P = J[i0] * (1 - fr) + J[(i0 + 1) % len(J)] * fr                              # a nyolcas hatszor egymás után, 30 kép/mp
        cands, W, H = synth(P, rng)
        world, img, brk = LW.select_person(cands, np.zeros(T, bool), W, H)
        out = LW.learn_tracks(world, img, brk, 30.0, W, H, bpm, None, 'Pop', m['n'], 'synth000000')
        mv = out['moves']; n += 1
        good = bool(mv) and all(len(a) == 22 for a in mv[0]['k']) and any(any(a[10:]) for a in mv[0]['k'])
        ok += good
        print(('✓' if good else '✗'), m['n'], f'{bpm:.0f} BPM →', len(mv), 'lépés', ' '.join(f"★{x['q']}" for x in mv), mv[0]['qi'] if mv else '')
    print(f'::notice::tanuló önellenőrzés (videó nélkül): {ok} / {n} profi nyolcasból lett lépés a 23 pontos adattal')
    sys.exit(0 if ok >= n - 1 else 1)


if __name__ == '__main__':
    main()
