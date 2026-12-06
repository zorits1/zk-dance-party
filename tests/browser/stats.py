import asyncio,json,random
from playwright.async_api import async_playwright
B='file://'+__import__('os').path.abspath(__import__('os').path.dirname(__file__)+'/../../index.html')+''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(locale='hu-HU',timezone_id='Europe/Budapest',viewport={'width':1440,'height':900})
        puts=[]
        async def fb(route):
            r=route.request
            if '/stats/s/' in r.url and r.method=='PUT': puts.append((r.url.split('/stats/s/')[1],json.loads(r.post_data)))
            if '/stats/s/' in r.url and r.method=='GET':
                day=r.url.split('/stats/s/')[1].split('.json')[0]; random.seed(day); out={}
                for i in range(random.randint(8,40)):
                    role=random.choice(['tv','tv','ph']);f={}
                    for k in random.sample(['dal_betoltes','tanc_inditas','song_vege','toplista','gyakorlas','kihivas_kuldes','telefon_csatlakozott','promo_hang','t_kereses','t_lista_now','t_beallitasok','szint_halado','nyelv_en','ui_b_gear','ui_b_now','ui_b_add','ui_p_backd__1','ui_p_backd__0','ui_pseg__halado','ui_pseg__profi','ui_cmd_team','ui_b_cam','ui_plv3__kid','ui_b_qclear','ui_psearch__elem','ui_mj_go','ui_promo_snd'],random.randint(1,8)):f[k]=random.randint(1,5)
                    out['id%010d'%i]={'k':'k'*16,'st':1765000000000,'r':role,'c':random.choice(['HU','HU','HU','AT','DE','RO','SK','US','GB']),'l':random.choice(['hu-HU','hu','en-US','de-DE']),'lg':random.choice(['hu','hu','en']),
                        'd':random.choice(['mobil','asztali','tv','tablet']),'h':random.choice([18,19,20,21,20,21,22,15,12,9]),'wd':random.randint(0,6),'du':random.randint(5,4000),'f':f,'sg':random.randint(0,4),'sf':random.randint(0,3),'sc':random.randint(0,9000),'pl':1,'src':random.choice(['qr','kozvetlen','link','kod']),'t':random.choice([0,0,0,1]),'cs':random.choice(['ip','ip','ip','tz'])}
                    if random.random()<.7:
                        vv='v%011d'%random.randint(0,60);out['id%010d'%i].update({'ok':1,'v':vv,'n':random.choice([1,1,2,3,5,12]),'fs':day,'dl':random.choice([0,1,3,9,40])})
                    elif random.random()<.5: out['id%010d'%i]['ok']=0
                return await route.fulfill(status=200,content_type='application/json',body=json.dumps(out))
            if '/songs.json' in r.url: return await route.fulfill(status=200,content_type='application/json',body=json.dumps({'abcdefghijk':{'title':'Tyla - Water (Official Music Video)','dancers':27},'bbbbbbbbbbb':{'title':'Michael Jackson - Thriller','dancers':18}}))
            await route.fulfill(status=200,content_type='application/json',body='null')
        await ctx.route('**/*firebasedatabase.app/**',fb)
        pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:160]))
        await pg.goto(B+'?modern=1&stattest');await pg.wait_for_timeout(2500)
        await pg.evaluate("document.getElementById('b-enter').click();__zk.fakePhone();__zk.fakeReady('Teszt','pop',120)");await pg.wait_for_timeout(500)
        await pg.evaluate("document.getElementById('b-practice').click()");await pg.wait_for_timeout(5000)
        await pg.evaluate("ZS.flush(true)");await pg.wait_for_timeout(800)
        print('TV PUT-ok:',len(puts));print('  utolsó rekord:',json.dumps(puts[-1][1],ensure_ascii=False)[:400] if puts else None)
        ph=await ctx.new_page();await ph.goto(B+'?modern=1&stattest&phone=ABCD&k=x');await ph.wait_for_timeout(2000)
        await ph.evaluate("document.getElementById('b-gear').click();document.querySelector('[data-cmd=team]').click()");await ph.wait_for_timeout(300);await ph.evaluate("ZS.flush(true)");await ph.wait_for_timeout(800)
        print('telefon rekord:',json.dumps(puts[-1][1],ensure_ascii=False)[:300])
        st=await ctx.new_page();h=await st.evaluate("1") 
        await st.goto(B+'?modern=1');await st.evaluate("localStorage.setItem('zk_admin_ok',ADMIN_PIN_H);localStorage.setItem('zk_fba',JSON.stringify({admin:true,uid:'x',rt:'r'}))")
        await st.goto(B+'?modern=1&stats');await st.wait_for_timeout(4000)
        print('stat oldal kártyák:',await st.evaluate("document.querySelectorAll('.st-card').length"),'KPI:',await st.evaluate("[...document.querySelectorAll('.st-kpi b')].map(b=>b.textContent)"))
        await st.screenshot(path='/tmp/st1.png',full_page=True)
        print('hibák:',errs[:4])
        await b.close()
asyncio.run(main())
