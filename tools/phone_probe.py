import asyncio,json,re,os
from playwright.async_api import async_playwright
BASE='http://localhost:8123/index.html'
os.makedirs('/tmp/shots',exist_ok=True)
async def main():
    async with async_playwright() as p:
        import sys
        WK=os.environ.get('PROBE_WK')=='1'
        b=await (p.webkit.launch() if WK else p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--no-sandbox']))
        print('ENGINE','webkit' if WK else 'chromium')
        tvc=await b.new_context(viewport={'width':1280,'height':720});tv=await tvc.new_page()
        await tv.goto(BASE+'?lang=hu');code=''
        for i in range(30):
            t=(await tv.inner_text('#code')).strip()
            if re.fullmatch(r'[A-Z0-9]{4}',t):code=t;break
            await tv.wait_for_timeout(1000)
        print('KOD',code)
        dev=p.devices['iPhone 14']
        pc=await b.new_context(**dev) if WK else await b.new_context(**dev,permissions=['camera','microphone'])
        ph=await pc.new_page();errs=[]
        ph.on('pageerror',lambda e:errs.append('PE:'+str(e)[:300]))
        ph.on('console',lambda m:errs.append('C:'+m.text[:200]) if m.type=='error' else None)
        await pc.add_init_script("localStorage.setItem('zk_profile',JSON.stringify({nick:'ZoriK',me:'m',ok:1,at:1,lv:'halado',skin:'',photo:{img:'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////wgALCAABAAEBAREA/8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQABPxA=',lm:[],w:1,h:1},look:{skin:'#c68642'}}));localStorage.setItem('zk_wiz_done','1')")
        await pc.add_init_script("localStorage.setItem('zk_acct',JSON.stringify({rt:'r',uid:'u1',email:'a@b.hu'}))")
        await pc.route('**/securetoken.googleapis.com/**',lambda r:r.fulfill(json={'id_token':'a.b.c','refresh_token':'r','user_id':'u1','expires_in':'3600'}))
        await pc.route('**/accounts/u1.json*',lambda r:r.fulfill(json={'nick':'Probe','name':'Teszt Elek','cc':'HU','by':1985,'svc':1,'em':'a@b.hu','ts':1,'v':20261206}))
        await ph.goto(BASE+'?phone='+code+'&lang=hu');await ph.wait_for_timeout(12000)
        await ph.screenshot(path='/tmp/shots/a_setup.png')
        async def hnd():
            r=await ph.evaluate("()=>{const o={};for(const id of ['su-join','su-cam-b','su-ph-clr','su-review','su-edit','su-save','b-prof','b-wiz','b-gear','b-gear-x']){const e=document.getElementById(id);o[id]=e?(e.onclick?'bound':'UNBOUND'):'missing'}const t=document.elementFromPoint(innerWidth-40,40);o.burger=t?(t.closest('button')||t).id:null;const bb=t&&t.closest('button');o.burgerBound=bb?(bb.onclick?'onclick':'noonclick'):'nobtn';return o}")
            print('HANDLERS',json.dumps(r))
        async def probe(tag):
            r=await ph.evaluate("""()=>{const out={};const pts={menu:[innerWidth-40,40],mid:[innerWidth/2,innerHeight/2]};
              const k=document.getElementById('su-review');if(k){const b=k.getBoundingClientRect();pts.kesz=[b.x+b.width/2,b.y+b.height/2];out.keszRect=[b.x|0,b.y|0,b.width|0,b.height|0,k.hidden]}
              for(const n in pts){const e=document.elementFromPoint(pts[n][0],pts[n][1]);out[n]=e?(e.tagName+'#'+e.id+'.'+String(e.className).slice(0,40)):null}
              const big=[...document.querySelectorAll('body *')].filter(e=>{const s=getComputedStyle(e);if(s.position!=='fixed')return false;const r=e.getBoundingClientRect();return r.width>innerWidth*.9&&r.height>innerHeight*.9&&s.display!=='none'&&s.visibility!=='hidden'}).map(e=>e.tagName+'#'+e.id+'.'+String(e.className).slice(0,30)+' bg='+getComputedStyle(e).backgroundColor+' z='+getComputedStyle(e).zIndex+' pe='+getComputedStyle(e).pointerEvents);
              out.fixedBig=big;return out}""")
            print(tag,json.dumps(r,ensure_ascii=False))
        await hnd();await probe('setup')
        if WK:
            print('ERR',errs[:10]);await hnd();await b.close();return
        cdp=await pc.new_cdp_session(ph)
        await cdp.send('Emulation.setCPUThrottlingRate',{'rate':4})
        await cdp.send('Profiler.enable');await cdp.send('Profiler.start')
        await ph.evaluate("()=>{window.__lt=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>window.__lt.push(Math.round(e.duration)))).observe({entryTypes:['longtask']})}")
        await ph.wait_for_timeout(8000)
        prof=(await cdp.send('Profiler.stop'))['profile']
        self={};dt=prof['timeDeltas'];nodes={n['id']:n for n in prof['nodes']}
        for i,sid in enumerate(prof['samples']):
            n=nodes[sid];cf=n['callFrame'];k=f"{cf['functionName'] or '(anon)'}@{cf['url'].split('/')[-1]}:{cf['lineNumber']+1}";self[k]=self.get(k,0)+dt[i]/1000
        tot=sum(self.values())
        print('TOP',json.dumps(sorted(self.items(),key=lambda x:-x[1])[:14]),'total_ms',round(tot))
        print('LONGTASKS',await ph.evaluate('window.__lt.slice(-40)'))
        import time
        async def st(tag):
            r=await ph.evaluate("""()=>{const v=id=>{const e=document.getElementById(id);if(!e)return 'none';const r=e.getBoundingClientRect();return (e.hidden?'H':'V')+' '+(r.x|0)+','+(r.y|0)+' '+(r.width|0)+'x'+(r.height|0)+' disp='+getComputedStyle(e).display};return {setup:v('setup'),mainui:v('mainui'),psheet:v('psheet'),review:v('su-review'),confirm:v('su-confirm'),save:v('su-save'),bodycls:document.body.className}}""")
            print('ST',tag,json.dumps(r))
        async def tap_id(id):
            await ph.evaluate("(id)=>document.getElementById(id).scrollIntoView({block:'center'})",id);await ph.wait_for_timeout(300)
            c=await ph.evaluate("(id)=>{const r=document.getElementById(id).getBoundingClientRect();const x=r.x+r.width/2,y=r.y+r.height/2;const t=document.elementFromPoint(x,y);return {x,y,top:t?(t.id||t.tagName)+'.'+String(t.className).slice(0,20):null}}",id)
            print('TAP',id,json.dumps(c));await ph.mouse.click(c['x'],c['y']);await ph.wait_for_timeout(700)
        await ph.mouse.click(dev['viewport']['width']-40,40);await ph.wait_for_timeout(800);await st('sheet')
        await tap_id('b-prof');await st('setup-open')
        await ph.evaluate("window.scrollTo(0,0);document.getElementById('phone').scrollTop=0")
        await ph.mouse.click(dev['viewport']['width']-40,40);await ph.wait_for_timeout(800);await st('burger-in-setup')
        await ph.screenshot(path='/tmp/shots/c_burger_in_setup.png')
        await tap_id('b-gear-x') if await ph.evaluate("()=>!document.getElementById('psheet').hidden") else None
        await tap_id('su-review');await st('after-kesz');await ph.screenshot(path='/tmp/shots/d_after_kesz.png')
        await tap_id('su-save');await st('after-save')
        print('ERR2',errs[-5:])
        await b.close()
asyncio.run(main())
