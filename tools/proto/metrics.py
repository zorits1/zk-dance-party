import json, sys, base64, numpy as np
meas, lab = sys.argv[1], sys.argv[2]
M = json.load(open(meas)); D = json.load(open(lab))
JA = (np.frombuffer(base64.b64decode(D['jA']), '<i2').astype(float) / 100).reshape(-1, 17, 3)
LIM = [('bal felkar', 0, 1, 5, 7), ('bal alkar', 1, 2, 7, 9), ('jobb felkar', 3, 4, 6, 8), ('jobb alkar', 4, 5, 8, 10),
       ('bal comb', 6, 7, 11, 13), ('bal lábszár', 7, 8, 13, 15), ('jobb comb', 9, 10, 12, 14), ('jobb lábszár', 10, 11, 14, 16)]
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
res = {}
for m in ['A', 'B']:
    P = M['probes'][m]; n = len(P)
    pts = np.array([[q for q in p['pts']] for p in P], float)            # (n,12,3)
    src = JA[:n]
    err = {}
    for nm, a, b, sa, sb in LIM:
        u = unit(pts[:, b] - pts[:, a]); v = unit(src[:, sb] - src[:, sa])
        err[nm] = np.degrees(np.arccos(np.clip((u * v).sum(1), -1, 1)))
    arm_err = np.concatenate([err[k] for k in err if 'kar' in k]); leg_err = np.concatenate([err[k] for k in err if 'kar' not in k])
    sh = np.array([[p['shL'][0], p['shR'][0]] for p in P], float)
    shv = np.abs(np.diff(np.unwrap(np.radians(sh), axis=0), axis=0)) * 30 * 180 / np.pi   # °/s
    wr = np.array([[p['wrL'][1], p['wrR'][1]] for p in P], float)
    hands = np.array([[p['lh'], p['rh']] for p in P], float); head = np.array([p['head'] for p in P], float)
    acc = lambda X: np.linalg.norm(X[2:] - 2 * X[1:-1] + X[:-2], axis=-1) * 100 * 30 * 30 / 100   # m/s² (cm-ből)
    hj = acc(hands).reshape(-1); dj = acc(head)
    lf = np.array([p['lf'] for p in P], float); rf = np.array([p['rf'] for p in P], float)
    slides = []
    for F, O in ((lf, rf), (rf, lf)):
        base = np.percentile(F[:, 1], 2); c = (F[:, 1] < base + .03) & (F[:, 1] <= O[:, 1] + .01)
        v = np.linalg.norm(np.diff(F[:, [0, 2]], axis=0), axis=1) * 30 * 100        # cm/s
        slides.append(v[c[1:] & c[:-1]])
    sl = np.concatenate(slides)
    res[m] = dict(
        kar_irany_hiba_median=round(float(np.median(arm_err)), 1), kar_irany_hiba_p95=round(float(np.percentile(arm_err, 95)), 1),
        lab_irany_hiba_median=round(float(np.median(leg_err)), 1), lab_irany_hiba_p95=round(float(np.percentile(leg_err, 95)), 1),
        felkar_csavar_abs_median=round(float(np.median(np.abs(sh))), 1), felkar_csavar_p95=round(float(np.percentile(np.abs(sh), 95)), 1),
        felkar_csavar_seb_p95=round(float(np.percentile(shv, 95)), 0), felkar_csavar_ugras_db=int((shv > 600).sum()),
        csuklo_hajlas_median=round(float(np.median(wr)), 1), csuklo_hajlas_p95=round(float(np.percentile(wr, 95)), 1),
        kez_gyorsulas_median=round(float(np.median(hj)), 1), kez_gyorsulas_p99=round(float(np.percentile(hj, 99)), 1),
        fej_gyorsulas_median=round(float(np.median(dj)), 2), fej_gyorsulas_p99=round(float(np.percentile(dj, 99)), 1),
        lab_csuszas_cm_s_median=round(float(np.median(sl)), 1), lab_csuszas_cm_s_p95=round(float(np.percentile(sl, 95)), 1), kontakt_kepek=int(len(sl)))
json.dump(res, open(meas.replace('.json', '_metrics.json'), 'w'), ensure_ascii=False, indent=1)
keys = list(res['A'].keys())
print(f"{'mérőszám':32s} {'MA (A)':>10s} {'PRÓBA (B)':>10s}")
for k in keys: print(f"{k:32s} {res['A'][k]:>10} {res['B'][k]:>10}")
