"""Központi admin lap (?admin): Központ-kártya + Fiókok és előfizetések fül (lista, keresés, csomag, kapcsoló, CSV). Firebase memóriában mockolva.
Futtatás: python3 tests/browser/admin_hub.py"""
import asyncio, base64, json, os, re, sys, threading, http.server, functools
from urllib.parse import urlparse, unquote
from playwright.async_api import async_playwright

ROOT = os.path.abspath(os.path.dirname(__file__) + '/../..')
FB = 'https://zk-dance-party-default-rtdb.europe-west1.firebasedatabase.app'
ACC = lambda n, nm, cc, em, nl: {'nick': n, 'name': nm, 'cc': cc, 'by': 1990, 'svc': 1796000000000, 'nl': nl, 'v': 20261206, 'em': em, 'ts': 1}
DB = {'accounts': {'k1': ACC('kAnna', 'Kiss Anna', 'HU', 'anna@x.hu', True), 'k2': ACC('kBela', 'Nagy Béla', 'AT', 'bela@x.hu', False), 'k3': ACC('kCili', 'Szabó Cili', 'DE', 'cili@x.hu', True)},
      'lb': {'k1': {'nk': 'kAnna', 'pts': 12345, 'n': 3}}, 'plans': {'k2': {'until': 1999999999999, 'p': 'plus'}}}


def jwt(uid):
    b = lambda o: base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
    return b({'alg': 'none'}) + '.' + b({'user_id': uid, 'email': 'zorits1@gmail.com', 'email_verified': True}) + '.x'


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
        return await route.fulfill(json={'id_token': jwt('adm'), 'idToken': jwt('adm'), 'refresh_token': 'adm', 'user_id': 'adm', 'expires_in': '3600'})
    if u.netloc != urlparse(FB).netloc:
        return await route.abort()
    path = unquote(u.path)[:-5]
    parts = [p for p in path.split('/') if p]
    if req.method == 'GET':
        return await route.fulfill(body=json.dumps(db_get(path)), content_type='application/json')
    val = json.loads(req.post_data) if req.post_data else None
    cur = DB
    for p in parts[:-1]: cur = cur.setdefault(p, {})
    if req.method == 'PUT':
        if val is None: cur.pop(parts[-1], None)
        else: cur[parts[-1]] = val
    elif req.method == 'DELETE': cur.pop(parts[-1], None)
    return await route.fulfill(body=json.dumps(val), content_type='application/json')


def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.server_address[1]


async def main():
    port = serve(); base = f'http://127.0.0.1:{port}/index.html'
    ok = True

    def check(name, cond):
        nonlocal ok
        print(('✔ ' if cond else '✘ ') + name); ok = ok and bool(cond)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await br.new_context(viewport={'width': 1280, 'height': 1000}, locale='hu-HU', accept_downloads=True)
        await ctx.route(re.compile(r'^https://(?!127\.0\.0\.1).*'), fb_route)
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(base + '?modern=1')
        await pg.evaluate("localStorage.setItem('zk_admin_ok',ADMIN_PIN_H);localStorage.setItem('zk_stat_ok','0');localStorage.setItem('zk_fba',JSON.stringify({admin:true,uid:'adm',rt:'adm',email:'zorits1@gmail.com'}))")
        await pg.goto(base + '?modern=1&admin'); await pg.wait_for_timeout(2500)
        hub = await pg.inner_text('#admin')
        links = await pg.evaluate("[...document.querySelectorAll('#admin a[href]')].map(a=>a.getAttribute('href'))")
        check('Központ: játék, stúdió, Manager, statisztika, GitHub-feladatok linkjei ' + str(links[:7]), all(any(x.endswith(s) or x == s for x in links) for s in ['?editor', '?studio', '?stats']) and any('github.com/zorits1/zk-dance-party/actions' in x for x in links) and 'központ' in hub.lower())
        await pg.get_by_role('button', name='Fiókok és előfizetések', exact=False).first.click(); await pg.wait_for_timeout(1500)
        t = await pg.inner_text('#admin')
        check('Fiókok: lista (3 fiók, nevek, e-mailek, csomag) ' + t[t.lower().index('játékos-fiókok'):][:200].replace('\n', ' | '), 'játékos-fiókok (3)' in t.lower() and 'Kiss Anna' in t and 'bela@x.hu' in t and '12 345' in t.replace(' ', ' '))
        await pg.fill('#admin input[placeholder^="Keresés: becenév"]', 'cili'); await pg.wait_for_timeout(300)
        t = await pg.inner_text('#admin')
        check('Fiókok: keresés (csak Cili)', 'Szabó Cili' in t and 'Kiss Anna' not in t)
        await pg.click('#admin td:has-text("kCili")'); await pg.wait_for_timeout(300)
        await pg.get_by_role('button', name='+3 hónap').click(); await pg.wait_for_timeout(600)
        pl = db_get('plans/k3') or {}
        check('Fiókok: +3 hónap csomag írva ' + json.dumps(pl), pl.get('p') == 'plus' and pl.get('until', 0) > 1796000000000)
        await pg.get_by_role('button', name='Visszavonás').click(); await pg.wait_for_timeout(600)
        check('Fiókok: visszavonás (lejárt)', (db_get('plans/k3') or {}).get('until', 1e18) < 1e13 * 2 and (db_get('plans/k3') or {}).get('until', 0) < 1900000000000)
        await pg.get_by_role('button', name='Bekapcsolás').click(); await pg.wait_for_timeout(600)
        check('Előfizetés-kapcsoló BE', db_get('cfg/pay/on') is True)
        async with pg.expect_download() as d:
            await pg.get_by_role('button', name='CSV (számlázáshoz)').click()
        csv = open(await (await d.value).path(), encoding='utf-8-sig').read()
        check('CSV: név, e-mail, hírlevél, csomag', 'Kiss Anna' in csv and 'bela@x.hu' in csv and 'Csomag eddig' in csv)
        await pg.screenshot(path='/tmp/admin_hub.png', full_page=True)
        check('nincs JS-hiba ' + str(errs[:3]), not errs)
        await br.close()
    print('\nEREDMÉNY:', 'MINDEN RENDBEN' if ok else 'HIBA'); sys.exit(0 if ok else 1)

asyncio.run(main())
