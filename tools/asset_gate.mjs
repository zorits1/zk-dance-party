#!/usr/bin/env node
/* Asset-kapu (P0-03, 2026-12-11): minden repóban lévő fájl pontosan egy jegyzék-csoportba tartozik (assets-manifest.json),
   a harmadik féltől származó assetek sha256-ja rögzített, karanténos fájl nem lehet a kiadásban.
   Használat:
     node tools/asset_gate.mjs            ellenőrzés (CI): ismeretlen fájl, eltérő hash, karantén → hiba; a „review” tételeket kilistázza
     node tools/asset_gate.mjs --release  nyilvános kiadás: a „review” tétel is hiba
     node tools/asset_gate.mjs --update   a rögzített hash-ek frissítése (szándékos asset-cserénél) */
import { readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';

const MF = 'assets-manifest.json';
const args = new Set(process.argv.slice(2));
const man = JSON.parse(readFileSync(MF, 'utf8'));
const files = execFileSync('git', ['ls-files', '-z'], { encoding: 'utf8' }).split('\0').filter(Boolean).sort();

const toRe = g => new RegExp('^' + g.replace(/[.+^${}()|[\]\\]/g, '\\$&').replace(/\*\*/g, '\u0000').replace(/\*/g, '[^/]*').replace(/\?/g, '[^/]').replace(/\u0000/g, '.*') + '$');
const groups = man.groups.map(g => ({ ...g, re: g.match.map(toRe) }));
const sha = f => createHash('sha256').update(readFileSync(f)).digest('hex');

const errors = [], byStatus = {}, pinned = {}, seen = new Map();
for (const f of files) {
  const hit = groups.filter(g => g.re.some(r => r.test(f)));
  if (!hit.length) { errors.push(`ismeretlen fájl (nincs jegyzék-csoportja): ${f}`); continue }
  if (hit.length > 1) { errors.push(`több csoportba is illik: ${f} → ${hit.map(g => g.id).join(', ')}`); continue }
  const g = hit[0];
  seen.set(g.id, (seen.get(g.id) || 0) + 1);
  byStatus[g.status] = (byStatus[g.status] || 0) + 1;
  if (g.status === 'quarantine') errors.push(`karanténos fájl a repóban: ${f} (${g.id})`);
  if (g.hash) {
    const h = sha(f);
    pinned[f] = h;
    if (!args.has('--update')) {
      const want = (man.files || {})[f];
      if (!want) errors.push(`új, nem rögzített asset: ${f} (${g.id}) – ellenőrizd a forrást és a licencet, majd --update`);
      else if (want !== h) errors.push(`megváltozott asset: ${f} (${g.id}) – ellenőrizd, majd --update`);
    }
  }
}
for (const f of Object.keys(man.files || {})) if (!files.includes(f) && !args.has('--update')) errors.push(`a jegyzékben szerepel, de nincs a repóban: ${f}`);
for (const g of groups) if (!seen.get(g.id)) console.log(`(figyelmeztetés) üres csoport: ${g.id}`);

if (args.has('--update')) {
  man.files = Object.fromEntries(Object.entries(pinned).sort());
  writeFileSync(MF, JSON.stringify(man, null, 2) + '\n');
  console.log(`jegyzék frissítve: ${Object.keys(pinned).length} rögzített hash`);
}

const review = groups.filter(g => g.status === 'review' && seen.get(g.id));
console.log(`fájlok: ${files.length} · ` + Object.entries(byStatus).map(([k, v]) => `${k}: ${v}`).join(' · '));
if (review.length) {
  console.log('Jogi/tulajdonosi megerősítésre vár (nyilvános kiadás előtt döntés kell):');
  for (const g of review) console.log(`  - ${g.title} [${g.id}, ${seen.get(g.id)} fájl]: ${g.review || g.license}`);
  if (args.has('--release')) errors.push(`${review.length} csoport még „review” állapotú – nyilvános kiadás nem engedélyezett`);
}
if (errors.length) { console.error('ASSET-KAPU: HIBA'); for (const e of errors) console.error('  ✘ ' + e); process.exit(1) }
console.log('ASSET-KAPU: RENDBEN');
