"""Koreográfus-folyamat böngészős próbája (2026-12-09): meghívott koreográfus beküld → fő admin átnézi, javítja, jóváhagyja / visszaküldi,
meghívás, riport (CSV). A Firebase (RTDB + token) memóriában mockolva, a YouTube-lejátszó is.
Futtatás: python3 tests/browser/editor_crew.py   (a repó gyökeréből; Playwright + Chrome kell)"""
import asyncio, base64, json, os, threading, http.server, functools, re, sys
from urllib.parse import urlparse, unquote
from playwright.async_api import async_playwright

ROOT = os.path.abspath(os.path.dirname(__file__) + '/../..')
FB = 'https://zk-dance-party-default-rtdb.europe-west1.firebasedatabase.app'
VID = 'dQw4w9WgXcQ'
MOCK = """window.YT={loaded:1,Player:class{constructor(el,o){this.t=0;this.st=5;this.o=o;const f=document.createElement('div');f.style.cssText='width:100%;height:100%;background:#123';f.textContent='[YT mock]';el.replaceWith(f);this.f=f;setTimeout(()=>o.events&&o.events.onReady&&o.events.onReady(),100);
 setInterval(()=>{if(this.st===1)this.t+=.1},100)}getDuration(){return 180}getCurrentTime(){return this.t}seekTo(t){this.t=t}playVideo(){this.st=1}pauseVideo(){this.st=2}getPlayerState(){return this.st}cueVideoById(){this.t=0}getIframe(){return this.f}}};"""
DB = {'invites': {'tanar,anna@gmail,com': {'em': 'tanar.anna@gmail.com', 'nm': 'Anna', 'ts': 1}}}
USERS = {'ta1': 'tanar.anna@gmail.com', 'adm': 'zorits1@gmail.com'}


def jwt(uid):
    b = lambda o: base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
    return b({'alg': 'none'}) + '.' + b({'user_id': uid, 'email': USERS[uid], 'email_verified': True}) + '.x'


def node(path, create=False):
    cur = DB
    parts = [p for p in path.split('/') if p]
    for p in parts[:-1]:
        if not isinstance(cur.get(p), dict):
            if not create: return None, None
            cur[p] = {}
        cur = cur[p]
    return cur, (parts[-1] if parts else None)


def db_get(path):
    cur = DB
    for p in [p for p in path.split('/') if p]:
        if not isinstance(cur, dict) or p not in cur: return None
        cur = cur[p]
    return cur


async def fb_route(route):
    req = route.request
    u = urlparse(req.url)
    if 'securetoken' in u.netloc:
        body = json.loads(req.post_data or '{}')
        uid = body.get('refresh_token', 'adm')
        return await route.fulfill(json={'id_token': jwt(uid), 'refresh_token': uid, 'user_id': uid, 'expires_in': '3600'})
    if u.netloc != urlparse(FB).netloc:
        return await route.abort()
    path = unquote(u.path)[:-5]  # .json
    m = req.method
    if m == 'GET':
        return await route.fulfill(body=json.dumps(db_get(path)), content_type='application/json')
    val = json.loads(req.post_data) if req.post_data else None
    parent, key = node(path, True)
    if m == 'PUT':
        if val is None: parent.pop(key, None)
        else: parent[key] = val
    elif m == 'PATCH':
        tgt = parent.setdefault(key, {})
        tgt.update(val)
    elif m == 'DELETE':
        parent.pop(key, None)
    elif m == 'POST':
        parent.setdefault(key, {})['p%d' % len(parent[key])] = val
    return await route.fulfill(json=val)


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Q, directory=ROOT)
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.server_address[1]


async def main():
    port = serve()
    base = f'http://127.0.0.1:{port}/index.html?modern=1&editor'
    ok = True

    def check(name, cond):
        nonlocal ok
        print(('✔ ' if cond else '✘ ') + name)
        ok = ok and bool(cond)

    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])

        async def session(uid, answers):
            ctx = await br.new_context(viewport={'width': 1600, 'height': 1000}, locale='hu-HU', accept_downloads=True)
            await ctx.add_init_script(MOCK)
            await ctx.add_init_script("localStorage.setItem('zk_fba',JSON.stringify({rt:'%s',uid:'%s',admin:true,email:'%s'}))" % (uid, uid, USERS[uid]))
            await ctx.route(re.compile(r'^https://(?!127\.0\.0\.1).*'), fb_route)
            pg = await ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            dl = []

            def on_dialog(d):
                dl.append(d.message[:160])
                a = answers.pop(0) if answers else ''
                asyncio.ensure_future(d.accept(a) if d.type == 'prompt' else d.accept())
            pg.on('dialog', on_dialog)
            return ctx, pg, errs, dl

        # 1) koreográfus: belép, koreót épít, beküld
        ctx, pg, errs, dl = await session('ta1', ['Kész a refrén is'])
        await pg.goto(base + '&v=' + VID)
        await pg.wait_for_selector('.ed-cell', timeout=20000)
        await pg.wait_for_timeout(1500)
        hd = await pg.evaluate("({chip:[...document.querySelectorAll('.ed-h .ed-chip')].map(e=>e.hidden?'':e.textContent).join('|'),pub:[...document.querySelectorAll('.ed-h .btn')].map(b=>b.textContent).join('|'),lockHidden:![...document.querySelectorAll('.ed-h .ed-b')].find(b=>/lock/i.test(b.textContent)).offsetParent})")
        check('koreográfus: fejléc (név, beküldés gomb, nincs lock) ' + json.dumps(hd, ensure_ascii=False), 'Koreográfus: Anna' in hd['chip'] and 'Beküldés jóváhagyásra' in hd['pub'] and hd['lockHidden'])
        check('koreográfus: nincs kizárás / lájk gomb a kártyákon', await pg.evaluate("!document.querySelector('.ed-card .ed-b.bad')"))
        check('koreográfus: editors profil létrejött', (db_get('editors/ta1') or {}).get('nm') == 'Anna')
        await pg.click('.ed-cell[data-i="1"]')
        await pg.keyboard.down('Shift'); await pg.keyboard.press('ArrowRight'); await pg.keyboard.press('ArrowRight'); await pg.keyboard.up('Shift')
        await pg.click('.ed-card >> nth=0'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300)
        await pg.get_by_role('button', name='Beküldés jóváhagyásra').click()
        await pg.wait_for_timeout(1200)
        subs = db_get('subs/ta1') or {}
        s0 = next(iter(subs.values()), {})
        check('koreográfus: beküldve (st=wait, üzenettel) ' + str(list(subs.keys())), s0.get('st') == 'wait' and s0.get('msg') == 'Kész a refrén is' and s0.get('vid') == VID)
        check('koreográfus: NEM került élesbe (choreo üres)', not db_get('choreo'))
        check('koreográfus: piszkozat a saját fiókjában', bool(db_get('adminlib/ta1/drafts')))
        await pg.get_by_role('button', name=re.compile('Beküldéseim')).click(); await pg.wait_for_timeout(400)
        check('koreográfus: Beküldéseim lista', 'Jóváhagyásra vár' in await pg.inner_text('.ed-modal'))
        await pg.screenshot(path='/tmp/crew_1_koreografus.png')
        check('koreográfus: nincs JS-hiba ' + str(errs[:3]), not errs)
        await ctx.close()

        # 2) fő admin: átnézi, javít, jóváhagyja
        ctx, pg, errs, dl = await session('adm', [])
        await pg.goto(base)
        await pg.wait_for_selector('.ed-h', timeout=20000); await pg.wait_for_timeout(1500)
        btxt = await pg.evaluate("[...document.querySelectorAll('.ed-h .ed-b')].map(b=>b.textContent).join('|')")
        check('admin: „Jóváhagyásra vár (1)” ' + btxt, 'Jóváhagyásra vár (1)' in btxt and 'Koreográfusok' in btxt)
        await pg.get_by_role('button', name=re.compile('Jóváhagyásra vár')).click(); await pg.wait_for_timeout(400)
        mt = await pg.inner_text('.ed-modal')
        check('admin: a listában a készítő és az üzenete', 'Anna' in mt and 'Kész a refrén is' in mt)
        await pg.screenshot(path='/tmp/crew_2_lista.png')
        await pg.get_by_role('button', name='Átnézés').click()
        await pg.wait_for_selector('.ed-cell.has', timeout=15000); await pg.wait_for_timeout(1500)
        rv = await pg.evaluate("({chip:[...document.querySelectorAll('.ed-h .ed-chip')].map(e=>e.hidden?'':e.textContent).join('|'),pub:[...document.querySelectorAll('.ed-h .btn')].map(b=>b.textContent).join('|'),has:document.querySelectorAll('.ed-cell.has').length})")
        n0 = next(iter((db_get('subs/ta1') or {}).values()), {}).get('n')
        check('admin: átnézés betöltve ' + json.dumps(rv, ensure_ascii=False), 'Átnézés: Anna' in rv['chip'] and 'Jóváhagyás és élesítés' in rv['pub'] and rv['has'] == n0)
        await pg.screenshot(path='/tmp/crew_3_atnezes.png')
        # javítás: a 6. nyolcasba is mozdulat
        await pg.click('.ed-cell[data-i="5"]'); await pg.click('.ed-card >> nth=1'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300)
        await pg.get_by_role('button', name='Jóváhagyás és élesítés').click(); await pg.wait_for_timeout(1500)
        ch = db_get(f'choreo/{VID}') or {}
        lv = next(iter(ch.keys()), '')
        cr = db_get(f'credits/{VID}/{lv}') or {}
        sub = next(iter((db_get('subs/ta1') or {}).values()), {})
        check('admin: élesítve (choreo) ' + lv, bool(ch.get(lv, {}).get('seq')))
        check('admin: a szerző rögzítve (credits: ta1, Anna, javított) ' + json.dumps(cr, ensure_ascii=False), cr.get('by') == 'ta1' and cr.get('nm') == 'Anna' and cr.get('ed') is True)
        check('admin: beküldés állapota ok', sub.get('st') == 'ok' and sub.get('ed') is True)
        check('admin: jóváhagyás után eltűnik az „Átnézés” jelzés', await pg.evaluate("![...document.querySelectorAll('.ed-h .ed-chip')].some(e=>e.offsetParent&&/Átnézés/.test(e.textContent))"))
        check('admin: a szerző NEM kerül a publikus koreóba', 'by' not in ch.get(lv, {}) and 'nm' not in ch.get(lv, {}))
        # meghívás + riport
        await pg.get_by_role('button', name='Koreográfusok').click(); await pg.wait_for_timeout(800)
        await pg.fill('.ed-modal input[type=email]', 'Uj.Tanar@Gmail.com'); await pg.fill('.ed-modal input[placeholder^="Név"]', 'Béla')
        await pg.get_by_role('button', name='Meghívás', exact=True).click(); await pg.wait_for_timeout(600)
        check('admin: meghívó írva (kisbetűs kulcs)', (db_get('invites/uj,tanar@gmail,com') or {}).get('nm') == 'Béla')
        rt = await pg.inner_text('.ed-modal')
        check('admin: riport-táblázat (Anna aktív, Béla meghívva)', 'Anna' in rt and 'Aktív' in rt and 'Béla' in rt and 'még nem lépett be' in rt)
        await pg.screenshot(path='/tmp/crew_4_koreografusok.png')
        async with pg.expect_download() as d:
            await pg.get_by_role('button', name=re.compile('Riport letöltése')).click()
        dlf = await d.value
        csv = open(await dlf.path(), encoding='utf-8-sig').read()
        check('admin: CSV riport (Anna, élesítve, admin javított)', 'Anna' in csv and 'Élesítve' in csv and ';"igen";"igen"' in csv)
        print(csv.splitlines()[0]); print(csv.splitlines()[1])
        # csomagok (előfizetés): becenév → csomag, kapcsoló
        DB.setdefault('nicks', {})['kcili'] = 'k3'; DB.setdefault('accounts', {})['k3'] = {'nick': 'kCili', 'name': 'Teszt Cili', 'em': 'cili@x.hu'}
        await pg.get_by_role('button', name='Bezár').first.click(); await pg.wait_for_timeout(300)
        await pg.get_by_role('button', name='Csomagok').click(); await pg.wait_for_timeout(600)
        await pg.fill('.ed-modal input[placeholder^="Becenév"]', 'kCili')
        await pg.get_by_role('button', name='Keresés').click(); await pg.wait_for_timeout(600)
        pt = await pg.inner_text('.ed-modal')
        check('admin: csomag-keresés (név, e-mail, nincs csomag) ' + pt.replace('\n', ' | ')[:500], 'Teszt Cili' in pt and 'Nincs csomagja' in pt)
        await pg.get_by_role('button', name='+3 hónap').click(); await pg.wait_for_timeout(600)
        pl = db_get('plans/k3') or {}
        check('admin: +3 hónap csomag írva ' + json.dumps(pl), pl.get('p') == 'plus' and pl.get('until', 0) > 1796000000000 + 80 * 86400000)
        await pg.get_by_role('button', name='Bezár').first.click(); await pg.wait_for_timeout(300)
        await pg.get_by_role('button', name='Csomagok').click(); await pg.wait_for_timeout(500)
        await pg.get_by_role('button', name='Bekapcsolás').click(); await pg.wait_for_timeout(600)
        check('admin: előfizetés-kapcsoló BE', db_get('cfg/pay/on') is True)
        check('admin: nincs JS-hiba ' + str(errs[:3]), not errs)
        await ctx.close()

        # 3) visszaküldés: újabb beküldés más szinten → admin visszaküldi megjegyzéssel → a koreográfus látja
        DB['subs']['ta1']['x2'] = dict(sub, st='wait', lv='kid', ts=1796800000000, msg='Gyerekeknek', d=sub['d'])
        DB['subs']['ta1']['x2'].pop('ed', None); DB['subs']['ta1']['x2'].pop('rts', None)
        ctx, pg, errs, dl = await session('adm', ['A második refrén túl gyors'])
        await pg.goto(base); await pg.wait_for_selector('.ed-h', timeout=20000); await pg.wait_for_timeout(1500)
        await pg.get_by_role('button', name=re.compile('Jóváhagyásra vár')).click(); await pg.wait_for_timeout(400)
        await pg.get_by_role('button', name='Átnézés').click(); await pg.wait_for_selector('.ed-cell.has', timeout=15000); await pg.wait_for_timeout(1200)
        await pg.get_by_role('button', name='Visszaküldés').click(); await pg.wait_for_timeout(800)
        x2 = db_get('subs/ta1/x2')
        check('admin: visszaküldve megjegyzéssel', x2.get('st') == 'no' and x2.get('note') == 'A második refrén túl gyors')
        check('admin: a visszaküldött nem került élesbe', 'kid' not in (db_get(f'choreo/{VID}') or {}))
        await ctx.close()
        ctx, pg, errs, dl = await session('ta1', [])
        await pg.goto(base); await pg.wait_for_selector('.ed-h', timeout=20000); await pg.wait_for_timeout(1500)
        bt = await pg.evaluate("[...document.querySelectorAll('.ed-h .ed-b')].map(b=>b.textContent).join('|')")
        check('koreográfus: „Beküldéseim (1 visszaküldve)” ' + bt, '1 visszaküldve' in bt)
        await pg.get_by_role('button', name=re.compile('Beküldéseim')).click(); await pg.wait_for_timeout(400)
        t = await pg.inner_text('.ed-modal')
        check('koreográfus: látja az állapotot és a megjegyzést', 'Visszaküldve' in t and 'túl gyors' in t and 'Élesítve' in t)
        await pg.screenshot(path='/tmp/crew_5_visszakuldve.png')
        await ctx.close()

        # 4) nem meghívott fiók nem lép be
        USERS['tb1'] = 'idegen@gmail.com'
        ctx, pg, errs, dl = await session('tb1', [])
        await pg.goto(base); await pg.wait_for_timeout(2500)
        check('nem meghívott: a belépő kapu marad', await pg.evaluate("!!document.getElementById('eg-go')&&!document.querySelector('.ed-h')"))
        await ctx.close()
        await br.close()
    print('\nEREDMÉNY:', 'MINDEN RENDBEN' if ok else 'HIBA')
    sys.exit(0 if ok else 1)

asyncio.run(main())
