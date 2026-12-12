#!/usr/bin/env python3
"""Koreográfia-videó a játék saját 3D-útjával (2026-12-12): a szerkesztő-előnézet (?edprev) lapot nyitja meg, és képkockánként
ugyanazzal a függvénylánccal rajzolja a táncost, mint a TV (pos3dRaw → smoothPose, rot3dRaw, V3D.draw) – a __zk.gstep horgon át,
determinisztikus idővel. Célja: Zori a telefonján nézze meg a mozgást (régi / új motor A/B), ne gépi mérőszám döntsön.

Használat:
  python3 tools/render_choreo.py --out /tmp/koreo.mp4 [--sec 25] [--fps 30] [--level halado] [--qa 'zk_qa=1...']
A three.js és a three-vrm a CDN helyett helyi npm-csomagból jön (CDN_DIR, alap: /tmp/cdn/node_modules)."""
import argparse, asyncio, functools, http.server, os, re, shutil, subprocess, threading
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CDN = os.environ.get('CDN_DIR', '/tmp/cdn/node_modules')
CLIPS = [('Pop', 118), ('Hip-hop / Rap', 96), ('House', 124), ('Latin / Reggaeton', 100), ('Disco / Funk', 110), ('R&B', 88)]
LVN = {'kid': 'Kisgyerek', 'junior': 'Junior', 'halado': 'Haladó', 'senior': 'Senior', 'profi': 'Profi', 'torna': 'Torna'}


def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.server_address[1]


async def route(r):
    u = r.request.url
    m = re.match(r'https://cdn\.jsdelivr\.net/npm/((?:@[^/]+/)?[^@/]+)@[^/]+/(.*)$', u)
    if m and os.path.exists(os.path.join(CDN, m.group(1), m.group(2))):
        return await r.fulfill(path=os.path.join(CDN, m.group(1), m.group(2)), content_type='application/javascript')
    if 'firebasedatabase' in u:
        return await r.fulfill(body='null', content_type='application/json')
    await r.abort()


async def main(a):
    port = serve()
    tmp = a.out + '.frames'
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    clips = [CLIPS[a.only]] if a.only is not None else CLIPS[:a.clips]
    num0 = a.only if a.only is not None else 0
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'),
                                    args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': a.w, 'height': a.h}, device_scale_factor=1)).new_page()
        await pg.route(re.compile(r'^https://.*'), route)
        await pg.add_init_script("localStorage.setItem('zk_stat_ok','0');" + (a.qa or ''))
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto(f'http://127.0.0.1:{port}/index.html?edprev&modern=1&lang=hu')
        await pg.wait_for_function("window.__zk&&__zk.v3d&&__zk.v3d().ready&&__zk.v3d().ready()", timeout=120000)
        n = 0
        for ci, (st, bpm) in enumerate(clips):
            vid = f'rnd{ci}{a.level[:3]}xx'
            await pg.evaluate("()=>{window.__prevCh=__zk.chor();__zk.ghold(false)}")
            await pg.evaluate("c=>window.postMessage(Object.assign({zkEd:'cfg'},c),location.origin)",
                              {'vid': vid, 'bpm': bpm, 't0': 1.2, 'dur': max(60, a.sec + 20), 'energy': 2, 'style': st, 'level': a.level, 'seq': []})
            await pg.wait_for_function(f"__zk.chor()&&__zk.chor()!==window.__prevCh&&__zk.chor().bpm==={bpm}", timeout=60000)
            t0 = await pg.evaluate("__zk.chor().segs[0].start")
            base = await pg.evaluate("performance.now()+60000")   # a simítás órája csak előre haladhat
            for f in range(int(a.sec * a.fps)):
                t = t0 + f / a.fps
                await pg.evaluate("([t,ms])=>__zk.gstep(t,ms,true,true)", [t, base + (t - t0) * 1000])
                await pg.screenshot(path=f'{tmp}/{n:06d}.jpg', type='jpeg', quality=82)
                n += 1
            print(f'{ci + 1}/{len(clips)} {st} {bpm} BPM kész ({n} kép)', flush=True)
        await b.close()
    # feliratok: klip neve + eltelt idő a klipen belül (Zori így tud időpontot mondani)
    fpc = int(a.sec * a.fps)
    font = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    dt = []
    fs = max(16, round(a.h * .055))
    for ci, (st, bpm) in enumerate(clips):
        s0, s1 = ci * a.sec, (ci + 1) * a.sec
        title = f'{num0 + ci + 1}. {a.label}{st} {bpm} BPM - {LVN.get(a.level, a.level)}'.replace(':', '\\:')
        dt.append(f"drawtext=fontfile={font}:text='{title}':x=16:y=14:fontsize={fs}:fontcolor=white:box=1:boxcolor=black@0.45:boxborderw=8:enable='between(t,{s0},{s1})'")
        dt.append(f"drawtext=fontfile={font}:text='%{{eif\\:t-{s0}\\:d}} mp':x=w-tw-16:y=h-th-16:fontsize={fs}:fontcolor=#ffd23f:box=1:boxcolor=black@0.45:boxborderw=8:enable='between(t,{s0},{s1})'")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(a.fps), '-i', f'{tmp}/%06d.jpg', '-vf', ','.join(dt),
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print('kész:', a.out, 'JS-hibák:', errs[:3])


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='/tmp/koreo.mp4'); ap.add_argument('--sec', type=float, default=25); ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--level', default='halado'); ap.add_argument('--clips', type=int, default=6); ap.add_argument('--w', type=int, default=960); ap.add_argument('--h', type=int, default=540)
    ap.add_argument('--qa', default=''); ap.add_argument('--only', type=int, default=None); ap.add_argument('--label', default='')
    asyncio.run(main(ap.parse_args()))
