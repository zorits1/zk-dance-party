// Védett kiadás (2026-12-06): az index.html beágyazott programkódját összezavarja (obfuszkálja) és tömöríti.
// Használat: npm i javascript-obfuscator@4  →  node tools/build_protected.mjs [kimeneti-mappa=dist]
// A forrás (index.html) változatlan marad; a dist/ mappa a teljes, közzétehető oldal (adatok, képek, videó másolatával).
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const JO = require(process.env.JO_PATH || 'javascript-obfuscator');
const OUT = process.argv[2] || 'dist';
const NOTICE = '/*! Cut The Rug – Dance Party. (c) 2026 Cut The Rug Team. Minden jog fenntartva / All rights reserved. A kód másolása, módosítása és visszafejtése tilos (legal.html). */';
const opt = { compact: true, simplify: true, renameGlobals: false, identifierNamesGenerator: 'hexadecimal',
  stringArray: true, stringArrayThreshold: 0.6, stringArrayEncoding: ['base64'], stringArrayRotate: true, stringArrayShuffle: true,
  splitStrings: false, controlFlowFlattening: false, deadCodeInjection: false, selfDefending: false, debugProtection: false,
  numbersToExpressions: false, transformObjectKeys: false, unicodeEscapeSequence: false, sourceMap: false };
function protect(html) {
  if (process.env.NO_OBF === '1') return html;   // 2026-12-13: gyors kiadás – obfuszkálás nélkül (a védett kód 1,5–2x lassabb a gyenge TV-/telefon-CPU-n)
  let n = 0;
  return html.replace(/<script(?![^>]*\b(src|type="importmap")\b)([^>]*)>([\s\S]*?)<\/script>/g, (m, _a, attrs, code) => {
    if (code.trim().length < 2000) return m;   // az apró indító szkript marad (régi-böngésző ellenőrzés)
    n++; const o = JO.obfuscate(code, opt).getObfuscatedCode();
    return `<script${attrs}>${NOTICE}\n${o}</script>`;
  }).replace(/<!--(?!\s*\[if)[\s\S]*?-->/g, '');   // HTML-megjegyzések ki
}
const skip = new Set(['.git', 'node_modules', OUT, 'tools', 'tests', 'mixamo', 'proto', '.github', 'firebase-rules.json', 'firebase.json', 'v1']);
function copy(src, dst) { fs.mkdirSync(dst, { recursive: true });
  for (const f of fs.readdirSync(src)) { if (skip.has(f) || f.endsWith('.md')) continue;
    const s = path.join(src, f), d = path.join(dst, f);
    if (fs.statSync(s).isDirectory()) copy(s, d); else fs.copyFileSync(s, d); } }
fs.rmSync(OUT, { recursive: true, force: true }); copy('.', OUT);
copy(path.join('tools', 'windows'), path.join(OUT, 'tools', 'windows'));   // a letölthető TV-parancsikon (Admin) – a tools mappa többi része nem kerül ki
for (const f of ['index.html', 'legacy.html']) { const p = path.join(OUT, f); const t0 = Date.now();
  fs.writeFileSync(p, protect(fs.readFileSync(f, 'utf8'))); console.log(f, '→', fs.statSync(p).size, 'bájt', ((Date.now() - t0) / 1000).toFixed(1) + ' s'); }
