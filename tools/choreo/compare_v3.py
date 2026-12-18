"""Paired synthetic draws with D's score bands. No game or TV simulation."""
import base64
import csv
import gzip
import json

import numpy as np

from tools.choreo import motion_graph_v3 as graph


def bands(matrix):
    weights = np.array([.1, .4, .75, 1, 1.15, 1.30])[np.digitize(matrix, [16, 30, 38, 49, 56])]
    weights[matrix == 255] = 1.
    np.fill_diagonal(weights, 0)
    return weights / weights.sum(axis=1, keepdims=True)


def sample(matrix, count=500, length=64):
    rng = np.random.default_rng(20261218)
    cumulative = bands(matrix).cumsum(axis=1)
    cumulative /= cumulative[:, -1:]
    paths = np.empty((count, length), dtype=int)
    paths[:, 0] = rng.integers(len(matrix), size=count)
    for i in range(1, length):
        paths[:, i] = (cumulative[paths[:, i-1]] < rng.random((count, 1))).sum(axis=1)
    return paths


def compare():
    obj = json.loads(graph.OUT.read_bytes())
    ids = obj['ids']
    quality = json.loads(graph.move_audit.OUTPUT.read_bytes())['moves']
    used = [i for i, key in enumerate(ids) if quality[key]['path'] == 'rot']
    lookup = {key: i for i, key in enumerate(ids)}
    ends = np.full((2, 2, len(ids), 3), np.nan)
    with gzip.open(graph.move_audit.CSV, 'rt') as stream:
        for r in csv.DictReader(stream):
            if r['frame'] in ('0', '191') and r['path'] == 'rot':
                ends[int(r['jlim']), int(r['frame'] == '191'), lookup[r['id']]] = [
                    float(r[k]) for k in ('torsoPitch', 'armTwistUL', 'armTwistUR')]
    n = len(ids)*2
    old = np.fromfile(graph.DATA/'motion_graph_v1.bin', dtype=np.uint8).reshape(n, n)[::2, ::2]
    new = np.frombuffer(base64.b64decode(obj['matrix']), dtype=np.uint8).reshape(n, n)[::2, ::2]
    for name, matrix in [('v2', old), ('v3', new)]:
        block = np.ix_(used, used)
        w = bands(matrix[block])
        print(name, 'exact v2', (w*old[block]).sum(axis=1).mean())
        for mode in ends:
            d = graph.distance(mode[1, used][:, None], mode[0, used][None, :])
            print('exact pitch, twist', (w*d[..., 0]).sum(axis=1).mean(),
                  (w*d[..., 1:].mean(axis=2)).sum(axis=1).mean())
        for pool in (np.array(used), np.arange(len(ids))):
            paths = pool[sample(matrix[np.ix_(pool, pool)])]
            a, b = paths[:, :-1], paths[:, 1:]
            repeat = np.logical_or.reduce([paths[:, 4:] == paths[:, 4-i:paths.shape[1]-i]
                                           for i in range(1, 5)]).mean()
            print(name, len(pool), 'unique, repeat%, v2 score',
                  np.mean([len(set(p)) for p in paths]), round(100*repeat, 3),
                  round(old[a, b].mean(), 3))
            for mode in ends:
                gap = graph.distance(mode[1, a], mode[0, b])
                print('pairs, pitch, twist, twist p90', np.isfinite(gap[..., 0]).sum(),
                      round(np.nanmean(gap[..., 0]), 3), round(np.nanmean(gap[..., 1:]), 3),
                      round(np.nanpercentile(gap[..., 1:], 90), 3))


if __name__ == '__main__':
    compare()
