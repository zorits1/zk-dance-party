#!/usr/bin/env python3
"""PRÓBA (eldobható): az AIST++ SMPL-mozgásainak (ízületi FORGÁSOK + gyökérpálya) kimentése a szabad koreográfiákhoz (sFM).
Bemenet: az AIST++ „motions” könyvtára (*.pkl: smpl_poses (N,72) tengely-szög, smpl_trans (N,3), smpl_scaling (1,), 60 kép/mp).
Kimenet: műfajonként egy npz – poses float16 (N,72), trans float32 (N,3) MÉTERBEN (trans / scaling), 30 kép/mp.
Használat: python tools/proto/export_aist_smpl.py <motions_könyvtár> <kimeneti_könyvtár>"""
import glob, os, pickle, sys
import numpy as np
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
# a játék profi mozdulatainak forrás-szekvenciái (sBM is) + minden szabad koreográfia (sFM)
need = set()
try:
    import json
    need = {m['src'] for m in json.load(open(os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'pro_moves.json')))['moves']}
except Exception as e:
    print('pro_moves.json nem olvasható:', e)
print('profi forrás:', len(need))
by, info = {}, []
files = sorted(glob.glob(os.path.join(src, '*.pkl')))
print('pkl:', len(files))
for p in files:
    n = os.path.basename(p)[:-4]
    if n.startswith('._') or ('_sFM_' not in n and n not in need): continue
    with open(p, 'rb') as f: d = pickle.load(f)
    if not info: print('kulcsok:', {k: getattr(v, 'shape', v) for k, v in d.items()})
    P = np.asarray(d['smpl_poses'], dtype=np.float32)[::2]
    T = np.asarray(d['smpl_trans'], dtype=np.float32)[::2]
    s = float(np.asarray(d.get('smpl_scaling', [1.0])).reshape(-1)[0])
    if P.ndim != 2 or P.shape[1] < 72 or len(P) < 60: continue
    g = n.split('_')[0]
    by.setdefault(g, {})[n + '__poses'] = P[:, :72].astype(np.float16)
    by[g][n + '__trans'] = (T / s).astype(np.float32)
    info.append((n, len(P), round(s, 3), float(np.ptp(T[:, 1] / s))))
for g, items in by.items():
    np.savez_compressed(os.path.join(out, g + '.npz'), **items)
    print(g, len(items) // 2, 'szekvencia', os.path.getsize(os.path.join(out, g + '.npz')) // 1024, 'kB')
for r in info[:12]: print(*r)
