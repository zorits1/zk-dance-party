"""Relé-forgalom mérése: régi (TV-s pontozás) vs új (telefonos pontozás). A telefon a saját feldolgozó útvonalán (handle) kap szintetikus testpontokat."""
import asyncio, json, sys, math
from playwright.async_api import async_playwright
BASE='file://'+__import__('os').path.abspath(__import__('os').path.dirname(__file__)+'/../../index.html')+'?modern=1'
LM="""(ph)=>{const L=[];for(let i=0;i<33;i++)L.push({x:.5,y:.5,z:0,visibility:1});const s=(i,x,y)=>{L[i]={x,y,z:0,visibility:1}};const a=Math.sin(ph)*.08;
 s(0,.5,.15);s(11,.58,.3);s(12,.42,.3);s(13,.64,.42-a);s(14,.36,.42+a);s(15,.66,.52-2*a);s(16,.34,.52+2*a);s(23,.55,.55);s(24,.45,.55);s(25,.56,.72);s(26,.44,.72);s(27,.56,.9);s(28,.44,.9);
 for(const i of [1,2,3,4,5,6,7,8,9,10])s(i,.5+(i%2?.02:-.02),.14);for(const i of [17,18,19,20,21,22])s(i,i%2?.67:.33,.54);for(const i of [29,30,31,32])s(i,i%2?.57:.43,.92);__zkp.lm(L)}"""
async def run(newphone, secs=20):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        tv=await (await b.new_context(locale='hu-HU',viewport={'width':1280,'height':720})).new_page();ph=await (await b.new_context(locale='hu-HU',viewport={'width':390,'height':844})).new_page()
        errs=[];tv.on('pageerror',lambda e:errs.append('TV '+str(e)[:160]));ph.on('pageerror',lambda e:errs.append('PH '+str(e)[:160]))
        await tv.goto(BASE);await ph.goto(BASE+'&phone=TEST&k=abcdefghijklmnop');await tv.wait_for_timeout(2500);await ph.wait_for_timeout(1500)
        await tv.evaluate("document.getElementById('b-enter').click();__zk.fakePhone();__zk.relay()");await ph.evaluate("__zkp.fake();__zkp.relay()")
        await tv.evaluate("__zk.data({t:'hello',caps:{cam:true,mic:true%s}})"%(',ps:1' if newphone else ''))
        await tv.evaluate("__zk.fakeReady('T','pop',120)");await tv.wait_for_timeout(600);await tv.evaluate("document.getElementById('b-practice').click()")
        global TY;TY={};loop=asyncio.get_event_loop();t0=loop.time();up=[];down=[];ph_t=0;meas=None;nposeK=0
        while loop.time()-t0<secs:
            now=loop.time()
            for m in await tv.evaluate("(()=>{const a=window.__tvSent||[];window.__tvSent=[];return a})()"):
                if meas: down.append(len(json.dumps(m,separators=(',',':'))));TY[m.get('t')]=TY.get(m.get('t'),0)+len(json.dumps(m,separators=(',',':')))
                if m.get('t')=='state': await ph.evaluate("d=>__zkp.tv(d)",m)   # a telefon tudja, hogy dal megy
                if m.get('t') in('psch','vc','ping','psoff'): await ph.evaluate("d=>__zkp.tv(d)",m)
            for m in await ph.evaluate("(()=>{const a=window.__sent||[];window.__sent=[];return a})()"):
                if meas: up.append(len(json.dumps(m,separators=(',',':'))))
                if m.get('t')=='pose' and m['ps'] and 'k' in m['ps'][0]: nposeK+=1
                await tv.evaluate("d=>__zk.data(d)",m)
            if meas: await ph.evaluate("__zkp.tv({t:'state',s:'song',info:{}})")
            ph_t+=.35;await ph.evaluate(LM,ph_t)
            st=await tv.evaluate("(()=>{const r=__zk.run();return r&&!r.cd})()")
            if st and meas is None: meas=loop.time()
            await asyncio.sleep(.03)
        dur=loop.time()-meas if meas else 1
        pl=await tv.evaluate("(()=>{const p=__zk.players()[0],r=__zk.run();return{n:p.n,cnt:p.cnt,psReady:!!r.psReady,seen:performance.now()-p.lastSeen<1500,kp:!!p.kp}})()")
        print(('ÚJ (telefonos pontozás)' if newphone else 'RÉGI (TV-s pontozás) '),'| telefon→TV: %d üzenet, %.0f bájt/mp | TV→telefon: %.0f bájt/mp | tömör sziluett-csomag: %d'%(len(up),sum(up)/dur,sum(down)/dur,nposeK),'|',pl,errs[:3])
        print('   TV→telefon üzenettípusok (bájt):',TY)
        await b.close()
async def main():
    await run(False);await run(True)
asyncio.run(main())
