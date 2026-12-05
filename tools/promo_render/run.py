import asyncio,base64,sys,os
from playwright.async_api import async_playwright
FPS=30;OUT='/tmp/rend/frames';os.makedirs(OUT,exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=await b.new_page(viewport={'width':1280,'height':720})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.goto('http://localhost:8765/index.html')
        try: await pg.wait_for_function('window.READY===true',timeout=240000)
        except Exception as e: print('ERR',errs[:5]);raise
        tot=await pg.evaluate('TOTAL');print('total',tot,flush=True)
        n=int(tot*FPS) if len(sys.argv)<2 else int(sys.argv[1])
        step=1 if len(sys.argv)<3 else int(sys.argv[2])
        for i in range(0,n,step):
            d=await pg.evaluate(f'frame({i/FPS})')
            open(f'{OUT}/f{i:05d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        print('frames',n,'errs',errs[:3]);await b.close()
asyncio.run(main())
