#!/usr/bin/env python3
"""Diagnosztika: a felhőből tanult (v…) lépések és a tanítási sor kimentése elemzéshez (a „Tanulás diagnosztika” munkafolyamat a diag-out ágra teszi)."""
import json, os, sys, urllib.request
FB = 'https://zk-dance-party-default-rtdb.europe-west1.firebasedatabase.app'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/lab'
os.makedirs(OUT, exist_ok=True)
def get(p, q=''):
    with urllib.request.urlopen(f'{FB}/{p}.json{q}', timeout=120) as r: return json.loads(r.read() or b'null')
res = {}
for k, q in [('mocap_idx', ''), ('moves', ''), ('movemeta', ''), ('moveban', ''), ('learnmix', ''), ('mocap', '?shallow=true')]:
    try: res[k] = get(k, q)
    except Exception as e: res[k] = {'_err': str(e)}
    print(k, len(res[k] or {}) if isinstance(res[k], dict) else res[k])
json.dump(res, open(os.path.join(OUT, 'firebase.json'), 'w'), ensure_ascii=False)

# (labor-futás újraindítása)
