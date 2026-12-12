import asyncio,json,sys
from playwright.async_api import async_playwright
URL=sys.argv[1]
async def m():
    async with async_playwright() as p:
        b=await p.webkit.launch()
        ctx=await b.new_context(**p.devices['iPhone 14'])
        await ctx.add_init_script("localStorage.setItem('zk_stat_ok','1')")
        pg=await ctx.new_page();errs=[]
        pg.on('pageerror',lambda e:errs.append('PE:'+(getattr(e,'stack',None) or str(e))[:600]))
        pg.on('console',lambda m: errs.append('C:'+m.text[:300]) if m.type=='error' else None)
        await pg.goto(URL);await pg.wait_for_timeout(8000)
        await pg.evaluate("()=>{const g=document.getElementById('acct-gate');if(g)g.remove();try{__zkp.fake()}catch(e){};document.getElementById('b-prof').click()}")
        await pg.wait_for_timeout(1000)
        print('elemAt:',await pg.evaluate("()=>{const b=document.getElementById('su-review');b.scrollIntoView();const r=b.getBoundingClientRect();const e=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return [Math.round(r.y),e&&(e.tagName+'#'+e.id+'.'+e.className)]}"))
        try: await pg.tap('#su-review',timeout=4000)
        except Exception as e: print('tap err',str(e)[:600])
        await pg.wait_for_timeout(1000)
        print('confirm shown:',await pg.evaluate("()=>!document.getElementById('su-confirm').hidden"))
        await pg.screenshot(path='/tmp/wk.png')
        for e in errs[:15]: print(e)
        await b.close()
asyncio.run(m())
