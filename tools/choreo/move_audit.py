"""ASTRA-003. Offline screening only, no runtime permissions."""
import csv
import gzip
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CSV = ROOT / 'docs/measurements/anatomy_ts_2026-12-18.csv.gz'
OUTPUT = ROOT / 'data/choreo/move_quality_v1.json'
FIELDS = 'torsoPitch hipHeight kneeL kneeR elbowL elbowR armTwistUL armTwistUR'.split()


def longest(flags):
    """First longest run in frames, half-open. Frame 192 is the endpoint."""
    best = [0, 0]
    start = 0
    for i, flag in enumerate(flags):
        if not flag:
            start = i + 1
        elif i + 1 - start > best[1]:
            best = [start, i + 1 - start]
    return best


def twist(angle):
    # Distance from nearest neutral turn, continuous across 180 degrees.
    return abs(math.remainder(angle, 360))


def measure(rows):
    if set(rows) != set(range(193)):
        raise ValueError('incomplete frames')
    p = [rows[i] for i in range(192)]
    out = {}
    for angle in (25, 40, 55):
        out[f'lean{angle}'] = longest(x['torsoPitch'] > angle for x in p)
    for side in 'LR':
        out['twist'+side] = longest(twist(x['armTwistU'+side]) > 140 for x in p)
        for limit in (15, 30):
            out[f'elbow{limit}{side}'] = longest(x['elbow'+side] < -limit for x in p)
    out['drop'] = longest(x['torsoPitch'] > 25 and x['hipHeight'] < .8
                          and min(x['kneeL'], x['kneeR']) > 45 for x in p)
    start, size = out['drop']
    if size:
        end = start + size
        out['return'] = any(rows[i]['hipHeight'] >= .9 and rows[i]['torsoPitch'] <= 25
                            for i in range(end, min(193, end + 25)))
    return out


def classify(off, on, lean_limit):
    def severe(m):
        return m['drop'][1] >= 24 and not m['return'] and m['lean55'][1] >= 12

    if severe(off) and severe(on):
        return 'BAN_CANDIDATE', ['persistent_drop']
    repair, review = [], []
    for mode, m in [('off', off), ('on', on)]:
        def duration(key):
            return max(m[key+s][1] for s in 'LR')
        if duration('elbow30') >= 3:
            repair.append(mode + '_elbow30')
        elif duration('elbow15') >= 6:
            review.append(mode + '_elbow15')
        if duration('twist') >= 6:
            review.append(mode + '_twist')
        if m['drop'][1] >= 12 and not m['return']:
            review.append(mode + '_drop')
        if (m['lean25'][1] > lean_limit or m['lean40'][1] >= 12
                or m['lean55'][1] >= 3):
            review.append(mode + '_lean')
    status = 'REPAIR' if repair else 'REVIEW' if review else 'KEEP'
    return status, repair + review or ['below_duration_limits']


def build():
    source = hashlib.sha256(CSV.read_bytes())
    catalog = {}
    for name in ('pro', 'mixamo'):
        for item in json.loads((ROOT / f'data/{name}_moves.json').read_bytes())['moves']:
            key = item['id']
            if key in catalog:
                raise ValueError('duplicate id')
            catalog[key] = item['g']
    ids = json.loads((ROOT / 'data/motion_graph_v1.json').read_bytes())['ids']
    if len(set(ids)) != len(ids) or set(ids) != set(catalog):
        raise ValueError('graph mismatch')
    source.update(json.dumps(catalog, sort_keys=True).encode())
    frames = defaultdict(lambda: {0: {}, 1: {}})
    paths = {}
    with gzip.open(CSV, 'rt', encoding='utf8') as stream:
        for row in csv.DictReader(stream):
            key, mode, i = row['id'], int(row['jlim']), int(row['frame'])
            if (key not in catalog or mode not in (0, 1) or i in frames[key][mode]
                    or row['path'] not in ('rot', 'ik')
                    or paths.setdefault(key, row['path']) != row['path']
                    or not math.isclose(float(row['beat']), i / 24, abs_tol=.0001)):
                raise ValueError('bad timebase, path or id')
            point = {k: float(row[k]) for k in FIELDS}
            if not all(map(math.isfinite, point.values())):
                raise ValueError('invalid angle')
            frames[key][mode][i] = point

    stats = {}
    styles = defaultdict(list)
    for key, modes in frames.items():
        stats[key] = [measure(modes[m]) for m in (0, 1)]
        if paths[key] == 'rot':
            styles[catalog[key]].append(stats[key][0]['lean25'][1])
    limits = {g: min(72, max(48, sorted(v)[math.ceil(.9 * len(v))-1]))
              for g, v in styles.items()}
    moves = {}
    for key, style in sorted(catalog.items()):
        path = paths.get(key, 'missing')
        item = moves[key] = dict(style=style, path=path)
        if path != 'rot':
            item.update(status='REVIEW', reasons=[path])
            continue
        off, on = stats[key]
        status, reasons = classify(off, on, limits[style])
        item.update(status=status, reasons=reasons, off=off, on=on)
    meta = dict(schema='move_audit', version=1, generator='tools/choreo/move_audit.py',
                sourceHash=source.hexdigest(), created='2026-12-18', framesPerBeat=24,
                lean25Limits=limits, advisoryOnly=True)
    return json.dumps(dict(meta=meta, moves=moves), sort_keys=True, separators=(',', ':')) + '\n'


if __name__ == '__main__':
    data = build().encode()
    if len(data) > 1_000_000:
        raise ValueError('oversize')
    OUTPUT.write_bytes(data)
