#!/usr/bin/env python3
"""Mixamo-animációk → cutrug-lépések (2026-12-05, bővített, "engedékeny" feldolgozás).

Bemenet:  a `mixamo/fk.mjs` kimenete (<név>.f32 + <név>.json: 24 SMPL-sorrendű pont / kép, 30 fps, cm).
Kimenet:  data/mixamo_moves.json (a meglévő lépésekhez hozzáfűzve – azonos 'src' esetén nem duplikál) + data/mixamo_report.json (mi került be / mi nem, és miért).

Miért új: a régi feldolgozás az AIST++ szűrőit használta (állva, ismétlődő alaplépés…), ezért kimaradtak a vicces (Chicken Dance, Macarena, Gangnam…),
latin, swing, retro és a padlós / záró breakdance-mozdulatok. Itt minden animáció kap egy bejegyzést:
  - 'main'  : ismétlődő nyolcasok (az animáció hosszából választott ütemhossz, hurokba zárva);
  - 'intro' : belépő mozdulat (a tánc elején) – egyszeri, az egész animáció 8 ütemre nyújtva;
  - 'outro' : kilépő / záró mozdulat (a tánc végén) – egyszeri.
A játék az 'intro' / 'outro' szerepet a koreográfia elejére / végére teszi (index.html: addEntryExit).
Használat:  python3 tools/mixamo_build.py <fk-mappa> [--out data/mixamo_moves.json]
"""
import argparse, hashlib, json, os, re, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pro_moves as PM
import mocap_to_moves as MM

# név → (magyar név, csoport, stílus-súlyok, szerep)
CFG = {
    'Chicken Dance':   ('Csirketánc',        'gFN', 'kids:5,pop:1.5,disco:1',                 'main'),
    'Macarena Dance':  ('Macarena',          'gFN', 'latin:3,pop:3,kids:4,disco:2',           'main'),
    'Gangnam Style':   ('Gangnam Style',     'gFN', 'pop:4,edm:2,kids:3,hiphop:1',            'main'),
    'Hokey Pokey':     ('Hokey Pokey',       'gFN', 'kids:5,pop:1',                           'main'),
    'Silly Dancing':   ('Bolondos tánc',     'gFN', 'kids:5,pop:2',                           'main'),
    'Thriller Part 3': ('Thriller',          'gFN', 'pop:3,disco:3,retro:3,kids:1',           'main'),
    'Twist Dance':     ('Twist',             'gRT', 'retro:5,disco:3,pop:2,kids:2',           'main'),
    'Moonwalk':        ('Moonwalk',          'gRT', 'retro:5,disco:4,funk:3,pop:3',           'main'),
    'Swing Dancing':   ('Swing',             'gRT', 'retro:5,disco:3,pop:2',                  'main'),
    'Salsa Dancing':   ('Salsa',             'gLT', 'latin:5,pop:2,disco:1',                  'main'),
    'Samba Dancing':   ('Szamba',            'gLT', 'latin:5,pop:2,disco:1',                  'main'),
    'Dancing':         ('Szabad tánc',       'gLH', 'hiphop:4,rap:4,rnb:4,trap:4,pop:3',      'main'),
    'Step Hip Hop Dance': ('Hip-hop lépés',  'gMH', 'hiphop:5,rap:5,trap:3,pop:2',            'main'),
    'Hip Hop Dancing': ('Hip-hop tánc',      'gMH', 'hiphop:5,rap:5,trap:3,pop:2',            'main'),
    'Robot Hip Hop Dance': ('Robot',         'gMH', 'hiphop:5,rap:5,trap:3,pop:2',            'main'),
    'Bboy Hip Hop Move': ('B-boy mozdulat',  'gBR', 'hiphop:3,rap:3',                         'main'),
    'Brooklyn Uprock': ('Brooklyn uprock',   'gBR', 'hiphop:3,rap:3',                         'main'),
    'Breakdance Uprock Var 2': ('Uprock',    'gBR', 'hiphop:3,rap:3',                         'main'),
    'Breakdance Ready':          ('Breakdance belépő',  'gPW', 'hiphop:4,rap:4,trap:2,rnb:1,pop:1.5,edm:1.5,techno:1', 'intro'),
    'Breakdance Freeze Var 2':   ('Breakdance fagyasztás', 'gPW', 'hiphop:4,rap:4,trap:2,rnb:1,pop:1.5,edm:1.5,techno:1', 'outro'),
    'Breakdance Freeze Var 4':   ('Breakdance fagyasztás', 'gPW', 'hiphop:4,rap:4,trap:2,rnb:1,pop:1.5,edm:1.5,techno:1', 'outro'),
    'Breakdance Ending 1':       ('Breakdance záró póz',   'gPW', 'hiphop:4,rap:4,trap:2,rnb:1,pop:1.5,edm:1.5,techno:1', 'outro'),
    'Breakdance Ending 3':       ('Breakdance záró póz',   'gPW', 'hiphop:4,rap:4,trap:2,rnb:1,pop:1.5,edm:1.5,techno:1', 'outro'),
    'Breakdance Uprock Var 1 End': ('Uprock záró',         'gPW', 'hiphop:4,rap:4,trap:2,rnb:1,pop:1.5,edm:1.5,techno:1', 'outro'),
    'Northern Soul Floor Combo': ('Padlókombó',            'gPW', 'hiphop:3,rap:3,trap:2,rnb:2,pop:2,retro:2,disco:2',   'outro'),
}
SKIP_BASES = {'Breakdance Uprock Var 1', 'Dancing Twerk', 'House Dancing', 'Locking Hip Hop Dance', 'Snake Hip Hop Dance', 'Tut Hip Hop Dance'}  # a régi feldolgozás már lefedi


def base_name(f):
    return re.sub(r'\s*\(\d+\)$', '', f).strip()


def load_clip(d, name):
    meta = json.load(open(os.path.join(d, name + '.json')))
    A = np.fromfile(os.path.join(d, name + '.f32'), dtype='<f4').reshape(meta['L'], 24, 3).astype(np.float64)
    return A, meta


def tile_to(K, minlen):
    """Rövid animáció: addig ismételjük (a varratnál simítva), míg minlen kép nem lesz."""
    while K.shape[0] < minlen:
        d = K[0] - K[-1]
        n = min(8, K.shape[0] // 3)
        K2 = K.copy()
        for i in range(n + 1):
            w = (i / n) ** 2 * (3 - 2 * i / n) if n else 1
            K2[K.shape[0] - n - 1 + i] = K[K.shape[0] - n - 1 + i] + d * w
        K = np.concatenate([K2[:-1], K2[:-1]], 0)
    return K


def keys_of(J17):
    return [[q / 4] + [PM.angles(J17[q * PM.SPB // 4])[a] for a in ['rU', 'rF', 'lU', 'lF', 'lean', 'rT', 'lT', 'rS', 'lS']] for q in range(32)]


def one_window(K, F, st, dur, loop):
    period = dur / 8.0
    w = PM.window(K, F, st, period)
    if w is None:
        return None, None
    J, yaw = w
    if not PM.mirror_check(J):
        J[..., 0] *= -1
    return (PM.loopfix(J) if loop else J[:8 * PM.SPB]), (60.0 / period, yaw)


def build_clip(base, K0, rep):
    hu, g, st, role = CFG[base]
    D = (K0.shape[0] - 1) / 30.0
    items = []
    if role in ('intro', 'outro'):
        # egyszeri: az egész animáció 8 ütemre (nyújtva); az ablak a teljes hosszt fedi
        K = K0
        F = PM.seq_frame(K[:, :17])
        J, info = one_window(K, F, 0.0, max(D - 1 / 30.0, 1.0), False)
        if J is None:
            rep['skipped'].append('az ablak nem fér a felvételre'); return []
        J17 = J[:, :17]
        yaw = info[1]
        f = PM.features(J17, yaw)
        items.append((J, f, info[0], 0.0, 0))
    else:
        K = tile_to(K0, int(3.4 * 30) + 2)
        F = PM.seq_frame(K[:, :17])
        D2 = (K.shape[0] - 1) / 30.0
        n = max(1, int(round(D2 / 4.6)))
        Dw = D2 / n                                    # az ablak hossza (mp): az animáció egész számú többszöröse → hurok
        Dw = min(max(Dw, 3.2), 6.0) * 0.985          # a legutolsó mintának még a felvételen belül kell lennie
        cands = []
        t = 0.0
        while t + Dw <= D2 - 1e-3:
            J, info = one_window(K, F, t, Dw, True)
            t += Dw / 2.0 if D2 > 2 * Dw else Dw
            if J is None:
                rep['skipped'].append('az ablak nem fér a felvételre'); continue
            f = PM.features(J[:, :17], info[1])
            if f['glitch'] > 1.6:
                rep['skipped'].append('remegő követés (glitch %.1f) @%.1fs' % (f['glitch'], t - Dw)); continue
            sc = f['energy'] + .6 * f['armAmp'] + .4 * f['legAct']
            cands.append((sc, J, f, info[0], t - Dw / 2.0 if D2 > 2 * Dw else 0.0))
            if len(cands) > 40:
                break
        cands.sort(key=lambda c: -c[0])
        picked = []
        for c in cands:
            if any(abs(c[4] - p[4]) < Dw * .9 for p in picked):
                continue
            if any(np.linalg.norm(PM.loopfix(c[1][:, :17])[::12] - PM.loopfix(p[1][:, :17])[::12], axis=-1).mean() < .25 for p in picked):
                continue
            picked.append(c)
            if len(picked) >= (4 if D2 > 14 else 3 if D2 > 7 else 2):
                break
        items = [(c[1], c[2], c[3], c[4], i) for i, c in enumerate(picked)]
    out = []
    for J, f, bpm, t, i in items:
        J17 = J[:, :17]
        leg, arm = PM.describe(J17, f, 'x')
        e = 1 if f['energy'] < 2.2 else 2 if f['energy'] < 3.4 else 3
        h = hashlib.md5((base + str(i) + role).encode()).hexdigest()[:6]
        nm = hu if len(items) == 1 else '%s %d' % (hu, i + 1)
        out.append(dict(id='MX%s%02d' % (h, i), n=nm, tip='%s – Mixamo mozgásrögzítés. Kövesd tükörként!' % hu, kind='m', g=g, st=st, role=role, e=e,
                        bpm=round(float(bpm), 2), len=8, sc=round(float(f['energy']), 2), per=round(float(f['armPer']), 2), amp=round(float(f['armAmp']), 2),
                        jump=round(float(f['jump']), 2), trav=round(float(f['travel']), 2), src='mx_' + re.sub(r'[^A-Za-z0-9]', '', base),
                        k=keys_of(J17), j3=PM.enc(J17), j3n=8 * PM.SPB, sig=1))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('fk'); ap.add_argument('--out', default='data/mixamo_moves.json'); ap.add_argument('--report', default='data/mixamo_report.json')
    a = ap.parse_args()
    cur = json.load(open(a.out)) if os.path.exists(a.out) else dict(source='Adobe Mixamo', keys=['b', 'rU', 'rF', 'lU', 'lF', 'lean', 'rT', 'lT', 'rS', 'lS'], spb=PM.SPB, moves=[])
    have = {m['src'] for m in cur['moves'] if m.get('role') is None}
    have_new = {m['id'] for m in cur['moves']}
    report = []
    seen_base = {}
    for fn in sorted(f[:-5] for f in os.listdir(a.fk) if f.endswith('.json')):
        b = base_name(fn)
        rep = dict(file=fn, base=b, added=0, skipped=[])
        report.append(rep)
        if b not in CFG:
            rep['skipped'].append('nincs besorolás' if b not in SKIP_BASES else 'a régi feldolgozás már lefedi'); continue
        if b in seen_base and CFG[b][3] != 'main':      # azonos nevű záró / belépő változatból elég egy
            rep['skipped'].append('azonos nevű változat már feldolgozva'); continue
        try:
            A, meta = load_clip(a.fk, fn)
            K = MM.smooth(MM.smpl_to_coco(A))
            if CFG[b][3] == 'main' and K.shape[0] < 20:
                rep['skipped'].append('túl rövid'); continue
            ms = build_clip(b, K, rep)
        except Exception as e:
            rep['skipped'].append('hiba: %s' % e); continue
        for m in ms:
            m['id'] = m['id'] + ('' if fn == b else 'v%d' % (len(seen_base.get(b, [])) + 1))
            if m['id'] in have_new: continue
            cur['moves'].append(m); have_new.add(m['id']); rep['added'] += 1
        seen_base.setdefault(b, []).append(fn)
        if not ms: rep['skipped'].append('nem maradt használható ablak')
    json.dump(cur, open(a.out, 'w'), separators=(',', ':'))
    json.dump(report, open(a.report, 'w'), ensure_ascii=False, indent=1)
    tot = sum(r['added'] for r in report)
    print('+%d lépés, összesen %d → %s' % (tot, len(cur['moves']), a.out))
    for r in report: print(('%3d ' % r['added']), r['file'], ('| ' + '; '.join(dict.fromkeys(r['skipped'])) if r['skipped'] else ''))


if __name__ == '__main__':
    main()
