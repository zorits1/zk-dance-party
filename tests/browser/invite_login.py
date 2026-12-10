"""Meghívó → regisztráció e-mail-linkkel, MÁSIK böngészőben megnyitva (pl. a Gmail beépített böngészője) – 2026-12-10.
1) A meghívott a kihívó-linkről (?c=…&lang=hu) a regisztrációs kapuhoz jut, látja, hogy kihívást kapott.
2) A belépő link kérésekor a levél a felhasználó nyelvén megy (X-Firebase-Locale), a link visszavisz a kihíváshoz (c), a nyelv (lang) és az e-mail (zm) is benne van.
3) A linket egy ÜRES böngészőben megnyitva nem kér e-mail-címet (nincs prompt), belép, és a kihívás megmarad.
4) Régi, cím nélküli link: a cím a kódból jön (resetPassword-ellenőrzés), szintén prompt nélkül.
5) A meghívó linkek a küldő nyelvét viszik (&lang=).
Futtatás: python3 tests/browser/invite_login.py"""
import asyncio, base64, json, os, re, sys, threading, http.server, functools
from urllib.parse import urlparse, parse_qs, unquote
from playwright.async_api import async_playwright

ROOT = os.path.abspath(os.path.dirname(__file__) + '/../..')
UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
CID = 'abcd1234ef'
MAIL = 'adri.teszt@example.com'
LOG = []
DB = {'chal': {CID: {'by': 'k1', 'nk': 'ZoriK', 'vid': 'dQw4w9WgXcQ', 't': 'Dragana Zezelj - Vjencanica', 'lv': 'profi', 'sc': 6527, 'ts': 1}}}


def jwt(uid):
    b = lambda o: base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
    return b({'alg': 'none'}) + '.' + b({'user_id': uid}) + '.x'


async def fb_route(route):
    req = route.request
    u = urlparse(req.url)
    if 'identitytoolkit' in u.netloc or 'securetoken' in u.netloc:
        body = json.loads(req.post_data or '{}')
        LOG.append({'path': u.path, 'body': body, 'hdr': {k.lower(): v for k, v in req.headers.items()}})
        if u.path.endswith('accounts:sendOobCode'):
            return await route.fulfill(json={'email': body.get('email')})
        if u.path.endswith('accounts:resetPassword'):
            return await route.fulfill(json={'email': MAIL, 'requestType': 'EMAIL_SIGNIN'})
        if u.path.endswith('accounts:signInWithEmailLink'):
            if body.get('email') != MAIL:
                return await route.fulfill(status=400, json={'error': {'message': 'INVALID_EMAIL'}})
            return await route.fulfill(json={'idToken': jwt('adri'), 'refreshToken': 'adri', 'localId': 'adri', 'email': MAIL, 'expiresIn': '3600'})
        uid = body.get('refresh_token') or 'anon'
        return await route.fulfill(json={'id_token': jwt(uid), 'idToken': jwt(uid), 'refresh_token': uid, 'refreshToken': uid, 'user_id': uid, 'localId': uid, 'expires_in': '3600'})
    if 'firebasedatabase' in u.netloc:
        path = [p for p in unquote(u.path)[:-5].split('/') if p]
        cur = DB
        for p in path:
            cur = cur.get(p) if isinstance(cur, dict) else None
        return await route.fulfill(json=cur if req.method == 'GET' else json.loads(req.post_data or 'null'))
    return await route.abort()


def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.server_address[1]


async def main():
    port = serve()
    ok = True

    def check(name, cond):
        nonlocal ok
        print(('✔ ' if cond else '✘ ') + name)
        ok = ok and bool(cond)

    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])

        async def fresh(url, locale='en-US'):
            ctx = await br.new_context(viewport={'width': 390, 'height': 844}, locale=locale, user_agent=UA, has_touch=True, is_mobile=True)
            await ctx.add_init_script("localStorage.setItem('zk_stat_ok','0')")
            await ctx.route(re.compile(r'^https://(?!127\.0\.0\.1).*'), fb_route)
            pg = await ctx.new_page()
            errs, dialogs = [], []
            pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            pg.on('dialog', lambda d: (dialogs.append(d.message), asyncio.ensure_future(d.dismiss())))
            await pg.goto(url)
            return ctx, pg, errs, dialogs

        base = f'http://127.0.0.1:{port}/index.html'
        # 1) meghívott: angol nyelvű telefon, de a meghívó magyarul jött (&lang=hu) → magyar kapu, kihívás-jelzés
        ctx, pg, errs, dialogs = await fresh(f'{base}?c={CID}&lang=hu')
        await pg.wait_for_selector('#acct-gate', timeout=8000)
        await pg.wait_for_timeout(500)
        gt = (await pg.inner_text('#acct-gate')).lower()
        inv = await pg.evaluate("(document.querySelector('#acct-gate .ag-inv')||{}).textContent||''")
        check('A kapu a meghívó nyelvén (magyar) és jelzi a kihívást: ' + inv, 'Kihívást kaptál' in inv and 'üdv a cut the rug-ban' in gt)
        await pg.fill('#acct-gate input[type=email]', MAIL)
        await pg.get_by_role('button', name='Belépő link küldése e-mailben').click()
        await pg.wait_for_timeout(800)
        snd = next((x for x in LOG if x['path'].endswith('sendOobCode')), None)
        cu = urlparse((snd or {}).get('body', {}).get('continueUrl', ''))
        q = parse_qs(cu.query)
        zm = q.get('zm', [''])[0]
        dec = base64.urlsafe_b64decode(zm + '=' * (-len(zm) % 4)).decode() if zm else ''
        check('Belépő levél a felhasználó nyelvén (X-Firebase-Locale: hu)', snd and snd['hdr'].get('x-firebase-locale') == 'hu')
        check('A link visszavisz a kihíváshoz, a nyelv és a cím benne van: ' + cu.query, q.get('c') == [CID] and q.get('lang') == ['hu'] and dec == MAIL)
        await pg.screenshot(path='/tmp/inv_1_kapu.png')
        check('nincs JS-hiba ' + str(errs[:3]), not errs)
        link = (snd or {}).get('body', {}).get('continueUrl', '') + '&apiKey=x&oobCode=CODE123&mode=signIn&lang=hu'
        await ctx.close()

        # 2) a link egy MÁSIK (üres) böngészőben: nincs prompt, belép, a kihívás megmarad, telefonos felület
        LOG.clear()
        ctx, pg, errs, dialogs = await fresh(link)
        await pg.wait_for_timeout(3000)
        si = next((x for x in LOG if x['path'].endswith('signInWithEmailLink')), None)
        check('Másik böngésző: nem kér e-mail-címet ' + str(dialogs), not dialogs)
        check('Másik böngésző: belépett a linkben kapott címmel', si and si['body'].get('email') == MAIL and si['body'].get('oobCode') == 'CODE123')
        st = await pg.evaluate("({acct:JSON.parse(localStorage.getItem('zk_acct')||'{}'),c:JSON.parse(localStorage.getItem('zk_pend_c')||'\"\"'),url:location.search,lang:window.ZK_LANG,phone:!document.getElementById('phone').hidden})")
        check('Belépve, a kihívás függőben, a cím eltűnt az URL-ből: ' + json.dumps(st)[:200], st['acct'].get('uid') == 'adri' and st['c'] == CID and 'zm=' not in st['url'] and 'oobCode' not in st['url'] and st['phone'] and st['lang'] == 'hu')
        gt = await pg.inner_text('#acct-gate') if await pg.query_selector('#acct-gate') else ''
        check('A regisztráció folytatódik (adatok bekérése): ' + gt.replace('\n', ' | ')[:100], 'Még néhány adat kell' in gt or 'becenév' in gt.lower())
        await pg.screenshot(path='/tmp/inv_2_belepve.png')
        check('nincs JS-hiba ' + str(errs[:3]), not errs)
        await ctx.close()

        # 3) régi link (cím nélkül), üres böngésző: a cím a kódból
        LOG.clear()
        ctx, pg, errs, dialogs = await fresh(f'{base}?c={CID}&apiKey=x&oobCode=OLD999&mode=signIn&lang=hu')
        await pg.wait_for_timeout(3000)
        si = next((x for x in LOG if x['path'].endswith('signInWithEmailLink')), None)
        check('Régi link: a cím a kódból, prompt nélkül ' + str(dialogs), not dialogs and si and si['body'].get('email') == MAIL)
        await ctx.close()

        # 4) meghívó linkek a küldő nyelvével
        ctx, pg, errs, dialogs = await fresh(f'{base}?modern=1&phone=TEST&k=abcdefghijklmnop', 'hu-HU')
        await pg.wait_for_timeout(1500)
        u = await pg.evaluate("zkInv('g','abcdefgh12')")
        check('Meghívó link: ' + u, u.endswith('?g=abcdefgh12&lang=hu'))
        await ctx.close()
        await br.close()
    print('MINDEN RENDBEN' if ok else 'HIBA')
    sys.exit(0 if ok else 1)


asyncio.run(main())
