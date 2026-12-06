// Heti slágerlista-építő (2026-12-06): országonként a top 20 zeneklip a YouTube hivatalos „legnépszerűbb zene” listájából.
// Használat: YT_API_KEY=... node tools/charts_build.mjs [kimeneti-mappa=data/charts]
// Költség: országonként 1 videos.list hívás = 1 kvótaegység (a napi ingyenes keret 10 000), vagyis a teljes futás ~55 egység.
// Kimenet: <mappa>/index.json (országok + frissítés ideje), <mappa>/<CC>.json, <mappa>/GLOBAL.json.
// A Global lista az országlisták helyezéseiből számolt összesített rangsor (nem külön hivatalos forrás).
import fs from 'fs'; import path from 'path';

export const COUNTRIES = ['HU','AT','DE','SK','RO','RS','HR','SI','PL','CZ','GB','IE','FR','IT','ES','PT','NL','BE','CH','LU','SE','NO','DK','FI','IS','GR','BG','UA','LT','LV','EE','TR',
  'US','CA','MX','BR','AR','CL','CO','AU','NZ','JP','KR','IN','ID','PH','TH','VN','ZA','NG','EG','SA','AE','IL'];
export const TOP_N = 20, FETCH_N = 50;
export const MIN_SEC = 90, MAX_SEC = 600;   // zeneklip hossza: 1,5–10 perc

export function secs(iso) {   // ISO-8601 időtartam (PT3M45S) → másodperc
  const m = /^P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$/.exec(iso || ''); if (!m) return 0;
  return (+m[1] || 0) * 86400 + (+m[2] || 0) * 3600 + (+m[3] || 0) * 60 + (+m[4] || 0);
}
export function usable(v, cc) {   // beágyazható, nyilvános, nem korhatáros, a régióban játszható, zene-hosszú
  const st = v.status || {}, cd = v.contentDetails || {};
  if (st.embeddable !== true || st.privacyStatus !== 'public') return false;
  const d = secs(cd.duration); if (d < MIN_SEC || d > MAX_SEC) return false;
  if (cd.contentRating && cd.contentRating.ytRating === 'ytAgeRestricted') return false;
  const rr = cd.regionRestriction;
  if (rr) { if (Array.isArray(rr.blocked) && rr.blocked.includes(cc)) return false; if (Array.isArray(rr.allowed) && !rr.allowed.includes(cc)) return false; }
  return true;
}
export function clean(s) { return String(s || '').replace(/\s+/g, ' ').trim().slice(0, 140); }
export function toItem(v) { return { id: v.id, t: clean(v.snippet && v.snippet.title), a: clean(v.snippet && v.snippet.channelTitle), d: secs(v.contentDetails && v.contentDetails.duration) }; }
export function pick(videos, cc, n = TOP_N) {
  const out = [], seen = new Set();
  for (const v of videos || []) { if (!v || !/^[\w-]{11}$/.test(v.id || '') || seen.has(v.id) || !usable(v, cc)) continue; seen.add(v.id); out.push(toItem(v)); if (out.length >= n) break; }
  return out;
}
export function globalList(byCc, n = TOP_N) {   // pontozás: 1. hely 50 pont … 50. hely 1 pont, összegezve az országokon át; holtversenynél a több országban szereplő nyer
  const S = new Map();
  for (const [cc, L] of Object.entries(byCc)) L.forEach((it, i) => { const e = S.get(it.id) || { it, p: 0, n: 0 }; e.p += FETCH_N - i; e.n++; S.set(it.id, e); });
  return [...S.values()].sort((a, b) => b.p - a.p || b.n - a.n).slice(0, n).map(e => e.it);
}
async function api(cc, key) {
  const u = 'https://www.googleapis.com/youtube/v3/videos?part=snippet,contentDetails,status&chart=mostPopular&videoCategoryId=10&maxResults=' + FETCH_N + '&regionCode=' + cc + '&key=' + encodeURIComponent(key);
  for (let t = 0; t < 3; t++) {
    try { const r = await fetch(u); const j = await r.json(); if (j.error) { if (r.status === 400 || r.status === 404) return { skip: j.error.message }; throw new Error(j.error.message || r.status); } return { items: j.items || [] }; }
    catch (e) { if (t === 2) return { err: String(e.message || e) }; await new Promise(r => setTimeout(r, 1500 * (t + 1))); }
  }
}
async function main() {
  const key = process.env.YT_API_KEY, OUT = process.argv[2] || 'data/charts';
  if (!key) { console.log('::warning::Nincs YT_API_KEY titok – a slágerlisták nem frissültek (Settings → Secrets and variables → Actions).'); return; }
  fs.mkdirSync(OUT, { recursive: true });
  const by = {}, fail = [], now = new Date().toISOString().slice(0, 10);
  for (const cc of COUNTRIES) {
    const r = await api(cc, key);
    if (r.items) { const L = pick(r.items, cc); if (L.length >= 5) { by[cc] = L; fs.writeFileSync(path.join(OUT, cc + '.json'), JSON.stringify({ cc, updated: now, items: L })); continue } fail.push(cc + ': kevés használható (' + L.length + ')') }
    else fail.push(cc + ': ' + (r.skip || r.err));
    // sikertelen ország: a régi fájl marad (ha van), és az index is azt tartja meg
    try { by[cc] = JSON.parse(fs.readFileSync(path.join(OUT, cc + '.json'), 'utf8')).items } catch (e) {}
  }
  if (!Object.keys(by).length) { console.error('Egyetlen lista sem készült el:', fail.join('; ')); process.exit(1) }
  const G = globalList(by); fs.writeFileSync(path.join(OUT, 'GLOBAL.json'), JSON.stringify({ cc: 'GLOBAL', updated: now, items: G }));
  fs.writeFileSync(path.join(OUT, 'index.json'), JSON.stringify({ updated: now, countries: Object.keys(by), top: TOP_N }));
  console.log('Kész:', Object.keys(by).length, 'ország,', G.length, 'globális dal.', fail.length ? 'Hiba/kihagyva: ' + fail.join('; ') : '');
  if (fail.length > COUNTRIES.length / 2) process.exit(1);
}
if (process.argv[1] && import.meta.url === new URL('file://' + path.resolve(process.argv[1])).href) main();
