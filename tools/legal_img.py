#!/usr/bin/env python3
"""A legal.html-ben kereshetetlen (kép formájú) adatok legyártása: e-mail-cím, üzemeltető, licenc-lista.
A botok (e-mail-gyűjtők) így nem találják meg szövegként. Futtatás: python3 tools/legal_img.py  (Playwright + Inter betűtípus kell)
Kimenet: legal-img/*.png (3x felbontás, átlátszó háttér). A méretet a legal.html width/height attribútumai adják (px = pixel/3)."""
import asyncio,os,sys
from playwright.async_api import async_playwright
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','legal-img')
CSS="*{margin:0;padding:0;box-sizing:border-box}body{background:transparent;font:16px/1.55 Inter,system-ui,sans-serif;color:#e9e7f2;display:inline-block;padding:2px}b{color:#fff}.c{color:#22D3EE}.m{color:#a9a6b8}"
LINKC='<span style="color:#22D3EE">%s</span>'
ITEMS={
 'mail':('<span class="c">'+'info'+'@'+'cutrug.com</span>',0),
 'team':('Cut The Rug Team',0),
 'cred-hu-1':('<b>Táncmozdulatok:</b> AIST++ Dance Motion Dataset – Google LLC, <span class="c">CC BY 4.0</span> (Li et al., „AI Choreographer”, ICCV 2021); EDGE (Stanford) feldolgozás; Adobe Mixamo animációk (Adobe feltételei szerint).',470),
 'cred-hu-2':('<b>3D figurák:</b> Microsoft Rocketbox Avatar Library (MIT); 100Avatars – Polygonal Mind (CC0); VALID avatarok.',470),
 'cred-hu-3':('<b>Programkönyvtárak:</b> three.js (MIT), @pixiv/three-vrm (MIT), MediaPipe (Apache 2.0), PeerJS (MIT), qrcode.js (MIT).',470),
 'cred-hu-4':('<b>Zenei adatok:</b> Apple iTunes Search API, Deezer API, MusicBrainz (CC0 adatok).',470),
 'cred-hu-5':('<b>Bemutató zene:</b> „Cut The Rug” intro – a Cut The Rug Team saját zenéje.',470),
 'cred-en-1':('<b>Dance motion:</b> AIST++ Dance Motion Dataset – Google LLC, <span class="c">CC BY 4.0</span> (Li et al., “AI Choreographer”, ICCV 2021); EDGE (Stanford) processing; Adobe Mixamo animations (under Adobe’s terms).',470),
 'cred-en-2':('<b>3D figures:</b> Microsoft Rocketbox Avatar Library (MIT); 100Avatars – Polygonal Mind (CC0); VALID avatars.',470),
 'cred-en-3':('<b>Libraries:</b> three.js (MIT), @pixiv/three-vrm (MIT), MediaPipe (Apache 2.0), PeerJS (MIT), qrcode.js (MIT).',470),
 'cred-en-4':('<b>Music data:</b> Apple iTunes Search API, Deezer API, MusicBrainz (CC0 data).',470),
 'cred-en-5':('<b>Intro music:</b> “Cut The Rug” intro – original music by the Cut The Rug Team.',470),
}
async def main():
    os.makedirs(OUT,exist_ok=True)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox'])
        pg=await (await b.new_context(device_scale_factor=3,viewport={'width':900,'height':300})).new_page()
        for k,(h,w) in ITEMS.items():
            await pg.set_content('<style>'+CSS+'</style><body'+(f' style="width:{w}px;display:inline-block"' if w else '')+'>'+h+'</body>')
            el=await pg.query_selector('body');bb=await el.bounding_box()
            await pg.screenshot(path=f'{OUT}/{k}.png',omit_background=True,clip={'x':0,'y':0,'width':bb['width'],'height':bb['height']})
            print(k,round(bb['width']),round(bb['height']))
        await b.close()
asyncio.run(main())
