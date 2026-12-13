import asyncio,sys
from playwright.async_api import async_playwright
URL=sys.argv[1]
import os;os.makedirs('/tmp/shots',exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--autoplay-policy=no-user-gesture-required','--use-gl=swiftshader','--enable-unsafe-swiftshader'])
        tv=await (await b.new_context(viewport={'width':1280,'height':720},locale='hu-HU')).new_page();errs=[]
        tv.on('pageerror',lambda e:errs.append('PE '+str(e)[:250]));tv.on('console',lambda m:errs.append('C '+m.text[:160]) if m.type=='error' else None)
        tv.on('console',lambda m:errs.append('W '+m.text[:200]) if m.type=='warning' else None);tv.on('response',lambda r:errs.append('HTTP %d %s'%(r.status,r.url[:150])) if r.status>=400 else None);await tv.goto(URL);await tv.wait_for_timeout(5000)
        await tv.evaluate("document.getElementById('b-enter').click();__zk.fakePhone()");await tv.wait_for_timeout(800)
        await tv.evaluate("__zk.data({t:'hello',caps:{cam:true,mic:true,ps:1}})")
        await tv.evaluate("__zk.fakeReady('Teszt dal','pop',120)");await tv.wait_for_timeout(1200)
        await tv.evaluate("document.getElementById('b-practice').click()");await tv.wait_for_timeout(7000)
        await tv.screenshot(path='/tmp/shots/tv_%s.png'%sys.argv[2])
        print(sys.argv[2],await tv.evaluate("(()=>{try{const V=__zk.v3d();return {ready:V.ready&&V.ready(),failed:V.failed,ok:V.ok,dancers:(V.dancers||[]).length}}catch(e){return 'ERR '+e.message}})()"))
        print('\n'.join([e for e in errs if e.startswith('HTTP') or e.startswith('PE')][:30]));await b.close()
asyncio.run(main())
