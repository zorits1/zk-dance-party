#!/usr/bin/env python3
"""AIST++ SMPL-mozgások (ízületi FORGÁSOK + gyökérpálya) kimentése a játék profi mozdulatainak forrás-felvételeihez és minden szabad koreográfiához (sFM).
Bemenet: egy vagy több könyvtár (':'-tal elválasztva, alkönyvtárakkal együtt) AIST++ mozgásfájlokkal (*.pkl: smpl_poses (N,72) tengely-szög,
smpl_trans (N,3), smpl_scaling (1,), 60 kép/mp). Ugyanaz a felvétel több helyen: az ELSŐ könyvtáré számít (a hivatalos kiadás);
az átfedő fájlokat bájtra összevetjük (a kiegészítő forrás csak akkor használható, ha az átfedés azonos).
Biztonság: a pickle-t korlátozott betöltővel olvassuk (csak numpy-tömb és alaptípus – kód nem futhat le belőle).
Kimenet: műfajonként egy npz – poses float16 (N,72), trans float32 (N,3) MÉTERBEN (trans / scaling), 30 kép/mp.
Használat: python tools/proto/export_aist_smpl.py <könyvtár[:könyvtár2…]> <kimeneti_könyvtár>"""
import glob, hashlib, io, json, os, pickle, re, sys
import numpy as np

NAME = re.compile(r'^g[A-Z]{2}_s[A-Z]{2}_c[A-Za-z0-9]+_d\d\d_m[A-Z]{2}\d_ch\d\d$')
ALLOW = {('numpy.core.multiarray', '_reconstruct'), ('numpy._core.multiarray', '_reconstruct'), ('numpy', 'ndarray'), ('numpy', 'dtype'),
         ('numpy.core.multiarray', 'scalar'), ('numpy._core.multiarray', 'scalar'), ('_codecs', 'encode')}


class SafeUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) in ALLOW: return super().find_class(module, name)
        raise pickle.UnpicklingError(f'tiltott típus: {module}.{name}')


def load(p):
    with open(p, 'rb') as f: return SafeUnpickler(io.BytesIO(f.read())).load()


srcs, out = sys.argv[1].split(':'), sys.argv[2]
os.makedirs(out, exist_ok=True)
need = set()
try:
    need = {m['src'] for m in json.load(open(os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'pro_moves.json')))['moves']}
except Exception as e:
    print('pro_moves.json nem olvasható:', e)
print('profi forrás:', len(need))
files, same, diff = {}, 0, 0
for k, d in enumerate(srcs):
    for p in sorted(glob.glob(os.path.join(d, '**', '*.pkl'), recursive=True)):
        n = os.path.basename(p)[:-4]
        if '__MACOSX' in p or not NAME.match(n): continue
        if n in files:
            if files[n][1] != k:
                h = lambda q: hashlib.sha256(open(q, 'rb').read()).hexdigest()
                if h(files[n][0]) == h(p): same += 1
                else: diff += 1
            continue
        files[n] = (p, k)
print('fájl:', len(files), '· forrásonként:', [sum(1 for v in files.values() if v[1] == k) for k in range(len(srcs))], '· átfedés azonos:', same, 'eltérő:', diff)
if diff > 0 and len(srcs) > 1:
    print('A kiegészítő forrás eltér a hivatalostól – csak a hivatalos fájlokat használjuk.')
    files = {n: v for n, v in files.items() if v[1] == 0}
by, info = {}, []
for n, (p, k) in sorted(files.items()):
    if '_sFM_' not in n and n not in need: continue
    try: d = load(p)
    except Exception as e: print('kihagyva', n, e); continue
    P = np.asarray(d['smpl_poses'], dtype=np.float32)[::2]
    T = np.asarray(d['smpl_trans'], dtype=np.float32)[::2]
    s = float(np.asarray(d.get('smpl_scaling', [1.0])).reshape(-1)[0])
    if P.ndim != 2 or P.shape[1] < 72 or len(P) < 60: continue
    g = n.split('_')[0]
    by.setdefault(g, {})[n + '__poses'] = P[:, :72].astype(np.float16)
    by[g][n + '__trans'] = (T / s).astype(np.float32)
    info.append((n, len(P), round(s, 3), k))
for g, items in sorted(by.items()):
    np.savez_compressed(os.path.join(out, g + '.npz'), **items)
    print(g, len(items) // 2, 'szekvencia', os.path.getsize(os.path.join(out, g + '.npz')) // 1024, 'kB')
print('profi forrásból megvan:', len(need & {i[0] for i in info}), '/', len(need))
