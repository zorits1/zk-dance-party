"""Motion Graph – az A motor (a jelenlegi stabil) átmeneteinek mérési alapja (2026-12-16).
A valódi buildChoreo-val (KOREO='a', alapértelmezett) koreográfiákat épít (6 dalprofil × 2 mag × szint), és kimenti a mozdulatok sorrendjét:
  tests/motion_graph_a_baseline.json = {choreos: {<szint>: [[[mozdulat-id, tükrözött, jelző], …], …]}}
  jelző: 0 = közvetlen átmenet · 1 = vágatlan (nx) folytatás, nem átmenet · 2 = a két mozdulat nem szomszédos (szünet / szakasz-határ)
A pontozást a tools/build_motion_graph.py végzi (--baseline). A játék működését nem érinti (csak olvas).
Futtatás: python3 tests/browser/motion_graph_baseline.py"""
import asyncio, json, os, re, sys, threading, http.server, functools
from playwright.async_api import async_playwright

ROOT = os.path.abspath(os.path.dirname(__file__) + '/../..')
ENGINE = os.environ.get('KOREO', 'a')   # KOREO=d → a D motor koreográfiái (összehasonlításhoz)
OUT = os.path.join(ROOT, 'tests', 'motion_graph_a_baseline.json' if ENGINE == 'a' else f'motion_graph_{ENGINE}_eval.json')
SONGS = [('Pop', 118), ('Hip-hop / Rap', 96), ('Latin / Reggaeton', 100), ('House', 124), ('Disco / Funk', 110), ('R&B', 88)]
LEVELS = ['kid', 'junior', 'halado', 'senior', 'profi']
JS = r"""async ([songs,levels])=>{const out={};
  for(const lv of levels){out[lv]=[];
    for(let k=0;k<songs.length;k++){const[st,bpm]=songs[k];
      for(const seed of['a','b']){
        const ch=buildChoreo({vid:'qa'+seed+lv+k+'xxxx'.slice(0,8-lv.length),bpm,t0:1.2,duration:150,energy:2,level:lv,style:st,chz:null,map:null});
        const S=(ch&&ch.segs)||[],seq=[];
        for(let i=0;i<S.length;i++){const a=S[i];let flag=0;
          if(i>0){const p=S[i-1];if(Math.abs(p.start+p.m.len*p.bd-a.start)>.02)flag=2;else if(p.m.nx===a.m&&!!p.mir===!!a.mir)flag=1}
          seq.push([a.m.id,a.mir?1:0,flag])}
        out[lv].push(seq)}}}
  const tm=[];for(let k=0;k<6;k++){const t0=performance.now();buildChoreo({vid:'tm'+k+'xxxxxx',bpm:110,t0:1.2,duration:180,energy:2,level:'halado',style:'Pop',chz:null,map:null});tm.push(performance.now()-t0)}
  return {engine:(typeof KOREO!=='undefined'?KOREO:'?'),mg:(typeof MG!=='undefined'&&MG.ok),out,ms:tm}}"""

def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.server_address[1]

async def main():
    port = serve()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
        pg = await (await b.new_context(viewport={'width': 640, 'height': 360}, locale='hu-HU')).new_page()
        await pg.route(re.compile(r'^https://.*'), lambda r: r.fulfill(body='null', content_type='application/json') if 'firebasedatabase' in r.request.url else r.abort())
        await pg.add_init_script("localStorage.setItem('zk_stat_ok','0');" + (f"localStorage.setItem('zk_koreo2','{ENGINE}');" if ENGINE != 'a' else ''))
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        await pg.goto(f'http://127.0.0.1:{port}/index.html?modern=1&lang=hu')
        for _ in range(60):
            if await pg.evaluate("!!(window.__zkP3&&typeof PRO2!=='undefined'&&PRO2.length>20&&typeof PROROT!=='undefined'&&PROROT&&(typeof koreoD==='undefined'||!koreoD()||MG.ok))"): break   # Koreó D: a gráf is töltődjön be
            await pg.wait_for_timeout(500)
        r = await pg.evaluate(JS, [SONGS, LEVELS])
        await b.close()
    if r['engine'] != ENGINE:
        print('FIGYELEM: a motor', r['engine'], '≠ kért', ENGINE); sys.exit(1)
    ch = r['out']
    json.dump(dict(engine=r['engine'], songs=SONGS, choreos=ch), open(OUT, 'w'), separators=(',', ':'))
    print('motor:', r['engine'], 'gráf betöltve:', r['mg'], 'építési idő (ms, Haladó, 180 mp):', [round(x, 1) for x in r['ms']])
    print('mentve:', OUT, {k: len(v) for k, v in ch.items()}, 'JS-hibák:', errs[:3])

asyncio.run(main())
