"""Zene feltérképezése – motor-teszt: egy szintetikus dal (intro, versszak, refrén, kiállás, refrén, outro) a valódi hangtérkép-építőn át.
Elvárás: a két refrén megvan, a csendes kiállás megvan, a tempó ~120 BPM. Futtatás: python3 tests/browser/station.py (http.server a tároló mappájából a 8765-ön)"""
import asyncio, json, sys
from playwright.async_api import async_playwright
BASE = 'http://localhost:8765/index.html?modern=1'
JS = r"""
async()=>{
  const sr=44100,DUR=150,N=sr*DUR,x=new Float32Array(N),bpm=120,beat=60/bpm;
  const note=m=>440*Math.pow(2,(m-69)/12);
  const CH={ver:[[57,60,64],[53,57,60],[48,52,55],[55,59,62]],cho:[[62,66,69],[59,62,66],[55,59,62],[57,61,64]],intro:[[57,60,64]]};
  const sec=t=>t<16?'intro':t<48?'ver':t<72?'cho':t<104?'ver':t<110?'brk':t<134?'cho':'out';
  for(let i=0;i<N;i++){const t=i/sr,s=sec(t);if(s==='brk'){x[i]=0;continue}
    const prog=s==='cho'?CH.cho:s==='intro'||s==='out'?CH.intro:CH.ver,bar=Math.floor(t/(beat*4)),ch=prog[bar%prog.length];
    const amp=s==='cho'?.32:s==='ver'?.18:.1;let v=0;for(const m of ch)v+=Math.sin(2*Math.PI*note(m)*t)*amp/ch.length*(s==='cho'?1.4:1);
    if(s==='ver'||s==='cho'){const bt=(t%beat),kick=Math.exp(-bt*28)*Math.sin(2*Math.PI*(55+120*Math.exp(-bt*40))*bt)*(s==='cho'?.7:.5);v+=kick;
      if(s==='cho'){const h=((t%(beat/2)));v+=(Math.random()*2-1)*Math.exp(-h*90)*.18}}
    x[i]=v}
  const S=window.__zk.station,A=S.newA(),frames=[];let last=-1;
  for(let o=0;o+4096<=N;o+=4096){const blk=x.subarray(o,o+4096),t=o/sr;S.feed(A,blk,sr);if(t-last>=.24){last=t;const f=S.take(A,t);if(f)frames.push(f)}}
  const M=S.build(frames,DUR);if(!M)return{err:'nincs térkép',n:frames.length};
  const sec2=S.sections(M,bpm,0);
  const pad=new Float32Array(sr+sr*24);pad.set(x.subarray(Math.round(50*sr),Math.round(74*sr)),sr);
  const an=analyzeRecording(pad,sr,0);
  return{frames:frames.length,chz:sec2.chz,brk:sec2.brk,fast:sec2.fast,slow:sec2.slow,bpm:an&&an.ok?an.bpm:null,e:M.e.length}}
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await (await b.new_context(viewport={'width':1280,'height':720})).new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto(BASE); await pg.wait_for_timeout(2500)
        r = await pg.evaluate(JS); print(json.dumps(r, ensure_ascii=False)); print('hibák:', errs)
        ok = 'chz' in r
        if ok:
            def cover(iv, a, b):  # a keresett [a,b] mekkora részét fedi az intervallumlista
                return sum(max(0, min(b, y) - max(a, x)) for x, y in iv) / (b - a)
            c1, c2, cb = cover(r['chz'], 48, 72), cover(r['chz'], 110, 134), cover(r['brk'], 104, 110)
            vers = cover(r['chz'], 16, 48) + cover(r['chz'], 74, 104)
            print('refrén1 %.0f%%, refrén2 %.0f%%, kiállás %.0f%%, versszak-tévedés %.0f%%, tempó %s' % (c1*100, c2*100, cb*100, vers*50, r['bpm']))
            ok = c1 >= .6 and c2 >= .6 and cb >= .5 and vers < .5 and r['bpm'] and abs(r['bpm']-120) < 2.5 and not errs
        print('RENDBEN' if ok else 'HIBA'); await b.close(); sys.exit(0 if ok else 1)
asyncio.run(main())
