// Helyi próbakörnyezet: a CDN-eket a node_modules-ból szolgálja ki, a YouTube-ot és a Firebase-t utánozza.
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path'), http = require('http');
const ROOT = process.env.ROOT || '/home/claude/zk-dance-party', NM = path.join(__dirname, '../lb/node_modules');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.vrm': 'model/gltf-binary', '.glb': 'model/gltf-binary', '.webmanifest': 'application/json' };
function serve(port) { return new Promise(r => { const s = http.createServer((q, a) => { let p = decodeURIComponent(q.url.split('?')[0]); if (p === '/') p = '/index.html'; const f = path.join(ROOT, p); fs.readFile(f, (e, d) => { if (e) { a.writeHead(404); a.end(); return } a.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); a.end(d) }) }); s.listen(port, () => r(s)) }) }
const YTMOCK = `window.YT={loaded:1,PlayerState:{ENDED:0,PLAYING:1,PAUSED:2,BUFFERING:3,CUED:5},Player:class{constructor(el,o){this.o=o;this.t=0;this.st=-1;this.vol=100;this.muted=false;this.id=o.videoId;
 const d=typeof el==='string'?document.getElementById(el):el;const f=document.createElement('div');f.id=d.id;f.style.cssText='width:100%;height:100%;background:linear-gradient(135deg,#402,#124 60%,#310);display:flex;align-items:center;justify-content:center;color:#fff;font:700 22px sans-serif';f.textContent='▶ YouTube-klip (16:9)';d.replaceWith(f);this.el=f;
 this._last=performance.now();setInterval(()=>{const n=performance.now();if(this.st===1){this.t+=(n-this._last)/1000;if(this.t>=(window.__ytDur||200)){this.t=window.__ytDur||200;this._s(0)}}this._last=n},50);
 setTimeout(()=>{o.events&&o.events.onReady&&o.events.onReady({target:this});if((o.playerVars||{}).autoplay)this.playVideo()},100)}
 _s(s){this.st=s;const e=this.o.events;e&&e.onStateChange&&e.onStateChange({data:s,target:this})}
 playVideo(){this._s(1)}pauseVideo(){this._s(2)}stopVideo(){this._s(5)}seekTo(t){this.t=t}getCurrentTime(){return this.t}getDuration(){return window.__ytDur||200}getPlayerState(){return this.st}
 setVolume(v){this.vol=v}getVolume(){return this.vol}mute(){this.muted=true}unMute(){this.muted=false}isMuted(){return this.muted}getVideoData(){return{video_id:this.id,title:'Teszt dal – Előadó'}}
 loadVideoById(a){this.id=a.videoId||a;this.t=0;this._s(1)}cueVideoById(a){this.id=a.videoId||a;this.t=0;this._s(5)}unloadModule(){}destroy(){}getIframe(){return this.el}setPlaybackRate(){}getPlaybackRate(){return 1}getAvailableQualityLevels(){return[]}setPlaybackQuality(){}}};
 setTimeout(()=>window.onYouTubeIframeAPIReady&&window.onYouTubeIframeAPIReady(),50);`;
async function open(opts = {}) {
  const port = opts.port || 8765; const srv = await serve(port);
  const br = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required','--auto-accept-this-tab-capture','--use-fake-ui-for-media-stream'] });
  const ctx = await br.newContext({ viewport: opts.viewport || { width: 1920, height: 1080 }, deviceScaleFactor: 1, ...(opts.ctx || {}) });
  const page = await ctx.newPage(); const logs = []; page.logs = logs;
  page.on('console', m => { if (['error', 'warning'].includes(m.type())) logs.push(m.type() + ': ' + m.text().slice(0, 300)) });
  page.on('pageerror', e => logs.push('PAGEERROR: ' + String(e.stack || e).slice(0, 600)));
  const fb = opts.fb || {};
  await page.route(u => !u.href.startsWith('http://localhost'), async rt => {
    const u = rt.request().url(); let m;
    if ((m = u.match(/cdn\.jsdelivr\.net\/npm\/three@[\d.]+\/(.*)$/))) return rt.fulfill({ path: path.join(NM, 'three', m[1]), contentType: 'text/javascript' });
    if ((m = u.match(/cdn\.jsdelivr\.net\/npm\/@pixiv\/three-vrm@[\d.]+\/(.*)$/))) return rt.fulfill({ path: path.join(NM, '@pixiv/three-vrm', m[1]), contentType: 'text/javascript' });
    if (/peerjs/.test(u)) return rt.fulfill({ path: path.join(NM, 'peerjs/dist/peerjs.min.js'), contentType: 'text/javascript' });
    if (/qrcode/.test(u)) return rt.fulfill({ path: path.join(NM, 'qrcodejs/qrcode.min.js'), contentType: 'text/javascript' });
    if (/youtube\.com\/iframe_api/.test(u)) return rt.fulfill({ body: YTMOCK, contentType: 'text/javascript' });
    if (/firebasedatabase\.app/.test(u)) { const k = new URL(u).pathname.replace(/^\/|\.json$/g, ''); if (rt.request().method() !== 'GET') { (page.fbw = page.fbw || []).push([rt.request().method(), k, rt.request().postData()]); return rt.fulfill({ body: 'null', contentType: 'application/json' }) } return rt.fulfill({ body: JSON.stringify(k in fb ? fb[k] : null), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } }) }
    return rt.abort();
  });
  await page.goto(`http://localhost:${port}/${opts.q || ''}`, { waitUntil: 'load' });
  return { br, page, srv, logs, close: async () => { await br.close(); srv.close() } };
}
module.exports = { open };
