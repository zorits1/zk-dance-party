#!/usr/bin/env python3
"""
cutrug – hosszú, VÁGATLAN profi szakaszok a nem tanított részekhez (intro, híd, kifutás, háttértáncosok).
Forrás: az AIST++ szabad koreográfiái (sFM, Google LLC, CC BY 4.0) – kulcspontok (aist-raw) + ízületi forgások (aist-smpl).

Egy szakasz = 32 ütem egyetlen táncos egyetlen előadásából, négy egymást követő nyolcasra bontva. A darabok bitre folytonosan
illeszkednek (ugyanaz az ütemrács, nincs körbezárás, nincs átúszás közöttük) – a játék egymás után, vágás nélkül játssza le őket.
Ugyanaz a feldolgozás, mint a profi mozdulatoknál (pro_moves.py: ütemrács, színpad-igazítás, tükrözés; build_pro_rot.py: forgások).

Kimenet:
  data/pro_phrases.json – darabonként j3 + k (mint a pro_moves.json), szakasz-azonosító, sorszám, következő darab
  data/pro_phrases.bin  – darabonként 96 minta × 20 ízület kvaternió (x, y, z int16, w ≥ 0), mint a pro_rot.bin
Használat: python tools/pro_phrases.py <kulcspont_npz_könyvtár> <smpl_npz_könyvtár> <data/pro_rot.json> <ki.json> <ki.bin>
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pro_moves as PM
import build_pro_rot as BR

BEATS, PIECE, PER = 32, 8, 3          # szakasz hossza (ütem), darab hossza, műfajonként ennyi szakasz (különböző táncosoktól)
N = PIECE * PM.SPB


def ok_long(f):
    # szabad táncnál a teljes fordulat és a helyváltoztatás természetes (a játék lassan középre húzza) – csak a padlómunka és a hibás követés esik ki
    return f['stand'] > .74 and f['upright'] > .8 and f['glitch'] < 1.2 and f['travel'] < 4.5 and f['depth'] < 4.0


def main():
    kdir, sdir, rotj, oj, ob = sys.argv[1:6]
    rd = {k: np.array(v) for k, v in json.load(open(rotj))['rd'].items()}
    keys = ['b', 'rU', 'rF', 'lU', 'lF', 'lean', 'rT', 'lT', 'rS', 'lS']
    moves, buf, report = [], [], []
    for g, (gname, st) in PM.GEN.items():
        if not st: continue
        kp_path, sm_path = os.path.join(kdir, g + '.npz'), os.path.join(sdir, g + '.npz')
        if not (os.path.exists(kp_path) and os.path.exists(sm_path)): continue
        KZ, SZ = np.load(kp_path), np.load(sm_path)
        cands = []
        for name in KZ.files:
            if '_sFM_' not in name or name + '__poses' not in SZ.files: continue
            mus = [x for x in name.split('_') if x.startswith('m') and len(x) == 4]
            kp = KZ[name].astype(np.float64); F = PM.seq_frame(kp)
            bpm, period, t0 = PM.beat_grid(F, PM.music_bpm(mus[0]), kp.shape[0])
            b = 0
            while True:
                st0 = t0 + b * period
                if st0 + BEATS * period > kp.shape[0] / PM.FPS - .05: break
                w = PM.window(kp, F, st0, period, BEATS); b += 4
                if w is None: continue
                J, yaw = w
                mir = not PM.mirror_check(J)
                if mir: J[..., 0] *= -1
                f = PM.features(J, yaw)
                if not ok_long(f): continue
                # minden nyolcas álló (nincs padlómunka) és él (nem álldogál)
                pf = [PM.features(J[i * N:(i + 1) * N + 1], yaw[i * N:(i + 1) * N + 1]) for i in range(BEATS // PIECE)]
                if min(x['stand'] for x in pf) < .72 or min(x['energy'] for x in pf) < 1.2: continue
                sc = PM.score_free(f) + .3 * min(x['armAmp'] for x in pf)
                cands.append(dict(name=name, st0=st0, period=period, bpm=bpm, beat=b - 4, J=J, mir=mir, f=f, pf=pf, sc=sc, kp_n=kp.shape[0], F=F))
        cands.sort(key=lambda c: -c['sc'])
        used, picked = set(), []
        for c in cands:
            d = c['name'].split('_')[3]
            if d in used: continue
            used.add(d); picked.append(c)
            if len(picked) >= PER: break
        for c in picked:
            name = c['name']; P = SZ[name + '__poses'].astype(np.float64)
            G = BR.fk(P)
            Q = BR.rot_window(G, c['F'], c['st0'], c['period'], c['kp_n'], BEATS)
            if Q is None: continue
            if c['mir']: Q = BR.mirror_q(Q)
            Q = BR.continuity(Q)
            J = c['J']
            legS = float(np.median((np.linalg.norm(J[:, 11] - J[:, 13], axis=1) + np.linalg.norm(J[:, 13] - J[:, 15], axis=1) +
                                    np.linalg.norm(J[:, 12] - J[:, 14], axis=1) + np.linalg.norm(J[:, 14] - J[:, 16], axis=1)) / 2))
            ph = 'X' + g[1:] + name.split('_')[3][1:] + str(c['beat'])
            lab = PM.LABEL[g]
            for i in range(BEATS // PIECE):
                Jp, Qp, pf = J[i * N:(i + 1) * N], Q[i * N:(i + 1) * N], c['pf'][i]
                k = [[q / 4] + [PM.angles(Jp[q * PM.SPB // 4])[a] for a in keys[1:]] for q in range(PIECE * 4)]
                e = 1 if pf['energy'] < 2.2 else 2 if pf['energy'] < 3.4 else 3
                mid = f'{ph}_{i}'
                moves.append(dict(id=mid, n=f'{lab} profi koreográfia', tip='Egy profi táncos vágatlan koreográfiája – nem kell utánozni, nézd és érezd!',
                                  kind='x', g=g, st=st, e=e, bpm=round(c['bpm'], 2), len=PIECE, sc=round(c['sc'], 2), amp=round(pf['armAmp'], 2), per=round(pf['armPer'], 2),
                                  jump=round(pf['jump'], 2), trav=round(pf['travel'], 2), src=name, ph=ph, pi=i, nx=f'{ph}_{i + 1}' if i < BEATS // PIECE - 1 else None,
                                  legS=round(legS, 3), k=k, j3=PM.enc(Jp), j3n=N))
                Qc = Qp[:, BR.JOINTS]; Qc = np.where(Qc[..., 3:4] < 0, -Qc, Qc)
                buf.append(np.clip(np.round(Qc[..., :3] * 32767), -32767, 32767).astype('<i2').reshape(-1))
            report.append((g, name, round(c['bpm'], 1), round(c['sc'], 2), round(c['f']['energy'], 2), round(c['f']['travel'], 2), round(c['f']['yaw'])))
    json.dump(dict(source='AIST++ Dance Motion Dataset (Google LLC), CC BY 4.0 – https://google.github.io/aistplusplus_dataset',
                   keys=keys, spb=PM.SPB, n=N, joints=BR.JOINTS, moves=moves), open(oj, 'w'), separators=(',', ':'))
    (np.concatenate(buf) if buf else np.zeros(0, '<i2')).tofile(ob)
    print('szakasz:', len(report), '· darab:', len(moves), '·', os.path.getsize(oj) // 1024, 'kB +', os.path.getsize(ob) // 1024, 'kB')
    for r in report: print(*r)


if __name__ == '__main__':
    main()
