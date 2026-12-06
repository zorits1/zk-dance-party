"""Telefonos pontozás – kétoldali integrációs teszt: egy TV- és egy telefon-oldal, köztük szimulált csatorna (késleltetéssel).
A „táncos” a TV saját edző-mozgását követi (késéssel + zajjal); összevetjük a telefonon számolt eredményt a TV-n ugyanarra számolttal."""
import asyncio, json, random, sys
from playwright.async_api import async_playwright
BASE = 'file://'+__import__('os').path.abspath(__import__('os').path.dirname(__file__)+'/../../index.html')+'?modern=1'
LAG = float(sys.argv[1]) if len(sys.argv) > 1 else 0.15     # a játékos késése az edzőhöz képest (mp)
NET = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0      # szimulált hálózati késés (mp) mindkét irányban
RELAY = (sys.argv[3] == 'relay') if len(sys.argv) > 3 else False
DUR = float(sys.argv[4]) if len(sys.argv) > 4 else 25
BAD = len(sys.argv) > 5 and sys.argv[5] == 'bad'
MODE = sys.argv[6] if len(sys.argv) > 6 else ''

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        tv = await (await b.new_context(viewport={'width': 1280, 'height': 720}, locale='hu-HU')).new_page()
        ph = await (await b.new_context(viewport={'width': 390, 'height': 844}, locale='hu-HU')).new_page()
        errs = []
        tv.on('pageerror', lambda e: errs.append('TV ' + str(e)[:200])); ph.on('pageerror', lambda e: errs.append('PH ' + str(e)[:200]))
        await tv.goto(BASE + '&pscore=1'); await ph.goto(BASE + '&phone=TEST&k=abcdefghijklmnop')
        await tv.wait_for_timeout(2500); await ph.wait_for_timeout(1500)
        await tv.evaluate("document.getElementById('b-enter').click();__zk.fakePhone()")
        if RELAY: await tv.evaluate("(()=>{const r=__zk.run;})()")
        await ph.evaluate("__zkp.fake()")
        # relé-mód szimulálása: a kapcsolat .relay jelzője
        if RELAY:
            await tv.evaluate("(()=>{})()")
        await tv.evaluate("__zk.data({t:'hello',caps:{cam:true,mic:true,ps:1}})")
        offTrue = await ph.evaluate("performance.timeOrigin") - await tv.evaluate("performance.timeOrigin")
        offTrue = -offTrue   # telefon-idő = TV-idő + (tvOrigin - phoneOrigin)
        await tv.evaluate("__zk.fakeReady('Teszt dal','pop',120)"); await tv.wait_for_timeout(800)
        await tv.evaluate("document.getElementById('b-practice').click();window.__bad="+('1' if BAD else '0'))
        q_tv2ph, q_ph2tv = [], []   # (kézbesítési idő, üzenet)
        loop = asyncio.get_event_loop(); t0 = loop.time()
        sent_js = []; ref = []; pongs = 0
        while loop.time() - t0 < DUR:
            now = loop.time()
            out = await tv.evaluate("(()=>{const a=window.__tvSent||[];window.__tvSent=[];return a})()")
            for m in out:
                if m.get('t') in ('psch', 'vc', 'ping', 'psoff'): q_tv2ph.append((now + NET, m))
            outp = await ph.evaluate("(()=>{const a=window.__sent||[];window.__sent=[];return a})()")
            for m in outp:
                if MODE == 'nojs' and m.get('t') == 'js': continue
                if m.get('t') in ('psok', 'js', 'pong', 'psneed', 'pose'): q_ph2tv.append((now + NET, m))
                if m.get('t') == 'js': sent_js += m['R']
                if m.get('t') == 'pong': pongs += 1
            for qq, page, fn in ((q_tv2ph, ph, '__zkp.tv'), (q_ph2tv, tv, '__zk.data')):
                due = [m for (t, m) in qq if t <= now]; qq[:] = [(t, m) for (t, m) in qq if t > now]
                for m in due: await page.evaluate(f"d=>{fn}(d)", m)
            # a táncos mintája a TV órája szerint (edző mozgása LAG késéssel + zaj), a telefonnak a saját idejében
            s = await tv.evaluate("""(lag)=>{const r=__zk.run();if(!r||!r.ch||r.cd)return null;const vt=r.clock(),tn=performance.now();
                const P=window.__bad?poseAt(r.ch,vt-lag+1.3):poseAt(r.ch,vt-lag),f={};for(const k of ['lean','rU','rF','lU','lF','rT','lT','rS','lS'])f[k]=Math.round(P[k]+(Math.random()-.5)*6);
                (window.__ref=window.__ref||[]).push({t:vt,f});return{tn,f}}""", LAG)
            if s:
                await ph.evaluate("([f,ts])=>__zkp.psFeed(0,f,ts)", [s['f'], s['tn'] + offTrue])
                await tv.evaluate("__zk.data({t:'pose',ps:[{id:0,a:.75,k:kpEnc([[.5,.2],[.45,.3],[.55,.3],[.4,.4],[.6,.4],[.38,.5],[.62,.5],[.46,.6],[.54,.6],[.45,.75],[.55,.75],[.45,.9],[.55,.9]])}]})")
            if MODE == 'rebuild' and not getattr(main, 'rb', 0) and now - t0 > 12:
                main.rb = 1; v = await tv.evaluate("(()=>{const r=__zk.run();finalizeChoreo(r.ch);return r.ch._ver})()"); print('koreográfia újraszámolva, új verzió:', v)
            await asyncio.sleep(0.06)
        # összevetés: a TV-n ugyanarra a mozgásra (pontos időkkel) számolt E / L
        cmp = await tv.evaluate("""(R)=>{const r=__zk.run(),ch=r&&r.ch,S=window.__ref||[];if(!ch)return{err:'nincs futás'};const out=[];
            for(const a of R){const j=ch.judges.find(q=>Math.abs(q.t-a[1])<.004);if(!j){out.push({t:a[1],miss:1});continue}
              const b=j.free?scoreFree(ch,j,S):scoreBeat(ch,j,S);out.push({t:a[1],free:j.free,ph:a[3],tv:b?(j.free?b.per:b.E):null,phL:a[4],tvL:b&&!j.free?b.L:null})}
            const pl=__zk.players()[0];return{rows:out,score:pl.score,n:pl.n,cnt:pl.cnt,psReady:!!r.psReady,ps:!!pl.ps,pq:(pl.pq||[]).length,judgesUpTo:ch.judges.filter(j=>j.t<r.clock()-1).length}}""", sent_js)
        rows = cmp.get('rows', [])
        d = [abs(r['ph'] - r['tv']) for r in rows if r.get('ph') is not None and r.get('tv') is not None]
        Ld = [abs(r['phL'] - r['tvL']) for r in rows if r.get('phL') is not None and r.get('tvL') is not None]
        print(json.dumps({k: v for k, v in cmp.items() if k != 'rows'}))
        print('telefonos eredmények:', len(sent_js), ' összevetve:', len(d), ' hiányzó ütem:', sum(1 for r in rows if r.get('miss')))
        if d: print('E/per eltérés: átlag %.3f  max %.3f' % (sum(d) / len(d), max(d)))
        if Ld: print('L eltérés: átlag %.3f  max %.3f' % (sum(Ld) / len(Ld), max(Ld)))
        print('példák:', rows[:4])
        print('pong:', pongs, 'hibák:', errs[:5])
        print('TV állapot:', await tv.evaluate("(()=>{const r=__zk.run();return {psDead:!!r.psDead,psv:r.psv,ver:r.ch._ver}})()"), 'telefon PS:', await ph.evaluate("(()=>{const p=__zkp.ps();return p?{rid:p.rid,done:p.done.size}:null})()"))
        await b.close()
asyncio.run(main())
