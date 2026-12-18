"""INT-005 export: p_<jl>_*.json -> docs/measurements/anatomy_ts_2026-12-18.csv.gz + összefoglaló."""
import os, json, glob, gzip, csv, io, sys, statistics as st
OUTD = sys.argv[1]
F = ['id', 'path', 'frame', 'beat', 'jlim', 'torsoPitch', 'torsoRoll', 'torsoYaw', 'hipHeight', 'kneeL', 'kneeR',
     'elbowL', 'elbowR', 'armTwistL', 'armTwistR', 'armTwistUL', 'armTwistUR', 'footHeightL', 'footHeightR', 'footSpeedL', 'footSpeedR']
rows = []; data = {0: {}, 1: {}}
for jl in (0, 1):
    for f in sorted(glob.glob(os.path.join(os.environ.get('SRC', '/tmp/ints'), f'p_{jl}_*.json'))):
        d = json.load(open(f)); assert bool(d['jlimActive']) == bool(jl), f
        data[jl].update(d['out'])
ids = sorted(set(data[0]) & set(data[1]))
bad = [i for i in ids if any(data[j][i].get('err') for j in (0, 1))]
for jl in (0, 1):
    for i in ids:
        v = data[jl][i]
        if v.get('err'): continue
        for r in v['rows']:
            assert r['mv'] == i, (i, r['mv'])
            rows.append([i, v['path'], r['frame'], r['beat'], jl] + [r[k] for k in F[5:]])
buf = io.StringIO(); w = csv.writer(buf, lineterminator='\n'); w.writerow(F); w.writerows(rows)
with gzip.GzipFile(f'{OUTD}/anatomy_ts_2026-12-18.csv.gz', 'wb', mtime=0) as g: g.write(buf.getvalue().encode())
# összefoglaló lépésenként (ugyanazokkal a mérőszámokkal, a régi CSV-vel összevethető)
S = []
for i in ids:
    o = {'id': i}
    for jl in (0, 1):
        r = data[jl][i].get('rows') or []
        if not r: continue
        sfx = '_jlim' if jl else ''
        o['pitchMax' + sfx] = max(x['torsoPitch'] for x in r)
        o['pitchOver25Beats' + sfx] = round(sum(1 for x in r if x['torsoPitch'] > 25) * 8 / (len(r) - 1), 2)
        o['elbowMin' + sfx] = min(min(x['elbowL'], x['elbowR']) for x in r)
        o['twistAbsMax' + sfx] = max(max(abs(x['armTwistL']), abs(x['armTwistR'])) for x in r)
        o['hipMin' + sfx] = min(x['hipHeight'] for x in r)
    S.append(o)
json.dump(dict(n=len(ids), errors=bad, rows=len(rows), moves=S), open(f'{OUTD}/anatomy_ts_2026-12-18_summary.json', 'w'), ensure_ascii=False)
print('lépés', len(ids), 'sor', len(rows), 'hibás', bad[:5])
