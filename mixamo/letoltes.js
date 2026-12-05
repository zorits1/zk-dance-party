/* Cutrug – Mixamo tánc-animációk automatikus letöltése (a SAJÁT, belépett böngésződben fut, semmit nem küld sehová a mixamo.com-on kívül).
   Használat: mixamo.com → belépve → kattints rá egy animációra (pl. Hip Hop Dancing) → F12 → Console → (Chrome: írd be: allow pasting, Enter) → ide másold be ezt az egészet → Enter.
   Megkeresi a tánc-animációkat, egyenként letölti FBX-ben, váz nélkül, 30 fps-sel. A böngésző egyszer rákérdez a több fájl letöltésére: engedélyezd.
   Nem hivatalos Mixamo-végpontokat használ (a weboldal saját hívásait) – lassan, kéréseket szüneteltetve dolgozik. Újrafuttatható: a már letöltöttet kihagyja. */
(async () => {
  const API = 'https://www.mixamo.com/api/v1';
  const QUERIES = ['hip hop', 'house dancing', 'breakdance', 'locking', 'popping', 'krump', 'shuffle', 'salsa', 'samba', 'rumba', 'swing dancing', 'thriller', 'jazz', 'twist', 'robot', 'dancing'];
  const MAX = 60;                                                     // legfeljebb ennyi animáció
  const NAME = /danc|hip hop|house|break|bboy|b-boy|salsa|samba|rumba|swing|thriller|macarena|gangnam|lock|popping|krump|shuffle|twist|robot|moonwalk|jazz|ballet|capoeira|belly|tango|waltz|bachata|freeze|toprock/i;
  const log = (...a) => console.log('%c[Cutrug]', 'color:#e91e8c;font-weight:bold', ...a);
  const sleep = ms => new Promise(r => setTimeout(r, ms));

  const tok = localStorage.getItem('access_token');
  if (!tok) { alert('Nem találom a Mixamo-belépést. Lépj be a mixamo.com-on, frissítsd az oldalt, és futtasd újra.'); return; }
  const H = { Authorization: 'Bearer ' + tok, 'X-Api-Key': 'mixamo2', 'X-Requested-With': 'XMLHttpRequest', 'Content-Type': 'application/json' };

  async function api(path, body) {
    for (let i = 0; i < 8; i++) {
      const r = await fetch(API + path, { method: body ? 'POST' : 'GET', headers: H, body: body ? JSON.stringify(body) : undefined });
      if (r.status === 429) { const w = 3000 * (i + 1); log('Túl sok kérés, várok', w / 1000, 'mp-et…'); await sleep(w); continue; }
      if (r.status !== 200 && r.status !== 202) throw new Error('HTTP ' + r.status + ' ' + path.split('?')[0]);
      return r.json();
    }
    throw new Error('túl sok kérés (429) – próbáld később újra');
  }

  // 1) a karakter azonosítója: az oldal saját, már lefutott hívásaiból (character_id=…), különben a tárolóból, különben keresés
  let cid = null;
  try { for (const e of performance.getEntriesByType('resource')) { const m = /character_id=([0-9a-f-]{36})/i.exec(e.name); if (m) cid = m[1]; } } catch (e) {}
  if (!cid) cid = localStorage.getItem('primary_character_id');
  if (!cid) { try { const c = await api('/products?page=1&limit=24&order=&type=Character&query=X%20Bot'); const L = c.results || []; cid = ((L.find(x => /x bot/i.test(x.name)) || L[0]) || {}).id; } catch (e) {} }
  if (!cid) { alert('Nem találom a karakter azonosítóját. Kattints rá egy animációra az oldalon (hogy a karakter betöltődjön), és futtasd újra.'); return; }

  // 2) a tánc-animációk összegyűjtése (csomagok és nem-tánc nevek nélkül, a már letöltöttek nélkül)
  const done = new Set(JSON.parse(localStorage.getItem('cutrug_mx_done') || '[]'));
  const picked = new Map();
  for (const q of QUERIES) {
    if (picked.size >= MAX) break;
    const j = await api('/products?page=1&limit=96&order=&type=Motion%2CMotionPack&query=' + encodeURIComponent(q));
    for (const p of j.results || []) {
      if (picked.size >= MAX) break;
      if ((p.type && /pack/i.test(p.type)) || p.name.includes(',') || !NAME.test(p.name) || done.has(p.id)) continue;
      picked.set(p.id, p.name);
    }
    await sleep(700);
  }
  log(picked.size + ' animáció lesz letöltve:', [...picked.values()].join(' | '));
  if (!picked.size) { alert('Nincs új letölthető tánc-animáció (vagy a keresés nem adott találatot).'); return; }

  // 3) letöltés egyenként: export kérése → várakozás → fájl
  let n = 0;
  for (const [id, name] of picked) {
    try {
      const d = await api('/products/' + id + '?similar=0&character_id=' + cid);
      const gh = d.details.gms_hash;
      const params = (gh.params || []).map(x => x[1]).join(',');         // alapértelmezett értékek
      await api('/animations/export', { character_id: cid, gms_hash: [Object.assign({}, gh, { params })], preferences: { format: 'fbx7', skin: 'false', fps: '30', reducekf: '0' }, product_name: name, type: 'Motion' });
      let url = null;
      for (let k = 0; k < 60; k++) {
        const m = await api('/characters/' + cid + '/monitor');
        if (m.status === 'completed') { url = m.job_result; break; }
        if (m.status === 'failed') throw new Error('a Mixamo nem tudta elkészíteni');
        await sleep(1500);
      }
      if (!url) throw new Error('időtúllépés');
      const f = document.createElement('iframe'); f.style.display = 'none'; f.src = url; document.body.appendChild(f); setTimeout(() => f.remove(), 60000);
      done.add(id); localStorage.setItem('cutrug_mx_done', JSON.stringify([...done]));
      n++; log('✓ ' + n + '/' + picked.size + ' ' + name);
    } catch (e) { log('✗ ' + name + ': ' + e.message); }
    await sleep(2500);
  }
  log('Kész: ' + n + ' animáció letöltve a Letöltések mappába.');
  alert('Kész: ' + n + ' animáció letöltve a Letöltések mappába (.fbx). Tömörítsd őket egy zip-be, és küldd el nekem.');
})();
