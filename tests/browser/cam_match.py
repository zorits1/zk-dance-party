"""„Táncos a kamerámból” – a TV a kamerán látott játékoshoz választ fő táncost (2026-12-10).
Felnőtt férfi (a profilban tévesen „Fiú” van) → felnőtt férfi figura, a ruhája színeivel; kopasz fej → nem lesz bőrszínű haj;
kamera nélkül is működő magabiztos nembecslés (cs); a kézi bőrtónus akkor is számít, ha az arcfotós külső ki van kapcsolva.
Futtatás: python3 tests/browser/cam_match.py"""
import asyncio, json, os, re, sys
from playwright.async_api import async_playwright

ROOT = os.path.abspath(os.path.dirname(__file__) + '/../..')
BASE = 'file://' + ROOT + '/index.html?modern=1'
NM = '/tmp/t3/node_modules/'


async def cdn(route):
    u = route.request.url
    m = re.match(r'https://cdn\.jsdelivr\.net/npm/(three|@pixiv/three-vrm)@[^/]+/(.*)', u)
    if m and os.path.exists(NM + m.group(1) + '/' + m.group(2)):
        return await route.fulfill(path=NM + m.group(1) + '/' + m.group(2), headers={'content-type': 'text/javascript', 'access-control-allow-origin': '*'})
    if 'qrcode' in u and os.path.exists('/tmp/qrcode.min.js'):
        return await route.fulfill(path='/tmp/qrcode.min.js', headers={'content-type': 'text/javascript'})
    return await route.abort()


async def main():
    ok = True

    def check(name, cond):
        nonlocal ok
        print(('✔ ' if cond else '✘ ') + name)
        ok = ok and bool(cond)

    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files'])
        ctx = await b.new_context(viewport={'width': 1280, 'height': 720}, locale='hu-HU')
        await ctx.route(re.compile(r'^https://.*'), cdn)
        tv = await ctx.new_page()
        errs = []
        tv.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await tv.goto(BASE)
        await tv.wait_for_timeout(2500)
        await tv.evaluate("document.getElementById('b-enter')&&document.getElementById('b-enter').click();__zk.fakePhone()")
        await tv.evaluate("__zk.data({t:'hello',caps:{cam:true,mic:true,ps:1}})")
        await tv.evaluate("__zk.fakeReady('Teszt dal','pop',120)")
        for _ in range(40):
            if await tv.evaluate("!!(__zk.v3d().list&&__zk.v3d().list.length&&__zk.v3d().T)"): break
            await tv.wait_for_timeout(500)
        check('a figuralista betöltve', await tv.evaluate("__zk.v3d().list.length>10"))

        lead = "(()=>{const V=__zk.v3d(),t=V.pickTeam(7,'real')[0];return{name:t.a.name,sex:t.a.sex,age:t.a.age,valid:!!t.a.valid,tint:t.tint||null}})()"
        # a telefon üzenetei: „Ki táncol?” (felnőtt férfi – a profil-hibát a telefon már kijavította), testarány, ruhaszín, kopasz fej
        await tv.evaluate("__zk.data({t:'cmd',c:'camlook'})")
        await tv.evaluate("__zk.data({t:'who',ps:[{sex:'m',age:'adult',a:34,man:1}]})")
        await tv.evaluate("__zk.data({t:'body',id:0,b:{ua:.5,fa:.45,th:.7,sn:.7,sh:.32,hp:.2},col:{top:'#1f4fbf',bot:'#3a3a3a',skin:'#c28a6c',hair:'#c48c6e'}})")
        await tv.wait_for_timeout(600)
        L = await tv.evaluate(lead)
        check('felnőtt férfi a fő táncos: ' + json.dumps(L), L['sex'] == 'm' and L['age'] != 'child')
        top = (L.get('tint') or {}).get('top', '')
        check('a ruhája kék (a kamerán látott felső): ' + top, top and int(top[5:7], 16) > int(top[1:3], 16) + 40)
        check('kopasz fej: nincs bőrszínű haj-átszínezés', 'hair' not in (L.get('tint') or {}))
        # nő, magabiztos kamerabecsléssel (profil nélkül) → női figura
        await tv.evaluate("__zk.data({t:'who',ps:[{sex:'f',age:'adult',a:27,cs:1}]})")
        L2 = await tv.evaluate(lead)
        check('magabiztos kamerabecslés (nő) számít profil nélkül is: ' + L2['name'], L2['sex'] == 'f')
        # bizonytalan becslés (cs nélkül) nem dönt
        await tv.evaluate("__zk.data({t:'who',ps:[{sex:'',age:'adult',a:30}]})")
        await tv.evaluate("__zk.data({t:'body',id:0,b:{ua:.5,fa:.45,th:.7,sn:.7,sh:.34,hp:.2},col:{top:'#1f4fbf',bot:'#3a3a3a'}})")
        L3 = await tv.evaluate(lead)
        check('bizonytalan arcbecslésnél a testarány dönt (széles váll → férfi): ' + L3['name'], L3['sex'] == 'm')
        # kézi bőrtónus akkor is számít, ha az arcfotós külső ki van kapcsolva
        await tv.evaluate("__zk.data({t:'who',ps:[{sex:'f',age:'adult',a:25,man:1}]})")
        await tv.evaluate("__zk.data({t:'look',id:0,look:{skin:'#5a3020'}})")
        L4 = await tv.evaluate("(()=>{const V=__zk.v3d(),t=V.pickTeam(7,'real')[0];return{name:t.a.name,skin:t.a.skin}})()")
        check('kézi sötét bőrtónus → sötét bőrű figura: ' + json.dumps(L4), L4['skin'] and int(L4['skin'][1:3], 16) < 0x80)
        check('nincs JS-hiba ' + str(errs[:3]), not errs)
        await b.close()
    print('MINDEN RENDBEN' if ok else 'HIBA')
    sys.exit(0 if ok else 1)


asyncio.run(main())
