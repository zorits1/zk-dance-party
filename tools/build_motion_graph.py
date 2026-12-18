#!/usr/bin/env python3
"""
cutrug – MOTION GRAPH (D1, offline): minden mozdulatpár fizikai átmeneti kompatibilitása.

A JÁTÉK EZT MÉG NEM HASZNÁLJA (nincs betöltve, nincs kapcsoló) – ez csak a számítás, a riport és a mérési alap.

Bemenet : data/pro_moves.json (+ data/mixamo_moves.json, ha a kulcsok egyeznek – ugyanúgy, ahogy a játék tölti), a tényleges 3D-ízületek (j3: 96 kép × 17 ízület × xyz,
          törzs-egységben, a csípő vízszintesen az origóban, y = fel, a padló y≈0).
Kimenet : data/motion_graph_v1.json  – kompakt: mozdulatonként / tükrözési változatonként a legjobb K folytatás (0–100)
          data/motion_graph_v1.bin   – a TELJES mátrix, uint8 (0–100, 255 = nem becsülhető), [forrás-változat][cél-változat]
          docs/motion_graph_report.md – emberi riport (20 legjobb / legrosszabb, elszigetelt mozdulatok, eloszlás, méret, megbízhatóság, A-motor alapmérés)

VÁLTOZAT = 2*mozdulat + tükrözött(0/1). Mind a 4 kombináció (eredeti→eredeti, eredeti→tükrözött, tükrözött→eredeti, tükrözött→tükrözött) ki van számolva.
Az átmenet = az „A” mozdulat VÉGE (utolsó kép) → a „B” mozdulat ELEJE (első kép); a lendületet a határ előtti / utáni ~200 ms-os ablak adja
(a mozdulat saját tempójában; ablak = round(200 ms / kép-idő), 2–6 kép). A sebességek „törzs-egység / ütem” mértékben vannak, mert a játék a mozdulatokat a dal tempójára igazítja.

Jellemzők (mindegyik 0–1; súlyok a --weights JSON-ból vagy az alapértékekből, konfigurálhatók):
  pose      testhelyzet-kompatibilitás   – az ízületek átlagos távolsága a határon
  jvel      ízületi sebesség és irány    – az ízület-sebességvektorok különbsége (a lendület folytonossága)
  foot      lábkontaktus                 – melyik láb van a talajon az A végén és a B elején
  com       súlypont-áthelyezés          – a támaszpont és a csípő-magasság a határon (vízszintes csípő-út az adatban nincs → nem vizsgálható)
  torso     törzs- és csípőirány         – váll- és csípővonal elfordulási szöge (yaw)
  intensity mozgás-intenzitás            – az átlagos ízület-sebesség aránya
  rhythm    ritmikai fázis               – a csípő függőleges sebessége (a rugózás iránya a határon)
Hiányzó / megbízhatatlan jellemző (pl. a lábkontaktus nem megállapítható, mert a táncos végig a levegőben vagy a padlón van) kimarad, a súlyok újraosztódnak;
ha a rendelkezésre álló súly < MIN_CONF, az átmenet „ismeretlen” (255) – a játékban ilyenkor 1,00× szorzó jár.

Használat:  python3 tools/build_motion_graph.py [--weights w.json] [--topk 16] [--baseline tests/motion_graph_a_baseline.json] [--out-dir .]
Determinisztikus: nincs véletlen, rendezés stabil (kompatibilitás szerint csökkenő, azonos érték esetén változat-sorszám).
"""
import argparse, base64, hashlib, json, math, os, sys
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
VERSION = 2   # 2026-12-18: v2 – a pro_moves.json két duplikált azonosítója (PMH05224, PWA08256) javítva; a gráf egyedi azonosítókat követel
PAIRS = [(1, 2), (3, 4), (5, 6), (7, 8), (9, 10), (11, 12), (13, 14), (15, 16)]   # ugyanaz, mint index.html PAIRS (bal ↔ jobb)
LSH, RSH, LHIP, RHIP, LANK, RANK = 5, 6, 11, 12, 15, 16
SPB = 12   # kép / ütem

DEFAULTS = dict(
    weights=dict(pose=.25, jvel=.20, foot=.20, com=.15, torso=.10, intensity=.05, rhythm=.05),
    window_ms=200, window_min=2, window_max=6,
    # skálák: pontszám = exp(-eltérés / skála); a skála ≈ a véletlen mozdulatpárok MEDIÁN eltérése (→ egy véletlen pár ≈ 0,37), a hurok-záródó saját mozdulat ≈ 0,9 körül van (lásd riport)
    s_pose=1.0, s_jvel=1.15, s_com=1.35, s_torso=.31, s_int=.6, s_rhythm=.45, cyclic_max=.5,
    contact_y=.18, contact_vh=1.2,   # talajon: boka-magasság < contact_y ÉS vízszintes sebesség < contact_vh (törzs-egység / ütem)
    min_conf=.6,                     # a rendelkezésre álló súlyarány alsó határa
    min_contact_frac=.25,            # a mozdulat ennyi részében kell legalább egy lábnak talajon lennie, különben a lábkontaktus megbízhatatlan
)
FEATS = list(DEFAULTS['weights'])


def decode_j3(b64):
    a = np.frombuffer(base64.b64decode(b64), '<i2').astype(np.float32) / 100.0
    return a.reshape(-1, 17, 3)


def mirror(P):
    """ugyanaz, mint az index.html mirror3: bal-jobb csere + x tükrözés"""
    Q = P.copy()
    for a, b in PAIRS:
        Q[..., a, :], Q[..., b, :] = P[..., b, :].copy(), P[..., a, :].copy()
    Q[..., 0] = -Q[..., 0]
    return Q


def load_moves(root=ROOT):
    d = json.load(open(os.path.join(root, 'data', 'pro_moves.json')))
    moves = list(d['moves'])
    try:
        m = json.load(open(os.path.join(root, 'data', 'mixamo_moves.json')))
        if m['keys'] == d['keys']:
            moves += m['moves']
    except Exception:
        pass
    import collections
    dup = [k for k, v in collections.Counter(o['id'] for o in moves if o.get('j3')).items() if v > 1]
    if dup:
        raise SystemExit(f'HIBA: duplikált mozdulat-azonosító a forrásadatban: {dup} – a gráf csak egyedi azonosítókkal építhető')
    out = []
    for o in moves:
        if not o.get('j3'):
            continue
        P = decode_j3(o['j3'])
        if P.shape[0] < 12:
            continue
        out.append(dict(id=o['id'], name=o.get('n', ''), g=o.get('g', ''), bpm=float(o.get('bpm') or 100), len=int(o.get('len') or 8), kind=o.get('kind', ''),
                        role=o.get('role', ''), nx=o.get('nx', ''), st=o.get('st', ''), P=P))
    return out, d


def _win(m, cfg):
    fms = 60000.0 / m['bpm'] / SPB
    return int(min(cfg['window_max'], max(cfg['window_min'], round(cfg['window_ms'] / fms))))


def is_cyclic(P, cfg):
    """hurok-záródó-e a mozdulat (a vége a kezdetébe ér): a tanított / szabad nyolcasok körbezártak (loopfix), a láncolt (nx) darabok és néhány Mixamo-felvétel nem"""
    return float(np.linalg.norm(P[-1] - P[0], axis=-1).mean()) < cfg['cyclic_max']


def boundary_feats(P, W, cfg, end, cyc):
    """a határ jellemzői a mozdulat végén (end=True) vagy elején. P: (T,17,3). Sebesség: törzs-egység / ütem (×SPB).
    A játék a mozdulatot CIKLIKUSAN játssza (j3At: lb mod len), ezért hurok-záródó mozdulatnál a határ-sebesség a körbezárt (központi) különbség –
    a körbezáráskor (loopfix) a vég lelassul, azt nem tekintjük a valódi lendületnek. Nem körbezárt (láncolt) darabnál egyoldalú különbség."""
    T = P.shape[0]
    if end:
        i = T - 1; seg = P[T - 1 - W:T]; pos = P[i]
        vel = (P[(i + W) % T] - P[i - W]) / (2 * W) * SPB if cyc else (P[i] - P[i - W]) / W * SPB
    else:
        i = 0; seg = P[0:W + 1]; pos = P[0]
        vel = (P[W] - P[-W]) / (2 * W) * SPB if cyc else (P[W] - P[0]) / W * SPB
    # lábkontaktus a határ körüli ablakban (kép-szinten)
    h = seg[:, [LANK, RANK], 1]
    vh = np.linalg.norm(np.diff(seg[:, [LANK, RANK]][..., [0, 2]], axis=0), axis=-1) * SPB   # (W,2)
    vh = np.vstack([vh[:1], vh]) if len(vh) else vh
    contact = ((h < cfg['contact_y']) & (vh < cfg['contact_vh'])).astype(np.float32)   # (W+1,2)
    c = contact.mean(0)
    # támaszpont (a talajon lévő bokák vízszintes átlaga), különben a két boka átlaga; csípő-magasság és függőleges sebessége
    ank = pos[[LANK, RANK]][:, [0, 2]]
    wsum = c.sum()
    sup = (ank * c[:, None]).sum(0) / wsum if wsum > 0 else ank.mean(0)
    hipy = (pos[LHIP, 1] + pos[RHIP, 1]) / 2
    hv = (vel[LHIP, 1] + vel[RHIP, 1]) / 2
    yaw = lambda L, R: math.atan2(pos[L, 2] - pos[R, 2], pos[L, 0] - pos[R, 0])
    spd = float(np.linalg.norm(vel, axis=-1).mean())
    return dict(pos=pos, vel=vel, c=c, sup=sup, hipy=hipy, hv=hv, ysh=yaw(LSH, RSH), yhp=yaw(LHIP, RHIP), spd=spd)


def reliability(P, cfg):
    h = P[:, [LANK, RANK], 1]
    contact_frac = float((h.min(1) < cfg['contact_y']).mean())
    return dict(contact_frac=round(contact_frac, 3), foot_ok=contact_frac >= cfg['min_contact_frac'])


def build_variants(moves, cfg):
    """minden változatra (2*i + mir) a két határ-jellemző-csomag: end (A-ként), start (B-ként)"""
    V = []
    for m in moves:
        W = _win(m, cfg)
        rel = reliability(m['P'], cfg)
        cyc = is_cyclic(m['P'], cfg); rel['cyclic'] = cyc
        for mir in (0, 1):
            P = mirror(m['P']) if mir else m['P']
            V.append(dict(end=boundary_feats(P, W, cfg, True, cyc), start=boundary_feats(P, W, cfg, False, cyc), rel=rel, W=W))
    return V


def _wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def pair_feats(a, b, cfg):
    """A.end → B.start: a 7 jellemző pontszáma (0–1) vagy None (megbízhatatlan)"""
    e, s = a['end'], b['start']
    d_pose = float(np.linalg.norm(e['pos'] - s['pos'], axis=-1).mean())
    d_vel = float(np.linalg.norm(e['vel'] - s['vel'], axis=-1).mean())
    f = {}
    f['pose'] = math.exp(-d_pose / cfg['s_pose'])
    f['jvel'] = math.exp(-d_vel / cfg['s_jvel'])
    if a['rel']['foot_ok'] and b['rel']['foot_ok']:
        f['foot'] = 1.0 - .5 * float(np.abs(e['c'] - s['c']).sum())
    else:
        f['foot'] = None
    dcom = math.hypot(*(e['sup'] - s['sup'])) / cfg['s_com'] + abs(e['hipy'] - s['hipy']) / (cfg['s_com'] * .75)
    f['com'] = math.exp(-dcom)
    f['torso'] = math.exp(-(abs(_wrap(e['ysh'] - s['ysh'])) + abs(_wrap(e['yhp'] - s['yhp']))) / (2 * cfg['s_torso']))
    f['intensity'] = math.exp(-abs(math.log((e['spd'] + .05) / (s['spd'] + .05))) / cfg['s_int'])
    f['rhythm'] = math.exp(-abs(e['hv'] - s['hv']) / cfg['s_rhythm'])
    return f


def score(f, cfg):
    w = cfg['weights']
    tot = sum(w[k] for k in FEATS)
    av = sum(w[k] for k in FEATS if f[k] is not None)
    if av / tot < cfg['min_conf']:
        return None, av / tot
    return sum(w[k] * f[k] for k in FEATS if f[k] is not None) / av, av / tot


def compute_matrix(V, cfg):
    """vektorizált változat: a pair_feats ciklus 474² ≈ 225 ezer elem – elég gyors (≈ 20–40 mp), de a teljes pontszám-mátrix és a jellemző-mátrixok is kellenek a riporthoz"""
    n = len(V)
    S = np.full((n, n), 255, np.uint8)
    F = {k: np.full((n, n), np.nan, np.float32) for k in FEATS}
    CONF = np.zeros((n, n), np.float32)
    for i in range(n):
        for j in range(n):
            if i // 2 == j // 2:
                continue   # önkapcsolat (ugyanaz a mozdulat, bármelyik változat) kimarad
            f = pair_feats(V[i], V[j], cfg)
            for k in FEATS:
                if f[k] is not None:
                    F[k][i, j] = f[k]
            sc, conf = score(f, cfg)
            CONF[i, j] = conf
            if sc is not None:
                S[i, j] = int(round(sc * 100))
    return S, F, CONF


def topk_json(S, ids, K):
    n = S.shape[0]
    rows = []
    for i in range(n):
        cand = [(int(S[i, j]), j) for j in range(n) if S[i, j] != 255 and i // 2 != j // 2]
        cand.sort(key=lambda x: (-x[0], x[1]))
        flat = []
        for c, j in cand[:K]:
            flat += [j, c]
        rows.append(flat)
    return rows


def a_engine_baseline(S, ids, base_file):
    """A motor (a jelenlegi stabil) által épített koreográfiák átmeneteinek kompatibilitása. A fájl: tests/browser/motion_graph_baseline.py kimenete.
    jelző: 0 közvetlen átmenet · 1 vágatlan (nx) folytatás (nem átmenet) · 2 nem szomszédos (szünet / szakasz-határ)"""
    if not base_file or not os.path.exists(base_file):
        return None
    B = json.load(open(base_file))
    idx = {m: i for i, m in enumerate(ids)}
    import re
    def look(x):
        if x in idx: return idx[x], False
        if x.endswith('p') and x[:-1] in idx: return idx[x[:-1]], False   # „…p”: profi szinten összeállított kombó (ugyanaz a mozgás)
        b = re.sub(r'_a\d+g?\d*$', '', x)                                  # „…_a90g”: a játék egyszerűsített változata (simpleOf: csillapított kar) – közelítés
        if b in idx: return idx[b], True
        return None, False
    res = {}
    for key, chs in B['choreos'].items():
        vals, miss, tot, chain, gap, appr = [], 0, 0, 0, 0, 0
        for seq in chs:
            for a, b in zip(seq, seq[1:]):
                tot += 1
                if b[2] == 1:
                    chain += 1; continue
                if b[2] == 2:
                    gap += 1; continue
                (ia, xa), (ib, xb) = look(a[0]), look(b[0])
                if ia is None or ib is None or ia == ib:
                    miss += 1; continue
                if xa or xb: appr += 1
                v = S[2 * ia + int(a[1]), 2 * ib + int(b[1])]
                if v == 255:
                    miss += 1; continue
                vals.append(int(v))
        res[key] = dict(trans=tot, scored=len(vals), unscored=miss, chain=chain, gap=gap, vals=vals, approx=appr, n_choreos=len(chs))
    return res


def pct(v, p):
    return float(np.percentile(v, p)) if len(v) else float('nan')


def report(moves, V, S, F, CONF, cfg, K, rows, sizes, base, out_path):
    ids = [m['id'] for m in moves]
    n = len(V)
    L = []
    w = L.append
    w('# Motion Graph v1 – riport\n')
    w(f'Generálva: `tools/build_motion_graph.py` · mozdulat: **{len(moves)}** (változat: {n}, tükrözéssel) · átmenet-kombináció (önkapcsolat nélkül): **{int(((S!=255)&np.array([[i//2!=j//2 for j in range(n)] for i in range(n)])).sum())}** pontszámmal\n')
    off = np.array([[i // 2 != j // 2 for j in range(n)] for i in range(n)])
    known = (S != 255) & off
    vals = S[known].astype(float)
    w('## 1. Eloszlás (minden irányított, önkapcsolat nélküli pár, mind a 4 tükrözési kombináció)\n')
    w(f'- irányított mozdulatpár: **{len(moves)*(len(moves)-1)}** → ×4 kombináció = **{len(moves)*(len(moves)-1)*4}**; pontszámmal rendelkező: {int(known.sum())}, ismeretlen (kevés adat): {int((off & (S==255)).sum())}')
    w(f'- kompatibilitás %: átlag {vals.mean():.1f} · medián {pct(vals,50):.0f} · p10 {pct(vals,10):.0f} · p25 {pct(vals,25):.0f} · p75 {pct(vals,75):.0f} · p90 {pct(vals,90):.0f} · p99 {pct(vals,99):.0f}')
    bins = [(90, 101), (75, 90), (60, 75), (40, 60), (20, 40), (0, 20)]
    mult = [1.30, 1.15, 1.00, .75, .40, .10]
    w('\nSávok (a javasolt szorzókkal):\n')
    w('| sáv | szorzó | arány |\n|---|---|---|')
    for (lo, hi), mu in zip(bins, mult):
        w(f'| {lo}–{min(hi-1,100)} | {mu:.2f}× | {((vals>=lo)&(vals<hi)).mean()*100:.1f}% |')
    P = [pct(vals, q) for q in (95, 90, 75, 40, 20, 5)]
    w('\n**Fontos megfigyelés:** a pontszámok a 20–70% tartományba esnek (a legjobb ~90%), ezért a 90–100 / 75–89 sávok szinte üresek; a rögzített %-sávos szorzók alig hatnának. '
      'A D2 szorzóit ezért **percentilis alapon** javaslom (az eloszláshoz igazítva):\n')
    w('| a pár helye az eloszlásban | pontszám-határ | szorzó |\n|---|---|---|')
    for lab, thr, mu in [('felső 10%', P[1], 1.30), ('felső 10–25%', P[2], 1.15), ('közép (25–60%)', P[3], 1.00), ('alsó 40–20%', P[4], .75), ('alsó 20–5%', P[5], .40), ('alsó 5%', 0, .10)]:
        w(f'| {lab} | ≥ {thr:.0f} | {mu:.2f}× |')
    # tükrözési szimmetria
    sym = []
    for i in range(0, n, 2):
        for j in range(0, n, 2):
            if i // 2 != j // 2 and S[i, j] != 255 and S[i + 1, j + 1] != 255:
                sym.append(abs(int(S[i, j]) - int(S[i + 1, j + 1])))
    w(f'\nTükrözési ellenőrzés: az „eredeti→eredeti” és „tükrözött→tükrözött” pontszám átlagos eltérése {np.mean(sym):.3f} pont (elvben 0; a lebegőpontos kerekítés miatt lehet ≤1).')
    oo = np.array([[S[2*i, 2*j] for j in range(len(moves))] for i in range(len(moves))], float)
    om = np.array([[S[2*i, 2*j+1] for j in range(len(moves))] for i in range(len(moves))], float)
    offm = ~np.eye(len(moves), dtype=bool)
    best = np.maximum(oo, om)
    w(f'Átlag: eredeti→eredeti {oo[offm].mean():.2f}%, eredeti→tükrözött {om[offm].mean():.2f}%; a kettő közül a jobbik {best[offm].mean():.2f}% → a tükrözés választása átlagosan **+{(best-oo)[offm].mean():.1f} pontot** ad páronként, és a párok {((om>oo)&offm).sum()/offm.sum()*100:.0f}%-ában a tükrözött folytatás a jobb.\n')
    # saját hurok (referencia)
    loop = []
    for m_i, m in enumerate(moves):
        f = pair_feats(V[2 * m_i], V[2 * m_i], cfg)
        s, _ = score(f, cfg)
        if s is not None:
            loop.append(s * 100)
    w(f'Saját hurok-záródás (egy mozdulat vége → saját eleje; referencia „jó” átmenetre): átlag {np.mean(loop):.1f}% · p10 {pct(loop,10):.0f}% · min {min(loop):.0f}%\n')
    w('## 2. Jellemzők átlaga (csak ahol megbízható)\n')
    w('| jellemző | súly | átlag | hiányzik |\n|---|---|---|---|')
    for k in FEATS:
        a = F[k][off]
        w(f'| {k} | {cfg["weights"][k]:.2f} | {np.nanmean(a):.2f} | {np.isnan(a).mean()*100:.1f}% |')
    w('')
    def nm(vi):
        m = moves[vi // 2]
        return f'{m["id"]}{" (tükr.)" if vi % 2 else ""} · {m["name"][:34]}'
    flat = [(int(S[i, j]), i, j) for i in range(n) for j in range(n) if known[i, j]]
    flat.sort(key=lambda x: (-x[0], x[1], x[2]))
    w('## 3. A 20 legjobb átmenet\n')
    w('| % | A (vége) → B (eleje) |\n|---|---|')
    seen = set()
    c = 0
    for v, i, j in flat:
        key = (i // 2, j // 2)
        if key in seen:
            continue
        seen.add(key); c += 1
        w(f'| {v} | {nm(i)} → {nm(j)} |')
        if c >= 20: break
    w('\n### A 20 legjobb átmenet KÜLÖNBÖZŐ nevű mozdulatok között (a „ugyanaz a mozdulat másik változata” párok nélkül)\n')
    w('| % | A (vége) → B (eleje) |\n|---|---|')
    seen = set(); c = 0
    for v, i, j in flat:
        key = (i // 2, j // 2)
        if key in seen or moves[i // 2]['name'].split(' ·')[0] == moves[j // 2]['name'].split(' ·')[0] or moves[i // 2]['name'][:18] == moves[j // 2]['name'][:18]:
            continue
        seen.add(key); c += 1
        w(f'| {v} | {nm(i)} → {nm(j)} |')
        if c >= 20: break
    w('\n## 4. A 20 legrosszabb átmenet\n')
    w('| % | A (vége) → B (eleje) |\n|---|---|')
    seen = set(); c = 0
    for v, i, j in sorted(flat, key=lambda x: (x[0], x[1], x[2])):
        key = (i // 2, j // 2)
        if key in seen:
            continue
        seen.add(key); c += 1
        w(f'| {v} | {nm(i)} → {nm(j)} |')
        if c >= 20: break
    # elszigetelt / problémás mozdulatok
    w('\n## 5. Elszigetelt és problémás mozdulatok\n')
    GOOD = int(round(pct(vals, 90)))
    iso, prob = [], []
    for mi, m in enumerate(moves):
        best_out = 0; good_out = 0; good_in = 0; best_in = 0
        for mir in (0, 1):
            row = S[2 * mi + mir]; col = S[:, 2 * mi + mir]
            ro = row[(row != 255) & np.array([j // 2 != mi for j in range(n)])]
            co = col[(col != 255) & np.array([j // 2 != mi for j in range(n)])]
            if len(ro): best_out = max(best_out, int(ro.max())); good_out = max(good_out, int((ro >= GOOD).sum()))
            if len(co): best_in = max(best_in, int(co.max())); good_in = max(good_in, int((co >= GOOD).sum()))
        if good_out < 3 or good_in < 3:   # „jó” = a pontszám-eloszlás felső 10%-ába tartozó átmenet
            iso.append((good_out + good_in, mi, good_out, good_in, best_out, best_in))
        r = V[2 * mi]['rel']
        if not r['foot_ok']:
            prob.append((mi, r['contact_frac']))
    iso.sort()
    w(f'Elszigetelt (a „jó” = a felső 10% (≥{GOOD}%) kimenő vagy bejövő átmenetből < 3): **{len(iso)}** mozdulat (összes {len(moves)}). A 25 legszigetelt:\n')
    w('| mozdulat | jó kimenő | jó bejövő | legjobb ki | legjobb be |\n|---|---|---|---|---|')
    for _, mi, go, gi, bo, bi in iso[:25]:
        m = moves[mi]
        w(f'| {m["id"]} · {m["name"][:34]} ({m["g"]}{", " + m["role"] if m["role"] else ""}) | {go} | {gi} | {bo} | {bi} |')
    w(f'\nMegbízhatatlan lábkontaktus (a mozdulat <{int(cfg["min_contact_frac"]*100)}%-ában van láb a talajon – padló / levegő): **{len(prob)}** mozdulat; náluk a „foot” jellemző kimarad.')
    if prob:
        w('\n' + ', '.join(f'`{moves[mi]["id"]}`' for mi, _ in prob[:40]) + (' …' if len(prob) > 40 else ''))
    w('\nNem egyenértékű adat: a `role=intro/outro` mozdulatok (belépő / kilépő) és a kisgyerek-készlet (`MOVES2`, kézzel tervezett, nincs j3) **nincs a gráfban** – a gráf csak a mozgásrögzített (j3) mozdulatokat fedi.\n')
    w('## 6. Méret és memória\n')
    for k, v in sizes.items():
        w(f'- {k}: {v}')
    w('\nA játék ebből jelenleg SEMMIT nem tölt be. Becslés a későbbi használatra: a teljes mátrix uint8-ként a memóriában ugyanennyi (nincs dekódolás), a JSON-t egyszer kell feldolgozni induláskor.\n')
    w('## 7. Hiányzó adat, mérési megbízhatóság\n')
    w('- A `j3` a csípőt vízszintesen az origóba teszi: **a gyökér-pálya (haladási irány) nincs az adatban** → ezt a jellemzőt nem becsüljük (csak a `trav` összesítő szám van). A `com` ezért a támaszpont + csípő-magasság alapján közelít.')
    w('- A lábkontaktus magasság + vízszintes sebesség küszöbből jön (nem érzékelő); a megbízhatatlan mozdulatoknál kimarad (7 jellemzőből 6-tal számolunk, a súlyok újraosztódnak).')
    w('- A torzó-forgás a váll- és csípővonal vízszintes elfordulása; ha a mozgásrögzítés ezt zajosan adja, a `torso` pontszám is zajos – ezért csak 10% a súlya.')
    w('- Az ablak 200 ms a mozdulat saját tempójában (2–6 kép); a játék más tempóra igazít → a sebességek ütem-egységben vannak.')
    w('- A súlyok és skálák (`DEFAULTS`) KEZDŐÉRTÉKEK; a TV-s összehasonlítás és mérés alapján hangolandók (`--weights`).')
    w('- Az egyszerűsített változatok (`simpleOf`, junior / senior / kisgyerek) a játékban módosított pózokat adnak; a gráf a nyers mozgásrögzítésből számol → ezeken a szinteken a kompatibilitás közelítő.')
    w('- A jóváhagyott, tanult mozdulatok (movemeta.ok) később ugyanezzel a számítással adhatók hozzá: `load_moves` bővíthető egy `--extra moves.json` bemenettel (még nincs bekötve).\n')
    if base:
        w('## 8. Az A motor átmenetei (alapmérés a későbbi összehasonlításhoz)\n')
        w('A jelenlegi stabil motor (A) által épített koreográfiák (6 dalprofil × 2 véletlen mag szintenként) szomszédos mozdulatpárjai a gráf szerint. A vágatlan (nx) folytatások, a nem szomszédos párok és a gráfban nem szereplő mozdulatok (kisgyerek-készlet, profi vágatlan frázis-darabok `X…`, belépő / kilépő) külön vannak jelölve. Az egyszerűsített változatok (`…_a90g`, Junior/Senior/Haladó alaplépés-felépítés) a nyers mozdulat gráf-értékével közelítve szerepelnek.\n')
        w('| szint | koreó | átmenet | pontozott (ebből egyszerűsített) | láncolt (nx) | nem szomszédos | nincs a gráfban | átlag % | medián | p10 | <40% | <60% | ≥75% |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|')
        allv = []
        for key, r in base.items():
            v = np.array(r['vals'], float)
            allv += list(v)
            if len(v):
                w(f'| {key} | {r.get("n_choreos","?")} | {r["trans"]} | {r["scored"]} ({r["approx"]}) | {r["chain"]} | {r["gap"]} | {r["unscored"]} | {v.mean():.1f} | {np.median(v):.0f} | {pct(v,10):.0f} | {(v<40).mean()*100:.0f}% | {(v<60).mean()*100:.0f}% | {(v>=75).mean()*100:.0f}% |')
            else:
                w(f'| {key} | {r.get("n_choreos","?")} | {r["trans"]} | 0 | {r["chain"]} | {r["gap"]} | {r["unscored"]} | – | – | – | – | – | – |')
        if allv:
            av = np.array(allv)
            w(f'\nÖsszesen: {len(av)} pontozott átmenet, átlag {av.mean():.1f}%, medián {np.median(av):.0f}%, a gyenge (<40%) átmenetek aránya **{(av<40).mean()*100:.1f}%**, a gyenge+közepes (<60%) **{(av<60).mean()*100:.1f}%**.')
            w(f'Viszonyításul: a gráf VÉLETLEN párjainak átlaga {vals.mean():.1f}%, a gyenge (<40%) arány {(vals<40).mean()*100:.1f}%. Az A motor átmenetei tehát átlagosan jobbak a véletlennél (a stílus-, tempó- és családszűrés közvetve segít), de a jó (≥75%) átmenet gyakorlatilag nincs – itt van a javítható rész. Ez az érték a D motor későbbi összehasonlításának alapja (KÉT oszlop: átlag és <40% arány).')
    open(out_path, 'w').write('\n'.join(L) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--weights'); ap.add_argument('--topk', type=int, default=16)
    ap.add_argument('--baseline', default=os.path.join(ROOT, 'tests', 'motion_graph_a_baseline.json'))
    ap.add_argument('--out-dir', default=ROOT)
    a = ap.parse_args()
    cfg = json.loads(json.dumps(DEFAULTS))
    if a.weights:
        cfg['weights'].update(json.load(open(a.weights)))
    moves, src = load_moves()
    ids = [m['id'] for m in moves]
    V = build_variants(moves, cfg)
    S, F, CONF = compute_matrix(V, cfg)
    rows = topk_json(S, ids, a.topk)
    meta = dict(version=VERSION, variants='2*moveIndex+mirrored', unit='kompatibilitás 0-100; 255 = ismeretlen', topk=a.topk, weights=cfg['weights'],
                params={k: v for k, v in cfg.items() if k != 'weights'}, source=src.get('source', ''),
                sourceHash=hashlib.sha256(b''.join(m['P'].tobytes() for m in moves)).hexdigest()[:16])
    js = json.dumps(dict(meta=meta, ids=ids, chain={m['id']: m['nx'] for m in moves if m['nx']}, g=rows), separators=(',', ':'), ensure_ascii=False)
    jp = os.path.join(a.out_dir, 'data', 'motion_graph_v1.json'); bp = os.path.join(a.out_dir, 'data', 'motion_graph_v1.bin')
    open(jp, 'w').write(js)
    open(bp, 'wb').write(S.tobytes())
    base = a_engine_baseline(S, ids, a.baseline)
    sizes = {'motion_graph_v1.json': f'{len(js.encode())/1024:.1f} kB (top-{a.topk}, {len(moves)} mozdulat × 2 változat)',
             'motion_graph_v1.bin': f'{S.nbytes/1024:.1f} kB (teljes {S.shape[0]}×{S.shape[1]} uint8 mátrix)',
             'memória (betöltve)': f'≈ {(S.nbytes + len(js.encode()))/1024:.0f} kB (mátrix) + a JSON objektumai – a TV-n ez elhanyagolható a mozdulat-adathoz (j3) képest'}
    rp = os.path.join(a.out_dir, 'docs', 'motion_graph_report.md')
    report(moves, V, S, F, CONF, cfg, a.topk, rows, sizes, base, rp)
    print('kész:', jp, bp, rp)
    print('sha256(json)=', hashlib.sha256(js.encode()).hexdigest()[:16], ' sha256(bin)=', hashlib.sha256(S.tobytes()).hexdigest()[:16])


if __name__ == '__main__':
    main()
