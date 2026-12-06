import asyncio,json
from playwright.async_api import async_playwright
MOCK="""window.YT={Player:class{constructor(el,o){this.t=0;this.st=5;this.o=o;const f=document.createElement('div');f.style.cssText='width:100%;height:100%;background:#123';f.textContent='[YT mock]';el.replaceWith(f);this.f=f;setTimeout(()=>o.events&&o.events.onReady&&o.events.onReady(),100);
 setInterval(()=>{if(this.st===1)this.t+=.1},100)}getDuration(){return 180}getCurrentTime(){return this.t}seekTo(t){this.t=t}playVideo(){this.st=1}pauseVideo(){this.st=2}getPlayerState(){return this.st}cueVideoById(){this.t=0}getIframe(){return this.f}}};"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':1600,'height':1000},locale='hu-HU');await ctx.add_init_script(MOCK)
        pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));dl=[];pg.on('dialog',lambda d:(dl.append(d.message[:120]),asyncio.ensure_future(d.accept())))
        await pg.goto('file://'+__import__('os').path.abspath(__import__('os').path.dirname(__file__)+'/../../index.html')+'?modern=1&editor');await pg.wait_for_timeout(800)
        h=await pg.evaluate("ADMIN_PIN_H");await pg.evaluate(f"localStorage.setItem('zk_admin_ok','{h}')")
        await pg.goto('file://'+__import__('os').path.abspath(__import__('os').path.dirname(__file__)+'/../../index.html')+'?modern=1&editor&v=dQw4w9WgXcQ');await pg.wait_for_timeout(3500)
        st=await pg.evaluate("({cells:document.querySelectorAll('.ed-cell').length,cards:document.querySelectorAll('.ed-card').length,tvHidden:document.getElementById('tv').hidden,title:document.title})")
        print('betöltve:',st)
        await pg.screenshot(path='/tmp/ed1.png')
        # mozdulat behelyezése: első kártya kiválasztása + Enter, 3 nyolcas tartomány Shift+→
        await pg.click('.ed-cell[data-i="2"]');await pg.keyboard.down('Shift');await pg.keyboard.press('ArrowRight');await pg.keyboard.press('ArrowRight');await pg.keyboard.up('Shift')
        await pg.click('.ed-card >> nth=0');await pg.keyboard.press('Enter');await pg.wait_for_timeout(200)
        r1=await pg.evaluate("[...document.querySelectorAll('.ed-cell')].slice(0,7).map(c=>c.classList.contains('has')?1:0)")
        name=await pg.evaluate("document.querySelector('.ed-card b').textContent")
        print('Enter után (2–4. nyolcas):',r1,'mozdulat:',name,'| jelző:',await pg.evaluate("document.querySelector('.ed-dirty').textContent"))
        # másolás / beillesztés
        await pg.click('.ed-cell[data-i="2"]');await pg.keyboard.press('Control+c');await pg.click('.ed-cell[data-i="10"]');await pg.keyboard.press('Control+v');await pg.wait_for_timeout(150)
        r2=await pg.evaluate("[...document.querySelectorAll('.ed-cell')].slice(8,13).map(c=>c.classList.contains('has')?1:0)")
        print('Ctrl+C/V (9–13.):',r2)
        await pg.keyboard.press('Control+z');await pg.wait_for_timeout(150)
        print('Ctrl+Z után (9–13.):',await pg.evaluate("[...document.querySelectorAll('.ed-cell')].slice(8,13).map(c=>c.classList.contains('has')?1:0)"))
        await pg.keyboard.press('Control+y');await pg.wait_for_timeout(150)
        print('Ctrl+Y után (9–13.):',await pg.evaluate("[...document.querySelectorAll('.ed-cell')].slice(8,13).map(c=>c.classList.contains('has')?1:0)"))
        await pg.click('.ed-cell[data-i="10"]');await pg.keyboard.press('Delete');await pg.wait_for_timeout(100)
        print('Delete után (11.):',await pg.evaluate("document.querySelector('.ed-cell[data-i=\"10\"]').classList.contains('has')"))
        # lejátszás + előnézet
        await pg.click('.ed-cell[data-i="2"]');await pg.keyboard.press(' ');await pg.wait_for_timeout(1500)
        print('lejátszás:',await pg.evaluate("document.querySelector('.ed-now').textContent"))
        await pg.keyboard.press(' ')
        # keresés
        await pg.keyboard.press('/');await pg.keyboard.type('taps');await pg.wait_for_timeout(200)
        print('keresés „taps”:',await pg.evaluate("document.querySelector('.ed-lib-h .ed-tm').textContent"))
        await pg.keyboard.press('Escape')
        # mentés (Firebase nélkül → érthető hibaüzenet)
        await pg.keyboard.press('Control+s');await pg.wait_for_timeout(800)
        print('mentés üzenet:',dl[-1:] if dl else None)
        await pg.screenshot(path='/tmp/ed2.png')
        print('hibák:',errs[:5])
        await b.close()
asyncio.run(main())
