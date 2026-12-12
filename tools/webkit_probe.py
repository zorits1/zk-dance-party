import asyncio,json,sys
from playwright.async_api import async_playwright
async def run(p,name,url,dev):
    b=await (p.webkit if name=='webkit' else p.chromium).launch()
    ctx=await b.new_context(**p.devices[dev]) if dev else await b.new_context(viewport={'width':1280,'height':720})
    pg=await ctx.new_page();errs=[]
    pg.on('pageerror',lambda e:errs.append('PE:'+str(e)[:300]))
    pg.on('console',lambda m: errs.append('C:'+m.text[:200]) if m.type in('error','warning') else None)
    await pg.goto(url);await pg.wait_for_timeout(15000)
    r=await pg.evaluate("()=>{try{const V=__zk.v3d();return {ready:V.ready&&V.ready(),failed:V.failed,ok:V.ok,dancers:(V.dancers||[]).length,gl:!!document.createElement('canvas').getContext('webgl2')}}catch(e){return 'ERR '+e.message}}")
    print(name,dev,url,'=>',json.dumps(r));[print('   ',e) for e in errs[:12]]
    await b.close()
async def m():
    async with async_playwright() as p:
        for url in ['https://zorits1.github.io/zk-dance-party/index.html?edprev&lang=hu','https://cutrug.pages.dev/?edprev&lang=hu','https://cutrug.pages.dev/?lang=hu']:
            await run(p,'webkit',url,'iPhone 14 landscape')
asyncio.run(m())
