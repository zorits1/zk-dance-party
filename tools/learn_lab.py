#!/usr/bin/env python3
"""Tanulás-labor (csak fejlesztéshez, a „Tanulás diagnosztika” munkafolyamat futtatja): szabad licencű Commons-táncvideókon lefuttatja a
követést, és a NYERS eredményt (33 pont / ember / képkocka, zene-ütem, pár kis állókép) elmenti – ebből az utófeldolgozás helyben finomítható."""
import json, os, subprocess, sys, urllib.parse, urllib.request
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import learn_worker as LW
UA = {'User-Agent': 'cutrug-lab/1.0 (github.com/zorits1/zk-dance-party)'}
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/lab'
os.makedirs(OUT, exist_ok=True)


def api(q):
    u = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(action='query', format='json', generator='search', gsrnamespace=6, gsrlimit=30,
        gsrsearch=q + ' filetype:video', prop='imageinfo', iiprop='url|size|mediatype|extmetadata'))
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30) as r: return json.load(r)


seen, cands = set(), []
for q in ['zumba', 'aerobic dance', 'hip hop dance', 'line dance', 'dance workout', 'shuffle dance', 'dance tutorial', 'dance choreography', 'salsa dance solo', 'k-pop dance cover']:
    try: d = api(q)
    except Exception as e: print('keresés hiba', q, e); continue
    for p in (d.get('query') or {}).get('pages', {}).values():
        ii = (p.get('imageinfo') or [{}])[0]; dur = ii.get('duration') or 0; t = p.get('title', '')
        if t in seen or not (30 <= dur <= 300) or ii.get('size', 0) > 150e6: continue
        seen.add(t); lic = ((ii.get('extmetadata') or {}).get('LicenseShortName') or {}).get('value', '')
        cands.append(dict(q=q, title=t, dur=dur, url=ii.get('url'), lic=lic))
print(len(cands), 'jelölt')
model = LW.get_model('/tmp'); meta = []
MAXV = int(os.environ.get('LAB_N', '8'))
for i, c in enumerate(cands[:MAXV]):
    try:
        raw = '/tmp/v.bin'; mp4 = '/tmp/v.mp4'
        subprocess.run(['curl', '-sSL', '-A', UA['User-Agent'], '-o', raw, c['url']], check=True)
        r0 = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-t', '150', '-i', raw, '-vf', "scale=-2:'min(480,ih)'", '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-c:a', 'aac', '-b:a', '128k', mp4])
        if r0.returncode: print('átkódolás hiba', c['title']); continue
        bpm, t0 = LW.music_grid(mp4)
        cs, cut, fps, W, H = LW.track_raw(mp4, model)
        L = len(cs); img = np.full((L, 4, 33, 3), np.nan, np.float16); wor = np.full((L, 4, 33, 3), np.nan, np.float16)
        for t, ps in enumerate(cs):
            for k, (xs, ws) in enumerate(ps[:4]): img[t, k] = xs; wor[t, k] = ws
        np.savez_compressed(os.path.join(OUT, f'v{i}.npz'), img=img, world=wor, cut=cut, fps=fps, W=W, H=H, bpm=bpm or 0, t0=-1 if t0 is None else t0)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', mp4, '-vf', 'fps=1/3,scale=320:-2', '-q:v', '6', os.path.join(OUT, f'v{i}_%03d.jpg')])
        c.update(i=i, L=L, fps=fps, W=W, H=H, bpm=bpm, t0=t0, cuts=int(cut.sum()), people=float(np.mean([len(p) for p in cs]))); meta.append(c)
        print('OK', i, c['title'], L, 'kép', bpm, flush=True)
    except Exception as e: print('HIBA', c.get('title'), e, flush=True)
json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w'), ensure_ascii=False, indent=1)
