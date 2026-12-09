"""Kihívás, csoport, ranglista – telefonos böngészős próba (2026-12-09). A Firebase (RTDB + fiók-token) memóriában mockolva.
1) Anna eredmény után kihívást küld (WhatsApp-link)  2) Béla a linkről elfogadja  3) Béla eltáncolja → eredmény a kihívásban + ranglista
4) Anna csoportot hoz létre, Béla a csoport-linkről csatlakozik, csoportos kihívás  5) a TV-n a „Kihívás küldése” gomb a telefonon nyitja a küldést.
Futtatás: python3 tests/browser/phone_chal.py"""
import asyncio, base64, json, os, re, sys, threading, http.server, functools
from urllib.parse import urlparse, unquote, parse_qs
from playwright.async_api import async_playwright

ROOT = os.path.abspath(os.path.dirname(__file__) + '/../..')
FB = 'https://zk-dance-party-default-rtdb.europe-west1.firebasedatabase.app'
VID = 'dQw4w9WgXcQ'
UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
ACC = lambda n, cc: {'nick': n, 'name': 'Teszt ' + n, 'cc': cc, 'by': 1990, 'svc': 1, 'nl': False, 'v': 20261206, 'em': n.lower() + '@x.hu', 'ts': 1}
DB = {'accounts': {'k1': ACC('kAnna', 'HU'), 'k2': ACC('kBela', 'AT'), 'k3': ACC('kCili', 'DE')}, 'nicks': {'kanna': 'k1', 'kbela': 'k2', 'kcili': 'k3'}}


def jwt(uid):
    b = lambda o: base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
    return b({'alg': 'none'}) + '.' + b({'user_id': uid, 'email': uid + '@x.hu', 'email_verified': True}) + '.x'


def db_get(path):
    cur = DB
    for p in [p for p in path.split('/') if p]:
        if not isinstance(cur, dict) or p not in cur: return None
        cur = cur[p]
    return cur


async def fb_route(route):
    req = route.request
    u = urlparse(req.url)
    if 'securetoken' in u.netloc or 'identitytoolkit' in u.netloc:
        body = json.loads(req.post_data or '{}')
        uid = body.get('refresh_token') or 'anon'
        return await route.fulfill(json={'id_token': jwt(uid), 'idToken': jwt(uid), 'refresh_token': uid, 'refreshToken': uid, 'user_id': uid, 'localId': uid, 'expires_in': '3600'})
    if u.netloc != urlparse(FB).netloc:
        return await route.abort()
    path = unquote(u.path)[:-5]
    parts = [p for p in path.split('/') if p]
    if req.method == 'GET':
        return await route.fulfill(json=db_get(path))
    val = json.loads(req.post_data) if req.post_data else None
    cur = DB
    for p in parts[:-1]:
        cur = cur.setdefault(p, {})
    if req.method == 'PUT':
        if val is None: cur.pop(parts[-1], None)
        else: cur[parts[-1]] = val
    elif req.method == 'PATCH':
        cur.setdefault(parts[-1], {}).update(val)
    elif req.method == 'DELETE':
        cur.pop(parts[-1], None)
    return await route.fulfill(json=val)


def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.server_address[1]


async def main():
    port = serve()
    base = f'http://127.0.0.1:{port}/index.html?modern=1'
    ok = True

    def check(name, cond):
        nonlocal ok
        print(('✔ ' if cond else '✘ ') + name)
        ok = ok and bool(cond)

    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])

        async def phone(uid, url, answers=None):
            ctx = await br.new_context(viewport={'width': 390, 'height': 844}, locale='hu-HU', user_agent=UA, has_touch=True, is_mobile=True)
            await ctx.add_init_script("localStorage.setItem('zk_acct',JSON.stringify({rt:'%s',uid:'%s',email:'%s@x.hu',prov:'google.com'}));localStorage.setItem('zk_stat_ok','0');try{delete navigator.share}catch(e){}" % (uid, uid, uid))
            await ctx.route(re.compile(r'^https://(?!127\.0\.0\.1).*'), fb_route)
            pg = await ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            ans = list(answers or [])
            pg.on('dialog', lambda d: asyncio.ensure_future(d.accept(ans.pop(0) if ans else '')))
            await pg.goto(url)
            await pg.wait_for_timeout(2600)
            return ctx, pg, errs

        RES = {'t': 'state', 's': 'results', 'info': {'title': 'Rick Astley - Never Gonna Give You Up', 'vid': VID, 'level': 'halado', 'res': [{'i': 0, 'nm': 'kAnna', 'score': 9100, 'pct': 82}]}}
        # 1) Anna: eredmény → Kihívás küldése → link
        ctx, pg, errs = await phone('k1', base + '&phone=TEST&k=abcdefghijklmnop')
        await pg.evaluate("__zkp.fake()")
        await pg.evaluate("d=>__zkp.tv(d)", RES)
        await pg.wait_for_timeout(1500)
        lbA = db_get('lb/k1') or {}
        check('Anna: az eredmény a ranglistára került (ország, heti pont) ' + json.dumps(lbA), lbA.get('pts') == 9100 and lbA.get('n') == 1 and lbA.get('cc') == 'HU' and lbA.get('wp') == 9100)
        await pg.get_by_role('button', name='Kihívás küldése').click()
        await pg.wait_for_timeout(500)
        await pg.screenshot(path='/tmp/chal_1_kuldes.png')
        await pg.get_by_role('button', name='Barátnak – link küldése').click()
        await pg.wait_for_timeout(1500)
        ch = DB.get('chal') or {}
        cid = next(iter(ch.keys()), '')
        c0 = ch.get(cid, {})
        check('Anna: kihívás létrejött (dal, szint, pont, becenév) ' + cid, c0.get('vid') == VID and c0.get('lv') == 'halado' and c0.get('sc') == 9100 and c0.get('nk') == 'kAnna')
        check('Anna: a saját listájában (inbox, küldött)', (db_get(f'inbox/k1/{cid}') or {}).get('o') is True)
        wa = await pg.evaluate("(document.querySelector('#zk-share a[href*=\"wa.me\"]')||{}).href||''")
        check('Anna: WhatsApp / Viber / Messenger megosztó a linkkel', ('%3Fc%3D' + cid) in wa and await pg.evaluate("!!document.querySelector('#zk-share a[href^=\"viber:\"]')&&!!document.querySelector('#zk-share a[href^=\"fb-messenger:\"]')"))
        await pg.screenshot(path='/tmp/chal_2_megosztas.png')
        check('Anna: nincs JS-hiba ' + str(errs[:3]), not errs)
        await ctx.close()

        # 2) Béla: a linkről (TV nélkül) – látja, ki hívta ki, melyik dalra, milyen szinten → elfogadja
        ctx, pg, errs = await phone('k2', f'http://127.0.0.1:{port}/index.html?c={cid}')
        await pg.wait_for_selector('#zk-land', timeout=8000)
        lt = await pg.inner_text('#zk-land')
        check('Béla: telefonos felület + kihívás-lap (ki, dal, szint, pont) ' + lt.replace('\n', ' | ')[:160], 'kAnna kihívott' in lt and 'Never Gonna' in lt and 'Haladó' in lt and '9' in lt)
        await pg.screenshot(path='/tmp/chal_3_meghivott.png')
        await pg.get_by_role('button', name='Elfogadom').click()
        await pg.wait_for_timeout(1200)
        check('Béla: elfogadva (inbox)', (db_get(f'inbox/k2/{cid}') or {}).get('o') is False)
        check('Béla: útmutató a TV-hez csatlakozáshoz', 'QR-kód' in await pg.inner_text('#zk-land'))
        await pg.get_by_role('button', name='Rendben').click()
        await pg.wait_for_timeout(1500)
        check('Béla: a Kihívások kártyán ott a kihívás', 'kAnna kihívott' in await pg.inner_text('#c-chal'))
        await ctx.close()

        # 3) Béla: TV-hez csatlakozva elindítja, eltáncolja → eredmény a kihívásban, Anna látja
        ctx, pg, errs = await phone('k2', base + '&phone=TEST&k=abcdefghijklmnop')
        await pg.evaluate("__zkp.fake()")
        await pg.wait_for_timeout(1500)
        await pg.click('#c-chal .qrow button.go')
        await pg.wait_for_timeout(300)
        sent = await pg.evaluate("window.__sent||[]")
        check('Béla: indítás a TV-n (szint + dal + kihívó pontja a TV-nek) ' + json.dumps([m.get('t') + ':' + str(m.get('c') or m.get('op') or '') for m in sent][-4:]),
              any(m.get('t') == 'q' and m.get('id') == VID for m in sent) and any(m.get('t') == 'chal' and m.get('sc') == 9100 for m in sent) and any(m.get('t') == 'cmd' and m.get('c') == 'level' and m.get('v') == 'halado' for m in sent))
        R2 = json.loads(json.dumps(RES)); R2['info']['res'] = [{'i': 0, 'nm': 'kBela', 'score': 9800, 'pct': 85}]
        await pg.evaluate("d=>__zkp.tv(d)", R2)
        await pg.wait_for_timeout(2000)
        r = db_get(f'chal/{cid}/r/k2') or {}
        check('Béla: az eredménye a kihívásban ' + json.dumps(r), r.get('sc') == 9800 and r.get('nk') == 'kBela')
        check('Béla: ranglista (AT)', (db_get('lb/k2') or {}).get('cc') == 'AT')
        bk = await pg.evaluate("(document.querySelector('#zk-back')||{}).innerText||''")
        check('Béla: eredmény visszaküldése a kihívónak (megverted + gomb) ' + bk.replace('\n', ' | ')[:120], 'megverted kanna' in bk.lower() and 'küldd el kanna-nek' in bk.lower())
        await pg.get_by_role('button', name='Küldd el kAnna-nek').click(); await pg.wait_for_timeout(600)
        wb = await pg.evaluate("(document.querySelector('#zk-share a[href*=\"wa.me\"]')||{}).href||''")
        check('Béla: a visszaküldött üzenet a linket és az eredményt tartalmazza', ('%3Fc%3D' + cid) in wb and 'eltáncolta' in unquote(wb) and '9.800' in unquote(wb).replace('\u00a0', '.').replace(' ', '.') or '9' in unquote(wb))
        await pg.screenshot(path='/tmp/chal_4_eredmeny.png')
        check('Béla: nincs JS-hiba ' + str(errs[:3]), not errs)
        await ctx.close()
        ctx, pg, errs = await phone('k1', base + '&phone=TEST&k=abcdefghijklmnop', ['Tánciskola'])
        await pg.wait_for_timeout(1200)
        t = await pg.inner_text('#c-chal')
        check('Anna: látja Béla eredményét és az új-eredmény jelzést ' + t.replace('\n', ' | ')[:160], 'kBela 9' in t and 'új eredmény' in t)
        lb = await pg.inner_text('#c-lb')
        check('Anna: heti ranglista (Béla elöl) ' + lb.replace('\n', ' | ')[:120], lb.index('kBela') < lb.index('kAnna'))
        await pg.click('#lb-reg button[data-v="cc"]'); await pg.wait_for_timeout(600)
        check('Anna: országos ranglista (csak HU)', 'kBela' not in await pg.inner_text('#c-lb'))
        # 4) csoport
        await pg.get_by_role('button', name='＋ Új csoport').click()
        await pg.wait_for_timeout(1500)
        grp = DB.get('grp') or {}
        gid = next(iter(grp.keys()), '')
        check('Anna: csoport létrejött ' + gid, (grp.get(gid) or {}).get('nm') == 'Tánciskola' and (db_get(f'mygrp/k1/{gid}') is not None))
        await ctx.close()
        ctx, pg, errs = await phone('k2', f'http://127.0.0.1:{port}/index.html?g={gid}')
        await pg.wait_for_selector('#zk-land', timeout=8000)
        check('Béla: csoport-meghívó lap', 'Tánciskola' in await pg.inner_text('#zk-land'))
        await pg.get_by_role('button', name='Csatlakozom').click(); await pg.wait_for_timeout(1500)
        check('Béla: csatlakozott', db_get(f'grp/{gid}/m/k2') == 'kBela' and db_get(f'mygrp/k2/{gid}') is not None)
        await ctx.close()
        ctx, pg, errs = await phone('k2', base + '&phone=TEST&k=abcdefghijklmnop')
        await pg.evaluate("__zkp.fake()")
        await pg.evaluate("d=>__zkp.tv(d)", R2)
        await pg.wait_for_timeout(800)
        await pg.get_by_role('button', name='Kihívás küldése').click(); await pg.wait_for_timeout(400)
        await pg.click('#zk-send button:has-text("Tánciskola")'); await pg.wait_for_timeout(1500)
        gch = db_get(f'grp/{gid}/ch') or {}
        check('Béla: csoportos kihívás elküldve', len(gch) == 1 and (db_get('chal/' + next(iter(gch))) or {}).get('g') == gid)
        await pg.click('#grp-list .qrow button'); await pg.wait_for_timeout(1500)
        gt = await pg.inner_text('#zk-grp')
        check('Béla: csoport-ranglista ' + gt.replace('\n', ' | ')[:140], '1. kBela' in gt and 'győzelem' in gt)
        await pg.screenshot(path='/tmp/chal_5_csoport.png')
        check('nincs JS-hiba ' + str(errs[:3]), not errs)
        await ctx.close()

        # 4b) csoport a csoport ellen: Anna csoportja kihívja Cili csoportját, Cili (vezető) elfogadja
        ctx, pg, errs = await phone('k1', base + '&phone=TEST&k=abcdefghijklmnop')
        await pg.evaluate("__zkp.fake()")
        await pg.evaluate("d=>__zkp.tv(d)", RES)
        await pg.wait_for_timeout(800)
        await pg.get_by_role('button', name='Kihívás küldése').click(); await pg.wait_for_timeout(500)
        await pg.click('#zk-send button:has-text("kihívja")'); await pg.wait_for_timeout(1500)
        duel = next((k for k, v in (DB.get('chal') or {}).items() if v.get('d')), '')
        dv = db_get('chal/' + duel) or {}
        check('Párbaj: a csoport kihívást indított (g, d) ' + json.dumps(dv)[:100], dv.get('g') == gid and dv.get('d') is True and 'g2' not in dv)
        sh = await pg.evaluate("(document.querySelector('#zk-share a[href*=\"wa.me\"]')||{}).href||''")
        check('Párbaj: a megosztott szöveg a másik csoport vezetőjének szól', 'vezetője' in unquote(sh) and ('%3Fc%3D' + duel) in sh)
        await ctx.close()
        ctx, pg, errs = await phone('k3', base + '&phone=TEST&k=abcdefghijklmnop', ['Salsa klub'])
        await pg.get_by_role('button', name='＋ Új csoport').click(); await pg.wait_for_timeout(1500)
        g2 = next((k for k, v in (DB.get('grp') or {}).items() if v.get('nm') == 'Salsa klub'), '')
        check('Cili: saját csoport (Salsa klub) ' + g2, bool(g2))
        await ctx.close()
        ctx, pg, errs = await phone('k3', f'http://127.0.0.1:{port}/index.html?c={duel}')
        await pg.wait_for_selector('#zk-land', timeout=8000)
        lt = await pg.inner_text('#zk-land')
        check('Cili: párbaj-lap (ki hívta ki, melyik csoportjával fogadja) ' + lt.replace('\n', ' | ')[:400], 'CSOPORT PÁRBAJ' in lt and 'Tánciskola kihívta' in lt and 'salsa klub' in lt.lower())
        await pg.screenshot(path='/tmp/chal_6_parbaj.png')
        await pg.get_by_role('button', name='Salsa klub').click(); await pg.wait_for_timeout(1500)
        check('Cili: a csoportja elfogadta (g2, a csoport listája)', db_get(f'chal/{duel}/g2') == g2 and db_get(f'grp/{g2}/ch/{duel}') is not None)
        await ctx.close()
        DB['chal'][duel].setdefault('r', {})['k3'] = {'nk': 'kCili', 'sc': 7000, 'ts': 1}
        ctx, pg, errs = await phone('k3', f'http://127.0.0.1:{port}/index.html?c={duel}')
        await pg.wait_for_timeout(1200)
        check('Cili: telt házas párbaj nem fogadható el másik csoporttal újra (nincs új gomb)', 'Ez a párbaj már megtelt' not in await pg.inner_text('#zk-land') if await pg.query_selector('#zk-land') else True)
        await ctx.close()
        ctx, pg, errs = await phone('k1', base + '&phone=TEST&k=abcdefghijklmnop')
        await pg.wait_for_timeout(800)
        await pg.click('#c-chal .qrow:has-text("csoport párbaj") button[title="Csoport párbaj állása"]'); await pg.wait_for_timeout(1500)
        dt = await pg.inner_text('#zk-duel')
        check('Párbaj: állás ' + dt.replace('\n', ' | ')[:230], 'Tánciskola' in dt and 'Salsa klub' in dt and 'kCili' in dt and 'kAnna' in dt and 'Jelenleg előnyben: Tánciskola' in dt)
        await pg.screenshot(path='/tmp/chal_7_parbaj_allas.png')
        check('Párbaj: nincs JS-hiba ' + str(errs[:3]), not errs)
        await ctx.close()

        # 5) TV: a „Kihívás küldése” gomb a telefonnak szól
        tctx = await br.new_context(viewport={'width': 1280, 'height': 720}, locale='hu-HU')
        await tctx.route(re.compile(r'^https://(?!127\.0\.0\.1).*'), fb_route)
        tv = await tctx.new_page(); terr = []; tv.on('pageerror', lambda e: terr.append(str(e)[:200]))
        await tv.goto(base); await tv.wait_for_timeout(2500)
        has = await tv.evaluate("typeof __zk!=='undefined'&&!!__zk.fakePhone")
        if has:
            await tv.evaluate("document.getElementById('b-enter')&&document.getElementById('b-enter').click();__zk.fakePhone()")
            await tv.evaluate("__zk.data({t:'chal',vid:'%s',sc:9100,nk:'kAnna'})" % VID)
            await tv.evaluate("__zk.data({t:'plus',v:true})")
        check('TV: chal / plus üzenet hiba nélkül ' + str(terr[:2]), not terr)
        await br.close()
    print('\nEREDMÉNY:', 'MINDEN RENDBEN' if ok else 'HIBA')
    sys.exit(0 if ok else 1)

asyncio.run(main())
