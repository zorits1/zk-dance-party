"""Zene feltérképezése – teljes futás-teszt hamis YouTube-lejátszóval és hamis lap-hanggal (40 mp-es szintetikus dal, elején 3 mp „hirdetés”).
Ellenőrzi: a hirdetés kimarad, a térkép és a tempó elkészül, a mentés (lib + Firebase PATCH) a szabályok szerinti mezőkkel megy.  ~50 mp."""
import asyncio, json, sys
from playwright.async_api import async_playwright
JS = r"""
async()=>{
  const sr=44100,SONG=40,AD=3,total=AD+SONG,bpm=120,beat=.5,AC=window.AudioContext,ac=new AC({sampleRate:sr}),buf=ac.createBuffer(1,sr*total,sr),x=buf.getChannelData(0);
  const note=m=>440*Math.pow(2,(m-69)/12),CH=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]];
  for(let i=0;i<x.length;i++){const T=i/sr;if(T<AD){x[i]=(Math.random()*2-1)*.8;continue}const t=T-AD,cho=(t>=14&&t<28),ch=CH[Math.floor(t/2)%4];let v=0;
    for(const m of ch)v+=Math.sin(2*Math.PI*note(m)*t)*(cho?.4:.2)/3;const bt=t%beat;v+=Math.exp(-bt*28)*Math.sin(2*Math.PI*(55+120*Math.exp(-bt*40))*bt)*(cho?.7:.45);x[i]=v}
  const dest=ac.createMediaStreamDestination(),src=ac.createBufferSource();src.buffer=buf;src.connect(dest);
  let T0=0;const now=()=>ac.currentTime-T0;
  window.capStream=async()=>{await ac.resume();const s=new MediaStream([...dest.stream.getAudioTracks()]);s.getVideoTracks=()=>[];return s};
  window.YT={Player:function(el,o){const self=this;setTimeout(()=>{T0=ac.currentTime;src.start();o.events.onReady()},300);
    this.unMute=()=>{};this.setVolume=()=>{};this.playVideo=()=>{};this.pauseVideo=()=>{};this.destroy=()=>{};
    this.getPlayerState=()=>now()>=total?0:1;this.getDuration=()=>now()<AD?15:SONG;this.getCurrentTime=()=>now()<AD?now():Math.max(.01,now()-AD);this.getVideoData=()=>({title:'Teszt dal – Szintetikus'})}};
  window.ensureYT=async()=>{};
  window.__fbp=[];window.fbGet=async()=>null;window.fbPatch=async(p,b)=>{window.__fbp.push([p,b])};
  const rows=[];const r=await window.__zk.station.run([{id:'TESTTEST001',title:'Teszt',d:40}],(j,o)=>rows.push(o.k+':'+o.msg),{redo:true});
  const lib=JSON.parse(localStorage.getItem('zk_lib')||'{}').TESTTEST001||{};
  return{r,last:rows.slice(-2),fbp:window.__fbp.map(([p,b])=>({p,keys:Object.keys(b),map:b.map&&{n:b.map.n,len:b.map.e.length,max:Math.max(...b.map.e)},bpm:b.bpm,energy:b.energy,style:b.style,title:b.title,plays:b.plays,dancers:b.dancers,dur:b.dur})),lib:{bpm:lib.bpm,n:lib.map&&lib.map.n,len:lib.map&&lib.map.e.length,e0:lib.map&&lib.map.e.slice(0,3)}}}
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
        pg = await (await b.new_context(viewport={'width':1280,'height':720})).new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html?modern=1'); await pg.wait_for_timeout(2500)
        r = await pg.evaluate(JS); print(json.dumps(r, ensure_ascii=False, indent=1)); print('hibák:', errs)
        f = (r.get('fbp') or [{}])[0]
        ok = (r['r']['ok']==1 and f.get('map',{}).get('n')==5 and f['map']['len']==40 and f.get('bpm') and abs(f['bpm']-120)<3
              and f.get('plays')==1 and f.get('dancers')==1 and set(f['keys'])<={'map','updated','title','plays','dancers','bpm','energy','style','dur'}
              and r['lib']['n']==5 and not errs)
        print('RENDBEN' if ok else 'HIBA'); await b.close(); sys.exit(0 if ok else 1)
asyncio.run(main())
