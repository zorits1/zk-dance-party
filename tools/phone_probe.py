import asyncio,json,re,os
from playwright.async_api import async_playwright
BASE='https://cutrug.pages.dev/'
os.makedirs('/tmp/shots',exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--no-sandbox'])
        tvc=await b.new_context(viewport={'width':1280,'height':720});tv=await tvc.new_page()
        await tv.goto(BASE+'?lang=hu');code=''
        for i in range(30):
            t=(await tv.inner_text('#code')).strip()
            if re.fullmatch(r'[A-Z0-9]{4}',t):code=t;break
            await tv.wait_for_timeout(1000)
        print('KOD',code)
        dev=p.devices['iPhone 14']
        pc=await b.new_context(**dev,permissions=['camera','microphone'])
        ph=await pc.new_page();errs=[]
        ph.on('pageerror',lambda e:errs.append('PE:'+str(e)[:300]))
        ph.on('console',lambda m:errs.append('C:'+m.text[:200]) if m.type=='error' else None)
        await pc.add_init_script("localStorage.setItem('zk_acct',JSON.stringify({rt:'r',uid:'u1',email:'a@b.hu'}))")
        await pc.route('**/securetoken.googleapis.com/**',lambda r:r.fulfill(json={'id_token':'a.b.c','refresh_token':'r','user_id':'u1','expires_in':'3600'}))
        await pc.route('**/accounts/u1.json*',lambda r:r.fulfill(json={'nick':'Probe','name':'Teszt Elek','cc':'HU','by':1985,'svc':1,'em':'a@b.hu','ts':1,'v':20261206}))
        await ph.goto(BASE+'?phone='+code+'&lang=hu');await ph.wait_for_timeout(12000)
        await ph.screenshot(path='/tmp/shots/a_setup.png')
        async def probe(tag):
            r=await ph.evaluate("""()=>{const out={};const pts={menu:[innerWidth-40,40],mid:[innerWidth/2,innerHeight/2]};
              const k=document.getElementById('su-review');if(k){const b=k.getBoundingClientRect();pts.kesz=[b.x+b.width/2,b.y+b.height/2];out.keszRect=[b.x|0,b.y|0,b.width|0,b.height|0,k.hidden]}
              for(const n in pts){const e=document.elementFromPoint(pts[n][0],pts[n][1]);out[n]=e?(e.tagName+'#'+e.id+'.'+String(e.className).slice(0,40)):null}
              const big=[...document.querySelectorAll('body *')].filter(e=>{const s=getComputedStyle(e);if(s.position!=='fixed')return false;const r=e.getBoundingClientRect();return r.width>innerWidth*.9&&r.height>innerHeight*.9&&s.display!=='none'&&s.visibility!=='hidden'}).map(e=>e.tagName+'#'+e.id+'.'+String(e.className).slice(0,30)+' bg='+getComputedStyle(e).backgroundColor+' z='+getComputedStyle(e).zIndex+' pe='+getComputedStyle(e).pointerEvents);
              out.fixedBig=big;return out}""")
            print(tag,json.dumps(r,ensure_ascii=False))
        await probe('setup')
        await ph.mouse.click(dev['viewport']['width']-40,40);await ph.wait_for_timeout(1500)
        await ph.screenshot(path='/tmp/shots/b_afterburger.png');await probe('after-burger')
        print('ERR',errs[:10])
        await b.close()
asyncio.run(main())
